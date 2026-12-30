"""v1.11.0: gravador do áudio (e vídeo) do SDR, a qualquer momento ou automático da passagem.

* **● Gravar / ■ Parar** no Receptor SDR grava a qualquer momento (não só de AOS a LOS); a gravação automática da
  passagem continua como antes ("Gravar passagens automaticamente") e não interrompe uma gravação manual.
* Durante a gravação: tempo e tamanho no próprio botão e na linha de estado.
* **Vídeo (MP4)**: junto do WAV grava o MP4 com o waterfall, os dados da passagem e o mesmo áudio
  (``media_export.Encoder``, 10 quadros/s), para compartilhar no WhatsApp.
* Ao terminar: ``<base>.json`` com satélite, modo, frequência, início, fim e duração; a lista de gravações
  (``recordings_dialog``) toca, renomeia, apaga, salva como e compartilha.
"""
from __future__ import annotations

import collections
from datetime import datetime, timezone

import numpy as np

from . import dsp, recordings


class SdrRecorder:
    def __init__(self, panel):
        self.panel = panel
        self.kind = ""             # "" | "manual" | "auto"
        self.stem = ""
        self.started: datetime | None = None
        self.encoder = None
        self._audio: collections.deque = collections.deque(maxlen=600)   # ~60 s de folga
        self.last_error = ""
        self._closing: list = []    # codificadores fechando o MP4 (mantidos vivos até o fim)

    # ------------------------------------------------------------ estado
    @property
    def active(self) -> bool:
        return bool(self.kind)

    @property
    def folder(self):
        return recordings.folder_for(self.panel.w.config.dir)

    def elapsed(self) -> float:
        if not self.started:
            return 0.0
        return (datetime.now(timezone.utc) - self.started).total_seconds()

    def size(self) -> int:
        return sum(p.stat().st_size for p in recordings.members(self.folder, self.stem)) if self.stem else 0

    def status_text(self) -> str:
        if not self.active:
            return ""
        from .i18n_runtime import tr
        what = tr("Gravando vídeo + áudio {}") if self.encoder is not None else tr("Gravando áudio {}")
        return what.format(recordings.duration_text(self.elapsed())) + " · " + recordings.size_text(self.size())

    # -------------------------------------------------------------- ações
    def start(self, kind: str, snap: dict | None, video: bool, iq: bool = False) -> str:
        """Começa a gravar (o receptor precisa estar ligado). Devolve o nome base ou '' se já gravava."""
        rec = self.panel.receiver
        if self.active or rec is None or not rec.status.running:
            return ""
        snap = snap or {}
        self.started = datetime.now(timezone.utc)
        self.stem = recordings.base_name(snap.get("norad"), snap.get("name", ""), self.started,
                                         manual=(kind == "manual"))
        self.folder.mkdir(parents=True, exist_ok=True)
        recordings.write_meta(self.folder, self.stem, {
            "satellite": snap.get("name", ""), "norad": snap.get("norad", ""), "mode": snap.get("rx_mode", ""),
            "frequency_hz": snap.get("rx_hz"), "started": self.started.isoformat(timespec="seconds"),
            "manual": kind == "manual", "video": bool(video)})
        rec.start_recording(self.folder, self.stem, iq)
        self.kind = kind
        self._audio.clear()
        self.encoder = None
        if video:
            from . import media_export
            if media_export.available():
                try:
                    self.encoder = media_export.Encoder(self.folder / f"{self.stem}.mp4", video=True,
                                                        on_done=self._video_done)
                    self.encoder.start()
                except Exception as exc:
                    self.encoder = None
                    self.last_error = f"Vídeo indisponível: {exc}"
            else:
                self.last_error = "Vídeo indisponível nesta versão do Qt"
        return self.stem

    def stop(self) -> str:
        if not self.active:
            return ""
        rec = self.panel.receiver
        if rec is not None:
            rec.stop_recording()
        stem, started = self.stem, self.started
        ended = datetime.now(timezone.utc)
        wav = self.folder / f"{stem}.wav"
        seconds = recordings.wav_seconds(wav)
        recordings.write_meta(self.folder, stem, {
            "ended": ended.isoformat(timespec="seconds"),
            "seconds": seconds if seconds is not None else (ended - started).total_seconds()})
        if self.encoder is not None:
            self.feed_video(final=True)
            enc, self.encoder = self.encoder, None
            self._closing.append(enc)
            enc.stop()
        self.kind = ""
        return stem

    # ----------------------------------------------------- áudio e vídeo
    def on_audio(self, audio: np.ndarray):
        """Chamado na thread do receptor; só enfileira (deque é seguro entre threads)."""
        if self.encoder is not None and self.kind:
            self._audio.append(dsp.float_to_pcm16(audio))

    def feed_video(self, final: bool = False):
        """10 Hz na thread da interface: áudio acumulado + um quadro novo."""
        enc = self.encoder
        if enc is None:
            return
        while self._audio:
            enc.push_audio(self._audio.popleft())
        if not final:
            from .video_frame import compose
            enc.push_frame(compose(self.panel.waterfall.snapshot_image(), self.panel.video_info()))

    def _video_done(self, path, error):
        self._closing = [e for e in self._closing if not e.finished]
        if error:
            self.panel.w.log(f"Vídeo da gravação com erro: {error}")
        else:
            from .media_export import video_codec
            self.panel.w.log(f"Vídeo da gravação salvo: {path} ({video_codec(path) or 'codec ?'})")
