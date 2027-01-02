"""Painel SDR / Equipamentos / Telemetria (v1.4.0), acoplável à janela principal.

- RTL-SDR embutido: detecção automática, Doppler em tempo real (4 Hz), áudio, waterfall,
  gravação automática das passagens e decodificação conforme o pipeline do transmissor.
- Equipamentos RX/TX separados: FT-817/818/857/897 e Hamlib rigctld (o TS-2000 segue com o
  Auto CAT existente). Rádios só recebem frequências com autorização explícita; nunca PTT.
- Telemetria: AFSK 1200 interno, SoundModem UZ7HO por KISS TCP, satnogs-decoders, CSV e SatNOGS.
"""
from __future__ import annotations

import collections
import queue
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .qt_compat import (Qt, QTimer, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QScrollArea,
                        QPushButton, QLineEdit, QComboBox, QGroupBox, QTabWidget, QCheckBox,
                        QTableWidget, QTableWidgetItem, QHeaderView, QDoubleSpinBox,
                        QAbstractItemView, QMessageBox, QProgressBar, QUrl)
from . import aprs_info, ax25, dsp, rigs, rtl_driver, sdr, telemetry
from .audio_ring import AudioRing

from PySide6.QtGui import QImage, QPainter, QColor, QPen, QDesktopServices
from PySide6.QtWidgets import QDockWidget, QSlider, QPlainTextEdit, QSplitter
from PySide6.QtCore import QIODevice


class RingDevice(QIODevice):
    """v1.6.0: a placa de som puxa o áudio (modo pull) direto do AudioRing, sem depender do timer da GUI."""

    def __init__(self, ring: AudioRing, parent=None, debug=None):
        super().__init__(parent)
        self.ring = ring
        self.debug = debug
        self.open(QIODevice.ReadOnly)

    def readData(self, maxlen):
        n = max(0, int(maxlen) // 2)
        if not n:
            return b""
        debug = self.debug
        if debug is not None and debug.enabled:
            level, before = self.ring.level_ms, self.ring.underruns
            data = self.ring.pull(n)
            debug.pull(n, level, self.ring.underruns != before)
            return dsp.float_to_pcm16(data)
        return dsp.float_to_pcm16(self.ring.pull(n))

    def writeData(self, data):
        return 0

    def bytesAvailable(self):
        return 48_000 + super().bytesAvailable()

    def isSequential(self):
        return True


FILTERS = {"FM": (6000, 10000, 12000, 16000), "USB": (1800, 2400, 2800, 3600),
           "LSB": (1800, 2400, 2800, 3600), "CW": (200, 500, 800, 1000)}


def colormap() -> np.ndarray:
    """Paleta 256 cores (preto → azul → ciano → amarelo → vermelho), ARGB32."""
    stops = [(0, (5, 8, 25)), (70, (15, 40, 140)), (130, (0, 180, 210)),
             (190, (250, 230, 60)), (255, (250, 60, 30))]
    out = np.zeros((256, 3))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        t = np.linspace(0, 1, b - a + 1)[:, None]
        out[a:b + 1] = np.array(ca) * (1 - t) + np.array(cb) * t
    rgb = out.astype(np.uint32)
    return (0xFF000000 | (rgb[:, 0] << 16) | (rgb[:, 1] << 8) | rgb[:, 2]).astype(np.uint32)


ZOOMS = [("±12 kHz", 12_000), ("±25 kHz", 25_000), ("±50 kHz", 50_000), ("±100 kHz", 100_000),
         ("±250 kHz", 250_000), ("±480 kHz", 480_000)]


def sdr_rec_clock(seconds: float) -> str:
    s = int(max(0, seconds))
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


class WaterfallWidget(QWidget):
    """Waterfall com marcas do canal/filtro e do transponder; clique sintoniza (sinal tuned)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(90)
        self.lut = colormap()
        self.rows = 180
        self.width_px = 600
        self.image = np.zeros((self.rows, self.width_px), dtype=np.uint32) | 0xFF050819
        self.span_hz = 50_000
        self.floor_db = -110.0
        self.range_db = 50.0
        self.auto_floor = True
        self.channel_hz = 0      # frequência do canal (absoluta)
        self.filter_hz = 12_000
        self.band = None         # (baixa, alta) do transponder já com Doppler
        self.last_spectrum = None
        self.on_click = lambda delta_hz: None
        self.on_filter = lambda width_hz: None
        self.average = 0.0          # 0 = sem média; até 0.9 suaviza as linhas
        self._avg_row = None
        self._drag = False
        self.setCursor(Qt.CrossCursor)
        self.setToolTip("Clique para sintonizar o sinal; o Doppler continua corrigindo")

    def push(self, spectrum_db: np.ndarray, center_hz: int):
        if not self.channel_hz:
            return
        n = len(spectrum_db)
        bin_hz = dsp.SDR_RATE / n
        mid = n // 2 + (self.channel_hz - center_hz) / bin_hz
        half = self.span_hz / bin_hz
        lo, hi = int(max(0, mid - half)), int(min(n, mid + half))
        if hi - lo < 4:
            return
        seg = spectrum_db[lo:hi]
        self.last_spectrum = seg
        if self.auto_floor:
            self.floor_db = float(np.percentile(seg, 20)) - 3
        row = np.interp(np.linspace(0, len(seg) - 1, self.width_px), np.arange(len(seg)), seg)
        if self.average and self._avg_row is not None and len(self._avg_row) == len(row):
            row = self.average * self._avg_row + (1 - self.average) * row
        self._avg_row = row
        idx = np.clip((row - self.floor_db) / max(self.range_db, 1) * 255, 0, 255).astype(np.uint8)
        self.image = np.roll(self.image, 1, axis=0)
        self.image[0] = self.lut[idx]
        self.update()

    def resizeEvent(self, event):
        w = max(200, self.width())
        if w != self.width_px:
            self.width_px = w
            self.image = np.zeros((self.rows, w), dtype=np.uint32) | 0xFF050819
        super().resizeEvent(event)

    def _x(self, hz: float) -> float:
        return (hz - (self.channel_hz - self.span_hz)) / (2 * self.span_hz) * self.width()

    def paintEvent(self, event):
        p = QPainter(self)
        img = QImage(self.image.data, self.width_px, self.rows, self.width_px * 4, QImage.Format_ARGB32)
        p.drawImage(self.rect(), img)
        if self.channel_hz:
            if self.band:
                p.fillRect(int(self._x(self.band[0])), 0, max(1, int(self._x(self.band[1]) - self._x(self.band[0]))),
                           6, QColor(120, 220, 160, 200))
            x0, x1 = self._x(self.channel_hz - self.filter_hz / 2), self._x(self.channel_hz + self.filter_hz / 2)
            p.fillRect(int(x0), 0, max(1, int(x1 - x0)), self.height(), QColor(255, 255, 255, 28))
            p.setPen(QPen(QColor(255, 80, 80), 1))
            xc = int(self._x(self.channel_hz))
            p.drawLine(xc, 0, xc, self.height())
            p.setPen(QColor(220, 235, 245))
            p.drawText(6, self.height() - 6, f"{self.channel_hz / 1e6:.4f} MHz · ±{self.span_hz / 1e3:.0f} kHz")
        p.end()

    def snapshot_image(self) -> QImage:
        """v1.11.0: cópia do waterfall com a marca do canal, para o vídeo da gravação (sem depender da janela)."""
        img = QImage(self.image.data, self.width_px, self.rows, self.width_px * 4, QImage.Format_ARGB32).copy()
        if self.channel_hz:
            p = QPainter(img)
            span = 2 * self.span_hz or 1
            x = lambda hz: (hz - (self.channel_hz - self.span_hz)) / span * self.width_px
            if self.band:
                p.fillRect(int(x(self.band[0])), 0, max(1, int(x(self.band[1]) - x(self.band[0]))), 4,
                           QColor(120, 220, 160, 200))
            p.setPen(QPen(QColor(255, 80, 80), 1))
            xc = int(x(self.channel_hz))
            p.drawLine(xc, 0, xc, self.rows)
            p.end()
        return img

    def _edge_hit(self, x: float) -> bool:
        if not self.channel_hz:
            return False
        left, right = self._x(self.channel_hz - self.filter_hz / 2), self._x(self.channel_hz + self.filter_hz / 2)
        return min(abs(x - left), abs(x - right)) <= 6

    def mousePressEvent(self, event):
        if not self.channel_hz:
            return
        pos = event.position().x() if hasattr(event, "position") else event.x()
        if self._edge_hit(pos):  # arrastar a borda ajusta a largura do filtro
            self._drag = True
            return
        delta = (pos / max(1, self.width()) - 0.5) * 2 * self.span_hz
        self.on_click(int(round(delta / 10) * 10))

    def mouseMoveEvent(self, event):
        pos = event.position().x() if hasattr(event, "position") else event.x()
        self.setCursor(Qt.SizeHorCursor if (self._drag or self._edge_hit(pos)) else Qt.CrossCursor)
        if self._drag:
            hz_per_px = 2 * self.span_hz / max(1, self.width())
            self.filter_hz = max(100, int(abs(pos - self.width() / 2) * 2 * hz_per_px))
            self.update()

    def mouseReleaseEvent(self, event):
        if self._drag:
            self._drag = False
            self.on_filter(int(self.filter_hz))


class SdrPanel(QWidget):
    """Conteúdo do dock "SDR · Equipamentos · Telemetria"."""

    def __init__(self, window):
        super().__init__(window)
        self.w = window
        self.cfg = window.config.values
        self.receiver: sdr.SdrReceiver | None = None
        self.devices: list[sdr.SdrDevice] = []
        self._asked_devices: set[str] = set()
        self._audio_q: collections.deque = collections.deque(maxlen=50)  # mantido por compatibilidade
        self.ring = AudioRing()
        self.ring_dev = None
        self.records: list[dict] = []
        self.heard: dict = {}
        self._detached: dict = {}
        self._known_devices: set = set()
        self._startup_detect = True
        self._spec_q: queue.Queue = queue.Queue(maxsize=4)
        self._frame_q: queue.Queue = queue.Queue()
        self._decoded_q: queue.Queue = queue.Queue()
        self.sink = None
        self.sink_io = None
        self.rx_rig = None
        self.tx_rig = None
        self.dispatch = rigs.DopplerDispatcher(threshold_hz=int(self.cfg.get("tune_threshold_hz", 10) or 10))
        self.kiss: telemetry.KissTcpClient | None = None
        self.decoder = telemetry.TelemetryDecoder(window.config.dir)
        self.tlm_log = telemetry.TelemetryLog(window.config.dir / "telemetria")
        self.last_snapshot: dict | None = None
        self._was_visible = False
        from .crash_diagnostics import diagnostic_dir
        from .rx_debug import RxAudioDebug
        self.rx_debug = RxAudioDebug(diagnostic_dir())
        self._sink_state = ""
        from .sdr_recorder import SdrRecorder
        self.recorder = SdrRecorder(self)
        self._build()
        self.fast = QTimer(self)
        self.fast.timeout.connect(self.fast_tick)
        self.fast.start(250)
        self.ui_timer = QTimer(self)
        self.ui_timer.timeout.connect(self.drain)
        self.ui_timer.start(40)
        self.video_timer = QTimer(self)          # v1.11.0: 10 quadros/s do vídeo da gravação
        self.video_timer.timeout.connect(self.recorder.feed_video)
        self.video_timer.start(100)
        self.detect_timer = QTimer(self)
        self.detect_timer.timeout.connect(self.detect)
        self.detect_timer.start(5000)
        QTimer.singleShot(2500, self.detect)
        self._prep_running = False
        self._prep_offered = False
        QTimer.singleShot(4000, self.check_preparation)
        self.change_wf_height()
        if self.cfg.get("kiss_enabled"):
            QTimer.singleShot(1500, self.start_kiss)

    # ----------------------------------------------------------------- UI
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 2, 4, 2)
        tabs = QTabWidget()
        root.addWidget(tabs)

        # --- Receptor
        rx_page = QWidget(); rl = QVBoxLayout(rx_page); rl.setContentsMargins(2, 2, 2, 2)
        bar = QHBoxLayout()
        self.sdr_led = QPushButton("Receptor: DESLIGADO")
        self.sdr_led.setMinimumWidth(150)
        self.sdr_led.setToolTip("Liga/desliga o receptor RTL-SDR (desligar fica salvo até você ligar de novo)")
        self.sdr_led.clicked.connect(self.toggle_sdr)
        bar.addWidget(self.sdr_led)
        self.device_combo = QComboBox(); self.device_combo.setMinimumWidth(170)
        bar.addWidget(self.device_combo)
        self.rx_info = QLabel("RX —"); self.rx_info.setStyleSheet("color:#7ee5d4;font-weight:700")
        bar.addWidget(self.rx_info, 1)
        self.level = QProgressBar(); self.level.setRange(0, 100); self.level.setTextVisible(False)
        self.level.setFixedWidth(90); self.level.setMaximumHeight(10)
        bar.addWidget(QLabel("Nível")); bar.addWidget(self.level)
        bar.addWidget(QLabel("Zoom"))
        self.zoom = QComboBox()
        for label, hz in ZOOMS:
            self.zoom.addItem(label, hz)
        self.zoom.setCurrentIndex(2)
        self.zoom.currentIndexChanged.connect(lambda *_: setattr(self.waterfall, "span_hz", int(self.zoom.currentData())))
        bar.addWidget(self.zoom)
        bar.addWidget(QLabel("Vol"))
        self.volume = QSlider(Qt.Horizontal); self.volume.setRange(0, 100); self.volume.setFixedWidth(80)
        self.volume.setValue(int(float(self.cfg.get("sdr_volume", 0.8)) * 100))
        self.volume.valueChanged.connect(self.change_volume)
        bar.addWidget(self.volume)
        bar.addWidget(QLabel("Squelch"))
        self.squelch = QSlider(Qt.Horizontal); self.squelch.setRange(0, 100); self.squelch.setFixedWidth(80)
        self.squelch.setValue(int(self.cfg.get("sdr_squelch_pct", 0)))
        self.squelch.setToolTip("Qualidade mínima do sinal para abrir o áudio (0 = sempre aberto). "
                                "A barra Nível mostra a qualidade atual: FM pelo ruído, SSB/CW pelo SNR.")
        self.squelch.valueChanged.connect(self.change_squelch)
        bar.addWidget(self.squelch)
        bar.addWidget(QLabel("Faixa dB"))
        self.contrast = QSlider(Qt.Horizontal); self.contrast.setRange(15, 90); self.contrast.setValue(50)
        self.contrast.setFixedWidth(70)
        self.contrast.valueChanged.connect(lambda v: setattr(self.waterfall, "range_db", float(v)))
        bar.addWidget(self.contrast)
        rl.addLayout(bar)
        bar2 = QHBoxLayout()
        bar2.addWidget(QLabel("Filtro"))
        self.filter_combo = QComboBox()
        self.filter_combo.setToolTip("Largura de banda do receptor; também é possível arrastar as bordas do filtro no waterfall")
        self.filter_combo.currentIndexChanged.connect(self.change_filter)
        bar2.addWidget(self.filter_combo)
        bar2.addWidget(QLabel("Velocidade"))
        self.wf_speed = QComboBox()
        for rows in (5, 10, 20, 30):
            self.wf_speed.addItem(f"{rows} linhas/s", rows)
        self.wf_speed.setCurrentIndex(max(0, self.wf_speed.findData(int(self.cfg.get("wf_rows_per_s", 20)))))
        self.wf_speed.currentIndexChanged.connect(self.change_wf_speed)
        bar2.addWidget(self.wf_speed)
        bar2.addWidget(QLabel("Média"))
        self.wf_avg = QSlider(Qt.Horizontal); self.wf_avg.setRange(0, 90); self.wf_avg.setFixedWidth(70)
        self.wf_avg.setValue(int(self.cfg.get("wf_average", 0)))
        self.wf_avg.valueChanged.connect(lambda v: (setattr(self.waterfall, "average", v / 100),
                                                    self.cfg.__setitem__("wf_average", int(v))))
        bar2.addWidget(self.wf_avg)
        bar2.addWidget(QLabel("Altura"))
        self.wf_height = QComboBox()
        for px in (90, 140, 200, 280, 380):
            self.wf_height.addItem(f"{px} px", px)
        self.wf_height.setCurrentIndex(max(0, self.wf_height.findData(int(self.cfg.get("wf_height", 90)))))
        self.wf_height.currentIndexChanged.connect(self.change_wf_height)
        bar2.addWidget(self.wf_height)
        bar2.addStretch(1)
        # v1.11.0: gravar a qualquer momento, com vídeo opcional, e lista das gravações
        self.rec_btn = QPushButton("● Gravar")
        self.rec_btn.setToolTip("Grava agora o áudio do receptor em WAV (e o vídeo, se marcado), até você parar")
        self.rec_btn.clicked.connect(self.toggle_manual_recording)
        bar2.addWidget(self.rec_btn)
        self.rec_video = QCheckBox("Vídeo (MP4)")
        self.rec_video.setToolTip("Junto do áudio, grava um MP4 com o waterfall e os dados da passagem "
                                  "(satélite, elevação, frequência, tempo para o LOS), pronto para o WhatsApp")
        self.rec_video.setChecked(bool(self.cfg.get("sdr_record_video", False)))
        self.rec_video.toggled.connect(lambda v: self.cfg.__setitem__("sdr_record_video", bool(v)))
        bar2.addWidget(self.rec_video)
        self.rec_list_btn = QPushButton("Gravações…")
        self.rec_list_btn.setToolTip("Tocar, renomear, apagar, salvar como e compartilhar as gravações")
        self.rec_list_btn.clicked.connect(self.open_recordings)
        bar2.addWidget(self.rec_list_btn)
        self.detach_wf = QPushButton("⇱ Destacar waterfall")
        self.detach_wf.clicked.connect(lambda: self.toggle_detached("waterfall"))
        bar2.addWidget(self.detach_wf)
        rl.addLayout(bar2)
        self.waterfall = WaterfallWidget()
        self.waterfall.span_hz = int(self.zoom.currentData())
        self.waterfall.on_click = self.click_tune
        self.waterfall.on_filter = self.drag_filter
        self.waterfall.average = self.wf_avg.value() / 100
        self.wf_holder = QVBoxLayout()
        self.wf_holder.addWidget(self.waterfall, 1)
        rl.addLayout(self.wf_holder, 1)
        self.sdr_status = QLabel("RTL-SDR: aguardando detecção")
        self.sdr_status.setWordWrap(True)
        self.sdr_status.setStyleSheet("color:#a8cee0;font-size:11px")
        rl.addWidget(self.sdr_status)
        tabs.addTab(rx_page, "Receptor SDR")

        # --- Equipamentos RX/TX
        eq = QWidget(); g = QGridLayout(eq)
        self.rx_dev = QComboBox(); self.tx_dev = QComboBox()
        for key, label in rigs.RIG_MODELS.items():
            self.rx_dev.addItem(label, key)
            if key != "SDR":
                self.tx_dev.addItem(label, key)
        self._select(self.rx_dev, self.cfg.get("rx_device", "TS-2000"))
        self._select(self.tx_dev, self.cfg.get("tx_device", "TS-2000"))
        g.addWidget(QLabel("RX (downlink)"), 0, 0); g.addWidget(self.rx_dev, 0, 1, 1, 3)
        g.addWidget(QLabel("TX (uplink)"), 1, 0); g.addWidget(self.tx_dev, 1, 1, 1, 3)
        self.ft_port = QComboBox(); self.ft_port.setEditable(True)
        self.ft_baud = QComboBox(); [self.ft_baud.addItem(b) for b in ("1200", "4800", "9600", "19200", "38400", "57600", "115200")]
        self.ft_baud.setCurrentText(str(self.cfg.get("ft817_baud", "9600")))
        g.addWidget(QLabel("Porta serial / baud (Yaesu, ICOM, Kenwood)"), 2, 0); g.addWidget(self.ft_port, 2, 1); g.addWidget(self.ft_baud, 2, 2)
        # v1.9.0: ICOM CI-V — modelo define o endereço de fábrica (o mesmo xx da linha CAT do manual)
        self.icom_model = QComboBox()
        for model, address in rigs.ICOM_ADDRESSES.items():
            self.icom_model.addItem(f"{model} · CI-V {address:02X}h", address)
        self._select(self.icom_model, int(self.cfg.get("icom_address", rigs.ICOM_ADDRESSES["IC-746"])))
        self.icom_model.setToolTip("Endereço CI-V do rádio ICOM (mude no rádio ou aqui se não for o de fábrica)")
        g.addWidget(self.icom_model, 2, 3)
        self.rig_host = QLineEdit(str(self.cfg.get("rigctld_host", "127.0.0.1:4532")))
        g.addWidget(QLabel("rigctld host:porta"), 3, 0); g.addWidget(self.rig_host, 3, 1, 1, 2)
        self.rig_connect = QPushButton("Conectar equipamentos")
        self.rig_connect.clicked.connect(self.connect_rigs)
        g.addWidget(self.rig_connect, 4, 0)
        self.rig_doppler = QCheckBox("Doppler automático nos equipamentos (Yaesu/ICOM/Kenwood/rigctld) — sem PTT")
        self.rig_doppler.toggled.connect(self.arm_rig_doppler)
        g.addWidget(self.rig_doppler, 4, 1, 1, 3)
        self.rig_status = QLabel("TS-2000 continua com o Auto CAT da aba Operação. RX e TX no mesmo rádio: "
                                 "FT-847 usa o modo SAT; ICOM IC-9700/910/9100/821 usam SUB (RX) e MAIN (TX); "
                                 "FTX-1 usa MAIN (RX) e SUB (TX); "
                                 "FT-817 e Yaesu CAT texto usam split (RX no VFO A, TX no VFO B).")
        self.rig_status.setWordWrap(True); self.rig_status.setStyleSheet("color:#a8cee0;font-size:11px")
        g.addWidget(self.rig_status, 5, 0, 1, 4)
        self.rtl_tcp = QLineEdit(str(self.cfg.get("rtl_tcp", "")))
        self.rtl_tcp.setPlaceholderText("opcional: rtl_tcp host:porta (dongle remoto)")
        g.addWidget(QLabel("RTL-SDR remoto"), 6, 0); g.addWidget(self.rtl_tcp, 6, 1, 1, 3)
        self.gain = QComboBox(); self.gain.addItem("Automático", None)
        for db in (0, 9.7, 19.7, 28.0, 33.8, 38.6, 42.1, 44.5, 49.6):
            self.gain.addItem(f"{db} dB", db)
        g.addWidget(QLabel("Ganho"), 7, 0); g.addWidget(self.gain, 7, 1)
        self.ppm = QDoubleSpinBox(); self.ppm.setRange(-200, 200); self.ppm.setDecimals(0)
        self.ppm.setValue(float(self.cfg.get("sdr_ppm", 0))); self.ppm.setSuffix(" ppm")
        g.addWidget(QLabel("Correção"), 7, 2); g.addWidget(self.ppm, 7, 3)
        self.bias = QCheckBox("Bias-tee (alimenta LNA)"); self.bias.setChecked(bool(self.cfg.get("sdr_bias_tee", False)))
        g.addWidget(self.bias, 8, 0, 1, 2)
        self.audio_dev = QComboBox()
        g.addWidget(QLabel("Saída de áudio"), 9, 0); g.addWidget(self.audio_dev, 9, 1, 1, 3)
        self.record = QCheckBox("Gravar passagens automaticamente (AOS→LOS, WAV)")
        self.record.setChecked(bool(self.cfg.get("sdr_record", False)))
        self.record_iq = QCheckBox("incluir IQ do canal (48 kHz)")
        self.record_iq.setChecked(bool(self.cfg.get("sdr_record_iq", False)))
        g.addWidget(self.record, 10, 0, 1, 2); g.addWidget(self.record_iq, 10, 2, 1, 2)
        diag = QPushButton("Diagnosticar RTL-SDR")
        diag.setToolTip("Biblioteca, USB, driver e abertura do dongle — resultado também vai para o log")
        diag.clicked.connect(self.diagnose_rtl)
        g.addWidget(diag, 11, 1)
        prep = QPushButton("Preparar RTL-SDR (driver/permissões)")
        prep.setToolTip("Windows: instala WinUSB na interface 0 · Linux: regra udev e bloqueio do driver de TV")
        prep.clicked.connect(lambda: self.check_preparation(interactive=True, force=True))
        g.addWidget(prep, 11, 2, 1, 2)
        save = QPushButton("Salvar configurações")
        save.clicked.connect(self.save_settings)
        g.addWidget(save, 11, 0)
        # v1.9.0: servidor DDE no formato do Orbitron para o WiSpDDE (CX6DD) e outros drivers DDE
        from . import dde_server
        self.dde = None
        self.dde_enable = QCheckBox("Servidor DDE para WiSpDDE e drivers do Orbitron (Windows)")
        self.dde_enable.setToolTip("Publica satélite, AZ/EL, frequências com Doppler e modos em Orbitron · Tracking · "
                                   "TrackingData. No WiSpDDE: Receive DDE from Orbitron. Feche o Orbitron antes.")
        self.dde_enable.setEnabled(dde_server.available())
        self.dde_enable.toggled.connect(self.toggle_dde)
        g.addWidget(self.dde_enable, 12, 0, 1, 4)
        self.dde_status = QLabel("" if dde_server.available() else "Servidor DDE disponível só no Windows.")
        self.dde_status.setWordWrap(True); self.dde_status.setStyleSheet("color:#a8cee0;font-size:11px")
        g.addWidget(self.dde_status, 13, 0, 1, 4)
        if dde_server.available() and self.cfg.get("dde_enabled", False):
            QTimer.singleShot(1200, lambda: self.dde_enable.setChecked(True))
        # v1.9.1: debug do caminho de áudio RX (cortes/interrupções) em arquivo
        self.rx_debug_enable = QCheckBox("Debug do áudio RX (grava rx-audio-debug.log)")
        self.rx_debug_enable.setToolTip("Grava a cada segundo o fluxo RTL-SDR → buffer → placa de som e cada falta de áudio, "
                                        "resintonia ou travamento da interface. Arquivo na pasta de diagnóstico; também vai "
                                        "no \"Baixar log completo (ZIP)\" da aba LOGs / CAT.")
        self.rx_debug_enable.toggled.connect(self.toggle_rx_debug)
        g.addWidget(self.rx_debug_enable, 14, 0, 1, 3)
        open_diag = QPushButton("Abrir pasta do log")
        open_diag.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.rx_debug.path.parent))))
        g.addWidget(open_diag, 14, 3)
        if self.cfg.get("rx_audio_debug", False):
            QTimer.singleShot(0, lambda: self.rx_debug_enable.setChecked(True))
        self.equipment_page = eq   # v1.11.2: vai para Configurações → Rádio (a janela principal põe lá)
        self._fill_audio_devices()
        self._fill_ports()

        # --- Telemetria
        tl = QWidget(); tv = QVBoxLayout(tl)
        top = QHBoxLayout()
        self.pipeline_label = QLabel("Pipeline: —"); self.pipeline_label.setStyleSheet("color:#7ee5d4")
        top.addWidget(self.pipeline_label, 1)
        self.kiss_enabled = QCheckBox("SoundModem/KISS")
        self.kiss_enabled.setChecked(bool(self.cfg.get("kiss_enabled", False)))
        self.kiss_enabled.toggled.connect(self.toggle_kiss)
        top.addWidget(self.kiss_enabled)
        self.kiss_host = QLineEdit(str(self.cfg.get("kiss_host", "127.0.0.1:8100"))); self.kiss_host.setFixedWidth(130)
        top.addWidget(self.kiss_host)
        self.satnogs_upload = QCheckBox("Enviar ao SatNOGS")
        self.satnogs_upload.setChecked(bool(self.cfg.get("satnogs_upload", False)))
        self.satnogs_upload.setToolTip("Envia cada quadro ao SatNOGS DB com seu indicativo e coordenadas da estação")
        top.addWidget(self.satnogs_upload)
        tv.addLayout(top)
        flt = QHBoxLayout()
        flt.addWidget(QLabel("Mostrar"))
        self.tlm_filter = QComboBox()
        for label, key in (("Todos", "all"), ("Só APRS", "aprs"), ("Só o satélite atual", "sat")):
            self.tlm_filter.addItem(label, key)
        self.tlm_filter.currentIndexChanged.connect(self.apply_tlm_filter)
        flt.addWidget(self.tlm_filter)
        self.tlm_call = QLineEdit(); self.tlm_call.setPlaceholderText("indicativo…"); self.tlm_call.setFixedWidth(110)
        self.tlm_call.textChanged.connect(self.apply_tlm_filter)
        flt.addWidget(self.tlm_call)
        self.heard_on_map = QCheckBox("Estações APRS no mapa")
        self.heard_on_map.setChecked(bool(self.cfg.get("aprs_on_map", True)))
        self.heard_on_map.toggled.connect(lambda v: (self.cfg.__setitem__("aprs_on_map", bool(v)), self.push_heard()))
        flt.addWidget(self.heard_on_map)
        flt.addStretch(1)
        export = QPushButton("Exportar JSON")
        export.clicked.connect(self.export_json)
        flt.addWidget(export)
        self.detach_tlm = QPushButton("⇱ Destacar telemetria")
        self.detach_tlm.clicked.connect(lambda: self.toggle_detached("telemetry"))
        flt.addWidget(self.detach_tlm)
        tv.addLayout(flt)
        self.frames = QTableWidget(0, 6)
        self.frames.setHorizontalHeaderLabels(["UTC", "Origem", "Quadro (AX.25 / hex)", "APRS", "Decodificador", "Campos"])
        self.frames.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.frames.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.frames.verticalHeader().hide()
        self.frames.setMinimumHeight(60)
        self.frames.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.frames.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.frames.itemSelectionChanged.connect(self.show_frame_detail)
        self.frame_detail = QPlainTextEdit(); self.frame_detail.setReadOnly(True)
        self.frame_detail.setPlaceholderText("Selecione um pacote para ver os campos, o hex e o texto bruto")
        self.tlm_split = QSplitter(Qt.Vertical)
        self.tlm_split.addWidget(self.frames); self.tlm_split.addWidget(self.frame_detail)
        self.tlm_split.setSizes([3, 1])
        self.tlm_holder = QVBoxLayout()
        self.tlm_holder.addWidget(self.tlm_split, 1)
        tv.addLayout(self.tlm_holder, 1)
        self.tlm_status = QLabel(f"Log CSV: {self.tlm_log.folder}")
        self.tlm_status.setStyleSheet("color:#a8cee0;font-size:11px")
        tv.addWidget(self.tlm_status)
        tabs.addTab(tl, "Telemetria")
        # v1.9.0: SSTV (recepção com imagem salva e transmissão)
        from .sstv_panel import SstvPanel
        self.sstv = SstvPanel(self)
        tabs.addTab(self._scroll(self.sstv), "SSTV")
        self._led(False)

    @staticmethod
    def _scroll(page):
        """Formulários longos não impõem altura mínima ao painel acoplado."""
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(page)
        area.setMinimumHeight(60)
        return area

    @staticmethod
    def _select(combo, key):
        i = combo.findData(key)
        combo.setCurrentIndex(max(0, i))

    def _fill_ports(self):
        try:
            from .cat import available_ports
            ports = available_ports()
        except Exception:
            ports = []
        self.ft_port.clear()
        self.ft_port.addItems(ports)
        if self.cfg.get("ft817_port"):
            self.ft_port.setCurrentText(str(self.cfg["ft817_port"]))

    def _fill_audio_devices(self):
        self.audio_dev.clear()
        try:
            try:
                from PySide6.QtMultimedia import QMediaDevices
            except ImportError:
                QMediaDevices = None
            if QMediaDevices is not None:
                for dev in QMediaDevices.audioOutputs():
                    self.audio_dev.addItem(dev.description(), dev.description())
        except Exception:
            pass
        if not self.audio_dev.count():
            self.audio_dev.addItem("Padrão do sistema", "")
        want = self.cfg.get("sdr_audio_device", "")
        if want:
            self._select(self.audio_dev, want)

    def _led(self, ok, warn=False):
        color = ("#125743", "#a4f7c9", "#3fd18e") if ok else (("#755225", "#ffead3", "#e0aa55") if warn
                                                               else ("#5a2a2a", "#ffd0c4", "#c96a5a"))
        style = f"font-weight:800;background:{color[0]};color:{color[1]};border:1px solid {color[2]}"
        self.sdr_led.setStyleSheet(style)
        self.sdr_led.setText("Receptor: LIGADO" if ok else "Receptor: DESLIGADO")
        top = getattr(self.w, "sdr_toggle", None)
        if top is not None:  # botão "SDR" do topo indica pela cor se o receptor está ligado
            from .app import top_button_style
            top.setStyleSheet(top_button_style(f"background:{color[0]};color:{color[1]};border:1px solid {color[2]}"))
            top.setToolTip("Mostrar/ocultar o painel SDR (não liga nem desliga o receptor) · receptor "
                           + ("LIGADO" if ok else "DESLIGADO"))

    def save_settings(self):
        c = self.cfg
        c.update({"rx_device": self.rx_dev.currentData(), "tx_device": self.tx_dev.currentData(),
                  "ft817_port": self.ft_port.currentText().strip(), "ft817_baud": int(self.ft_baud.currentText()),
                  "icom_address": int(self.icom_model.currentData() or rigs.ICOM_ADDRESSES["IC-746"]),
                  "rigctld_host": self.rig_host.text().strip(), "rtl_tcp": self.rtl_tcp.text().strip(),
                  "sdr_ppm": int(self.ppm.value()), "sdr_bias_tee": self.bias.isChecked(),
                  "sdr_gain_db": self.gain.currentData(), "sdr_audio_device": self.audio_dev.currentData() or "",
                  "sdr_record": self.record.isChecked(), "sdr_record_iq": self.record_iq.isChecked(),
                  "kiss_enabled": self.kiss_enabled.isChecked(), "kiss_host": self.kiss_host.text().strip(),
                  "satnogs_upload": self.satnogs_upload.isChecked(),
                  "sdr_volume": self.volume.value() / 100, "sdr_squelch_db": self.squelch.value()})
        self.w.config.save()
        self.w.log("Configurações de SDR/equipamentos salvas")

    # ------------------------------------------------------------ detecção
    def show_dock_automatically(self):
        """Mostra o painel uma única vez por sessão, a menos que o operador o tenha ocultado."""
        dock = self.parentWidget()
        if dock is None or dock.isVisible() or getattr(self, "_auto_shown", False):
            return
        self._auto_shown = True
        if self.cfg.get("sdr_dock_user_hidden", False):
            return
        dock.setVisible(True)

    def detect(self):
        if self.receiver and self.receiver.status.running:
            return
        devices, message = sdr.detect_devices()
        remote = self.rtl_tcp.text().strip()
        if remote:
            devices.append(sdr.SdrDevice(-1, "rtl_tcp", remote=remote))
        labels = [d.label for d in devices]
        if labels != [self.device_combo.itemText(i) for i in range(self.device_combo.count())]:
            self.device_combo.clear()
            self.device_combo.addItems(labels)
        self.devices = devices
        if not devices:
            self.sdr_status.setText("RTL-SDR: " + message)
            self._led(False)
            return
        self.sdr_status.setText(f"RTL-SDR detectado: {', '.join(labels)}")
        # v1.7.1: mostra o painel só na primeira detecção da sessão e nunca depois que o operador o
        # fechou (antes, a detecção a cada 5 s reabria o painel sem parar).
        self.show_dock_automatically()
        self._led(False, warn=True)
        key = devices[0].serial or devices[0].label
        keys = {d.serial or d.label for d in devices}
        newly = bool(keys - self._known_devices)
        first = self._startup_detect
        self._known_devices, self._startup_detect = keys, False
        if self.cfg.get("rx_device") == "SDR":
            # v1.6.0: liga sozinho só ao abrir o programa ou ao reconectar o dongle, nunca depois de
            # o operador desligar (sdr_user_stopped vale até ele ligar de novo).
            if (self.cfg.get("sdr_autostart", True) and not self.cfg.get("sdr_user_stopped", False)
                    and (first or newly)):
                self.start_sdr()
        elif key not in self._asked_devices and not any(d.remote for d in devices[:1]):
            self._asked_devices.add(key)
            answer = QMessageBox.question(
                self.w, "RTL-SDR detectado",
                f"{devices[0].label} conectado.\n\nUsar o RTL-SDR para a recepção (RX) dos satélites, "
                "com Doppler, áudio, waterfall e decodificação? O rádio continua disponível para TX.")
            if answer == QMessageBox.Yes:
                self._select(self.rx_dev, "SDR")
                self.save_settings()
                self.start_sdr()

    # ------------------------------------------------- plug and play / diagnóstico
    def check_preparation(self, interactive=False, force=False):
        """Verifica em segundo plano se o sistema precisa de driver/permissão para o RTL-SDR."""
        if self._prep_running or (self._prep_offered and not force):
            return
        self._prep_running = True

        def work():
            try:
                need, reason, _ = rtl_driver.needs_preparation()
            except Exception as exc:
                need, reason = False, str(exc)
            self._decoded_q.put(("prep", need, reason, interactive or force))
        threading.Thread(target=work, daemon=True).start()

    def _prep_result(self, need, reason, interactive):
        self._prep_running = False
        if not need:
            if interactive:
                self.sdr_status.setText("RTL-SDR: driver/permissões OK. " + (reason or ""))
            return
        self._prep_offered = True
        self.w.log("RTL-SDR precisa de preparação: " + reason)
        windows = sdr.sys.platform == "win32"
        text = (f"{reason}\n\nO PT2VHF Sat Tool pode preparar o RTL-SDR agora "
                + ("instalando o driver WinUSB somente na interface 0 do dongle (o Windows pedirá permissão de "
                   "administrador uma vez). Depois disso o dongle deixa de servir para programas de TV digital; "
                   "para reverter use o Gerenciador de Dispositivos." if windows else
                   "instalando a permissão USB e desativando o driver de TV digital (pede a senha uma vez).")
                + "\n\nPreparar agora?")
        if QMessageBox.question(self.w, "Preparar RTL-SDR", text) != QMessageBox.Yes:
            return
        self.sdr_status.setText("Preparando o RTL-SDR…")
        self._prep_running = True

        def work():
            try:
                ok, msg = rtl_driver.prepare()
            except Exception as exc:
                ok, msg = False, str(exc)
            self._decoded_q.put(("prepared", ok, msg))
        threading.Thread(target=work, daemon=True).start()

    def _prepared(self, ok, msg):
        self._prep_running = False
        self.w.log("Preparação do RTL-SDR: " + msg)
        self.sdr_status.setText(("RTL-SDR pronto: " if ok else "RTL-SDR: ") + msg)
        if ok:
            if self.receiver:
                self.receiver.status.error = ""
            self.devices = []
            self.detect()
            if self.devices:
                self._select(self.rx_dev, "SDR")
                self.save_settings()
                self.start_sdr()
        else:
            QMessageBox.warning(self.w, "Preparar RTL-SDR", msg)

    def diagnose_rtl(self):
        self.sdr_status.setText("Diagnosticando o RTL-SDR…")
        busy = self.receiver is not None and self.receiver.status.running

        def work():
            try:
                report = rtl_driver.diagnose() if not busy else "Pare o SDR antes de diagnosticar a abertura do dongle.\n" + rtl_driver.diagnose().split("Abertura")[0]
            except Exception as exc:
                report = f"Diagnóstico falhou: {exc}"
            self._decoded_q.put(("diag", report))
        threading.Thread(target=work, daemon=True).start()

    def _show_diag(self, report):
        self.w.log("Diagnóstico RTL-SDR:\n" + report)
        self.sdr_status.setText(report.splitlines()[-1] if report else "")
        box = QMessageBox(self.w)
        box.setWindowTitle("Diagnóstico do RTL-SDR")
        box.setText(report)
        box.setTextInteractionFlags(Qt.TextSelectableByMouse)
        box.exec()

    # ------------------------------------------------------------ receptor
    def toggle_sdr(self):
        if self.receiver and self.receiver.status.running:
            self.cfg["sdr_user_stopped"] = True
            self.w.config.save()
            self.stop_sdr()
        else:
            self.cfg["sdr_user_stopped"] = False
            self.w.config.save()
            self.start_sdr()

    def start_sdr(self):
        if self.receiver and self.receiver.status.running:
            return
        if not self.devices:
            self.detect()
            if not self.devices:
                self.check_preparation(interactive=True)
                self.sdr_status.setText("Nenhum RTL-SDR utilizável. Use \"Diagnosticar RTL-SDR\" para ver o motivo.")
                return
        dev = self.devices[max(0, self.device_combo.currentIndex())]
        settings = sdr.SdrSettings(gain_db=self.gain.currentData(), ppm=int(self.ppm.value()),
                                   bias_tee=self.bias.isChecked())
        self.receiver = sdr.SdrReceiver(lambda: sdr.RtlSource(dev, settings),
                                        on_audio=self._on_audio,
                                        on_spectrum=self._on_spectrum,
                                        on_frame=lambda f, s: self._frame_q.put((f, s)))
        self.receiver.debug = self.rx_debug if self.rx_debug.enabled else None
        self.rx_debug.event(f"SDR iniciado: {dev.label} · ganho {settings.gain_db} · ppm {settings.ppm}")
        self.receiver.set_volume(self.volume.value() / 100)
        self.receiver.set_squelch_pct(self.squelch.value())
        self.receiver.set_spectrum_rate(int(self.wf_speed.currentData() or 20))
        self._open_audio()
        self.dispatch.reset()
        self.fast_tick()
        self.receiver.start()
        self.show_dock_automatically()
        self.w.log(f"SDR iniciado: {dev.label}")

    def stop_sdr(self):
        if self.receiver:
            self.receiver.stop()
            self.w.log("SDR parado")
        self._close_audio()
        self._led(False, warn=bool(self.devices))

    def _on_audio(self, audio):
        self.ring.push(audio)
        self.recorder.on_audio(audio)
        sstv_panel = getattr(self, "sstv", None)
        if sstv_panel is not None:
            sstv_panel.feed_sdr(audio)

    def _on_spectrum(self, spec, center):
        try:
            self._spec_q.put_nowait((spec, center))
        except queue.Full:
            pass

    def _open_audio(self):
        self._close_audio()
        try:
            from PySide6.QtMultimedia import QAudioFormat, QAudioSink, QMediaDevices
        except ImportError:
            self.sdr_status.setText("Áudio indisponível nesta versão do Qt")
            return
        fmt = QAudioFormat()
        fmt.setSampleRate(dsp.AUDIO_RATE)
        fmt.setChannelCount(1)
        fmt.setSampleFormat(QAudioFormat.Int16)
        device = QMediaDevices.defaultAudioOutput()
        want = self.audio_dev.currentData()
        for d in QMediaDevices.audioOutputs():
            if want and d.description() == want:
                device = d
        self.sink = QAudioSink(device, fmt, self)
        self.sink.setBufferSize(dsp.AUDIO_RATE * 2 // 5)  # ~200 ms no dispositivo + jitter buffer no AudioRing
        self.ring.clear()
        self.ring_dev = RingDevice(self.ring, self, debug=self.rx_debug)
        self.rx_debug.event(f"saída de áudio aberta: {device.description()} · buffer do dispositivo "
                            f"{self.sink.bufferSize() * 1000 // (2 * dsp.AUDIO_RATE)} ms")
        self.sink.start(self.ring_dev)   # modo pull: a placa de som busca o áudio quando precisa
        self.sink_io = None

    def _close_audio(self):
        if self.sink is not None:
            try:
                self.sink.stop()
            except Exception:
                pass
        self.sink = self.sink_io = None
        self.ring_dev = None
        self.ring.clear()

    def change_volume(self, v):
        if self.receiver:
            self.receiver.set_volume(v / 100)

    def change_squelch(self, v):
        self.cfg["sdr_squelch_pct"] = int(v)
        if self.receiver:
            self.receiver.set_squelch_pct(float(v))

    def _mode_key(self):
        snap = self.last_snapshot or {}
        mode = rigs.normalize_mode(snap.get("rx_mode", "FM"))
        return "FM" if mode in ("FM", "PKT", "AM") else mode

    def refresh_filter_choices(self):
        mode = self._mode_key()
        if getattr(self, "_filter_mode", None) == mode:
            return
        self._filter_mode = mode
        saved = (self.cfg.get("sdr_filters") or {}).get(mode)
        self.filter_combo.blockSignals(True)
        self.filter_combo.clear()
        for hz in FILTERS.get(mode, FILTERS["FM"]):
            self.filter_combo.addItem(f"{hz / 1000:g} kHz" if hz >= 1000 else f"{hz} Hz", hz)
        if saved and self.filter_combo.findData(saved) < 0:
            self.filter_combo.addItem(f"{saved / 1000:g} kHz" if saved >= 1000 else f"{saved} Hz", saved)
        default = saved or dsp.CHANNEL_WIDTH.get(mode, 12000)
        idx = self.filter_combo.findData(int(default))
        self.filter_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.filter_combo.blockSignals(False)
        self.change_filter()

    def change_filter(self, *args):
        hz = self.filter_combo.currentData()
        if not hz:
            return
        mode = self._mode_key()
        self.cfg.setdefault("sdr_filters", {})[mode] = int(hz)
        self.waterfall.filter_hz = int(hz)
        if self.receiver:
            self.receiver.set_mode(mode, int(hz))

    def drag_filter(self, width_hz):
        width_hz = int(round(width_hz / 100) * 100) or 100
        idx = self.filter_combo.findData(width_hz)
        if idx < 0:
            self.filter_combo.addItem(f"{width_hz / 1000:g} kHz" if width_hz >= 1000 else f"{width_hz} Hz", width_hz)
            idx = self.filter_combo.count() - 1
        self.filter_combo.setCurrentIndex(idx)

    def change_wf_speed(self, *args):
        rows = int(self.wf_speed.currentData() or 20)
        self.cfg["wf_rows_per_s"] = rows
        if self.receiver:
            self.receiver.set_spectrum_rate(rows)

    def change_wf_height(self, *args):
        px = int(self.wf_height.currentData() or 90)
        self.cfg["wf_height"] = px
        self.waterfall.setMinimumHeight(px)

    # ------------------------------------------- janelas destacáveis (v1.6.0)
    def toggle_detached(self, which):
        from .qt_compat import QWidget as _W
        if which in self._detached:
            win = self._detached.pop(which)
            self.cfg.setdefault("detached_geometry", {})[which] = [win.x(), win.y(), win.width(), win.height()]
            widget, holder, button, label = ((self.waterfall, self.wf_holder, self.detach_wf, "⇱ Destacar waterfall")
                                             if which == "waterfall" else
                                             (self.tlm_split, self.tlm_holder, self.detach_tlm, "⇱ Destacar telemetria"))
            holder.addWidget(widget, 1)
            button.setText(label)
            win.close()
            return
        widget, button = ((self.waterfall, self.detach_wf) if which == "waterfall" else (self.tlm_split, self.detach_tlm))
        win = _W(None, Qt.Window)
        win.setWindowTitle("PT2VHF Sat Tool · " + ("Waterfall" if which == "waterfall" else "Telemetria"))
        lay = QVBoxLayout(win)
        top = QHBoxLayout()
        on_top = QCheckBox("Sempre no topo")
        def pin(v, w=win):
            w.setWindowFlag(Qt.WindowStaysOnTopHint, bool(v)); w.show()
        on_top.toggled.connect(pin)
        back = QPushButton("⇲ Reacoplar")
        back.clicked.connect(lambda: self.toggle_detached(which))
        top.addWidget(on_top); top.addStretch(1); top.addWidget(back)
        lay.addLayout(top)
        lay.addWidget(widget, 1)
        geo = (self.cfg.get("detached_geometry") or {}).get(which)
        if geo:
            win.setGeometry(*geo)
        else:
            win.resize(900, 360)
        win.closeEvent = lambda e, k=which: (self._detached.get(k) is not None and self.toggle_detached(k), e.accept())
        button.setText("Destacado (⇲ reacoplar)")
        self._detached[which] = win
        win.show()

    def click_tune(self, delta_hz):
        self.w.retune_nominal_downlink(delta_hz)

    # --------------------------------------------------------- tempo real
    def fast_tick(self):
        """4 Hz: Doppler no SDR e nos equipamentos, gravação AOS→LOS, pipeline."""
        try:
            snap = self.w.doppler_snapshot()
        except Exception:
            snap = None
        self.last_snapshot = snap
        if getattr(self, "dde", None) is not None:
            from .dde_server import tracking_text
            self.dde.update(tracking_text(snap))
        if not snap:
            return
        rx_hz, mode = snap["rx_hz"], snap["rx_mode"]
        self.rx_info.setText(f"RX {rx_hz / 1e6:.5f} MHz · {mode} · Doppler {snap['rx_offset_hz']:+d} Hz")
        self.pipeline_label.setText(f"{snap['name']} · Pipeline: {telemetry.PIPELINE_LABELS.get(snap['pipeline'], '—')}")
        self.waterfall.channel_hz = rx_hz
        self.refresh_filter_choices()
        self.waterfall.band = snap.get("band")
        rec = self.receiver
        if rec and rec.status.running:
            rec.tune(rx_hz)
            rec.set_mode(self._mode_key(), int(self.filter_combo.currentData() or 0) or None)
            rec.set_decoder(snap["pipeline"])
            self._recording(snap)
        self._dispatch_rigs(snap)

    def _recording(self, snap):
        visible = bool(snap.get("visible"))
        r = self.recorder
        if self.record.isChecked() and visible and not self._was_visible and not r.active:
            name = r.start("auto", snap, self.rec_video.isChecked(), self.record_iq.isChecked())
            if name:
                self.w.log(f"Gravação da passagem iniciada: {name}")
        if self._was_visible and not visible and r.kind == "auto":
            name = r.stop()
            self.w.log(f"Gravação da passagem concluída: {r.folder / name}.wav")
        self._was_visible = visible

    def toggle_manual_recording(self):
        """v1.11.0: ● Gravar / ■ Parar a qualquer momento (também para uma gravação automática em curso)."""
        r = self.recorder
        if r.active:
            name = r.stop()
            self.w.log(f"Gravação concluída: {r.folder / name}.wav")
            self._update_rec_button()
            return
        if not (self.receiver and self.receiver.status.running):
            self.start_sdr()
        if not (self.receiver and self.receiver.status.running):
            QMessageBox.information(self, "Gravar", "Ligue o receptor RTL-SDR para gravar o áudio.")
            return
        name = r.start("manual", self.last_snapshot, self.rec_video.isChecked(), self.record_iq.isChecked())
        if name:
            self.w.log(f"Gravação iniciada: {name}" + (f" · {r.last_error}" if r.last_error else ""))
        self._update_rec_button()

    def _update_rec_button(self):
        r = self.recorder
        if r.active:
            from .i18n_runtime import tr
            self.rec_btn.setText(tr("■ Parar {}").format(sdr_rec_clock(r.elapsed())))
            self.rec_btn.setStyleSheet("background:#b3261e;color:#fff;font-weight:800")
            self.rec_btn.setToolTip(r.status_text())
        else:
            self.rec_btn.setText("● Gravar")
            self.rec_btn.setStyleSheet("")
            self.rec_btn.setToolTip("Grava agora o áudio do receptor em WAV (e o vídeo, se marcado), até você parar")

    def open_recordings(self):
        from .recordings_dialog import RecordingsDialog
        dlg = getattr(self, "_rec_dialog", None)
        if dlg is None:
            dlg = self._rec_dialog = RecordingsDialog(self.w, self.recorder.folder)
        dlg.reload()
        dlg.show(); dlg.raise_(); dlg.activateWindow()

    def video_info(self) -> dict:
        """Dados que vão escritos no vídeo (satélite, frequência, elevação, tempo para o LOS, estação)."""
        snap = self.last_snapshot or {}
        b = getattr(self.w, "pass_banner", None) or {}
        cfg = self.cfg
        grid = ""
        try:
            from .aprs_info import latlon_to_maidenhead
            grid = latlon_to_maidenhead(float(cfg.get("lat")), float(cfg.get("lon")), 4)
        except Exception:
            grid = ""
        from . import __version__
        from .i18n_runtime import tr
        return {"satellite": snap.get("name") or "", "mode": snap.get("rx_mode") or "", "rx_hz": snap.get("rx_hz"),
                "doppler_hz": snap.get("rx_offset_hz"), "elevation": snap.get("elevation"),
                "azimuth": snap.get("azimuth"), "banner_title": tr(b.get("title", "")),
                "banner_detail": tr(b.get("detail", "")), "banner_color": b.get("color", "#5ae1a6"),
                "callsign": str(cfg.get("callsign") or "").upper(), "grid": grid, "version": "v" + __version__}

    # ------------------------------------------------------- equipamentos
    def connect_rigs(self):
        self.save_settings()
        self.disconnect_rigs()
        msgs = []
        for role in ("rx", "tx"):
            kind = self.cfg.get(f"{role}_device")
            other = self.rx_rig if role == "tx" and self.cfg.get("rx_device") == kind else None
            if other is not None:
                self.tx_rig = other
                continue
            try:
                if kind == "FT-817":
                    rig = rigs.FT817(self.w.log)
                    rig.connect(self.cfg["ft817_port"], self.cfg["ft817_baud"])
                elif kind == "FT-847":
                    rig = rigs.FT847(self.w.log)
                    rig.connect(self.cfg["ft817_port"], self.cfg["ft817_baud"])
                elif kind == "YAESU":
                    rig = rigs.YaesuText(self.w.log)
                    rig.connect(self.cfg["ft817_port"], self.cfg["ft817_baud"])
                elif kind == "ICOM":
                    rig = rigs.Icom(self.w.log, int(self.cfg.get("icom_address", rigs.ICOM_ADDRESSES["IC-746"])))
                    rig.connect(self.cfg["ft817_port"], self.cfg["ft817_baud"])
                elif kind == "IC-9700":
                    # v1.11.1: atalho do IC-9700 (PY2LGR): endereço de fábrica A2h, a não ser que o operador
                    # tenha escolhido o IC-9700 com outro endereço na lista ICOM
                    address = int(self.cfg.get("icom_address", 0))
                    if rigs.icom_model_for_address(address) != "IC-9700":
                        address = rigs.ICOM_ADDRESSES["IC-9700"]
                    rig = rigs.Icom(self.w.log, address, model="IC-9700")
                    rig.connect(self.cfg["ft817_port"], self.cfg["ft817_baud"])
                elif kind == "FTX-1":
                    rig = rigs.FTX1(self.w.log)
                    rig.connect(self.cfg["ft817_port"], self.cfg["ft817_baud"])
                elif kind == "KENWOOD":
                    rig = rigs.KenwoodText(self.w.log)
                    rig.connect(self.cfg["ft817_port"], self.cfg["ft817_baud"])
                elif kind == "RIGCTLD":
                    host, _, port = self.cfg["rigctld_host"].partition(":")
                    rig = rigs.Rigctld(self.w.log)
                    rig.connect(host or "127.0.0.1", int(port or 4532))
                else:
                    continue
                setattr(self, f"{role}_rig", rig)
                msgs.append(f"{role.upper()}: {rig.name} conectado")
            except Exception as exc:
                msgs.append(f"{role.upper()}: falha {kind}: {exc}")
        # v1.9.4: mesmo rádio no RX e no TX → MAIN/SUB (ICOM), modo SAT (FT-847) ou VFO-B (Yaesu texto)
        same = self.rx_rig is not None and self.rx_rig is self.tx_rig
        for rig in {id(r): r for r in (self.rx_rig, self.tx_rig) if r}.values():
            if hasattr(rig, "use_same_rig"):
                rig.use_same_rig(same)
        if same and getattr(self.rx_rig, "dual_band", False):
            msgs.append("RX na MAIN, TX na SUB" if getattr(self.rx_rig, "_rx_on_main", lambda: False)()
                        else "RX na SUB, TX na MAIN")
        elif same and isinstance(self.rx_rig, rigs.FTX1):
            msgs.append("RX na MAIN, TX na SUB (FT1), sem SPLIT")
        elif same and isinstance(self.rx_rig, rigs.FT847):
            msgs.append("modo SAT: RX = SAT RX, TX = SAT TX")
        elif same and isinstance(self.rx_rig, rigs.YaesuText):
            msgs.append("RX no VFO-A, TX no VFO-B: ligue o SPLIT no rádio")
        self.rig_status.setText(" · ".join(msgs) or "Nenhum equipamento externo a conectar (TS-2000/SDR já tratados).")
        self.dispatch.reset()

    def disconnect_rigs(self):
        for rig in {id(r): r for r in (self.rx_rig, self.tx_rig) if r}.values():
            try:
                rig.disconnect()
            except Exception:
                pass
        self.rx_rig = self.tx_rig = None
        self.rig_doppler.setChecked(False)

    def toggle_rx_debug(self, enabled):
        self.cfg["rx_audio_debug"] = bool(enabled)
        self.w.config.save()
        if enabled:
            from . import __version__
            dev = self.audio_dev.currentText() or "padrão"
            self.rx_debug.start(f"versão {__version__} · saída de áudio: {dev}")
            self.w.log(f"Debug do áudio RX ligado: {self.rx_debug.path}")
        else:
            self.rx_debug.stop()
            self.w.log("Debug do áudio RX desligado")
        if self.receiver is not None:
            self.receiver.debug = self.rx_debug if enabled else None

    def toggle_dde(self, enabled):
        from . import dde_server
        self.cfg["dde_enabled"] = bool(enabled)
        self.w.config.save()
        if enabled:
            try:
                self.dde = dde_server.DdeServer(self.w.log)
                self.dde.start()
                self.dde.update(dde_server.tracking_text(self.last_snapshot))
                self.dde_status.setText("DDE ativo: Orbitron · Tracking · TrackingData (consulta a cada 1 s no WiSpDDE).")
            except OSError as exc:
                self.dde = None
                self.dde_status.setText(f"DDE: {exc}")
                self.dde_enable.blockSignals(True); self.dde_enable.setChecked(False); self.dde_enable.blockSignals(False)
        elif self.dde is not None:
            self.dde.stop()
            self.dde = None
            self.dde_status.setText("DDE desligado.")

    def arm_rig_doppler(self, enabled):
        if enabled:
            if not (self.rx_rig or self.tx_rig):
                self.rig_doppler.setChecked(False)
                QMessageBox.information(self.w, "Equipamentos", "Conecte FT-817, ICOM, Kenwood ou rigctld antes.")
                return
            if QMessageBox.question(self.w, "Doppler nos equipamentos",
                                    "Permitir alterar periodicamente as frequências RX/TX dos equipamentos "
                                    "conectados? Nenhum comando de PTT é enviado; o TX não muda durante a "
                                    "transmissão.") != QMessageBox.Yes:
                self.rig_doppler.setChecked(False)
                return
            self.dispatch.reset()
            self.w.log("Doppler automático nos equipamentos habilitado pelo operador")
        else:
            self.w.log("Doppler automático nos equipamentos desabilitado")

    def _dispatch_rigs(self, snap):
        if not self.rig_doppler.isChecked() or "rig" in self.w.pending_jobs:
            return
        jobs = []
        same = self.rx_rig is not None and self.rx_rig is self.tx_rig
        warned = getattr(self, "_range_warned", set())
        self._range_warned = warned
        rx_mode = rigs.normalize_mode(snap["rx_mode"])
        if self.rx_rig and self.dispatch.due("rx", snap["rx_hz"], rx_mode):
            jobs.append(("rx", self.rx_rig, snap["rx_hz"], rx_mode))
        tx_hz = snap.get("tx_hz")
        tx_mode = rigs.normalize_mode(snap["tx_mode"])
        if self.tx_rig and tx_hz and self.dispatch.due("tx", tx_hz, tx_mode):
            jobs.append(("tx", self.tx_rig, tx_hz, tx_mode))
        norad = snap.get("norad")
        if norad is not None and getattr(self, "_rig_norad", None) not in (None, norad):
            self._rig_new_sat = True   # vale até o próximo envio ao rádio
        self._rig_norad = norad
        new_sat = getattr(self, "_rig_new_sat", False)
        kept = []
        for job in jobs:
            role, rig, hz = job[0], job[1], job[2]
            supports = getattr(rig, "supports", None)
            if supports is not None and not supports(hz):
                key = (role, int(hz) // 1_000_000)
                if key not in warned:   # avisa uma vez por faixa, sem repetir o comando a cada passo
                    warned.add(key)
                    model = getattr(rig, "model", "") or rig.name
                    msg = f"{role.upper()} {hz / 1e6:.3f} MHz fora das faixas do {model}: não enviado ao rádio."
                    self.rig_status.setText(msg)
                    self.w.log(msg)
                continue
            kept.append(job)
        jobs = kept
        if not jobs:
            return

        rigs_new_sat = [r for r in {id(r): r for r in (self.rx_rig, self.tx_rig) if r}.values()
                        if new_sat and hasattr(r, "new_satellite")]
        self._rig_new_sat = False

        def work():
            for rig in rigs_new_sat:   # IC-9700: VFO de novo ao trocar de satélite
                rig.new_satellite()
            done = []
            for role, rig, hz, mode in jobs:
                ok = rig.set_rx(hz, mode) if role == "rx" else rig.set_tx(hz, mode, same_rig_rx=same)
                done.append((role, hz, mode, ok))
            return done
        self.w.background("rig", work)

    # v1.11.3 (log do PY2LGR): com o cabo/rádio desligado o Windows responde "WriteFile failed" a cada passo,
    # para sempre. Três falhas seguidas da porta (não um NG do rádio) desconectam e avisam o operador.
    PORT_ERRORS = ("WriteFile failed", "ReadFile failed", "handle is invalid", "hEvent", "byref()",
                   "has no attribute 'read'", "has no attribute 'write'", "ClearCommError", "desconectado")

    def rig_failed(self, message):
        text = str(message)
        if not any(p in text for p in self.PORT_ERRORS):
            self._rig_port_errors = 0
            return
        self._rig_port_errors = getattr(self, "_rig_port_errors", 0) + 1
        if self._rig_port_errors < 3 or not (self.rx_rig or self.tx_rig):
            return
        self._rig_port_errors = 0
        self.disconnect_rigs()
        self.rig_status.setText("Porta do rádio perdida (cabo USB ou rádio desligado): equipamentos desconectados.")
        self.w.log("Equipamentos desconectados: a porta serial parou de responder. Reconecte em Configurações → Rádio.")

    def rig_result(self, done):
        self._rig_port_errors = 0
        for role, hz, mode, ok in done:
            if ok:
                self.dispatch.mark(role, hz, mode)
        self.rig_status.setText(" · ".join(f"{r.upper()} {hz / 1e6:.5f} {m}{'' if ok else ' (aguardando fim do TX)'}"
                                           for r, hz, m, ok in done))

    # ----------------------------------------------------------- telemetria
    def toggle_kiss(self, enabled):
        self.cfg["kiss_enabled"] = bool(enabled)
        self.cfg["kiss_host"] = self.kiss_host.text().strip()
        self.w.config.save()
        if enabled:
            self.start_kiss()
        elif self.kiss:
            self.kiss.stop()
            self.kiss = None

    def start_kiss(self):
        host, _, port = (self.cfg.get("kiss_host") or "127.0.0.1:8100").partition(":")
        self.kiss = telemetry.KissTcpClient(host or "127.0.0.1", int(port or 8100),
                                            lambda f, s: self._frame_q.put((f, s)),
                                            on_status=lambda s: self._decoded_q.put(("status", s)))
        self.kiss.start()

    def _handle_frame(self, frame: bytes, source: str):
        snap = self.last_snapshot or {}
        norad, name = str(snap.get("norad", "")), snap.get("name", "")
        upload = self.satnogs_upload.isChecked()
        try:
            station = self.w.saved_station()
            call, lat, lon = station.callsign, station.lat, station.lon
        except Exception:
            call, lat, lon, upload = "", 0.0, 0.0, False

        def work():
            dec_name, fields = self.decoder.decode(frame, norad) if norad else ("", {})
            record = telemetry.make_record(frame, norad, name, source, dec_name, fields)
            pkt = aprs_info.parse(record.get("ax25", ""))
            if pkt:
                summary, details = aprs_info.describe(pkt, (lat, lon) if call or lat else None)
                record["aprs"], record["aprs_fields"] = summary, details
                if "latitude" in pkt and "longitude" in pkt:
                    record["aprs_pos"] = (float(pkt["latitude"]), float(pkt["longitude"]), pkt.get("from", ""))
            path = self.tlm_log.append(record)
            status = ""
            if upload and norad and call:
                try:
                    status = f"SatNOGS HTTP {telemetry.upload_to_satnogs(frame, norad, call, lat, lon)}"
                except Exception as exc:
                    status = f"SatNOGS: {exc}"
            self._decoded_q.put(("frame", record, str(path), status))
        threading.Thread(target=work, daemon=True).start()

    def _add_frame_row(self, record, path, status):
        self.records.insert(0, record)
        del self.records[1000:]
        if record.get("aprs_pos"):
            lat, lon, who = record["aprs_pos"]
            self.heard[who or record["utc"]] = {"lat": lat, "lon": lon, "call": who, "utc": record["utc"][11:19]}
            self.push_heard()
        self.apply_tlm_filter()
        self.tlm_status.setText(f"{len(self.records)} quadros · log {path}" + (f" · {status}" if status else ""))

    def _record_visible(self, rec):
        mode = self.tlm_filter.currentData()
        if mode == "aprs" and not rec.get("aprs"):
            return False
        if mode == "sat" and rec.get("norad") != str((self.last_snapshot or {}).get("norad", "")):
            return False
        call = self.tlm_call.text().strip().upper()
        return not call or call in (rec.get("ax25") or "").upper()

    def apply_tlm_filter(self, *args):
        rows = [r for r in self.records if self._record_visible(r)][:500]
        self._view = rows
        t = self.frames
        t.setRowCount(len(rows))
        for i, record in enumerate(rows):
            fields = record["fields"] if record["fields"] != "{}" else ""
            for col, value in enumerate((record["utc"][11:19], record["source"], record["ax25"] or record["hex"],
                                         record.get("aprs", ""), record["decoder"] or "—", fields)):
                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))
                t.setItem(i, col, item)

    def show_frame_detail(self):
        rows = self.frames.selectionModel().selectedRows() if self.frames.selectionModel() else []
        view = getattr(self, "_view", [])
        if not rows or rows[0].row() >= len(view):
            return
        rec = view[rows[0].row()]
        lines = [f"UTC {rec['utc']} · origem {rec['source']} · NORAD {rec.get('norad', '')} {rec.get('satellite', '')}"]
        for k, v in (rec.get("aprs_fields") or {}).items():
            lines.append(f"{k}: {v}")
        if rec.get("decoder"):
            lines.append(f"Decodificador {rec['decoder']}: {rec['fields']}")
        lines.append("")
        lines.append("Texto: " + (rec.get("ax25") or "—"))
        hexs = rec["hex"]
        lines.append("Hex: " + " ".join(hexs[i:i + 2] for i in range(0, len(hexs), 2)))
        self.frame_detail.setPlainText("\n".join(lines))

    def push_heard(self):
        """Estações APRS ouvidas via satélite no mapa (camada própria, não apaga a órbita)."""
        import json as _json
        items = list(self.heard.values())[-200:] if self.heard_on_map.isChecked() else []
        try:
            self.w.map.page().runJavaScript("window.updateHeard && window.updateHeard(" + _json.dumps(items) + ");")
        except Exception:
            pass

    def export_json(self):
        import json as _json
        from datetime import datetime as _dt
        folder = self.tlm_log.folder
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"telemetria_{_dt.now():%Y%m%d_%H%M%S}.json"
        path.write_text(_json.dumps([r for r in self.records if self._record_visible(r)], ensure_ascii=False,
                                    indent=1, default=str), encoding="utf-8")
        self.tlm_status.setText(f"Exportado: {path}")
        self.w.log(f"Telemetria exportada em JSON: {path}")

    def feed_display_scope(self, fed):
        """v1.7.1: o escopo dos displays estilo rádio usa a mesma FFT do waterfall (sem segundo fluxo de IQ)."""
        lcd = getattr(self.w, "lcd", None)
        if lcd is None or not hasattr(lcd, "push_scope"):
            return
        wf = self.waterfall
        now = time.monotonic()
        if fed and wf._avg_row is not None:
            self._scope_t = now
            row = np.asarray(wf._avg_row, dtype=float)
            idx = np.linspace(0, len(row) - 1, min(160, len(row)))
            row = np.interp(idx, np.arange(len(row)), row)
            lcd.push_scope(np.clip((row - wf.floor_db) / max(wf.range_db, 1.0), 0, 1).tolist(), wf.span_hz)
        elif lcd.state.scope is not None and now - getattr(self, "_scope_t", 0.0) > 2.0:
            lcd.push_scope(None)

    # -------------------------------------------------------- drenagem GUI
    def drain(self):
        debug = self.rx_debug
        debug.heartbeat()
        if debug.enabled:
            state = ""
            if self.sink is not None:
                try:
                    state = f"{self.sink.state().name}/{self.sink.error().name}"
                except Exception:
                    state = str(self.sink.state())
            if state != self._sink_state:
                debug.event(f"saída de áudio: estado {self._sink_state or '—'} → {state or 'fechada'}")
                self._sink_state = state
            debug.second(self.ring, state)
        rec = self.receiver
        if rec is not None:
            st = rec.status
            if st.running:
                self._led(True)
                self.level.setValue(int(np.clip(getattr(st, "quality", 0), 0, 100)))
                self.level.setToolTip(f"Qualidade {getattr(st, 'quality', 0):.0f} % · nível {st.level_db:.1f} dB · "
                                      f"áudio {self.ring.level_ms:.0f} ms · falhas {self.ring.underruns}")
                self.sdr_led.setToolTip(f"RTL-SDR ativo · centro {st.center_hz / 1e6:.4f} MHz · {st.mode}"
                                        + (f" · gravando {Path(st.recording).name}" if st.recording else ""))
            elif st.error:
                self._led(False)
                self.sdr_status.setText(st.error)
                if not self._prep_offered:
                    self.check_preparation(interactive=True)
        if self.recorder.active and not (rec and rec.status.recording):
            self.recorder.stop()       # receptor parou ou erro de disco: fecha o vídeo e o .json
        if self.recorder.active or self.rec_btn.text() != "● Gravar":
            self._update_rec_button()
        fed = False
        try:
            while True:
                spec, center = self._spec_q.get_nowait()
                self.waterfall.push(spec, center)
                fed = True
        except queue.Empty:
            pass
        self.feed_display_scope(fed)
        try:
            while True:
                frame, source = self._frame_q.get_nowait()
                self._handle_frame(frame, source)
        except queue.Empty:
            pass
        try:
            while True:
                item = self._decoded_q.get_nowait()
                if item[0] == "frame":
                    self._add_frame_row(*item[1:])
                elif item[0] == "prep":
                    self._prep_result(*item[1:])
                elif item[0] == "prepared":
                    self._prepared(*item[1:])
                elif item[0] == "diag":
                    self._show_diag(item[1])
                else:
                    self.tlm_status.setText(item[1])
        except queue.Empty:
            pass

    def shutdown(self):
        for win in list(self._detached.values()):
            win.close()
        for timer in (self.fast, self.ui_timer, self.detect_timer, self.video_timer):
            timer.stop()
        if self.recorder.active:
            self.recorder.stop()
        if self.receiver:
            self.receiver.stop()
        if self.kiss:
            self.kiss.stop()
        if getattr(self, "sstv", None) is not None:
            self.sstv.shutdown()
        if getattr(self, "dde", None) is not None:
            self.dde.stop()
            self.dde = None
        self.disconnect_rigs()
        self._close_audio()
        self.rx_debug.stop()


def make_dock(window) -> tuple[QDockWidget, SdrPanel]:
    dock = QDockWidget("SDR · Telemetria", window)
    dock.setObjectName("sdr_dock")
    panel = SdrPanel(window)
    dock.setWidget(panel)
    dock.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable |
                     QDockWidget.DockWidgetClosable)
    return dock, panel
