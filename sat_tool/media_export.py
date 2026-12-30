"""v1.11.0: arquivos para compartilhar (M4A e MP4) gerados pelo próprio programa, sem programa externo.

Pedido do operador (29 e 30/12/2026): gravar o áudio do SDR, salvar e compartilhar; gravar também o vídeo, "só o que
precisa e não a tela inteira. Salvando localmente e compartilhando em whatsapp".

* O áudio continua gravado em WAV 48 kHz (robusto: um corte de energia não estraga o que já foi escrito). Para o
  WhatsApp, o WAV é convertido em **M4A (AAC)**, que toca direto na conversa e fica ~10× menor (64 kbit/s mono).
* O vídeo é montado pelo programa: waterfall do RTL-SDR + dados da passagem (satélite, elevação, azimute, frequência,
  tempo para o LOS, indicativo e hora UTC) + o áudio do SDR, em **MP4 (H.264 + AAC)**, 960×540 a 10 quadros/s.
  WhatsApp aceita MP4 H.264/AAC; ~650 kbit/s dá ~50 MB numa passagem de 10 min (limite padrão de vídeo: 64–100 MB;
  como documento, até 2 GB).

Os codificadores são os do Qt Multimedia (FFmpeg embutido no PySide6, QVideoFrameInput/QAudioBufferInput, Qt ≥ 6.8).
No Windows o H.264 vem do Media Foundation; onde não houver H.264 (algumas distribuições Linux), o Qt escolhe outro
codec de vídeo do MP4 e a tela de gravações avisa que pode não tocar no WhatsApp.
"""
from __future__ import annotations

import collections
import wave
from pathlib import Path

VIDEO_SIZE = (960, 540)
VIDEO_FPS = 10
VIDEO_BITRATE = 600_000
AUDIO_BITRATE = 64_000
AUDIO_RATE = 48_000
CHUNK_FRAMES = 4_800           # 0,1 s de áudio por buffer


def _mm():
    from PySide6 import QtMultimedia as mm
    return mm


def available() -> bool:
    """QVideoFrameInput/QAudioBufferInput existem (Qt ≥ 6.8)."""
    try:
        mm = _mm()
        return hasattr(mm, "QAudioBufferInput") and hasattr(mm, "QVideoFrameInput")
    except Exception:
        return False


def h264_supported() -> bool:
    try:
        mm = _mm()
        fmt = mm.QMediaFormat(mm.QMediaFormat.FileFormat.MPEG4)
        return mm.QMediaFormat.VideoCodec.H264 in fmt.supportedVideoCodecs(mm.QMediaFormat.ConversionMode.Encode)
    except Exception:
        return False


def video_codec(path) -> str:
    """Codec de vídeo de um MP4 pelo átomo da amostra: 'H.264' (avc1), 'MPEG-4' (mp4v) ou ''."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return ""
    if b"avc1" in data:
        return "H.264"
    if b"hvc1" in data or b"hev1" in data:
        return "H.265"
    if b"mp4v" in data:
        return "MPEG-4"
    return ""


def _audio_format():
    mm = _mm()
    fmt = mm.QAudioFormat()
    fmt.setSampleRate(AUDIO_RATE)
    fmt.setChannelCount(1)
    fmt.setSampleFormat(mm.QAudioFormat.SampleFormat.Int16)
    return fmt


class Encoder:
    """Grava M4A (só áudio) ou MP4 (vídeo + áudio) a partir de PCM 16 bits 48 kHz mono e QImage.

    Uso no laço de eventos do Qt (thread da interface): ``start()``, ``push_audio()``/``push_frame()`` e ``stop()``;
    ``on_done(path, error)`` é chamado quando o arquivo fecha. O tempo vem do áudio: cada quadro de vídeo recebe o
    instante do áudio já enviado, então som e imagem não se separam mesmo se a interface atrasar.
    """

    def __init__(self, path, *, video: bool, on_done=None, size=VIDEO_SIZE, fps=VIDEO_FPS):
        from PySide6.QtCore import QSize, QUrl
        mm = _mm()
        self.path = Path(path)
        self.video = bool(video)
        self.on_done = on_done
        self.error = ""
        self.finished = False
        self._audio_q: collections.deque = collections.deque()
        self._video_q: collections.deque = collections.deque(maxlen=fps * 4)
        self._samples = 0
        self._last_frame_us = -1_000_000
        self._stopping = False
        self.session = mm.QMediaCaptureSession()
        self.recorder = mm.QMediaRecorder()
        self.session.setRecorder(self.recorder)
        if self.video:
            fmt = mm.QMediaFormat(mm.QMediaFormat.FileFormat.MPEG4)
            if h264_supported():
                fmt.setVideoCodec(mm.QMediaFormat.VideoCodec.H264)
            fmt.setAudioCodec(mm.QMediaFormat.AudioCodec.AAC)
            self.recorder.setVideoResolution(QSize(*size))
            self.recorder.setVideoFrameRate(fps)
            self.recorder.setVideoBitRate(VIDEO_BITRATE)
            self.video_in = mm.QVideoFrameInput()
            self.session.setVideoFrameInput(self.video_in)
            self.video_in.readyToSendVideoFrame.connect(self._drain)
        else:
            fmt = mm.QMediaFormat(mm.QMediaFormat.FileFormat.Mpeg4Audio)
            fmt.setAudioCodec(mm.QMediaFormat.AudioCodec.AAC)
            self.video_in = None
        self.recorder.setMediaFormat(fmt)
        self.recorder.setAudioBitRate(AUDIO_BITRATE)
        self.recorder.setAudioSampleRate(AUDIO_RATE)
        self.recorder.setAudioChannelCount(1)
        self.recorder.setEncodingMode(mm.QMediaRecorder.EncodingMode.AverageBitRateEncoding)
        self.recorder.setOutputLocation(QUrl.fromLocalFile(str(self.path)))
        self.audio_in = mm.QAudioBufferInput()
        self.session.setAudioBufferInput(self.audio_in)
        self.audio_in.readyToSendAudioBuffer.connect(self._drain)
        self.recorder.errorOccurred.connect(self._error)
        self.recorder.recorderStateChanged.connect(self._state)
        self._fmt = _audio_format()

    # -------------------------------------------------------------- entrada
    def start(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.recorder.record()

    @property
    def seconds(self) -> float:
        return self._samples / AUDIO_RATE

    def push_audio(self, pcm16: bytes):
        """PCM 16 bits, 48 kHz, mono (bytes)."""
        if self._stopping or not pcm16:
            return
        self._audio_q.append(bytes(pcm16))
        self._drain()

    def push_frame(self, image):
        """QImage do quadro atual; recebe o instante do áudio já enfileirado."""
        if not self.video or self._stopping:
            return
        queued = sum(len(b) for b in self._audio_q) // 2
        start_us = int((self._samples + queued) * 1_000_000 / AUDIO_RATE)
        step = 1_000_000 // VIDEO_FPS
        if start_us < self._last_frame_us + step:
            if start_us <= self._last_frame_us - step:
                return          # áudio atrasado: pula o quadro em vez de repetir o instante
            start_us = self._last_frame_us + step
        self._last_frame_us = start_us
        self._video_q.append((image, start_us))
        self._drain()

    def stop(self):
        if self._stopping:
            return
        self._stopping = True
        self._drain()
        self._maybe_close()

    # ------------------------------------------------------------- internos
    def _drain(self, *args):
        if self.finished or self.audio_in is None:
            return
        mm = _mm()
        while self._audio_q:
            data = self._audio_q[0]
            buf = mm.QAudioBuffer(data, self._fmt, int(self._samples * 1_000_000 / AUDIO_RATE))
            if not self.audio_in.sendAudioBuffer(buf):
                break
            self._audio_q.popleft()
            self._samples += len(data) // 2
        if self.video_in is not None:
            while self._video_q:
                image, start_us = self._video_q[0]
                if start_us > self._samples * 1_000_000 / AUDIO_RATE + 200_000:
                    break       # imagem à frente do áudio: espera o som chegar
                frame = mm.QVideoFrame(image)
                frame.setStartTime(start_us)
                frame.setEndTime(start_us + 1_000_000 // VIDEO_FPS)
                if not self.video_in.sendVideoFrame(frame):
                    break
                self._video_q.popleft()
        if self._stopping:
            self._maybe_close()

    def _maybe_close(self):
        if self._audio_q or self.recorder is None:
            return
        if self.recorder.recorderState() == _mm().QMediaRecorder.RecorderState.StoppedState:
            if not self.finished and self.error:
                self._finish()
            return
        self.recorder.stop()

    def _error(self, err, text):
        self.error = text or str(err)
        if self.recorder is not None and self.recorder.recorderState() == _mm().QMediaRecorder.RecorderState.StoppedState:
            self._finish()

    def _state(self, state):
        if state == _mm().QMediaRecorder.RecorderState.StoppedState and (self._stopping or self.error):
            self._finish()

    def _finish(self):
        if self.finished:
            return
        self.finished = True
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self._release)
        if self.on_done is not None:
            try:
                self.on_done(self.path, self.error)
            except Exception:
                pass


    def _release(self):
        """Solta os objetos do Qt Multimedia logo que o arquivo fecha (não deixar para o fim do programa)."""
        for name in ("audio_in", "video_in", "recorder", "session"):
            obj = getattr(self, name, None)
            if obj is not None:
                try:
                    obj.disconnect()
                except (RuntimeError, TypeError):
                    pass
                obj.deleteLater()
            setattr(self, name, None)


def convert_wav(wav_path, out_path=None, on_done=None) -> Encoder:
    """WAV 16 bits mono → M4A (AAC 64 kbit/s), mais rápido que o tempo real. Reamostra se não for 48 kHz."""
    import numpy as np
    wav_path = Path(wav_path)
    out = Path(out_path) if out_path else wav_path.with_suffix(".m4a")
    with wave.open(str(wav_path), "rb") as w:
        rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width != 2:
        raise ValueError("WAV precisa ser PCM 16 bits")
    pcm = np.frombuffer(raw, dtype="<i2")
    if channels > 1:
        pcm = pcm.reshape(-1, channels).mean(axis=1).astype("<i2")
    if rate != AUDIO_RATE and len(pcm):
        n = int(len(pcm) * AUDIO_RATE / rate)
        pcm = np.interp(np.linspace(0, len(pcm) - 1, n), np.arange(len(pcm)), pcm).astype("<i2")
    enc = Encoder(out, video=False, on_done=on_done)
    enc.start()
    data = pcm.tobytes()
    step = CHUNK_FRAMES * 2
    for i in range(0, len(data), step):
        enc.push_audio(data[i:i + step])
    enc.stop()
    return enc


def wait(encoder: Encoder, timeout_ms: int = 120_000) -> str:
    """Espera o arquivo fechar (testes e autoteste do binário). Devolve o erro ('' se deu certo)."""
    from PySide6.QtCore import QEventLoop, QTimer, QElapsedTimer
    clock = QElapsedTimer()
    clock.start()
    loop = QEventLoop()
    while not encoder.finished and clock.elapsed() < timeout_ms:
        QTimer.singleShot(50, loop.quit)
        loop.exec()
    if not encoder.finished:
        return "tempo esgotado"
    return encoder.error
