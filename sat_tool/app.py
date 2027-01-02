"""PT2VHF Sat Tool desktop Windows MVP.

UI is intentionally non-transmitting: no CAT TX/PTT commands exist.
"""
from __future__ import annotations
import json
import os
import math
import time
import unicodedata
import sys
import threading
import traceback
import wave
import struct
from datetime import datetime, timezone, timedelta
from pathlib import Path
from .qt_compat import Qt, QTimer, QObject, Signal, Slot, QUrl
from .crash_diagnostics import heartbeat,report_event,report_exception,diagnostic_dir
from .log_journal import EventJournal
from .qt_compat import QDoubleValidator, QFont, QIcon, QPixmap, QColor, QBrush
from PySide6.QtWidgets import QSizePolicy
from .qt_compat import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QGroupBox, QTabWidget, QPlainTextEdit,
    QSplitter, QMessageBox, QDialog, QMenu, QCheckBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QDoubleSpinBox, QAbstractItemView, QProgressDialog, QScrollArea, QProgressBar, QFileDialog,
)
from .qt_compat import QWebEngineView, QGeoPositionInfoSource, qt_exec, QT_BINDING
from skyfield.api import load
from . import __version__
from .build_info import version_with_date, version_date_html
from . import i18n_runtime
from .passfmt import radial_kmh_text
from .appearance import DEFAULTS as THEME_DEFAULTS
from .rotor_ui import RotorUiMixin
from .cat import TS2000, available_ports, decode_satellite_status
from . import manual_sats
from . import amsat_activity
from .catalog import refresh_orbits, load_orbits, refresh_transmitters, refresh_all_transmitters, load_transmitters, age_hours, satellite_search_text, normalized_satellite_search, DEFAULT_GROUPS
from .config import Config, DEFAULT_SATELLITES, DEFAULT_SATELLITE_NAMES
from .geolocation import GeoFix
from .maidenhead import maidenhead_to_latlon
from .location_map import parse_coordinate_fields, sanitize_map_pick, valid_coordinates
from .frequency import format_frequency,parse_mhz_input,frequency_label
from .transponder import prioritized_transponders,cat_pair_diagnostic
from .i18n import LANGUAGES,translated,resolve_language,flag_icon
from .satellite_info import orbital_characteristics, operational_characteristics, characteristics_text
from .updater import check_for_update, download_update, install_flavor, launch_staged_update
from .profile import choose_satellites, capability, render_service, CANDIDATES, OPERATION_MODES, OPERATION_LABELS, satellite_operation_modes
from .selection import change_selection, transmitter_batch_ids
from .alerts import eta_seconds, format_duration, selected_aos_alarm
from .web_ui import LocalStatusServer
from .media import find_photo, photo_html
from .operations import (select_next_pass, select_selected_satellite_pass,
                         frequency_prediction, status_at, orbital_age_days)
from .core import (naked_eye_visible, Station, now_utc, make_satellite, position, ground_track, footprint,
                   predict_passes, transponder_options, doppler_frequencies, paired_linear_uplink,
                   ground_track_between, track_period_bounds)

WELCOME_SECONDS = 10   # v1.7.2: tempo do banner de abertura na tela
# v1.11.2: rádios escolhidos em Configurações → Rádio. TS-2000 usa o CAT da aba Operação (modo SAT); os outros usam
# os drivers de rigs.py (mesmo rádio no RX e no TX) pelo painel SDR → Equipamentos.
RADIO_MODELS = {"Kenwood": ["TS-2000"], "ICOM": ["IC-9700"], "Yaesu": ["FTX-1"]}
RADIO_RIG_KEYS = {"IC-9700": "IC-9700", "FTX-1": "FTX-1"}
RADIO_DEFAULT_BAUD = {"IC-9700": "115200", "FTX-1": "38400"}
RADIO_MODEL_HINTS = {
    "IC-9700": "IC-9700: porta USB (CI-V A2h), menu CI-V USB Baud Rate igual ao daqui. O programa não liga o modo satélite "
               "e põe o rádio em VFO. Sem modo satélite: uplink na MAIN, downlink na SUB. Com modo satélite: downlink na "
               "MAIN, uplink na SUB. Doppler automático logo abaixo, sem PTT.",
    "FTX-1": "FTX-1: porta CAT-1 (Enhanced COM), 38400 bps e 2 stop bits (fábrica), firmware MAIN 1.08 ou mais novo. "
             "RX na MAIN, TX na SUB, sem SPLIT. Doppler automático logo abaixo, sem PTT.",
}
ANDROID_DOWNLOAD_URL = 'https://www.pt2vhf.com/sat#android'   # v1.11.1: aviso da versão Android


TOP_BUTTON_WIDTH = 72   # v1.8.0: CAT, SDR e ROTOR com a mesma largura e altura
# v1.10.3: filtro "Em uso (30 d)" (AMSAT)
MODE_FILTER_TIP = ("Escolher satélites pelo tipo de operação: FM (repetidor de voz), SSB (transponder linear), CW, "
                   "dados (AFSK/BPSK/FSK/GMSK), SSTV e APRS, pelos canais publicados no SatNOGS e pelos do satélite manual. "
                   "Nenhum modo marcado: mostra todos.")

IN_USE_TIP = ("Mostrar só satélites com relato Heard ou Crew Active à AMSAT nos últimos 30 dias. "
              "Satélite fora do catálogo da AMSAT (ex.: AO-27, IO-117) não tem confirmação e fica de fora do filtro.")


def top_button_style(colors):
    """Estilo comum dos botões do topo (CAT, SDR, ROTOR): só as cores mudam com o estado."""
    return "font-size:12px;font-weight:800;padding:0px 4px;border-radius:5px;" + colors


def branding_asset(name):
    root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[1]))
    return root/'assets'/'branding'/name


STYLE = """
QWidget {background:#0b1526; color:#e8edf5;font-family:'Segoe UI';font-size:12px}
QMainWindow {background:#081323} QGroupBox {border:1px solid #253f58;border-radius:9px;
 margin-top:13px;padding:13px 10px 8px;font-weight:600;background:#0e1f34}
QGroupBox::title {subcontrol-origin:margin;left:10px;padding:0 6px;color:#64ded2}
QLineEdit,QComboBox,QDoubleSpinBox {background:#14283d;border:1px solid #33506c;
 border-radius:6px;padding:6px;selection-background-color:#1e8caa}
QPushButton {background:#184b6b;border:1px solid #306f8d;border-radius:6px;padding:7px 10px;font-weight:600}
QPushButton:hover {background:#226688} QPushButton:disabled {background:#183045;color:#778fa0}
QPushButton#primary {background:#087b75;border-color:#24ad9d} QPushButton#danger {background:#653c3a}
QTabWidget::pane {border:0} QTabBar::tab {padding:11px 21px;background:#162943;color:#bdd0df}
QTabBar::tab:selected {background:#145d72;color:white} QLabel#metric {font-size:20px;font-weight:700;color:#62ead8}
QPlainTextEdit,QTableWidget {background:#0b1b2e;border:1px solid #2b4a65;border-radius:5px}
QHeaderView::section{background:#18334c;color:#c1d9e4;padding:6px}
QSplitter::handle {background:#1d354a}
QTabBar::tab:selected {background:#155b82;border-bottom:2px solid #27d7f1}
QGroupBox {border-color:#244b6b;background:#0a1c30}
QGroupBox::title {color:#36d3ed;font-size:11px}
QTableWidget {gridline-color:#173a55;alternate-background-color:#10283f}
QTableWidget::item:selected {background:#155b80;color:white}
QPushButton#primary {background:#087a75;border:1px solid #22cab4}
QScrollBar:vertical {background:#091b2b;width:9px}
QScrollBar::handle:vertical {background:#1e5775;border-radius:4px;min-height:24px}
QHeaderView::section {background:#163750;color:#bbdceb;font-weight:700}
QStatusBar {background:#08182c;color:#88b7c9;font-size:11px}
"""

class Events(QObject):
    result = Signal(str, object)
    failure = Signal(str, str)
    progress = Signal(int, int)
    record = Signal(str)


def label(t):
    w = QLabel(t)
    w.setWordWrap(True)
    return w


def group(title):
    g = QGroupBox(title)
    return g, QVBoxLayout(g)


class MainWindow(RotorUiMixin, QMainWindow):
    def __init__(self):
        super().__init__()
        # v1.8.1: textos dinâmicos também no idioma escolhido (criados em português; traduzidos em apply_language)
        from . import qt_compat as _qt, i18n_runtime
        i18n_runtime.install(_qt)
        i18n_runtime.set_locale("pt-BR")
        self._i18n_polish = i18n_runtime.PolishTranslator(QApplication.instance())
        self.setWindowTitle(f'PT2VHF Sat Tool  •  {version_with_date(__version__)}')
        icon_path=branding_asset('icon-256.png')
        if icon_path.exists():self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(1650, 930)
        self.setMinimumSize(1120, 700)
        self.config = Config()
        self.journal = EventJournal(self.config.dir / "logs")
        self.ts = load.timescale(builtin=True)
        self.radio = TS2000(self.log)
        self.rotor_init()
        self.events = Events()
        self.events.result.connect(self.background_result)
        self.events.failure.connect(self.background_error)
        self.events.progress.connect(self.download_progress)
        self.events.record.connect(self._append_log)
        self.available_update = None
        self.update_dialog = None
        self.update_last_checked = 0
        self.update_distribution = install_flavor(QT_BINDING)
        self.manual_update_requested = False
        self._update_prompted_version = None
        self.omm = {}
        self.sat = None
        self.options = []
        self.last_pos = None
        self.last_map_time = None
        self.pending_jobs = set()
        self.passes = []
        self.next_candidate = None
        self.track_cache_key = None
        self.track_pending_key = None
        self.track_cache = {"past": [], "future": []}
        self.plan_satellites = {}
        self.pass_rows = {}
        self.pass_enabled = set()
        self.tx_prefetch_started = set()
        self.last_freqs = (None, None)
        self.last_radio_poll = 0
        self.last_cat_success = None
        self.last_cat_telemetry = None
        self.selected_cat_target = None
        self.freq_update_cancel = False
        self.freq_update_stats = None
        self.frequency_progress_dialog = None
        self.frequency_started_at = None
        self.orbit_started_at = None
        self.orbit_progress_dialog = None
        self.orbit_quiet = False
        self.aos_alarm_dialog = None
        self.aos_alarm_target = None
        self.aos_alarm_title = None
        self.aos_alarm_count = None
        self.aos_alarm_detail = None
        self.aos_alarm_silenced = False
        self.aos_alarm_last_second = None
        self._alarm_sound_effect = None
        self.web_server = None
        self._web_last_push = 0.0
        self.cat_selection_generation = 0
        self.cat_autotune_requested_generation = -1
        self.cat_retry_after = 0.0
        self.cat_consecutive_failures = 0
        self.cat_tune_manual_request = False
        self.cat_tracking_armed = False
        self.cat_connecting = False
        self.cat_connect_was_startup = False
        self.last_tracking_write = 0.0
        self.last_cat_poll_started = 0.0
        self.last_cat_track_completed = 0.0
        self.last_cat_frequency_readback = 0.0
        self.cat_live_queued = False
        self.cat_last_requested = (None,None)
        self.cat_last_roundtrip_ms = None
        self.last_cat_readback_requested = 0.0
        self.cat_last_preview_time = 0.0
        self.cat_last_gate = None
        self.cat_last_gate_time = 0.0
        self.cat_tracking_commands = 0
        self.cat_tracking_confirmed = 0
        self._mode_catalog_sat_id = None
        self._loading_satellites = False
        self._loading_catalog = False
        self._active_satellite_id = None
        self._passes_refresh_again = False
        self._pass_refresh_last = 0.0
        self._pass_refresh_sat = None
        self.pos_source = None
        self.map_pick_active = False
        self.map_pick_position = None
        # v1.10.3: satélites confirmados em uso em 30 dias (AMSAT, pela cópia do site); cache lido antes da tela
        self.amsat=amsat_activity.load_cache(self.config.dir)
        self.init_ui()
        self.capture_static_language()
        self.load_fields()
        self.apply_language()
        self.populate_catalog(load_orbits(self.config.dir))
        self.update_ports()
        self.init_sdr_dock()
        # v1.7.2: ao abrir, atualiza os TLE/OMM em segundo plano (sem janela modal) enquanto o app é usado.
        # O cache só é reaproveitado se tiver menos de 2 h (limite de download do CelesTrak).
        QTimer.singleShot(1500, self.startup_refresh_catalog)
        from . import config as _config_module
        for _bad, _why in _config_module.RECOVERIES:
            self.log(f"Configuração ilegível ({_why}); o programa abriu com os padrões. Cópia do arquivo antigo: {_bad}")
        self.tick_timer = QTimer(self)
        self.tick_timer.timeout.connect(self.tick)
        self.tick_timer.start(1000)
        self.cat_live_timer=QTimer(self)
        self.cat_live_timer.timeout.connect(self.cat_live_tick)
        self.cat_live_timer.start(250)
        self.tick()
        self.diagnostic_timer=QTimer(self)
        self.diagnostic_timer.timeout.connect(heartbeat)
        self.diagnostic_timer.start(30000)
        # Delay startup network I/O until the UI is visible.
        QTimer.singleShot(1800, self.show_official_site_notice)
        QTimer.singleShot(12000, self.check_for_updates)
        QTimer.singleShot(5000, self.refresh_amsat_activity)
        self.amsat_timer=QTimer(self)
        self.amsat_timer.timeout.connect(self.refresh_amsat_activity)
        self.amsat_timer.start(amsat_activity.REFRESH_S*1000)
        if self.config.values.get("cat_auto_connect_startup",True) and self.config.values.get("port","").strip():
            QTimer.singleShot(1200, self.startup_cat_connect)
        if self.config.values.get("web_enabled",False):
            QTimer.singleShot(700,self.start_web_server)
        if self.config.values.get("display_detached",False):
            QTimer.singleShot(400,self.toggle_display_detached)
        self.install_display_shortcuts()
        if self.theme_options()!=THEME_DEFAULTS:
            QTimer.singleShot(0,self.apply_appearance)

    def top_control_height(self):
        fm=self.utc.fontMetrics()
        return max(28,fm.height()+14,self.language_menu_button.sizeHint().height())

    def align_top_controls(self):
        """v1.8.0: os três botões com o mesmo tamanho; idioma e relógio UTC na mesma altura."""
        h=self.top_control_height()
        for btn in (self.cat_indicator,self.sdr_toggle,getattr(self,"rotor_top_btn",None)):
            if btn is not None:btn.setFixedSize(TOP_BUTTON_WIDTH,h)
        self.language_menu_button.setFixedHeight(h)
        self.utc.setFixedHeight(h)
        self.utc.setAlignment(Qt.AlignCenter)
        if getattr(self,"resource_meter",None) is not None:
            self.resource_meter.setFixedHeight(h+8)

    def install_display_shortcuts(self):
        """Atalhos do display: F6 = TIPO, F7 = LUZ, F8 = destacar/voltar."""
        from .qt_compat import QShortcut, QKeySequence
        self.display_shortcuts=[]
        for key,func in (("F6",lambda:self.cycle_display("model")),("F7",lambda:self.cycle_display("theme")),
                         ("F8",self.toggle_display_detached)):
            sc=QShortcut(QKeySequence(key),self)
            sc.setContext(Qt.ApplicationShortcut)
            sc.activated.connect(func)
            self.display_shortcuts.append(sc)

    def show_fitted(self):
        """v1.9.2: abre do tamanho da tela quando ela é menor que o tamanho padrão (antes passava da borda)."""
        screen=QApplication.primaryScreen()
        avail=screen.availableGeometry() if screen is not None else None
        if avail is not None and (avail.width()<self.width()+16 or avail.height()<self.height()+40):
            self.showMaximized()
        else:
            self.show()
        QTimer.singleShot(2500,self.check_ui_scale)

    def check_ui_scale(self):
        """Se a aba Operação ainda rola com a janela maximizada, guarda o fator que faz caber (vale ao reabrir)."""
        from . import ui_scale
        c=self.config.values
        if c.get("ui_scale","auto") not in ("auto","",None):
            return
        screen=self.screen() if hasattr(self,"screen") else QApplication.primaryScreen()
        if screen is None or not hasattr(self,"operation_scroll"):
            return
        learned=ui_scale.learn_from_window(self,self.operation_scroll,screen.availableGeometry().height())
        if learned:
            c["ui_scale_learned"]=learned
            self.config.save()
            self.log(f"Escala da interface: a tela pede {learned['scale']*100:.0f} % para caber sem rolar; "
                     "vale na próxima abertura (Configurações → Tema → Escala da interface)")

    def show_android_notice(self):
        """v1.11.1 (pedido 02/01/2027): aviso ao entrar de que existe o SAT Tool para Android, baixado em
        www.pt2vhf.com/sat. Cartão dentro da janela, como a abertura; "Não mostrar de novo" desliga para sempre."""
        from .qt_compat import QShortcut, QKeySequence
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtWidgets import QFrame
        if self.config.values.get("android_notice_hidden"):
            return None
        old = getattr(self, 'android_overlay', None)
        if old is not None:
            old.close_notice()
        url = ANDROID_DOWNLOAD_URL
        overlay = QWidget(self)
        overlay.setObjectName('androidOverlay')
        overlay.setAttribute(Qt.WA_StyledBackground, True)
        overlay.setStyleSheet('#androidOverlay{background:rgba(4,10,18,150)}')
        outer = QVBoxLayout(overlay)
        outer.setAlignment(Qt.AlignCenter)
        card = QFrame(overlay)
        card.setObjectName('androidCard')
        card.setStyleSheet('#androidCard{background:#0f1c2c;border:1px solid #f08a24;border-radius:10px}')
        card.setMaximumWidth(520)
        outer.addWidget(card, 0, Qt.AlignCenter)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 12)
        title = QLabel('SAT Tool também para Android')
        title.setObjectName('androidTitle')
        title.setStyleSheet('font-size:18px;font-weight:800;color:#ffd7a8')
        layout.addWidget(title)
        text = QLabel('O PT2VHF Sat Tool tem versão para celulares e tablets Android, com passagens, Doppler, '
                      'rotor e receptor RTL-SDR. Baixe grátis no site oficial.')
        text.setWordWrap(True)
        text.setStyleSheet('font-size:13px;color:#d6e6f5')
        layout.addWidget(text)
        link = QLabel(f'<a href="{url}" style="color:#6cc7ff;font-weight:700;font-size:15px">www.pt2vhf.com/sat</a>')
        link.setObjectName('androidLink')
        link.setOpenExternalLinks(True)
        layout.addWidget(link)
        never = QCheckBox('Não mostrar de novo')
        never.setObjectName('androidNever')
        download = QPushButton('Baixar para Android')
        download.setObjectName('androidDownload')
        close = QPushButton('Fechar')
        close.setObjectName('androidClose')

        def close_notice():
            if never.isChecked():
                self.config.values["android_notice_hidden"] = True
                self.config.save()
            if getattr(self, 'android_overlay', None) is overlay:
                self.android_overlay = None
            overlay.hide()
            overlay.deleteLater()

        def open_download():
            QDesktopServices.openUrl(QUrl(url))
            close_notice()

        download.clicked.connect(open_download)
        close.clicked.connect(close_notice)
        overlay.mousePressEvent = lambda event: close_notice()
        card.mousePressEvent = lambda event: event.accept()
        esc = QShortcut(QKeySequence('Esc'), overlay)
        esc.activated.connect(close_notice)
        overlay.close_notice = close_notice
        row = QHBoxLayout()
        row.addWidget(never)
        row.addStretch(1)
        row.addWidget(download)
        row.addWidget(close)
        layout.addLayout(row)
        self.android_overlay = overlay
        if not getattr(self, '_welcome_filter', False):
            self.installEventFilter(self)
            self._welcome_filter = True
        overlay.setGeometry(self.rect())
        overlay.show()
        overlay.raise_()
        download.setFocus()
        return overlay

    def show_official_site_notice(self):
        """Boas-vindas: banner "Powered by www.PT2VHF.com" (v1.7.2), clicável, com link e botão Fechar.

        v1.9.2: era um QDialog (janela própria, com barra de título, aparecendo como outro programa por cima).
        Agora é uma camada dentro da janela principal: fundo escurecido sobre o programa e o cartão no centro;
        acompanha a janela ao mover/redimensionar e some sozinho no fim da contagem (ou Fechar / Esc / clique fora).
        """
        from .qt_compat import QShortcut, QKeySequence
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtWidgets import QFrame
        old = getattr(self, 'welcome_overlay', None)
        if old is not None:
            old.close_welcome()
        url = 'https://www.pt2vhf.com'
        overlay = QWidget(self)
        overlay.setObjectName('welcomeOverlay')
        overlay.setAttribute(Qt.WA_StyledBackground, True)
        overlay.setStyleSheet('#welcomeOverlay{background:rgba(4,10,18,170)}')
        outer = QVBoxLayout(overlay)
        outer.setAlignment(Qt.AlignCenter)
        card = QFrame(overlay)
        card.setObjectName('welcomeCard')
        card.setStyleSheet('#welcomeCard{background:#0f1c2c;border:1px solid #2c4a6b;border-radius:10px}')
        outer.addWidget(card, 0, Qt.AlignCenter)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 14, 14, 10)
        pix = QPixmap(str(branding_asset('welcome-banner.jpg')))
        if not pix.isNull():
            avail = self.width() or 900
            width = max(320, min(760, int(avail * 0.8)))
            dpr = overlay.devicePixelRatioF()
            pix = pix.scaledToWidth(int(width * dpr), Qt.SmoothTransformation)
            pix.setDevicePixelRatio(dpr)
            banner = QLabel()
            banner.setPixmap(pix)
            banner.setCursor(Qt.PointingHandCursor)
            banner.setToolTip('www.PT2VHF.com')
            banner.setAccessibleName('Powered by www.PT2VHF.com')
            banner.mousePressEvent = lambda event: QDesktopServices.openUrl(QUrl(url))
            layout.addWidget(banner)
        else:  # sem o arquivo do banner: texto de antes
            title = QLabel('Feito por radioamadores, para radioamadores')
            title.setStyleSheet('font-size:18px;font-weight:700')
            layout.addWidget(title)
        link = QLabel(f'<a href="{url}" style="color:#6cc7ff;font-weight:700">www.PT2VHF.com</a>')
        link.setOpenExternalLinks(True)
        close = QPushButton('Fechar')
        close.setObjectName('welcomeClose')
        # v1.7.2: fica 10 s na tela, com contagem regressiva discreta embaixo, e fecha sozinha
        countdown = QLabel()
        countdown.setObjectName('welcomeCountdown')
        countdown.setStyleSheet('color:#8fa9c4;font-size:11px')
        bar = QProgressBar()
        bar.setRange(0, WELCOME_SECONDS)
        bar.setTextVisible(False)
        bar.setFixedSize(90, 4)
        bar.setStyleSheet('QProgressBar{background:#1c3049;border:0;border-radius:2px}'
                          'QProgressBar::chunk{background:#f08a24;border-radius:2px}')
        left = {'s': WELCOME_SECONDS}
        timer = QTimer(overlay)

        def close_welcome():
            timer.stop()
            if getattr(self, 'welcome_overlay', None) is overlay:
                self.welcome_overlay = None
            overlay.hide()
            overlay.deleteLater()
            # v1.11.1: em seguida, o aviso da versão Android (uma vez por abertura, se não foi desligado)
            if not getattr(self, '_android_notice_done', False):
                self._android_notice_done = True
                QTimer.singleShot(300, self.show_android_notice)

        def tick():
            countdown.setText(f"\u23f1 {left['s']} s")
            bar.setValue(left['s'])
            if left['s'] <= 0:
                close_welcome()
                return
            left['s'] -= 1

        timer.timeout.connect(tick)
        close.clicked.connect(close_welcome)
        # clique no fundo escurecido (fora do cartão) também fecha
        overlay.mousePressEvent = lambda event: close_welcome()
        card.mousePressEvent = lambda event: event.accept()
        esc = QShortcut(QKeySequence('Esc'), overlay)
        esc.activated.connect(close_welcome)
        overlay.close_welcome = close_welcome
        row = QHBoxLayout()
        row.addWidget(link)
        row.addStretch(1)
        row.addWidget(bar)
        row.addWidget(countdown)
        row.addWidget(close)
        layout.addLayout(row)
        self.welcome_overlay = overlay
        if not getattr(self, '_welcome_filter', False):
            self.installEventFilter(self)
            self._welcome_filter = True
        overlay.setGeometry(self.rect())
        overlay.show()
        overlay.raise_()
        close.setFocus()
        tick()
        timer.start(1000)
        return overlay

    def log(self,message):
        """Qt widgets may only be modified from the GUI thread.

        CAT polling and transmitter downloads run in Python background threads.
        Posting their messages directly to QPlainTextEdit can crash PySide/Qt.
        """
        msg=str(message)
        self.journal.append(msg)
        if not msg.startswith(("RX ","TX ")):
            report_event(msg)
        if threading.current_thread() is threading.main_thread():
            self._append_log(msg)
        else:
            try:
                self.events.record.emit(msg)
            except RuntimeError:
                # Application already closing; late worker result is discarded.
                pass

    @Slot(str)
    def _append_log(self,message):
        if hasattr(self,"log_view"):
            self.log_view.appendPlainText(
                f"{datetime.now().astimezone():%H:%M:%S}  {message}")

    def background(self, key, fn):
        if key in self.pending_jobs:
            return
        self.pending_jobs.add(key)
        def run():
            try:
                value = fn()
                self.events.result.emit(key, value)
            except Exception as exc:
                report_exception("Worker "+key,exc)
                try:self.events.failure.emit(key,str(exc))
                except RuntimeError:pass
        threading.Thread(target=run, name='sat-'+key, daemon=True).start()

    def init_ui(self):
        root = QTabWidget()
        self.tabs = root
        self.setCentralWidget(root)
        operation = QWidget(); op = QVBoxLayout(operation); op.setContentsMargins(8,6,8,6)
        op.setSpacing(5)
        header = QHBoxLayout()
        logo_path=branding_asset('icon-256.png')
        if logo_path.exists():
            icon=QLabel()
            icon.setPixmap(QPixmap(str(logo_path)).scaled(37,37,Qt.KeepAspectRatio,Qt.SmoothTransformation))
            header.addWidget(icon)
        headline = QLabel(f'PT2VHF  SAT TOOL   v{__version__}{version_date_html()}')  # data do build em fonte menor
        headline.setStyleSheet('font-size:20px;font-weight:800;color:#e9fbff;letter-spacing:1px')
        header.addWidget(headline)
        self.version_btn = QPushButton("Verificar atualizações")
        self.version_btn.setToolTip("Verificar versões em www.pt2vhf.com; iniciar atualização com autorização")
        self.version_btn.clicked.connect(lambda: self.request_update(manual=True))
        self.version_btn.setStyleSheet('background:#155a3e;border:1px solid #30a579;color:#e6fff4')
        header.addWidget(self.version_btn)
        # PT2VHF Support: contribuição voluntária. Só abre por clique; nada é consultado antes disso.
        from .support_dialog import BUTTON_TEXT as _SUPPORT_TEXT, BUTTON_TIP as _SUPPORT_TIP
        self.support_button = QPushButton(_SUPPORT_TEXT)
        self.support_button.setObjectName("supportButton")
        self.support_button.setToolTip(_SUPPORT_TIP)
        self.support_button.setAccessibleName("Apoie o projeto")
        self.support_button.setStyleSheet('background:#5a2340;border:1px solid #c0587e;color:#ffe3ee;font-weight:700')
        self.support_button.clicked.connect(self.open_support)
        header.addWidget(self.support_button)
        self.summary = label("Dados orbitais não carregados")
        self.summary.setStyleSheet('color:#85aaba;font-size:11px')
        self.summary.setWordWrap(False)
        self.summary.setMinimumWidth(80)
        header.addWidget(self.summary, 1)
        from .resource_meter import ResourceMeter
        self.resource_meter=ResourceMeter()   # v1.8.0: CPU e RAM do programa, como no APRS Client
        header.addWidget(self.resource_meter,0,Qt.AlignVCenter)
        self.cat_indicator=QPushButton("CAT")
        self.cat_indicator.setToolTip("Clique para conectar ou desconectar o TS-2000 pela porta CAT configurada")
        self.cat_indicator.clicked.connect(self.toggle_connection)
        self.cat_indicator.setStyleSheet(top_button_style("color:#ef9a9a;background:#243143;border:1px solid #3d5470"))
        header.addWidget(self.cat_indicator)
        self.sdr_toggle=QPushButton("SDR")
        self.sdr_toggle.setToolTip("Mostrar/ocultar o painel SDR (não liga nem desliga o receptor)")
        self.sdr_toggle.setStyleSheet(top_button_style("color:#ffd0c4;background:#5a2a2a;border:1px solid #c96a5a"))
        header.addWidget(self.sdr_toggle)
        self.build_rotor_top_button(header)  # v1.7.2: liga/desliga o controlador do rotor, como CAT e SDR
        self.build_language_menu(header)
        self.utc = QLabel("DATA/HORA UTC —")
        self.utc.setStyleSheet("font-size:12px;font-weight:700;color:#dff9ff;padding:4px;background:#153751;border:1px solid #34758c;border-radius:5px")
        self.utc.setWordWrap(False)
        self.utc.setMinimumWidth(0)
        header.addWidget(self.utc)
        self.align_top_controls()   # v1.8.0: CAT, SDR e ROTOR do mesmo tamanho, na altura do idioma e do relógio
        op.addLayout(header)
        upcoming,upcoming_layout=group("PRÓXIMA PASSAGEM DO SATÉLITE SELECIONADO · CONTAGEM REGRESSIVA")
        upcoming_row=QHBoxLayout()
        self.next_event_label=label("Cadastre a estação e selecione FM / SSB / CW")
        self.next_event_label.setStyleSheet("font-size:14px;font-weight:800;color:#70d8ed")
        self.next_countdown=label("--:--:--")
        self.next_countdown.setStyleSheet("font-size:23px;font-weight:800;color:#e5faff")
        self.next_countdown.setAlignment(Qt.AlignRight)
        self.next_select=QPushButton("Mostrar no mapa")
        self.next_select.clicked.connect(self.select_next_candidate)
        self.next_select.setEnabled(False)
        upcoming_row.addWidget(self.next_event_label,4)
        upcoming_row.addWidget(self.next_countdown,1)
        upcoming_row.addWidget(self.next_select)
        # v1.9.0: PREVER — passagens de todos os satélites selecionados numa lista só
        self.forecast_button=QPushButton("PREVER")
        self.forecast_button.setToolTip("Passagens das próximas horas de todos os satélites selecionados, com elevação mínima")
        self.forecast_button.clicked.connect(self.open_forecast)
        upcoming_row.addWidget(self.forecast_button)
        upcoming_layout.addLayout(upcoming_row)
        self.next_event_label.setWordWrap(False)
        self.next_times=label("AOS — · TCA — · LOS — · Elevação máxima —")
        self.next_times.setStyleSheet("color:#b5cfde;font-size:11px")
        self.next_times.setWordWrap(False)
        upcoming_layout.addWidget(self.next_times)
        self.next_frequencies=label("RX/TX: aguardando transponder publicado e TLE válido")
        self.next_frequencies.setStyleSheet("color:#7ee5d4;font-size:12px;font-weight:700")
        self.next_frequencies.setWordWrap(False)
        upcoming_layout.addWidget(self.next_frequencies)
        self.pass_progress=QProgressBar()
        self.pass_progress.setRange(0,1000)
        self.pass_progress.setValue(0)
        self.pass_progress.setMaximumHeight(7)
        self.pass_progress.setTextVisible(False)
        self.pass_progress.setStyleSheet("QProgressBar{background:#10243c;border:0;border-radius:3px}QProgressBar::chunk{background:#35d9b6;border-radius:3px}")
        upcoming_layout.addWidget(self.pass_progress)
        # The next-pass countdown belongs to orbital telemetry, not a
        # separate banner consuming the full width above the operation.
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        left = QWidget()
        left_container=QVBoxLayout(left);left_container.setContentsMargins(0,0,0,0)
        left_scroll=QScrollArea();left_scroll.setWidgetResizable(True)
        left_body=QWidget();lv=QVBoxLayout(left_body);lv.setContentsMargins(3,0,3,0)
        left_scroll.setWidget(left_body);left_container.addWidget(left_scroll)
        pick,pv=group("SATÉLITE E TRANSPONDER")
        self.search = QLineEdit();self.search.setPlaceholderText("Filtrar satélites por nome / NORAD...")
        self.search.textChanged.connect(self.filter_sats)
        # v1.10.3: filtro dos satélites confirmados em uso nos últimos 30 dias (AMSAT)
        self.sat_in_use=QCheckBox("Em uso (30 d)")
        self.sat_in_use.setToolTip(IN_USE_TIP)
        self.sat_in_use.setChecked(bool(self.config.values.get("sat_in_use_filter",False)))
        self.sat_in_use.toggled.connect(self.change_in_use_filter)
        search_row=QHBoxLayout();search_row.setContentsMargins(0,0,0,0)
        # v1.10.4: escolher satélite pelo tipo de operação (FM, SSB, CW, dados, SSTV, APRS)
        self.sat_mode_button,self.sat_mode_actions=self.build_mode_filter("sat_mode_filter",False)
        search_row.addWidget(self.search,1);search_row.addWidget(self.sat_mode_button);search_row.addWidget(self.sat_in_use)
        pv.addLayout(search_row)
        self.sat_list=QTableWidget(0,2)
        self.sat_list.setHorizontalHeaderLabels(["SATÉLITE / NORAD","MODOS"])
        self.sat_list.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.sat_list.verticalHeader().setVisible(False)
        self.sat_list.setShowGrid(False)
        self.sat_list.setMinimumHeight(115);self.sat_list.setMaximumHeight(165)
        self.sat_list.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.sat_list.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.sat_list.cellClicked.connect(self.select_list_satellite)
        pv.addWidget(self.sat_list)
        self.sat_combo = QComboBox()
        self.sat_combo.setMinimumWidth(190)
        self.sat_combo.currentIndexChanged.connect(self.choose_satellite)
        self.sat_combo.activated.connect(self.arm_cat_tracking)
        self.sat_detail = label("Atualize o catálogo OMM")
        self.sat_detail.setStyleSheet("color:#a9c5d9")
        pv.addWidget(self.sat_detail)
        self.photo=QWebEngineView()
        self.photo.setMaximumHeight(120)
        self.photo.setHtml(photo_html(None))
        pv.addWidget(self.photo)
        self.refresh_omm_btn = QPushButton("Atualizar órbitas (OMM + TLE)")
        self.refresh_omm_btn.clicked.connect(self.refresh_catalog)
        pv.addWidget(self.refresh_omm_btn)
        self.mode_combo=QComboBox()
        self.mode_combo.currentIndexChanged.connect(self.choose_mode)
        self.mode_combo.activated.connect(self.arm_cat_tracking)
        self.mode_combo.setMinimumWidth(220)
        self.refresh_tx_btn=QPushButton("Atualizar frequências / modos")
        self.refresh_tx_btn.clicked.connect(lambda:self.refresh_modes(force=True))
        pv.addWidget(self.refresh_tx_btn)
        lv.addWidget(pick)
        freqs,fv=group("FREQUÊNCIAS NOMINAIS")
        form=QGridLayout()
        self.down_edit=QLineEdit();self.up_edit=QLineEdit()
        for inp in (self.down_edit,self.up_edit):
            inp.setPlaceholderText("145.825.00 ou 145,825000 MHz")
        form.addWidget(label("Downlink · RX (MHz)"),0,0)
        form.addWidget(self.down_edit,1,0)
        form.addWidget(label("Uplink · TX (MHz)"),2,0)
        form.addWidget(self.up_edit,3,0)
        self.down_edit.editingFinished.connect(self.pair_linear)
        self.down_edit.editingFinished.connect(self.on_cat_operator_changed)
        self.up_edit.editingFinished.connect(self.on_cat_operator_changed)
        self.rx_mode=QComboBox();self.tx_mode=QComboBox()
        for cb in (self.rx_mode,self.tx_mode):cb.addItems(["FM","USB","LSB","CW","AM","FSK"])
        self.rx_mode.activated.connect(self.on_cat_operator_changed)
        form.addWidget(label("Modo RX"),4,0);form.addWidget(self.rx_mode,5,0)
        form.addWidget(label("Modo TX (referência)"),6,0);form.addWidget(self.tx_mode,7,0)
        fv.addLayout(form)
        self.mode_note=label("Selecione uma frequência do SatNOGS ou informe manualmente.")
        self.mode_note.setStyleSheet("color:#e3c477")
        fv.addWidget(self.mode_note)
        # Retire the competing legacy Doppler control; use Auto CAT as the single control.
        self.doppler_checkbox=QCheckBox()
        self.doppler_checkbox.setChecked(False)
        # The old manual apply/sync buttons are removed: Auto CAT is the sole
        # user-authorized, continuously verified frequency/mode write path.
        lv.addWidget(freqs)
        lv.addStretch(1)
        # Old satellite editor moves to Settings without deleting its controls.
        # Predicted RX/TX operates without CAT or satellite visibility.
        operator_panel,ov=group("SATÉLITE · FREQUÊNCIAS")
        selectors=QHBoxLayout()
        selectors.addWidget(label("Satélite"))
        selectors.addWidget(self.sat_combo)
        selectors.addSpacing(8)
        selectors.addWidget(label("Serviço / modo"))
        selectors.addWidget(self.mode_combo)
        selectors.addStretch(1)   # v1.8.0: menus do tamanho do texto, sobra à direita
        from .form_sizing import keep_combo_fitted
        self.sat_combo.setMinimumWidth(0); self.mode_combo.setMinimumWidth(0)
        keep_combo_fitted(self.sat_combo, "SAUDISAT 1C")
        keep_combo_fitted(self.mode_combo, "Aguardando frequências")
        ov.addLayout(selectors)
        frequency_cards=QHBoxLayout()
        frequency_cards.setSpacing(4)
        frequency_cards.setContentsMargins(2,0,2,0)
        self.pred_rx=label("RX / DOWNLINK\nAguardando satélite")
        self.pred_tx=label("TX / UPLINK\nAguardando satélite")
        # v1.6.0: display LCD âmbar de matriz de pontos no lugar dos cartões RX/TX (textos mantidos ocultos
        # para acessibilidade/painel Web).
        from .lcd import LcdDisplay
        self.lcd=LcdDisplay(theme=str(self.config.values.get("lcd_theme","âmbar")),
                            model=str(self.config.values.get("display_model","matriz")),
                            font=str(self.config.values.get("display_font","normal")))
        self.lcd.swap_clicked.connect(self.toggle_main_sub)
        self.lcd.rx_only_clicked.connect(self.toggle_rx_only)
        # v1.7.1: teclas TIPO/LUZ, menu de contexto e destacar o display
        self.lcd.type_clicked.connect(lambda:self.cycle_display("model"))
        self.lcd.light_clicked.connect(lambda:self.cycle_display("theme"))
        self.lcd.model_chosen.connect(lambda code:self.set_display_choice(model=code))
        self.lcd.theme_chosen.connect(lambda name:self.set_display_choice(theme=name))
        self.lcd.scope_clicked.connect(self.display_scope_tune)
        self.lcd.detach_requested.connect(self.toggle_display_detached)
        self.lcd.set_state(rx_only=bool(self.config.values.get("rx_only",False)))
        for card in (self.pred_rx,self.pred_tx):
            card.setVisible(False)
        frequency_cards.addWidget(self.lcd,1)
        self.display_cards=frequency_cards
        self.display_window=None
        self.display_placeholder=label("Display destacado em outra janela · clique para trazer de volta")
        self.display_placeholder.setStyleSheet("color:#9fb8c4;font-size:11px;padding:4px")
        self.display_placeholder.setVisible(False)
        self.display_placeholder.mousePressEvent=lambda _e:self.toggle_display_detached()
        frequency_cards.addWidget(self.display_placeholder,1)
        ov.addLayout(frequency_cards)
        self.corrected_label=label("Previsão orbital sem CAT e sem transmissão")
        self.corrected_label.setStyleSheet("color:#a4d5df;font-size:11px")
        self.corrected_label.setVisible(False)
        ov.addWidget(self.corrected_label)
        # Distinguish calculated Doppler frequency from real FA/FB CAT state.
        # Never silently copy the radio dial to the mathematical prediction.
        self.pred_cat_status=label("CAT · sem leitura recente FA/FB")
        self.pred_cat_status.setStyleSheet("font-size:12px;color:#c5dbe7")
        ov.addWidget(self.pred_cat_status)
        op.insertWidget(1,operator_panel)
        mid=QWidget();mv=QVBoxLayout(mid);mv.setContentsMargins(0,0,0,0)
        trail_bar=QHBoxLayout()
        trail_bar.setContentsMargins(4,1,4,2)
        trail_bar.addWidget(label("Trajetória:"))
        self.trail_period=QComboBox()
        for _period in ["Última passagem","2 h","5 h","10 h","24 h","Personalizado"]:self.trail_period.addItem(_period,_period)
        self.trail_direction=QComboBox()
        for _direction in ["Futuro","Passado","Ambos"]:self.trail_direction.addItem(_direction,_direction)
        self.trail_custom=QDoubleSpinBox()
        self.trail_custom.setRange(0.5,48);self.trail_custom.setDecimals(1)
        self.trail_custom.setSuffix(" h")
        self.trail_custom.setValue(3)
        trail_bar.addWidget(self.trail_period,2)
        trail_bar.addWidget(self.trail_direction,1)
        trail_bar.addWidget(self.trail_custom,1)
        self.map_edit_bar=QWidget()
        map_edit_layout=QVBoxLayout(self.map_edit_bar)
        map_edit_layout.setContentsMargins(4,2,4,2)
        self.map_edit_notice=label("MARCAÇÃO · Clique no mapa ou arraste o marcador · Coordenadas WGS-84")
        self.map_edit_notice.setStyleSheet("color:#f1dc89;font-weight:700")
        map_edit_layout.addWidget(self.map_edit_notice)
        location_row=QHBoxLayout()
        self.map_edit_lat=QLineEdit()
        self.map_edit_lon=QLineEdit()
        for box,placeholder in ((self.map_edit_lat,"Latitude ±90"),(self.map_edit_lon,"Longitude ±180")):
            box.setPlaceholderText(placeholder)
            box.setMinimumWidth(80)
            box.editingFinished.connect(self.update_station_map_numeric)
        location_row.addWidget(label("Latitude:"))
        location_row.addWidget(self.map_edit_lat,1)
        location_row.addWidget(label("Longitude:"))
        location_row.addWidget(self.map_edit_lon,1)
        map_edit_layout.addLayout(location_row)
        buttons_row=QHBoxLayout()
        self.map_edit_copy=QPushButton("Copiar")
        self.map_edit_copy.setToolTip("Copiar latitude, longitude decimais para a área de transferência")
        self.map_edit_copy.clicked.connect(self.copy_station_map)
        self.map_edit_restore=QPushButton("Restaurar anterior")
        self.map_edit_restore.clicked.connect(self.restore_station_map)
        self.map_edit_confirm=QPushButton("Confirmar posição")
        self.map_edit_confirm.setObjectName("primary")
        self.map_edit_confirm.clicked.connect(self.confirm_station_map)
        self.map_edit_cancel=QPushButton("Cancelar")
        self.map_edit_cancel.clicked.connect(self.cancel_station_map)
        for control in (self.map_edit_copy,self.map_edit_restore,self.map_edit_confirm,self.map_edit_cancel):
            buttons_row.addWidget(control)
        map_edit_layout.addLayout(buttons_row)
        self.map_edit_bar.setVisible(False)
        mv.addWidget(self.map_edit_bar)
        self.trail_period.currentTextChanged.connect(self.trail_changed)
        self.trail_direction.currentTextChanged.connect(self.trail_changed)
        self.trail_custom.valueChanged.connect(self.trail_changed)
        self.map=QWebEngineView()
        # A Chromium renderer crash may leave the GUI running, so record it.
        try:self.map.page().renderProcessTerminated.connect(self.web_renderer_terminated)
        except AttributeError:pass
        self.load_map_page()
        # The built-in browser asks for geolocation only when the operator
        # explicitly clicks Solicitar coordenadas ao navegador.
        try:
            self.map.page().featurePermissionRequested.connect(self.grant_browser_geo)
        except (AttributeError,TypeError):
            self.log("Geolocalização QtWebEngine não suportada nesta edição")
        mv.addWidget(self.map,1)
        self.map_radio_label=label("CAT desconectado · RX — MHz · TX — MHz · Modo —")
        self.map_radio_label.setStyleSheet("font-size:13px;color:#f0c186;font-weight:700")
        mv.addWidget(self.map_radio_label)
        self.map_desc=label("Trajetória · cobertura · estação · mapa vetorial offline (Natural Earth)")
        self.map_desc.setStyleSheet('color:#8caec3')
        mv.addWidget(self.map_desc)
        # v1.7.0: o mapa é que cede largura quando a tabela de passagens precisa de espaço.
        for w in (self.map_radio_label,self.map_desc):
            w.setWordWrap(True);w.setMinimumWidth(0)
        mid.setMinimumWidth(220)
        splitter.addWidget(mid)
        right=QWidget();rv=QVBoxLayout(right);rv.setContentsMargins(2,0,2,0)
        stat,sv=group("TELEMETRIA ORBITAL")
        self.orbit_metrics={}
        for key,title in (("elevation","Elevação"),("azimuth","Azimute"),("range_km","Distância"),
                          ("radial_m_s","Velocidade radial"),("height_km","Altitude orbital")):
            r=QHBoxLayout();r.addWidget(label(title));v=label("—");v.setAlignment(Qt.AlignRight)
            v.setStyleSheet("font-size:14px;font-weight:600;color:#90e7df")
            v.setWordWrap(False)
            v.setMinimumHeight(max(28,v.fontMetrics().height()+10))
            self.orbit_metrics[key]=v;r.addWidget(v);sv.addLayout(r)
        self.visibility=label("Aguardando localização")
        self.visibility.setObjectName('metric')
        sv.addWidget(self.visibility)
        # v1.11.0: status AMSAT das últimas 24 h, log de QSOs e relato à AMSAT (paridade com o Android)
        self.amsat_status=label("AMSAT —")
        self.amsat_status.setStyleSheet("font-size:12px;font-weight:700;color:#9aa9b5")
        self.amsat_status.setWordWrap(False)
        self.amsat_status.setMinimumWidth(0)
        self.amsat_status.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        qrow=None
        self.qso_button=QPushButton("Log de QSOs")
        self.qso_button.setToolTip("Registra o QSO desta passagem; exporta ADIF (LoTW) e envia ao QRZ.com")
        self.qso_button.clicked.connect(self.open_qso_log)
        self.amsat_report_button=QPushButton("Relatar à AMSAT")
        self.amsat_report_button.setToolTip("Conte à AMSAT se você ouviu o satélite (status.amsat.org); "
                                            "só sai quando você clicar em Enviar")
        self.amsat_report_button.clicked.connect(self.open_amsat_report)
        for b in (self.qso_button,self.amsat_report_button):
            b.setStyleSheet("padding:1px 6px;font-size:11px")
        # status e botões vão para a barra das passagens (sem roubar altura da aba em 1366×768)
        # v1.3.15: bloco "Próxima passagem do satélite selecionado" removido da
        # tela; os widgets continuam vivos (atualizados pelo timer) sem exibição.
        self._upcoming_group=upcoming
        self._telemetry_group=stat
        window_h=int(self.config.values.get("pass_window_hours",36) or 36)
        nextpass,np=group(f"PASSAGENS DO SATÉLITE SELECIONADO · {window_h} H")
        self.pass_group=nextpass
        nextpass.setMinimumWidth(0)
        pass_bar=QHBoxLayout();pass_bar.setContentsMargins(0,0,0,0)
        pass_bar.addWidget(label("Janela"))
        self.pass_window=QComboBox()
        for hours in (6,12,24,36,48,72,168):
            self.pass_window.addItem(f"{hours} h" if hours<168 else "7 dias",hours)
        idx=self.pass_window.findData(window_h)
        if idx<0:
            self.pass_window.addItem(f"{window_h} h",window_h);idx=self.pass_window.count()-1
        self.pass_window.setCurrentIndex(idx)
        self.pass_window.setToolTip("Quantas horas à frente a lista de passagens mostra (salvo nas configurações)")
        self.pass_window.currentIndexChanged.connect(self.change_pass_window)
        pass_bar.addWidget(self.pass_window)
        pass_bar.addWidget(self.amsat_status,1)
        pass_bar.addWidget(self.qso_button)
        pass_bar.addWidget(self.amsat_report_button)
        self.pass_sort=QCheckBox("Ordenar por qualidade")
        self.pass_sort.setToolTip("Mostra primeiro as melhores passagens; desmarque para ordem cronológica")
        self.pass_sort.toggled.connect(lambda *_:self.render_pass_table())
        pass_bar.addWidget(self.pass_sort)
        np.addLayout(pass_bar)
        self.pass_table=QTableWidget(0,7)
        # Selected satellite appears in the combo; redundant table column removed.
        self.pass_table.setHorizontalHeaderLabels(["AOS","TCA","LOS","Duração","Máx °","Qualidade","Modos"])
        for col,tip in enumerate(("Início da passagem (horário local)","Máxima aproximação (horário local)",
                                  "Fim da passagem (horário local)")):
            self.pass_table.horizontalHeaderItem(col).setToolTip(tip)
        self.pass_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.pass_table.customContextMenuRequested.connect(self.pass_context_menu)
        pass_header=self.pass_table.horizontalHeader()
        pass_header.setStretchLastSection(False)
        pass_header.setMinimumSectionSize(50)
        pass_header.setDefaultAlignment(Qt.AlignCenter)
        pass_header.setFixedHeight(max(46,self.pass_table.fontMetrics().height()*2+14))
        # v1.6.0: larguras pelo conteúdo e sobra repartida entre todas as colunas (fit_pass_columns).
        for col in range(7):
            pass_header.setSectionResizeMode(col,QHeaderView.Interactive)
        self.pass_table.viewport().installEventFilter(self)
        self.pass_table.setWordWrap(False)
        self.pass_table.setTextElideMode(Qt.ElideNone)
        self.pass_table.verticalHeader().setMinimumSectionSize(max(28,self.pass_table.fontMetrics().height()+10))
        self.pass_table.verticalHeader().setDefaultSectionSize(max(30,self.pass_table.fontMetrics().height()+12))
        self.pass_table.verticalHeader().hide()
        # Sem altura máxima: a tabela cresce no espaço livre abaixo da telemetria.
        self.pass_table.setMinimumHeight(self.pass_table.fontMetrics().height()*3+20)
        self.pass_table.setStyleSheet("QTableWidget::item { padding: 1px 2px; }")
        self.pass_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.pass_table.cellDoubleClicked.connect(self.select_pass_satellite)
        self.pass_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        np.addWidget(self.pass_table)
        # v1.6.0: divisor arrastável entre Passagens e Telemetria (proporção lembrada; nunca sobrepõe).
        self.right_splitter=QSplitter(Qt.Vertical)
        self.right_splitter.setChildrenCollapsible(True)
        self.right_splitter.setHandleWidth(8)
        self.right_splitter.addWidget(nextpass)
        self.right_splitter.addWidget(stat)
        fm=self.pass_table.fontMetrics()
        nextpass.setMinimumHeight(fm.height()*4+80)   # cabeçalho + barra + linhas visíveis
        stat.setMinimumHeight(fm.height()*6+30)       # métricas com rolagem se faltar espaço
        saved=self.config.values.get("right_splitter_sizes")
        self.right_splitter.setSizes(saved if isinstance(saved,list) and len(saved)==2 else [3,2])
        self.right_splitter.splitterMoved.connect(
            lambda *_:self.config.values.__setitem__("right_splitter_sizes",self.right_splitter.sizes()))
        self.right_splitter.setToolTip("Arraste a divisória para ajustar Passagens × Telemetria; "
                                       "duplo clique na divisória recolhe/expande a telemetria")
        rv.insertWidget(0,self.right_splitter,1)
        catview,cv=group("RÁDIO / CAT  ·  KENWOOD TS-2000")
        self.cat_status=label("● Desconectado  ·  porta CAT indisponível")
        self.cat_status.setStyleSheet("color:#efc17b;font-size:12px")
        cv.addWidget(self.cat_status)
        catrow=QHBoxLayout()
        self.cat_rx=label("RX / DOWNLINK\n— MHz")
        self.cat_tx=label("TX / UPLINK\n— MHz")
        for widget,color in ((self.cat_rx,"#74e9c4"),(self.cat_tx,"#fa8e8e")):
            widget.setMinimumHeight(95)
            widget.setWordWrap(False)
            widget.setStyleSheet("font-size:15px;font-weight:800;color:"+color+";background:#10263b;border:1px solid #284e6e;padding:6px")
            catrow.addWidget(widget,1)
        cv.addLayout(catrow)
        self.cat_details=label("SAT: —  ·  MAIN: —  ·  Leitura CAT: —")
        self.cat_details.setStyleSheet("color:#a8cee0;font-size:12px")
        cv.addWidget(self.cat_details)
        self.cat_operating_detail=label("CTRL — · TRACE — · VFO/MEM — · TS-2000 sem telemetria CAT")
        self.cat_operating_detail.setStyleSheet("color:#bce4e1;font-size:12px")
        cv.addWidget(self.cat_operating_detail)
        meter=QHBoxLayout()
        self.smeter_main=QProgressBar();self.smeter_main.setRange(0,30);self.smeter_main.setTextVisible(True)
        self.smeter_sub=QProgressBar();self.smeter_sub.setRange(0,15);self.smeter_sub.setTextVisible(True)
        for w in (self.smeter_main,self.smeter_sub):
            w.setFormat("sem leitura");w.setValue(0);w.setMaximumHeight(19)
        meter.addWidget(label("S MAIN:"));meter.addWidget(self.smeter_main,1)
        meter.addWidget(label("S SUB:"));meter.addWidget(self.smeter_sub,1)
        cv.addLayout(meter)
        self.cat_telemetry=label("Potência ajustada: — W · Medidor: — · RX/TX: indisponível via CAT")
        self.cat_telemetry.setToolTip("Potência PC é um ajuste, não medição de potência RF. RM mostra medidor selecionado; PTT não é comandado.")
        cv.addWidget(self.cat_telemetry)
        splitter.addWidget(right)
        splitter.setSizes([910,640])
        op.addWidget(splitter,1)
        # Settings owns the COM port, baud, stop bits, SAT/TRACE and CAT telemetry.
        self.ports=QComboBox();self.ports.setEditable(True)
        self.refresh_ports=QPushButton("↻ Portas")
        self.refresh_ports.clicked.connect(self.update_ports)
        self.baud_combo=QComboBox();self.baud_combo.addItems(["4800","9600","19200","38400","57600","115200"])
        self.stops_combo=QComboBox();self.stops_combo.addItems(["1","2"])
        self.connection=QPushButton("Conectar")
        self.connection.clicked.connect(self.toggle_connection)
        self.enable_sat=QPushButton("Ativar SAT / desativar TRACE")
        self.enable_sat.clicked.connect(self.enable_satellite)
        quick_cat=QHBoxLayout()
        self.radio_label=label("CAT desconectado · configure a porta em Configurações")
        self.radio_label.setStyleSheet("color:#ecc48f;font-size:12px")
        # v1.7.0: detalhes de CAT recolhidos por padrão (escolha salva); erros seguem no botão CAT do topo.
        self.cat_details_toggle=QPushButton("Detalhes CAT ▸")
        self.cat_details_toggle.setCheckable(True)
        self.cat_details_toggle.setToolTip("Mostrar/ocultar leitura FA/FB/FC/MD, orientação SAT, Auto CAT e diagnóstico")
        quick_cat.addWidget(self.cat_details_toggle)
        quick_cat.addWidget(self.radio_label,1)
        quick_cat.addWidget(self.connection)
        op.addLayout(quick_cat)
        self.build_rotor_bar(op)
        # v1.7.1 (mockup aprovado): faixa ROTOR entre o display e o mapa
        op.removeWidget(self.rotor_bar)
        op.insertWidget(op.indexOf(operator_panel)+1,self.rotor_bar)
        self.cat_details_box=QWidget()
        cdl=QVBoxLayout(self.cat_details_box);cdl.setContentsMargins(0,0,0,0);cdl.setSpacing(3)
        self.cat_live_label=label("RÁDIO REAL (CAT) · aguardando FA (RX SAT) / FB (TX SAT) / FC (SUB) / MD")
        self.cat_live_label.setStyleSheet("font-size:14px;font-weight:800;color:#d8f5c0")
        cdl.addWidget(self.cat_live_label)
        self.cat_sat_orientation=label("SAT: aguardando resposta SA do TS-2000")
        self.cat_sat_orientation.setStyleSheet("font-size:12px;font-weight:700;color:#d8c399")
        cdl.addWidget(self.cat_sat_orientation)
        self.cat_diagnose=QPushButton("Diagnosticar comunicação CAT · somente leitura")
        self.cat_diagnose.setToolTip("Consulta ID, SA, FA, FB, FC e MD; sem alterar SAT, VFO ou PTT")
        self.cat_diagnose.setEnabled(False)
        self.cat_diagnose.clicked.connect(self.diagnose_cat)
        cdl.addWidget(self.cat_diagnose)
        self.cat_tune_status=label("Auto CAT desligado · ative em Configurações para acompanhar a seleção")
        self.cat_tune_status.setStyleSheet("font-size:12px;font-weight:700;color:#b4d7e7")
        cdl.addWidget(self.cat_tune_status)
        self.cat_sync_status=label("CAT SYNC · previsto — · confirmado — · atraso —")
        self.cat_sync_status.setStyleSheet("font-size:11px;color:#a8d7e5")
        cdl.addWidget(self.cat_sync_status)
        op.addWidget(self.cat_details_box)
        shown=bool(self.config.values.get("cat_details_visible",False))
        self.cat_details_toggle.setChecked(shown)
        self.cat_details_box.setVisible(shown)
        self.cat_details_toggle.setText("Detalhes CAT ▾" if shown else "Detalhes CAT ▸")
        self.cat_details_toggle.toggled.connect(self.toggle_cat_details)
        # v1.6.0: com o painel SDR aberto em telas baixas a aba rola em vez de espremer/sobrepor blocos.
        operation.setMinimumHeight(640)
        operation_scroll=QScrollArea();operation_scroll.setWidgetResizable(True)
        operation_scroll.setFrameShape(QScrollArea.NoFrame)
        operation_scroll.setWidget(operation)
        self.operation_scroll=operation_scroll
        root.addTab(operation_scroll,"Operação")
        catalog_page=QWidget(); catalog_layout=QVBoxLayout(catalog_page)
        catalog_layout.addWidget(label("Satélites atuais no catálogo orbital CelesTrak. 'Canal publicado' não comprova serviço ativo nem autoriza TX. Clique duas vezes para selecionar."))
        self.catalog_search=QLineEdit()
        self.catalog_search.setPlaceholderText("Filtrar nome, NORAD, modo ou frequência…")
        self.catalog_search.textChanged.connect(self.refresh_satellite_table)
        from .form_sizing import text_width
        self.catalog_search.setMaximumWidth(text_width(self.catalog_search, 48))   # v1.8.0: pelo conteúdo
        catalog_filters=QHBoxLayout()
        catalog_filters.addWidget(self.catalog_search,1)
        self.catalog_category=QPushButton("Categorias · múltipla seleção")
        self.catalog_category_menu=QMenu(self.catalog_category)
        self.catalog_category_actions={}
        initial=set(self.config.values.get("catalog_category_filter",list(DEFAULT_GROUPS)))
        for name in DEFAULT_GROUPS:
            action=self.catalog_category_menu.addAction(name.upper())
            action.setCheckable(True)
            action.setChecked(name in initial)
            action.toggled.connect(self.change_catalog_categories)
            self.catalog_category_actions[name]=action
        self.catalog_category_menu.addSeparator()
        mark_all=self.catalog_category_menu.addAction("Marcar todas")
        mark_all.triggered.connect(lambda:self.set_catalog_categories(True))
        clear_all=self.catalog_category_menu.addAction("Limpar filtro")
        clear_all.triggered.connect(lambda:self.set_catalog_categories(False))
        self.catalog_category.setMenu(self.catalog_category_menu)
        catalog_filters.addWidget(self.catalog_category)
        self.catalog_mode_button,self.catalog_mode_actions=self.build_mode_filter("catalog_mode_filter",True)
        catalog_filters.addWidget(self.catalog_mode_button)
        self.catalog_in_use=QCheckBox("Em uso (30 d)")
        self.catalog_in_use.setToolTip(IN_USE_TIP)
        self.catalog_in_use.setChecked(bool(self.config.values.get("catalog_in_use_filter",False)))
        self.catalog_in_use.toggled.connect(self.change_in_use_filter)
        catalog_filters.addWidget(self.catalog_in_use)
        catalog_filters.addStretch(1)
        catalog_layout.addLayout(catalog_filters)
        catalog_actions=QHBoxLayout()
        self.scope_filtered=QCheckBox("Somente resultados filtrados")
        self.scope_filtered.setToolTip("Marcar/desmarcar somente os satélites exibidos; desmarcado: catálogo inteiro")
        self.mark_catalog_all=QPushButton("Marcar todos")
        self.mark_catalog_none=QPushButton("Desmarcar todos")
        self.mark_catalog_all.clicked.connect(lambda:self.bulk_catalog_selection(True))
        self.mark_catalog_none.clicked.connect(lambda:self.bulk_catalog_selection(False))
        # Frequency catalog update always covers ALL downloaded OMM/TLE NORAD IDs;
        # selection/favorites and search filters affect only visibility/monitoring.
        self.refresh_catalog_freq=QPushButton("Baixar/atualizar frequências · todos")
        self.refresh_catalog_freq.setToolTip(
            "Consulta frequências de TODOS os satélites do catálogo, inclusive não selecionados. "
            "Pode envolver milhares de consultas; há confirmação, progresso e cancelamento.")
        self.refresh_catalog_freq.clicked.connect(self.refresh_catalog_transmitters)
        self.manual_sat_btn=QPushButton("Satélite manual…")
        self.manual_sat_btn.setToolTip("Cadastrar à mão nome, TLE e frequências de um satélite recém-lançado, "
                                       "que ainda não está na CelesTrak nem no SatNOGS")
        self.manual_sat_btn.clicked.connect(self.open_manual_satellites)
        self.stop_catalog_freq=QPushButton("Cancelar download")
        self.stop_catalog_freq.clicked.connect(self.cancel_catalog_transmitters)
        self.stop_catalog_freq.setEnabled(False)
        for widget in (self.scope_filtered,self.mark_catalog_all,self.mark_catalog_none,
                       self.refresh_catalog_freq,self.stop_catalog_freq,self.manual_sat_btn):
            catalog_actions.addWidget(widget)
        catalog_actions.addStretch(1)
        catalog_layout.addLayout(catalog_actions)
        self.catalog_progress=label("SatNOGS: frequências em cache; atualização sob demanda.")
        catalog_layout.addWidget(self.catalog_progress)
        self.catalog_table=QTableWidget(0, 7)
        self.catalog_table.setObjectName("catalogSatellites")
        self.catalog_table.setStyleSheet(
            "QTableWidget#catalogSatellites::item:selected {"
            "background:#ffe36a;color:#111111;}"
        )
        self.catalog_table.setHorizontalHeaderLabels(
            ["Satélite", "NORAD", "Inclinação", "Período", "Modos", "Downlink MHz", "Situação"])
        self.catalog_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.catalog_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        # Favorito é marcado por cores persistentes, não pela seleção visual
        # temporária do Qt. Não deixar uma linha desmarcada amarela só
        # por continuar com o foco após o clique.
        self.catalog_table.setSelectionMode(QAbstractItemView.NoSelection)
        self.catalog_table.setMouseTracking(True)
        self.catalog_table.itemEntered.connect(self.catalog_item_hovered)
        self.catalog_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.catalog_table.setToolTip(
            "Clique uma vez na linha para marcar/desmarcar o favorito (amarelo). "
            "Duplo clique abre a operação do satélite.")
        self.catalog_table.cellDoubleClicked.connect(self.select_catalog_satellite)
        self.catalog_table.cellClicked.connect(self.queue_catalog_single_click)
        self.catalog_click_timer=QTimer(self)
        self.catalog_click_timer.setSingleShot(True)
        self.catalog_click_timer.timeout.connect(self.commit_catalog_single_click)
        self.catalog_click_norad=None
        self.catalog_ignore_clicks_until=0.0
        catalog_layout.addWidget(self.catalog_table)
        self.catalog_note=label("Dados orbitais: CelesTrak OMM/TLE · Frequências e modos: SatNOGS · Não confundir catálogo com atividade confirmada.")
        catalog_layout.addWidget(self.catalog_note)
        root.addTab(catalog_page,"Satélites")
        config_page=QWidget();config_root=QVBoxLayout(config_page)
        config_root.setContentsMargins(0,0,0,0)
        # v1.7.0: Configurações em abas (Apresentação, Estação, Rádio, Rotor, Geral), cada uma com rolagem.
        self.settings_tabs=QTabWidget()
        config_root.addWidget(self.settings_tabs)
        self.settings_pages={}
        def settings_page(title):
            scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QScrollArea.NoFrame)
            frame=QWidget();lay=QVBoxLayout(frame);lay.setContentsMargins(20,16,20,16)
            scroll.setWidget(frame);self.settings_tabs.addTab(scroll,title)
            self.settings_pages[title]=scroll
            return lay
        look_l=settings_page("Aparência")
        station_l=settings_page("Estação")
        radio_l=settings_page("Rádio")
        rotor_l=settings_page("Rotores")
        cfg=settings_page("Geral")
        self.build_presentation_settings(look_l)
        station_group,sg=group("ESTAÇÃO TERRENA")
        grid=QGridLayout();grid.setColumnStretch(1,1)
        self.callsign=QLineEdit();self.lat=QLineEdit();self.lon=QLineEdit()
        self.altitude=QDoubleSpinBox();self.altitude.setRange(-500,9000);self.altitude.setDecimals(1)
        self.min_el=QDoubleSpinBox();self.min_el.setRange(0,90);self.min_el.setSuffix(" °")
        fields=[("Indicativo",self.callsign),("Latitude decimal (S negativa)",self.lat),
                ("Longitude decimal (O negativa)",self.lon),("Altitude estação (m)",self.altitude),
                ("Elevação mínima (°)",self.min_el)]
        for i,(txt,widget) in enumerate(fields):
            grid.addWidget(label(txt),i,0);grid.addWidget(widget,i,1)
        sg.addLayout(grid)
        locator_row=QHBoxLayout()
        locator_row.addWidget(label("Grid Locator / QTH (Maidenhead):"))
        self.grid_locator=QLineEdit()
        self.grid_locator.setPlaceholderText("Ex.: GH64ab")
        self.grid_locator.setToolTip(
            "Informe um Grid Locator de 2, 4, 6, 8 ou 10 caracteres. "
            "O centro da quadrícula preenche latitude/longitude; não é posição GPS exata.")
        self.grid_locator.returnPressed.connect(self.apply_grid_locator)
        self.grid_apply=QPushButton("Converter grid em coordenadas")
        self.grid_apply.clicked.connect(self.apply_grid_locator)
        locator_row.addWidget(self.grid_locator,1)
        locator_row.addWidget(self.grid_apply)
        sg.addLayout(locator_row)
        place=QHBoxLayout()
        self.get_position=QPushButton("Solicitar coordenadas ao navegador")
        self.get_position.setToolTip(
            "Solicita permissão explícita de localização ao navegador incorporado; "
            "pode estar indisponível dependendo do Windows, permissões e QtWebEngine.")
        self.get_position.clicked.connect(self.geolocate)
        self.save_station_btn=QPushButton("Salvar estação")
        self.save_station_btn.setObjectName("primary")
        self.save_station_btn.clicked.connect(self.save_station)
        self.station_map_button=QPushButton()  # obsolete map-picker methods stay inert
        self.station_map_button.hide()
        place.addWidget(self.get_position)
        place.addWidget(self.save_station_btn)
        sg.addLayout(place)
        self.location_status=label(
            "Escolha: latitude/longitude manual, Grid Locator, ou autorização de "
            "geolocalização do navegador. Revise e salve a estação.")
        self.location_status.setStyleSheet("color:#a6cede;font-size:11px")
        sg.addWidget(self.location_status)
        sg.addWidget(label(
            "Grid Locator preenche o centro da quadrícula, não uma posição exata. "
            "A localização do navegador depende de autorização e suporte do sistema; "
            "nada será salvo nem enviado ao rádio sem clicar em Salvar estação."))
        station_l.addWidget(station_group)
        profile_group,pg=group("PERFIL OPERACIONAL — MODOS E BANDAS")
        pg.addWidget(label("Modos selecionados determinam candidatos automáticos; as escolhas manuais permanecem salvas."))
        mode_row=QHBoxLayout();self.station_modes={}
        for name in ("FM","SSB","CW"):
            w=QCheckBox(name);self.station_modes[name]=w;mode_row.addWidget(w)
        pg.addLayout(mode_row)
        band_row=QHBoxLayout();self.station_bands={}
        for name in ("VHF","UHF","23cm"):
            w=QCheckBox(name);self.station_bands[name]=w;band_row.addWidget(w)
        pg.addLayout(band_row)
        profile_save=QPushButton("Salvar capacidades e recalcular")
        profile_save.clicked.connect(self.save_profile)
        pg.addWidget(profile_save);station_l.addWidget(profile_group)
        station_l.addStretch(1)

        radio_settings,rs=group("CONEXÃO CAT — RÁDIO")
        rr=QHBoxLayout()
        # v1.11.2: IC-9700 e FTX-1 também aqui (na 1.11.1 só estavam no painel SDR → Equipamentos)
        self.radio_brand=QComboBox();self.radio_brand.addItems(list(RADIO_MODELS))
        self.radio_model=QComboBox()
        self.radio_brand.currentTextChanged.connect(self.fill_radio_models)
        self.radio_model.currentTextChanged.connect(self.radio_model_changed)
        self.radio_model.addItems(RADIO_MODELS["Kenwood"])
        rr.addWidget(label("Fabricante"));rr.addWidget(self.radio_brand)
        rr.addWidget(label("Modelo"));rr.addWidget(self.radio_model)
        rr.addWidget(label("Porta COM"));rr.addWidget(self.ports,1)
        rr.addWidget(self.refresh_ports)
        rs.addLayout(rr)
        cat_options=QHBoxLayout()
        cat_options.addWidget(label("Baud"));cat_options.addWidget(self.baud_combo)
        cat_options.addWidget(label("Stop bits"));cat_options.addWidget(self.stops_combo)
        cat_options.addWidget(self.enable_sat,1)
        rs.addLayout(cat_options)
        self.radio_model_hint=label("")
        self.radio_model_hint.setWordWrap(True)
        self.radio_model_hint.setStyleSheet("color:#ffd7a8;font-size:11px")
        rs.addWidget(self.radio_model_hint)
        self.auto_cat=QCheckBox("Auto CAT contínuo · acompanhar Doppler a cada segundo")
        self.auto_cat.setToolTip("Acompanha o Doppler acima e abaixo do horizonte. Reprograma FA/FB quando a previsão muda ou diverge da leitura CAT. Sem PTT; exige SAT ON e crossband.")
        self.auto_cat.toggled.connect(self.change_auto_cat)
        rs.addWidget(self.auto_cat)
        self.auto_cat_startup=QCheckBox("Conectar ao abrir e seguir satélite se Auto CAT estiver habilitado")
        self.auto_cat_startup.toggled.connect(self.change_startup_connect)
        rs.addWidget(self.auto_cat_startup)
        rs.addWidget(label("O programa pode conectar ao abrir, mas só rastreia após escolha explícita do satélite. Não habilita SAT nem transmite."))
        rs.addWidget(catview)
        connect_btn=QPushButton("Conectar pela porta selecionada")
        connect_btn.clicked.connect(self.connect_from_settings)
        rs.addWidget(connect_btn);radio_l.addWidget(radio_settings)
        track_settings,tsv=group("MAPA E TRAJETÓRIA")
        tsv.addLayout(trail_bar)
        tsv.addWidget(label("O mapa respeita as preferências salvas. Para marcar a estação, use Estação Terrena."))
        look_l.addWidget(track_settings)

        sel_group,ss=group("SATÉLITES VISÍVEIS NA PÁGINA PRINCIPAL")
        ss.addWidget(label("Auto sugere satélites por FM/SSB/CW e banda. A confirmação de funcionamento depende das fontes atuais."))
        self.tracked_search=QLineEdit()
        self.tracked_search.setPlaceholderText("Pesquisar por nome ou NORAD…")
        self.tracked_search.textChanged.connect(self.refresh_tracked_table)
        ss.addWidget(self.tracked_search)
        self.tracked_search_summary=label("Nenhum satélite carregado")
        ss.addWidget(self.tracked_search_summary)
        self.tracked_table=QTableWidget(0,3)
        self.tracked_table.setHorizontalHeaderLabels(["Selecionado","Satélite / NORAD","Compatibilidade"])
        self.tracked_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tracked_table.cellChanged.connect(self.satellite_checked)
        self.tracked_table.setMinimumHeight(200)
        ss.addWidget(self.tracked_table)
        action_row=QHBoxLayout()
        for title,func in (("Sugestões automáticas",self.restore_auto_selection),
                           ("Marcar tudo",lambda:self.bulk_select_satellites(True)),
                           ("Desmarcar tudo",lambda:self.bulk_select_satellites(False))):
            button=QPushButton(title);button.clicked.connect(func);action_row.addWidget(button)
        ss.addLayout(action_row);cfg.addWidget(sel_group)

        tle_group,tg=group("TLE / EFEMÉRIDES ORBITAIS")
        tg.addWidget(label("CelesTrak OMM prioritário; TLE de contingência. Intervalo mínimo de 2 h por conjunto."))
        self.tle_hours=QDoubleSpinBox();self.tle_hours.setRange(2,24)
        self.tle_hours.setDecimals(0);self.tle_hours.setSuffix(" horas")
        tg.addWidget(self.tle_hours)
        tg.addWidget(label("Categorias orbitais para download automático em lote:"))
        self.orbit_group_checks={}
        group_grid=QGridLayout()
        for index,group_name in enumerate(DEFAULT_GROUPS):
            check=QCheckBox(group_name.upper())
            self.orbit_group_checks[group_name]=check
            group_grid.addWidget(check,index//4,index%4)
        tg.addLayout(group_grid)
        save_groups=QPushButton("Salvar categorias / Atualizar órbitas")
        save_groups.clicked.connect(self.save_orbit_groups)
        tg.addWidget(save_groups)
        button=QPushButton("Salvar intervalo TLE")
        button.clicked.connect(self.save_tle_settings);tg.addWidget(button)
        cfg.addWidget(tle_group)
        alert_group,alert_layout=group("ALARMES DE PASSAGEM")
        self.aos_enabled=QCheckBox("Avisar antes da entrada do satélite selecionado (AOS)")
        self.aos_enabled.toggled.connect(lambda v:self.set_alarm_option("aos_alarm_enabled",v))
        self.aos_sound=QCheckBox("Alarme sonoro")
        self.aos_sound.toggled.connect(lambda v:self.set_alarm_option("aos_alarm_sound",v))
        alert_layout.addWidget(self.aos_enabled)
        alert_layout.addWidget(self.aos_sound)
        self.hide_not_heard=QCheckBox("Esconder satélites não ouvidos (AMSAT)")
        self.hide_not_heard.setToolTip("Some da previsão e não toca alarme o satélite cujos relatos à AMSAT nas "
                                       "últimas 24 h foram todos \"Não ouvido\". Sem relatos, ou dado da AMSAT com "
                                       "mais de 6 h, não esconde.")
        self.hide_not_heard.setChecked(bool(self.config.values.get("hide_not_heard",False)))
        self.hide_not_heard.toggled.connect(lambda v:self.set_alarm_option("hide_not_heard",v))
        alert_layout.addWidget(self.hide_not_heard)
        lead_row=QHBoxLayout()
        lead_row.addWidget(label("Antecedência do AOS"))
        self.aos_lead=QDoubleSpinBox()
        self.aos_lead.setRange(1,120)
        self.aos_lead.setDecimals(0)
        self.aos_lead.setSuffix(" s")
        self.aos_lead.setValue(int(self.config.values.get("aos_alarm_lead_seconds",10)))
        self.aos_lead.valueChanged.connect(self.save_aos_lead)
        lead_row.addWidget(self.aos_lead)
        alert_layout.addLayout(lead_row)
        alarm_test=QPushButton("Testar som")
        alarm_test.clicked.connect(lambda:self.play_aos_sound(critical=True))
        alert_layout.addWidget(alarm_test)
        cfg.addWidget(alert_group)
        web_group,wg=group("ACESSO PELA REDE · INTERFACE WEB")
        self.web_enabled=QCheckBox("Habilitar painel Web ao abrir o Sat Tool")
        self.web_enabled.setChecked(bool(self.config.values.get("web_enabled",False)))
        self.web_enabled.toggled.connect(self.change_web_settings)
        wg.addWidget(self.web_enabled)
        webrow=QHBoxLayout()
        self.web_lan=QCheckBox("Permitir outros dispositivos da rede local (LAN)")
        self.web_lan.setChecked(bool(self.config.values.get("web_allow_lan",False)))
        self.web_lan.toggled.connect(self.change_web_settings)
        webrow.addWidget(self.web_lan)
        webrow.addWidget(label("Porta TCP"))
        self.web_port=QDoubleSpinBox()
        self.web_port.setDecimals(0)
        self.web_port.setRange(1024,65535)
        self.web_port.setValue(int(self.config.values.get("web_port",8094)))
        self.web_port.valueChanged.connect(self.change_web_settings)
        webrow.addWidget(self.web_port)
        webrow.addWidget(label("Sessão expira em"))
        self.web_session_hours=QDoubleSpinBox()
        self.web_session_hours.setDecimals(0)
        self.web_session_hours.setRange(1,72)
        self.web_session_hours.setSuffix(" h")
        self.web_session_hours.setValue(int(self.config.values.get("web_session_hours",8)))
        self.web_session_hours.valueChanged.connect(self.change_web_settings)
        webrow.addWidget(self.web_session_hours)
        wg.addLayout(webrow)
        addr=QHBoxLayout()
        addr.addWidget(label("Endereços desta máquina"))
        self.web_addresses=QComboBox()
        self.web_addresses.setToolTip("Todos os IPv4 da rede local deste computador. Use o da mesma rede do outro aparelho.")
        addr.addWidget(self.web_addresses)
        web_copy=QPushButton("Copiar endereço")
        web_copy.clicked.connect(self.copy_web_url)
        addr.addWidget(web_copy)
        wg.addLayout(addr)
        controls=QHBoxLayout()
        web_launch=QPushButton("Abrir interface Web")
        web_launch.clicked.connect(self.open_web_dashboard)
        self.web_firewall_btn=QPushButton("Liberar no firewall do Windows")
        self.web_firewall_btn.setToolTip("Cria uma regra de entrada só para esta porta TCP, perfil Privado, só da rede local (pede confirmação do Windows).")
        self.web_firewall_btn.clicked.connect(self.web_request_firewall)
        self.web_firewall_btn.setEnabled(sys.platform=="win32")
        web_rotate=QPushButton("Renovar chave")
        web_rotate.setToolTip("Gera uma nova chave: links copiados antes e navegadores conectados deixam de ter acesso.")
        web_rotate.clicked.connect(self.web_rotate_key)
        for b in (web_launch,self.web_firewall_btn,web_rotate):
            controls.addWidget(b)
        wg.addLayout(controls)
        ctl=QHBoxLayout()
        self.web_controls=QCheckBox("Permitir controle pela rede (sem PTT)")
        self.web_controls.setToolTip("Pelo navegador: satélite, Auto CAT, A/B, RX ONLY, rastrear/estacionar/PARAR do rotor. "
                                     "PTT/TX nunca. Cada ação pede o PIN e fica registrada no log com o IP.")
        self.web_controls.setChecked(bool(self.config.values.get("web_controls",False)))
        self.web_controls.toggled.connect(self.change_web_settings)
        ctl.addWidget(self.web_controls)
        ctl.addWidget(label("PIN da estação"))
        self.web_pin=QLineEdit()
        self.web_pin.setEchoMode(QLineEdit.Password)
        self.web_pin.setMaxLength(12)
        self.web_pin.setPlaceholderText("definido" if self.config.values.get("web_pin_hash") else "4 a 12 dígitos")
        ctl.addWidget(self.web_pin)
        web_pin_save=QPushButton("Salvar PIN")
        web_pin_save.clicked.connect(self.web_save_pin)
        ctl.addWidget(web_pin_save)
        wg.addLayout(ctl)
        self.web_status=label("Interface Web desativada")
        self.web_status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.web_status.setStyleSheet("color:#98d8e7;font-size:11px")
        wg.addWidget(self.web_status)
        self.web_diag=label("")
        self.web_diag.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.web_diag.setStyleSheet("color:#c5dbe7;font-size:11px")
        wg.addWidget(self.web_diag)
        wg.addWidget(label("Acesso local: 127.0.0.1. LAN: requer a chave do endereço copiado; só aparelhos da rede privada "
                           "(IP público é recusado). Sem controle pela rede, o navegador só consulta. "
                           "HTTP na LAN não tem criptografia; nunca encaminhe a porta à Internet."))
        cfg.addWidget(web_group)
        advanced,adv=group("DOPPLER E SEGURANÇA")
        self.interval=QDoubleSpinBox();self.interval.setRange(0.25,15);self.interval.setSingleStep(0.25);self.interval.setDecimals(2);self.interval.setSuffix(' segundos')
        self.threshold=QDoubleSpinBox();self.threshold.setRange(1,1000);self.threshold.setDecimals(0);self.threshold.setSuffix(' Hz')
        ag=QGridLayout();ag.addWidget(label("Intervalo de ajuste automático"),0,0);ag.addWidget(self.interval,0,1)
        ag.addWidget(label("Mínima variação para reprogramar CAT"),1,0);ag.addWidget(self.threshold,1,1)
        adv.addLayout(ag)
        adv.addWidget(label("Auto CAT acompanha o Doppler sempre, inclusive abaixo do horizonte, enquanto estiver habilitado e com CAT conectado. Requer SAT ON, efeméride recente e perfil crossband válido; nunca aciona PTT."))
        radio_l.addWidget(advanced)
        radio_l.addStretch(1)
        self.radio_settings_layout=radio_l   # v1.11.2: recebe os outros rádios e o receptor SDR (init_sdr_dock)
        local_group,lg=group("IDIOMA E FORMATO DE FREQUÊNCIA")
        local_row=QHBoxLayout()
        local_row.addWidget(label("Idioma da aplicação"))
        self.language_combo=QComboBox()
        for code,native in LANGUAGES.items():
            self.language_combo.addItem(native,code)
        self.language_combo.currentIndexChanged.connect(self.change_language)
        local_row.addWidget(self.language_combo,1)
        local_row.addWidget(label("Formato de frequência"))
        self.freq_style_combo=QComboBox()
        for name,code in (("426.252.12 MHz (10 Hz)","radio10"),
                          ("426.252.120 MHz (1 Hz)","radio1"),
                          ("426,252120 MHz (decimal)","decimal")):
            self.freq_style_combo.addItem(name,code)
        self.freq_style_combo.currentIndexChanged.connect(self.change_frequency_style)
        local_row.addWidget(self.freq_style_combo,1)
        lg.addLayout(local_row)
        look_l.addWidget(local_group)
        look_l.addStretch(1)
        update_group, ug=group("ATUALIZAÇÕES DO APLICATIVO")
        self.update_minutes=QDoubleSpinBox();self.update_minutes.setRange(5,1440);self.update_minutes.setDecimals(0)
        self.update_minutes.setSuffix(' min')
        ug.addWidget(label("Verificar novas versões automaticamente a cada"))
        ug.addWidget(self.update_minutes)
        self.include_prerelease=QCheckBox("Incluir versões de testes / pré-lançamentos")
        ug.addWidget(self.include_prerelease)
        self.share_callsign=QCheckBox("Informar meu indicativo ao consultar versão nova (lista de usuários em www.pt2vhf.com/sat)")
        self.share_callsign.setToolTip("Envia apenas o indicativo da estação, junto com a consulta de versão. O país vem do "
                                       "prefixo. Desmarque para não aparecer na lista.")
        ug.addWidget(self.share_callsign)
        self.auto_update_check=QCheckBox("Atualizar automaticamente, sem perguntar (recomendado)")
        self.auto_update_check.setChecked(bool(self.config.values.get("auto_update",True)))
        self.auto_update_check.setToolTip("Ao detectar versão nova em www.pt2vhf.com: baixa, confere SHA-256 e instala. "
                                          "Adia durante passagem com CAT/SDR/rotor ativos ou transmissão.")
        ug.addWidget(self.auto_update_check)
        ug.addWidget(label("Ligado: a versão nova é baixada, verificada (SHA-256) e instalada sozinha, nunca no meio de uma "
                           "passagem em operação, transmissão, gravação ou rastreamento do rotor. Desligado: aparece o aviso "
                           "'Atualizar agora / Depois' e o botão de versão no topo. Linux/macOS: abre a página de download. "
                           "Configurações preservadas."))
        self.save_update_btn=QPushButton("Salvar preferências de atualização")
        self.save_update_btn.clicked.connect(self.save_update_preferences)
        ug.addWidget(self.save_update_btn)
        cfg.addWidget(update_group)
        extra_controls,extras=group("EDITOR AVANÇADO DE SATÉLITE E TRANSPONDER")
        extras.addWidget(left)
        cfg.addWidget(extra_controls)
        cfg.addStretch(1)
        self.build_rotor_settings(rotor_l)
        # v1.7.1: menus e campos do tamanho do conteúdo, não esticados na largura toda
        from .form_sizing import fit_settings
        fit_settings(self,self.settings_tabs)
        root.addTab(config_page,"Configurações")
        logs=QWidget();ll=QVBoxLayout(logs)
        self.log_view=QPlainTextEdit();self.log_view.setReadOnly(True)
        self.log_view.document().setMaximumBlockCount(4000)
        self.log_view.setToolTip("Últimas 4.000 linhas na tela; o histórico CAT persistido pode ser exportado localmente em ZIP.")
        ll.addWidget(self.log_view)
        log_actions=QHBoxLayout()
        clear=QPushButton("Limpar logs da tela");clear.clicked.connect(self.log_view.clear)
        self.export_logs=QPushButton("Baixar log completo (ZIP)")
        self.export_logs.setToolTip("Salva CAT RX/TX, eventos SAT e arquivos de diagnóstico localmente")
        self.export_logs.clicked.connect(self.save_complete_logs)
        log_actions.addWidget(clear)
        log_actions.addWidget(self.export_logs)
        log_actions.addStretch(1)
        ll.addLayout(log_actions)
        root.addTab(logs,"LOGs / CAT")
        about=QWidget();about_layout=QVBoxLayout(about)
        about_layout.addWidget(label(f"PT2VHF Sat Tool {version_with_date(__version__)} — Controle CAT do TS-2000"))
        about_layout.addWidget(label("Distribuição: Windows 10/11 x64 (Setup e Portátil), Linux x64 e macOS Apple Silicon."))
        about_layout.addWidget(label("Elementos orbitais: CelesTrak OMM/TLE. Transponders e modos: SatNOGS (créditos e licenças nos provedores)."))
        about_layout.addWidget(label("Satélites em uso (30 dias): relatos dos operadores à AMSAT, https://status.amsat.org (CC BY 4.0)."))
        about_layout.addWidget(label("Site oficial e downloads: https://www.pt2vhf.com/sat · Licença MIT"))
        about_layout.addWidget(label("Colaboradores: PY2LGR (testes do CAT no ICOM IC-9700 e no Yaesu FTX-1)."))
        btn=QPushButton("Verificar versão");btn.clicked.connect(lambda:self.request_update(manual=True))
        about_layout.addWidget(btn)
        about_layout.addWidget(label("O PT2VHF Sat Tool é 100% gratuito, sem publicidade e sem assinatura. "
                                     "Contribuir é opcional e não muda nenhuma função do programa."))
        self.about_support_button=QPushButton(self.support_button.text() if hasattr(self,"support_button") else "♥ Apoie o projeto")
        self.about_support_button.setToolTip(self.support_button.toolTip())
        self.about_support_button.clicked.connect(self.open_support)
        about_layout.addWidget(self.about_support_button);about_layout.addStretch()
        root.addTab(about,"Sobre")
        self.statusBar().showMessage("PT2VHF Sat Tool | Mapa offline Natural Earth | CAT passivo · PTT não controlado | CelesTrak OMM / SatNOGS")

    def open_support(self, *args):
        """Tela "Apoie o projeto" (PT2VHF Support). Só por clique; qualquer falha deixa a tela como indisponível."""
        from . import support_dialog
        try:
            if getattr(self, "support_service", None) is None:
                self.support_service = support_dialog.create_service(self.config.dir / "support")
        except Exception as exc:  # falha segura: o restante do programa segue normal
            report_exception("PT2VHF Support", exc)
            self.support_service = None
        dialog = getattr(self, "support_dialog", None)
        if dialog is None:
            dialog = self.support_dialog = support_dialog.SupportDialog(self.support_service, self)
        else:
            dialog.refresh()
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def init_sdr_dock(self):
        """v1.4.0: painel acoplável SDR · Telemetria (v1.11.2: equipamentos em Configurações → Rádio)."""
        from .sdr_panel import make_dock
        self.sdr_dock,self.sdr_panel=make_dock(self)
        # v1.11.2 (pedido 02/01/2027: "deixe tudo relacionado a rádio na aba CAT rádio", "SDR podia ficar ali também"):
        # outros rádios (RX/TX separados, IC-9700, FTX-1, FT-817, FT-847, ICOM, Kenwood, rigctld), DDE e ajustes do
        # receptor SDR ficam em Configurações → Rádio. No painel de baixo fica só o uso na passagem.
        layout=getattr(self,"radio_settings_layout",None)
        page=getattr(self.sdr_panel,"equipment_page",None)
        if layout is not None and page is not None:
            from PySide6.QtWidgets import QGroupBox
            box=QGroupBox("OUTROS RÁDIOS, RX E TX SEPARADOS E RECEPTOR SDR")
            QVBoxLayout(box).addWidget(page)
            layout.insertWidget(max(0,layout.count()-1),box)
            self.radio_equipment_group=box
        self.addDockWidget(Qt.BottomDockWidgetArea,self.sdr_dock)
        self.sdr_dock.setVisible(bool(self.config.values.get("sdr_dock_visible",False)))
        # v1.6.0: altura menor por padrão e lembrada; flutuante também lembrado.
        self.resizeDocks([self.sdr_dock],[int(self.config.values.get("sdr_dock_height",200) or 200)],Qt.Vertical)
        self.sdr_dock.setFloating(bool(self.config.values.get("sdr_dock_floating",False)))
        self.sdr_dock.topLevelChanged.connect(lambda f:self.config.values.__setitem__("sdr_dock_floating",bool(f)))
        self.sdr_dock.visibilityChanged.connect(self._remember_sdr_dock)
        self.sdr_toggle.clicked.connect(self.toggle_sdr_dock)

    def toggle_sdr_dock(self):
        """Botão SDR: a escolha do operador vale até ele mudar (v1.7.1: o painel não reabre sozinho)."""
        show=not self.sdr_dock.isVisible()
        self.config.values["sdr_dock_user_hidden"]=not show
        self.sdr_dock.setVisible(show)
        self.config.save()

    def _remember_sdr_dock(self,visible):
        if self.isVisible() and not self.isMinimized():
            self.config.values["sdr_dock_visible"]=bool(visible)
            # fechado pelo X do painel ou pelo botão: não reabrir automaticamente; aberto: volta ao normal
            self.config.values["sdr_dock_user_hidden"]=not visible

    def doppler_snapshot(self):
        """Estado Doppler atual para SDR/equipamentos (chamado a 4 Hz; nunca escreve CAT)."""
        if not self.sat:
            return None
        ul,dl=self.nominal_hz()
        from .operations import frequency_prediction
        from .telemetry import pipeline_for
        pos=position(self.sat,self.saved_station(),ts=self.ts)
        calc=frequency_prediction({"downlink_hz":dl,"uplink_hz":ul},pos["radial_m_s"])
        i=self.mode_combo.currentData()
        opt=self.options[i] if isinstance(i,int) and 0<=i<len(self.options) else {"mode":self.rx_mode.currentText()}
        band=None
        if opt.get("downlink_high",0)>opt.get("downlink",0):
            band=(opt["downlink"]+calc["rx_offset_hz"],opt["downlink_high"]+calc["rx_offset_hz"])
        return {"norad":str(self.sat_combo.currentData() or ""),"name":self.sat.name,
                "rx_hz":int(calc["rx_hz"]),"tx_hz":int(calc["tx_hz"]) if calc["tx_hz"] else None,
                "rx_offset_hz":int(calc["rx_offset_hz"]),"rx_mode":self.rx_mode.currentText(),
                "tx_mode":self.tx_mode.currentText(),"visible":bool(pos["visible"]),
                "azimuth":float(pos["azimuth"]),"elevation":float(pos["elevation"]),
                "pipeline":pipeline_for(opt),"band":band}

    def retune_nominal_downlink(self,delta_hz):
        """Clique no waterfall: move a frequência nominal; em lineares o uplink acompanha."""
        try:
            dl=parse_mhz_input(self.down_edit.text())
        except ValueError:
            return
        self.down_edit.setText(f"{(dl+int(delta_hz))/1e6:.6f}")
        self.pair_linear()
        self.preview_doppler()
        self.log(f"Sintonia pelo waterfall: {delta_hz:+d} Hz")

    def load_fields(self):
        c=self.config.values
        self.callsign.setText(str(c['callsign']))
        self.lat.setText(str(c['lat']))
        self.lon.setText(str(c['lon']))
        self.altitude.setValue(float(c['altitude_m']))
        self.min_el.setValue(float(c['min_elevation']))
        brand=str(c.get("radio_brand") or "Kenwood")
        brand=brand if brand in RADIO_MODELS else "Kenwood"
        self.radio_brand.blockSignals(True);self.radio_brand.setCurrentText(brand);self.radio_brand.blockSignals(False)
        self.fill_radio_models(brand)
        model=str(c.get("radio_model") or "")
        if self.radio_model.findText(model)>=0:
            self.radio_model.setCurrentText(model)
        if self.radio_model.currentText() in RADIO_RIG_KEYS:
            self.baud_combo.setCurrentText(str(c.get("ft817_baud") or RADIO_DEFAULT_BAUD[self.radio_model.currentText()]))
        else:
            self.baud_combo.setCurrentText(str(c['baud']))
        for name,w in self.station_modes.items():
            w.setChecked(name in c.get("radio_modes",["FM","SSB","CW"]))
        for name,w in self.station_bands.items():
            w.setChecked(name in c.get("radio_bands",["VHF","UHF"]))
        self.tle_hours.setValue(float(c.get("tle_update_hours",4)))
        enabled_groups=set(c.get("orbit_groups",DEFAULT_GROUPS))
        for group_name,check in self.orbit_group_checks.items():
            check.setChecked(group_name in enabled_groups)
        self.aos_enabled.setChecked(bool(c.get("aos_alarm_enabled",True)))
        self.aos_sound.setChecked(bool(c.get("aos_alarm_sound",True)))
        self.auto_cat.blockSignals(True)
        self.auto_cat.setChecked(bool(c.get("cat_auto_select",True)))
        self.auto_cat.blockSignals(False)
        self.auto_cat_startup.blockSignals(True)
        self.auto_cat_startup.setChecked(bool(c.get("cat_auto_connect_startup",True)))
        self.auto_cat_startup.blockSignals(False)
        self.cat_tune_status.setText("Auto CAT habilitado · conecte rádio com SAT ON" if self.auto_cat.isChecked() else "Auto CAT desligado · ative em Configurações para sintonizar ao selecionar")
        self.stops_combo.setCurrentText(str(c['stopbits']))
        self.interval.setValue(float(c['update_interval_s']))
        self.threshold.setValue(float(c['tune_threshold_hz']))
        self.update_minutes.setValue(float(c.get('version_check_minutes',15)))
        self.include_prerelease.setChecked(bool(c.get('include_prereleases', True)))
        self.share_callsign.setChecked(bool(c.get('share_callsign', True)))
        self.language_combo.blockSignals(True)
        self.language_combo.setCurrentIndex(max(0,self.language_combo.findData(self.ui_language())))
        self.language_combo.blockSignals(False)
        self.freq_style_combo.blockSignals(True)
        self.freq_style_combo.setCurrentIndex(max(0,self.freq_style_combo.findData(c.get("frequency_style","radio10"))))
        self.freq_style_combo.blockSignals(False)
        self.trail_period.blockSignals(True)
        self.trail_direction.blockSignals(True)
        period=str(c.get("trail_period","2 h"))
        self.trail_period.setCurrentIndex(max(0,self.trail_period.findData(period if period in ["Última passagem","2 h","5 h","10 h","24 h","Personalizado"] else "2 h")))
        self.trail_direction.setCurrentIndex(max(0,self.trail_direction.findData(str(c.get("trail_direction","Futuro")))))
        self.trail_custom.blockSignals(True)
        self.trail_custom.setValue(float(c.get("trail_custom_hours",3)))
        self.trail_custom.blockSignals(False)
        self.trail_custom.setVisible(self.trail_period.currentData()=="Personalizado")
        self.trail_period.blockSignals(False)
        self.trail_direction.blockSignals(False)
        # Always require an explicit enable on each launch to avoid surprise CAT writes.
        self.doppler_checkbox.setChecked(False)

    def ui_language(self):
        """Idioma da interface: o salvo, ou o do sistema quando suportado (padrão pt-BR)."""
        return resolve_language(self.config.values.get("language",""))

    def capture_static_language(self):
        """Snapshot only creation-time UI strings; do not translate live CAT telemetry.
        v1.7.1: inclui tooltips, textos de exemplo, sub-abas das Configurações e itens de menus com dados."""
        self._language_texts=[]
        for widget in self.findChildren(QWidget):
            if isinstance(widget,QGroupBox):
                original=widget.title()
                if original:self._language_texts.append((widget,"group",original))
            elif isinstance(widget,(QPushButton,QCheckBox,QLabel)):
                original=widget.text()
                if original:self._language_texts.append((widget,"text",original))
            if widget.toolTip() and "<" not in widget.toolTip():
                self._language_texts.append((widget,"tooltip",widget.toolTip()))
            if isinstance(widget,QLineEdit) and widget.placeholderText():
                self._language_texts.append((widget,"placeholder",widget.placeholderText()))
            if isinstance(widget,QComboBox) and not widget.isEditable() and widget is not getattr(self,"language_combo",None):
                # só menus cujo código vem do itemData: traduzir o texto não muda o comportamento
                if widget.count() and all(widget.itemData(i) is not None for i in range(widget.count())):
                    self._language_texts.append((widget,"items",[widget.itemText(i) for i in range(widget.count())]))
        self._language_tabs=[(tabs,[tabs.tabText(i) for i in range(tabs.count())]) for tabs in self.findChildren(QTabWidget)]
        self._language_tables=[]
        for widget in self.findChildren(QTableWidget):
            labels=[]
            for i in range(widget.columnCount()):
                item=widget.horizontalHeaderItem(i)
                labels.append(item.text() if item is not None else "")
            self._language_tables.append((widget,labels))

    def apply_language(self):
        from . import i18n_runtime
        locale=self.ui_language()
        old=getattr(self,"_language_active","pt-BR")
        i18n_runtime.set_locale(locale)
        i18n_runtime.tr.cache_clear()
        if hasattr(self,"rotor_set_state_button"):  # botão RASTREANDO/PARADO muda em tempo de execução
            self.rotor_set_state_button(bool(getattr(self,"rotor_tracking",False) and getattr(self,"rotor_auto",True)))
        for widget,kind,original in self._language_texts:
            if kind=="items":
                for i,text in enumerate(original):
                    if i<widget.count():widget.setItemText(i,text)   # v1.8.1: o gancho traduz e guarda o original
                continue
            names={"group":("title","setTitle"),"text":("text","setText"),"tooltip":("toolTip","setToolTip"),
                   "placeholder":("placeholderText","setPlaceholderText")}[kind]
            getter,setter=getattr(widget,names[0]),getattr(widget,names[1])
            old_value=translated(original,old)
            current=getter()
            if current in (old_value,original):  # não sobrescreve textos que mudaram em tempo de execução
                setter(original)   # v1.8.1: o gancho traduz para o idioma atual e guarda o original
        for tabs,originals in self._language_tabs:
            for i,original in enumerate(originals):
                if i<tabs.count():tabs.setTabText(i,original)
        for widget,originals in self._language_tables:
            for i,original in enumerate(originals):
                item=widget.horizontalHeaderItem(i)
                if item:item.setText(translated(original,locale))
        if hasattr(self,"language_menu_button"):
            self.language_menu_button.setIcon(flag_icon(locale))
            self.language_menu_button.setText(LANGUAGES[locale])
            self.language_menu_button.setToolTip(translated("Idioma",locale))
            for action in self.language_actions:
                action.setChecked(action.data()==locale)
        if hasattr(self,"language_combo"):
            self.language_combo.blockSignals(True)
            self.language_combo.setCurrentIndex(max(0,self.language_combo.findData(locale)))
            self.language_combo.blockSignals(False)
        self._language_active=locale
        # v1.8.1: textos escritos depois da abertura (estados, tooltips, janelas abertas) também mudam na hora
        app=QApplication.instance()
        if getattr(self,"_map_page_locale",locale)!=locale and hasattr(self,"map"):
            self.load_map_page()
            if getattr(self,"sat",None) is not None:QTimer.singleShot(400,self.update_map)
        if app is not None:
            i18n_runtime.retranslate_all(app, adopt=(old=="pt-BR"))

    def build_language_menu(self,header):
        """v1.7.1: seletor de idioma no topo (bandeira + nome nativo), sincronizado com Configurações."""
        from .qt_compat import QMenu
        from PySide6.QtWidgets import QToolButton
        self.language_menu_button=QToolButton()
        self.language_menu_button.setPopupMode(QToolButton.InstantPopup)
        self.language_menu_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.language_menu_button.setStyleSheet("font-size:12px;font-weight:700;padding:3px 6px")
        menu=QMenu(self.language_menu_button)
        self.language_actions=[]
        for code,native in LANGUAGES.items():
            action=menu.addAction(flag_icon(code),native)
            action.setData(code);action.setCheckable(True)
            action.triggered.connect(lambda _=False,c=code:self.set_language(c))
            self.language_actions.append(action)
        self.language_menu_button.setMenu(menu)
        header.addWidget(self.language_menu_button)

    def set_language(self,locale):
        """Troca o idioma na hora, sem reiniciar, e salva em settings.json."""
        if locale not in LANGUAGES:return
        self.config.values["language"]=locale
        self.config.save()
        self.apply_language()
        self.log(f"Idioma da interface: {LANGUAGES[locale]}")

    def change_language(self,*args):
        self.set_language(self.language_combo.currentData())

    def change_frequency_style(self,*args):
        style=self.freq_style_combo.currentData()
        if style not in ("radio10","radio1","decimal"):return
        self.config.values["frequency_style"]=style
        self.config.save()
        self.preview_doppler()
        if self.radio.connected and self.radio.state.downlink is not None:
            self.render_radio_state(self.radio.state)

    def save_update_preferences(self):
        self.config.values['version_check_minutes']=int(self.update_minutes.value())
        self.config.values['include_prereleases']=self.include_prerelease.isChecked()
        self.config.values['share_callsign']=self.share_callsign.isChecked()
        self.config.values['auto_update']=self.auto_update_check.isChecked()
        self.config.save()
        self.log('Preferências de atualizações salvas')
        # Saving preferences only refreshes the quiet top-menu indicator.
        # It must never install a release without clicking the version button.
        self.manual_update_requested = False
        self.check_for_updates(force=True)

    def check_for_updates(self, force=False):
        import time
        interval=int(self.config.values.get('version_check_minutes',15))*60
        now=time.monotonic()
        if not force and self.update_last_checked and now-self.update_last_checked<interval:
            return
        if not self.update_distribution:
            self.version_btn.setText('Desenvolvimento')
            return
        self.update_last_checked=now
        variant,kind=self.update_distribution
        self.version_btn.setText('Verificando…')
        self.background('update-check', lambda: check_for_update(
            __version__,variant,kind,
            include_prereleases=bool(self.config.values.get('include_prereleases',True)),
            callsign=self.update_callsign()))

    def update_callsign(self):
        """v1.8.0: indicativo informado ao site na consulta de versão (só ele), se a opção estiver ligada e a
        estação configurada (evita mandar o indicativo de exemplo de quem nunca preencheu a estação)."""
        c=self.config.values
        if not c.get('share_callsign',True):
            return None
        if not str(c.get('lat','')).strip() or not str(c.get('lon','')).strip():
            return None
        return str(c.get('callsign','')).strip().upper() or None

    def request_update(self,manual=False,silent=False):
        if not self.update_distribution:
            QMessageBox.information(self,'Atualizações','O atualizador funciona apenas nos executáveis Windows instalável ou portátil. Compile ou instale uma versão para testar.')
            return
        if self.available_update is None:
            # Clicking the version button first checks the release. If a newer
            # build exists, launch the download immediately after that check.
            self.manual_update_requested = bool(manual)
            self.check_for_updates(force=True)
            return
        if 'update-download' in self.pending_jobs:
            return
        u=self.available_update
        if self.update_distribution[1]=='Manual':
            # Linux/macOS: sem instalação automática; abre a página oficial de downloads.
            import webbrowser
            webbrowser.open(u.html_url or 'https://www.pt2vhf.com/sat')
            self.log(f'Versão {u.version} disponível em www.pt2vhf.com/sat')
            return
        # The version button click is authorization. No separate confirmation
        # or changelog popup; keep progress and SHA256 integrity checks.
        # v1.7.0: no OTA automático (opção ligada por padrão) o download é discreto: progresso no botão do topo.
        if not silent:
            self.update_dialog=QProgressDialog('Baixando e verificando atualização…','',0,100,self)
            self.update_dialog.setCancelButton(None)
            self.update_dialog.setAutoClose(False)
            self.update_dialog.setMinimumDuration(0)
            self.update_dialog.setValue(0)
        self._auto_update_running=bool(silent)
        self.version_btn.setText('Atualização em andamento…')
        self.background('update-download', lambda: download_update(u, lambda n,total:self.events.progress.emit(n,total)))

    AUTO_UPDATE_RETRY_SECONDS = 6 * 3600

    def operation_busy(self):
        """Motivo para adiar o OTA automático, ou '' se o programa está livre (v1.7.0)."""
        try:
            if bool((self.radio.state.extras or {}).get("if",{}).get("tx")):
                return "rádio transmitindo"
            event=getattr(self,"next_candidate",None)
            in_pass=bool(event and event.get("in_progress"))
            if in_pass and self.radio.connected and self.cat_tracking_armed:
                return "passagem em curso com Auto CAT"
            if getattr(self,"rotor_tracking",False):
                return "rotor rastreando"
            rec=getattr(getattr(self,"sdr_panel",None),"receiver",None)
            if rec is not None and rec.status.running and (in_pass or rec.status.recording):
                return "SDR recebendo/gravando"
            if QApplication.activeModalWidget() is not None:
                return "janela de diálogo aberta"
        except Exception:
            return ""
        return ""

    def try_auto_update(self,data=None):
        """OTA automático: baixa, confere SHA-256 e instala sem perguntar, fora de operação (v1.7.0)."""
        data=data or self.available_update
        if data is None or 'update-download' in self.pending_jobs or not self.config.values.get('auto_update',True):
            return
        failed=getattr(self,'_auto_update_failed',None) or {}
        if failed.get('version')==data.version and time.time()-float(failed.get('at') or 0)<self.AUTO_UPDATE_RETRY_SECONDS:
            return
        busy=self.operation_busy()
        if busy:
            self.version_btn.setText(f'Nova versão {data.version} · instala ao ficar livre')
            self.version_btn.setToolTip('Atualização automática adiada: '+busy)
            if not getattr(self,'_auto_update_timer_armed',False):
                self._auto_update_timer_armed=True
                def retry():
                    self._auto_update_timer_armed=False
                    self.try_auto_update()
                QTimer.singleShot(60_000,retry)
            return
        self.log(f'Atualização automática para {data.version} iniciada (www.pt2vhf.com)')
        self.show_tray_message('PT2VHF Sat Tool',f'Atualizando para a versão {data.version}…')
        self.request_update(manual=True,silent=True)

    def show_tray_message(self,title,text):
        try:
            tray=getattr(self,'_tray',None)
            if tray is None:
                from PySide6.QtWidgets import QSystemTrayIcon
                if not QSystemTrayIcon.isSystemTrayAvailable():
                    return
                self._tray=tray=QSystemTrayIcon(self.windowIcon(),self);tray.show()
            if tray is not None:
                tray.showMessage(title,text)
        except Exception:
            pass

    UPDATE_PROMPT_SNOOZE_SECONDS = 24 * 3600

    def maybe_prompt_update(self, data):
        """Pergunta se deseja atualizar ao detectar versão nova (v1.3.13; manifesto do site desde v1.3.14).

        Só "Atualizar agora" inicia o download, como o clique no botão de
        versão; "Depois" adia a mesma versão por 24 h. Não abre sobre outro
        diálogo nem repete a pergunta da mesma versão na sessão.
        """
        import time
        if data is None or 'update-download' in self.pending_jobs:
            return
        if self._update_prompted_version == data.version:
            return
        snooze = self.config.values.get('update_prompt_snooze') or {}
        if (snooze.get('version') == data.version
                and time.time() - float(snooze.get('at') or 0) < self.UPDATE_PROMPT_SNOOZE_SECONDS):
            return
        if QApplication.activeModalWidget() is not None:
            QTimer.singleShot(5000, lambda: self.maybe_prompt_update(self.available_update))
            return
        self._update_prompted_version = data.version
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Question)
        box.setWindowTitle('Nova versão disponível')
        box.setText(f'PT2VHF Sat Tool {data.version} está disponível (instalada: {__version__}).\n\n'
                    'Deseja atualizar agora?')
        update_now = box.addButton('Atualizar agora', QMessageBox.AcceptRole)
        box.addButton('Depois', QMessageBox.RejectRole)
        box.exec()
        if box.clickedButton() is update_now:
            self.request_update(manual=True)
        else:
            self.config.values['update_prompt_snooze'] = {'version': data.version, 'at': time.time()}
            self.config.save()
            self.log(f'Atualização {data.version} adiada por 24 h')

    def download_progress(self, current, total):
        if getattr(self,'_auto_update_running',False) and total:
            self.version_btn.setText(f'Atualizando para {getattr(self.available_update,"version","")}… {min(99,int(current*100/total))}%')
        if self.update_dialog:
            if total:
                self.update_dialog.setMaximum(100)
                self.update_dialog.setValue(min(99,int(current*100/total)))
            else:
                self.update_dialog.setMaximum(0)

    def update_ready(self,package):
        if self.update_dialog:
            self.update_dialog.setValue(100)
            self.update_dialog.close()
            self.update_dialog=None
        try:
            base=Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1]))
            script=base/'scripts'/'apply-update.ps1'
            version=getattr(self.available_update,'version','')
            launch_staged_update(Path(package), portable=self.update_distribution[1]=='Portable', script_path=script,
                                 version=version)
            from .updater import mark_update_pending
            mark_update_pending(version)   # v1.9.4: se nada terminar, a próxima abertura avisa com o log
            self.doppler_checkbox.setChecked(False)
            self.cat_tracking_armed=False
            self.radio.disconnect()
            self.log('Atualização verificada; fechando para atualização externa')
            self._quitting_for_update=True
            self.close()
            # v1.6.0: encerra o processo inteiro (inclusive o mapa/QtWebEngine) para liberar os arquivos.
            QApplication.quit()
            QTimer.singleShot(8000,lambda:os._exit(0))
        except Exception as exc:
            self.version_btn.setText('Falha ao instalar · tentar novamente')
            QMessageBox.critical(self,'Atualização não aplicada',str(exc))

    def selftest_ota(self):
        """Só para o CI: aplica o Setup de PT2VHF_SELFTEST_OTA como se viesse do site (mesmo caminho do OTA).
        As variáveis saem do ambiente antes, para o programa reaberto não repetir o teste."""
        package=os.environ.pop("PT2VHF_SELFTEST_OTA","")
        version=os.environ.pop("PT2VHF_SELFTEST_OTA_VERSION",__version__)
        os.environ.pop("PT2VHF_SELFTEST_OTA_DELAY_MS",None)
        if not package:
            return
        from .updater import AvailableUpdate
        self.available_update=AvailableUpdate(version=version,body="",is_prerelease=False,
                                              asset_name=Path(package).name,url="",expected_sha256=None,
                                              expected_size=0,html_url="")
        self.log(f"Teste de OTA do CI: aplicando {package}")
        self.update_ready(package)

    def show_last_update_result(self):
        from .updater import read_update_result, check_pending_update
        result=read_update_result()
        if not result:
            # v1.9.4: a atualização foi lançada, mas o atualizador não deixou resultado (relato 21/11: "baixou,
            # fechou e não instalou"): avisa com as últimas linhas do log do atualizador.
            pending=check_pending_update(__version__)
            if pending:
                target,lines=pending
                tail="\n".join(lines) or "(o atualizador não chegou a registrar nada)"
                self.log(f"Atualização para {target} não terminou; log do atualizador: {tail}")
                QMessageBox.warning(self,"Atualização não concluída",
                                    f"A atualização para a versão {target} não terminou e o programa continua na "
                                    f"versão {__version__}.\n\nÚltimas linhas do atualizador:\n{tail}\n\n"
                                    "Instale a versão nova pelo site www.pt2vhf.com/sat e, se puder, envie o "
                                    "arquivo %TEMP%\\PT2VHF-Sat-Tool-update-helper.log.")
            return
        check_pending_update(__version__)
        status,version,detail=result
        self.log(f"Resultado da última atualização: {status} {version} {detail}")
        if status=="ok":
            QMessageBox.information(self,"Atualização concluída",f"PT2VHF Sat Tool atualizado para a versão {version or __version__}.")
        else:
            from .updater import update_failure_message
            box=QMessageBox(QMessageBox.Warning,"Atualização não concluída",update_failure_message(detail),parent=self)
            box.setTextFormat(Qt.RichText)
            box.setTextInteractionFlags(Qt.TextBrowserInteraction)
            box.exec() if hasattr(box,"exec") else box.exec_()

    def station(self):
        if not self.lat.text().strip() or not self.lon.text().strip():
            raise ValueError("Cadastre latitude e longitude na aba Configurações")
        st=Station(self.callsign.text().strip().upper(),float(self.lat.text().replace(',','.')),
                   float(self.lon.text().replace(',','.')),
                   self.altitude.value(),self.min_el.value())
        st.validate()
        return st

    def saved_station(self):
        """Only the confirmed station coordinates may drive orbit/Doppler/CAT."""
        c=self.config.values
        if c.get("lat") in ("",None) or c.get("lon") in ("",None):
            raise ValueError("Cadastre e salve latitude/longitude da estação")
        st=Station(str(c.get("callsign","")).strip().upper(),
                   float(c["lat"]),float(c["lon"]),
                   float(c.get("altitude_m",0)),float(c.get("min_elevation",10)))
        st.validate()
        return st

    def stored_map_position(self):
        try:
            st=self.saved_station()
            return {"lat":st.lat,"lon":st.lon}
        except (ValueError,TypeError):
            return None

    def begin_station_map(self):
        """No change to saved station until explicit confirmation AND Save station."""
        if self.map_pick_active:
            self.tabs.setCurrentIndex(0)
            return
        self.map_pick_active=True
        self.map_pick_position=self.stored_map_position()
        self.map_edit_bar.setVisible(True)
        self.station_map_button.setEnabled(False)
        self.tabs.setCurrentIndex(0)
        self.show_station_map_preview(self.map_pick_position)
        payload=json.dumps(self.map_pick_position,ensure_ascii=False)
        self.map.page().runJavaScript("window.beginLocationPick && window.beginLocationPick("+payload+")")
        if self.map_pick_position is not None:
            self.map.page().runJavaScript(
                "window.focusLocation && window.focusLocation("+
                str(self.map_pick_position["lat"])+","+
                str(self.map_pick_position["lon"])+")")
        self.log("Modo de marcação manual no mapa ativo; CAT e dados salvos permanecem inalterados")

    def show_station_map_preview(self,point):
        if point is None:
            self.map_edit_lat.clear();self.map_edit_lon.clear()
            self.map_edit_notice.setText("Clique no mapa para marcar a antena · coordenadas WGS-84")
            return
        lat,lon=valid_coordinates(point["lat"],point["lon"])
        self.map_edit_lat.setText(f"{lat:.7f}")
        self.map_edit_lon.setText(f"{lon:.7f}")
        self.map_edit_notice.setText("PRÉVIA NÃO SALVA · arraste o marcador ou ajuste números")

    def poll_station_map(self):
        if not self.map_pick_active:return
        self.map.page().runJavaScript(
            "window.takeLocationPick && window.takeLocationPick()",
            self.receive_station_map_pick)

    def receive_station_map_pick(self,pick):
        if not self.map_pick_active or pick is None:return
        try:
            lat,lon=sanitize_map_pick(pick)
            self.map_pick_position={"lat":lat,"lon":lon}
            self.show_station_map_preview(self.map_pick_position)
        except (ValueError,TypeError) as exc:
            self.log(f"Marcação no mapa ignorada: {exc}")

    def update_station_map_numeric(self):
        if not self.map_pick_active:return
        try:
            lat,lon=parse_coordinate_fields(self.map_edit_lat.text(),self.map_edit_lon.text())
            self.map_pick_position={"lat":lat,"lon":lon}
            self.map_edit_notice.setText("PRÉVIA NÃO SALVA · valores ajustados manualmente")
            self.map.page().runJavaScript(
                f"window.setLocationPickPreview && window.setLocationPickPreview({lat},{lon})")
        except ValueError as exc:
            self.map_edit_notice.setText(str(exc)+" · ajuste os valores antes de confirmar")

    def copy_station_map(self):
        if not self.map_pick_active:return
        try:
            lat,lon=parse_coordinate_fields(self.map_edit_lat.text(),self.map_edit_lon.text())
            QApplication.clipboard().setText(f"{lat:.7f}, {lon:.7f}")
            self.map_edit_notice.setText("Coordenadas copiadas · ainda não salvas")
        except ValueError as exc:
            self.map_edit_notice.setText(str(exc))

    def restore_station_map(self):
        if not self.map_pick_active:return
        original=self.stored_map_position()
        self.map_pick_position=original
        self.show_station_map_preview(original)
        self.map.page().runJavaScript(
            "window.beginLocationPick && window.beginLocationPick("+
            json.dumps(original)+")")
        self.log("Posição de edição restaurada à última estação salva")

    def cancel_station_map(self):
        self.map_pick_active=False
        self.map_pick_position=None
        self.map_edit_bar.setVisible(False)
        self.station_map_button.setEnabled(True)
        self.map.page().runJavaScript("window.finishLocationPick && window.finishLocationPick()")

    def confirm_station_map(self):
        if not self.map_pick_active:return
        try:
            lat,lon=parse_coordinate_fields(self.map_edit_lat.text(),self.map_edit_lon.text())
        except ValueError as exc:
            QMessageBox.warning(self,"Posição inválida",str(exc));return
        before=self.stored_map_position()
        previous=(f"{before['lat']:.7f}, {before['lon']:.7f}" if before else "Nenhuma estação cadastrada")
        summary=(f"Posição anterior: {previous}\\n"
                 f"Posição proposta (WGS-84): {lat:.7f}, {lon:.7f}\\n"
                 f"Origem: marcador no mapa offline\\n"
                 "A altitude atual será mantida.\\n\\n"
                 "Preencher os campos para revisão? A estação, as órbitas e o rádio"
                 " só serão alterados após clicar em Salvar estação.")
        if QMessageBox.question(self,"Confirmar marcador",summary,
                                QMessageBox.Yes | QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:
            return
        self.lat.setText(f"{lat:.7f}")
        self.lon.setText(f"{lon:.7f}")
        self.location_status.setText(
            "Posição marcada manualmente no mapa; campos preenchidos, ainda NÃO salvos. "
            "Confira a altitude e clique em Salvar estação.")
        self.log("Coordenadas do mapa preenchidas para revisão; estação salva permanece inalterada")
        self.cancel_station_map()
        self.open_settings("Estação")
        self.lat.setFocus()

    def save_station(self):
        try: st=self.station()
        except Exception as exc:
            QMessageBox.warning(self,"Localização inválida",str(exc));return
        c=self.config.values
        c.update({"callsign":st.callsign,"lat":st.lat,"lon":st.lon,
                  "altitude_m":st.altitude_m,"min_elevation":st.min_elevation,
                  "update_interval_s":float(self.interval.value()),"tune_threshold_hz":int(self.threshold.value())})
        self.config.save()
        self.log(f"Estação salva: {st.callsign} lat={st.lat:.5f} lon={st.lon:.5f}")
        self.track_cache_key=None
        self.map_desc.setText("Trajetória prevista por TLE/OMM · mapa offline Natural Earth")
        self.refresh_passes()
        self.update_map()
        self.map.page().runJavaScript("window.finishLocationPick && window.finishLocationPick()")
        self.map_pick_active=False
        self.map_edit_bar.setVisible(False)
        self.station_map_button.setEnabled(True)

    def apply_grid_locator(self):
        """Preview the geometric center; only Salvar estação persists location."""
        try:
            lat,lon=maidenhead_to_latlon(self.grid_locator.text())
        except ValueError as exc:
            self.location_status.setText("Grid Locator inválido: "+str(exc))
            self.grid_locator.setFocus()
            return
        self.lat.setText(f"{lat:.8f}")
        self.lon.setText(f"{lon:.8f}")
        self.location_status.setText(
            f"Grid {self.grid_locator.text().strip().upper()}: centro da quadrícula "
            f"{lat:.8f}, {lon:.8f} · confira e clique em Salvar estação.")
        self.log("Grid Locator convertido para prévia; estação salva permanece inalterada")

    def geolocate(self):
        """Request browser-native geolocation on operator click, never via IP/GPS."""
        self.location_waiting=True
        self.browser_geo_started=time.monotonic()
        self.get_position.setEnabled(False)
        self.location_status.setText(
            "Navegador: solicitando permissão de localização; nenhuma informação foi salva.")
        try:
            self.map.page().runJavaScript(
                "window.requestBrowserGeolocation && window.requestBrowserGeolocation()")
            if not hasattr(self,"browser_geo_timer"):
                self.browser_geo_timer=QTimer(self)
                self.browser_geo_timer.timeout.connect(self.poll_browser_geolocation)
            self.browser_geo_timer.start(700)
        except Exception as exc:
            self.finish_browser_geolocation("Navegador não disponível: "+str(exc))

    def grant_browser_geo(self,security_origin,feature):
        """Grant only an explicitly requested geolocation permission."""
        page=self.map.page()
        try:
            from .qt_compat import QT_BINDING
            from PySide6.QtWebEngineCore import QWebEnginePage
            geo=getattr(QWebEnginePage,"Geolocation",None)
            if geo is None:geo=QWebEnginePage.Feature.Geolocation
            granted=getattr(QWebEnginePage,"PermissionGrantedByUser",None)
            denied=getattr(QWebEnginePage,"PermissionDeniedByUser",None)
            if granted is None:
                granted=QWebEnginePage.PermissionPolicy.PermissionGrantedByUser
                denied=QWebEnginePage.PermissionPolicy.PermissionDeniedByUser
            page.setFeaturePermission(
                security_origin,feature,
                granted if self.location_waiting and feature==geo else denied)
        except Exception as exc:
            self.log("Navegador: serviço de permissão de localização indisponível: "+str(exc))

    def finish_browser_geolocation(self,message):
        self.location_waiting=False
        self.get_position.setEnabled(True)
        if hasattr(self,"browser_geo_timer"):self.browser_geo_timer.stop()
        self.location_status.setText(message)

    def poll_browser_geolocation(self):
        if not self.location_waiting:return
        if time.monotonic()-self.browser_geo_started>18:
            self.finish_browser_geolocation(
                "Tempo excedido ao solicitar localização do navegador. "
                "Informe latitude/longitude ou Grid Locator.")
            return
        self.map.page().runJavaScript(
            "window.takeBrowserGeolocation && window.takeBrowserGeolocation()",
            self.browser_geolocation_result)

    def browser_geolocation_result(self,reply):
        if not self.location_waiting or not isinstance(reply,dict):return
        if reply.get("pending"):return
        if reply.get("error"):
            self.finish_browser_geolocation(
                "Navegador não forneceu coordenadas: "+str(reply["error"])+
                ". Use inserção manual ou Grid Locator.")
            return
        try:
            fix=GeoFix(
                float(reply["lat"]),float(reply["lon"]),"Navegador (geolocalização autorizada)",
                accuracy_m=float(reply["accuracy"]) if reply.get("accuracy") is not None else None
            ).validate()
        except (ValueError,TypeError,KeyError) as exc:
            self.finish_browser_geolocation("Posição do navegador inválida: "+str(exc))
            return
        self.finish_browser_geolocation(
            "Navegador retornou coordenadas; confirme a prévia antes de salvar.")
        self.apply_location_fix(fix)

    def apply_location_fix(self,fix):
        """Explicit preview; applies to edit controls only after confirmation."""
        fix=fix.validate()
        alt=f" · altitude {fix.altitude_m:.1f} m" if fix.altitude_m is not None else ""
        accuracy=(f" · precisão informada ±{fix.accuracy_m:.0f} m"
                  if fix.accuracy_m is not None else " · precisão não informada")
        approximate="\nATENÇÃO: resultado aproximado; não use como localização precisa da antena." if fix.approximate else ""
        summary=(f"Fonte: {fix.source}\n"
                 f"Latitude: {fix.latitude:.7f}\nLongitude: {fix.longitude:.7f}"
                 f"{alt}{accuracy}\n{fix.description}{approximate}\n\n"
                 "Preencher os campos? A estação só será alterada ao clicar em Salvar estação.")
        if QMessageBox.question(self,"Conferir coordenadas",summary,
                                QMessageBox.Yes | QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:
            self.location_status.setText("Sugestão recusada; coordenadas anteriores preservadas.")
            return
        self.lat.setText(f"{fix.latitude:.7f}")
        self.lon.setText(f"{fix.longitude:.7f}")
        if fix.altitude_m is not None and -500<=fix.altitude_m<=9000:
            self.altitude.setValue(fix.altitude_m)
        self.location_status.setText(f"{fix.source}: campos preenchidos, aguardando Salvar estação.")
        self.log(f"Nova posição pré-preenchida (origem: {fix.source}); salvar estação requer ação manual")

    def update_ports(self):
        previous=self.ports.currentText() or self.config.values['port']
        ports=available_ports()
        self.ports.clear()
        self.ports.addItems(ports)
        if previous:self.ports.setCurrentText(previous)
        if hasattr(self,"gps_port"):
            old_gps=self.gps_port.currentText() or self.config.values.get("gps_port","")
            self.gps_port.clear();self.gps_port.addItems(ports)
            if old_gps:self.gps_port.setCurrentText(old_gps)

    def change_startup_connect(self,enabled):
        self.config.values["cat_auto_connect_startup"]=bool(enabled)
        self.config.save()

    def startup_cat_connect(self):
        """Autoconnect; only the configured Auto CAT opt-in can authorize tuning."""
        if str(self.config.values.get("radio_model","")) in RADIO_RIG_KEYS:
            return   # v1.11.2: IC-9700/FTX-1 não são TS-2000; conectar pelo botão de Configurações → Rádio
        if not self.radio.connected and self.config.values.get("port","").strip():
            self.request_cat_connection(startup=True)

    def request_cat_connection(self,startup=False):
        if self.cat_connecting or "cat-connect" in self.pending_jobs:
            return
        port=self.config.values.get("port","").strip() if startup else self.ports.currentText().strip()
        if not port:
            if not startup:
                self.start_cat_scan()  # v1.5.0: sem porta configurada, procura o rádio sozinho
            return
        baud=int(self.baud_combo.currentText())
        stopbits=int(self.stops_combo.currentText())
        self.cat_connecting=True
        self.cat_connect_was_startup=bool(startup)
        self.cat_indicator.setText("CAT")
        self.cat_indicator.setToolTip("CAT conectando · "+port)
        self.cat_indicator.setStyleSheet(top_button_style("color:#ffe4b0;background:#755225;border:1px solid #e0aa55"))
        self.cat_indicator.setEnabled(False)
        self.connection.setEnabled(False)
        self.cat_tune_status.setText("CAT: conectando "+port+" (somente leitura inicial)…")
        self.log("CAT: iniciando conexão "+port+"; auto="+str(startup))
        self.background("cat-connect",lambda:self.radio.connect(port,baud,stopbits))

    def start_cat_scan(self):
        """Varre portas/velocidades em segundo plano e conecta ao rádio encontrado (somente leitura)."""
        if "cat-scan" in self.pending_jobs:
            return
        from .cat import available_ports
        from .cat_scan import scan
        self._cat_scan_cancel=threading.Event()
        self._cat_scan_progress="Procurando o rádio nas portas seriais…"
        saved=self.config.values.get("port","").strip()
        preferred=(saved,int(self.config.values.get("baud",9600) or 9600)) if saved else None
        self.cat_indicator.setToolTip("Procurando o rádio · clique para cancelar")
        self.cat_indicator.setStyleSheet(top_button_style("color:#ffe4b0;background:#755225;border:1px solid #e0aa55"))
        self.cat_tune_status.setText(self._cat_scan_progress)
        self.log("CAT: varredura automática de portas iniciada")
        def progress(text):
            self._cat_scan_progress="Procurando o rádio: "+text
        self.background("cat-scan",lambda:scan(available_ports(),preferred=preferred,progress=progress,
                                                cancel=self._cat_scan_cancel))

    def cat_scan_finished(self,result):
        found,report=result
        self._cat_scan_progress=""
        for line in report:
            self.log("CAT varredura: "+line)
        if found is None:
            cancelled=report[-1:]==["Varredura cancelada"]
            self.cat_tune_status.setText("Varredura cancelada" if cancelled else "Nenhum rádio encontrado nas portas seriais")
            self.cat_indicator.setStyleSheet(top_button_style("color:#ffe7e7;background:#783437;border:1px solid #db565e"))
            if not cancelled:
                QMessageBox.warning(self,"CAT não encontrado",
                    "Nenhum TS-2000 ou FT-817/818 respondeu nas portas seriais.\n\nConfira cabo, driver USB-serial, "
                    "se o rádio está ligado e se outro programa não está usando a porta.\n\n"+"\n".join(report[-8:]))
            return
        self.log(f"CAT: {found.model} encontrado em {found.port} · {found.baud} bps ({found.detail})")
        if found.model=="TS-2000":
            self.config.values.update({"port":found.port,"baud":found.baud,"stopbits":found.stopbits})
            self.config.save()
            if self.ports.findText(found.port)<0:self.ports.addItem(found.port)
            self.ports.setCurrentText(found.port)
            self.baud_combo.setCurrentText(str(found.baud))
            self.stops_combo.setCurrentText(str(found.stopbits))
            self.cat_tune_status.setText(f"TS-2000 encontrado em {found.port} · {found.baud} bps · conectando…")
            self._cat_after_scan=True
            self.request_cat_connection(startup=False)
        else:
            panel=getattr(self,"sdr_panel",None)
            c=self.config.values
            c.update({"ft817_port":found.port,"ft817_baud":found.baud,"tx_device":"FT-817"})
            if c.get("rx_device") in ("TS-2000","NONE",""):
                c["rx_device"]="FT-817"
            self.config.save()
            self.cat_tune_status.setText(f"{found.model} encontrado em {found.port} · {found.baud} bps")
            if panel is not None:
                panel._select(panel.rx_dev,c["rx_device"]);panel._select(panel.tx_dev,"FT-817")
                panel.ft_port.setCurrentText(found.port);panel.ft_baud.setCurrentText(str(found.baud))
                panel.connect_rigs()
            QMessageBox.information(self,"Rádio encontrado",
                f"Yaesu {found.model}/818 encontrado em {found.port} ({found.baud} bps, {found.detail}).\n\n"
                "Ele foi configurado em Configurações → Rádio (outros rádios). Para o Doppler automático, marque "
                "\"Doppler automático nos equipamentos\" (nunca aciona PTT).")

    def toggle_connection(self):
        if "cat-scan" in self.pending_jobs:
            self._cat_scan_cancel.set()
            return
        if self.cat_connecting or "cat-connect" in self.pending_jobs:
            return
        if not self.radio.connected:
            model=self.radio_model.currentText() if hasattr(self,"radio_model") else ""
            if model in RADIO_RIG_KEYS and self.ports.currentText().strip():
                self.connect_external_radio(model,self.ports.currentText().strip())   # v1.11.2
                return
            self.request_cat_connection(startup=False)
            return
        self.cat_tracking_armed=False
        self.last_freqs=(None,None)
        self.doppler_checkbox.setChecked(False)
        self.radio.disconnect()
        self.cat_selection_generation+=1
        self.cat_diagnose.setEnabled(False)
        self.cat_live_label.setText("RÁDIO REAL (CAT) · desconectado")
        self.cat_sat_orientation.setText("SAT: rádio desconectado")
        self.last_cat_success=None
        self.cat_indicator.setText("CAT")
        self.cat_indicator.setToolTip("CAT desconectado · clique para conectar")
        self.cat_indicator.setStyleSheet(top_button_style("color:#ffe7e7;background:#783437;border:1px solid #db565e"))
        self.connection.setText("Conectar")
        self.radio_label.setText("Desconectado")
        self.map_radio_label.setText("CAT desconectado · RX — MHz · TX — MHz · Modo —")
        self.cat_status.setText("● Desconectado · CAT inativo")
        self.cat_status.setStyleSheet("color:#efc17b;font-size:12px")
        self.cat_rx.setText("RX / DOWNLINK (CAT)\\n— MHz")
        self.cat_tx.setText("TX / UPLINK (CAT)\\n— MHz")
        self.cat_details.setText("SAT — · MAIN — · sem leitura atual")
        self.cat_telemetry.setText("Potência: — · Medidor: — · sem leitura CAT")
        self.cat_operating_detail.setText("CTRL — · TRACE — · VFO/MEM — · CAT desconectado")
        self.last_cat_telemetry=None
        for widget in (self.smeter_main,self.smeter_sub):
            widget.setValue(0);widget.setFormat("sem leitura")
        self.cat_tune_status.setText("CAT desconectado · rastreamento pausado")
        self.log("CAT desconectado pelo operador")

    def enable_satellite(self):
        try:
            if not self.radio.connected: raise ConnectionError("Conecte ao TS-2000 primeiro")
            msg="O TS-2000 será colocado em modo SAT, com MAIN=RX, SUB=TX e TRACE desativado. Continuar?"
            if QMessageBox.question(self,"Configurar SAT",msg) != QMessageBox.Yes:return
            self.render_radio_state(self.radio.enable_satellite_mode())
            if self.config.values.get("cat_auto_select",False):
                self.arm_cat_tracking()
        except Exception as exc:
            QMessageBox.critical(self,"CAT",str(exc))

    def render_radio_state(self, st):
        # v1.6.0: medidores e estado do rádio no display LCD (somente leitura).
        try:
            ex=dict(getattr(st,"extras",{}) or {})
            swapped=not getattr(st,"main_downlink",True)
            # v1.7.0: a orientação real lida (SA) manda — inclusive troca feita no painel do rádio.
            if st.sat and getattr(st,"main_downlink",True)!=self.radio.main_downlink_expected \
                    and "cat-swap" not in self.pending_jobs:
                self.radio.main_downlink_expected=bool(st.main_downlink)
                ident=str(self.sat_combo.currentData() or "")
                if ident:
                    self.config.values.setdefault("main_sub_swapped",{})[ident]=swapped
                    self.config.save()
                self.last_freqs=(None,None)
                self.log("TS-2000: orientação "+("MAIN TX / SUB RX" if swapped else "MAIN RX / SUB TX")+
                         " lida do rádio; display e Auto CAT acompanham")
            signal=st.signal_sub if swapped else st.signal_main
            # RM SWR do TS-2000 vem em 0–30 pontos do medidor; 1+pontos/10 é uma aproximação exibida como SWR.
            swr=(1+st.meter_value/10.0 if st.meter_type.upper().startswith("SWR") and st.meter_value is not None else None)
            self.lcd.set_state(sat_on=bool(st.sat),link="CAT",signal=signal,power_w=st.power_set_w,swr=swr,
                               transmitting=bool((ex.get("if") or {}).get("tx")),extras=ex,swapped=swapped)
        except Exception:
            pass
        self.radio_label.setText(f"{st.model} · SAT {'ON' if st.sat else 'OFF'} · RX {self.radio_freq(st.downlink)} | TX {self.radio_freq(st.uplink)} · Modo {st.mode}")
        self.radio_label.setStyleSheet("color:#69e3bc" if st.sat else "color:#f0c186")
        self.last_cat_success=now_utc()
        self.cat_indicator.setText("CAT")
        self.cat_indicator.setToolTip("CAT conectado e validado · "+self.ports.currentText()+" · clique para desconectar")
        self.cat_indicator.setStyleSheet(top_button_style("color:#ddfff0;background:#12533f;border:1px solid #36b88a"))
        self.cat_live_label.setText(
            "RÁDIO REAL (CAT) · MAIN RX [FA] "+self.radio_freq(st.downlink)+
            "  |  SAT UPLINK [FB] "+self.radio_freq(st.uplink)+
            "  |  SUB VFO [FC] "+self.radio_freq(st.sub_receiver)+
            "  |  MAIN "+str(st.mode))
        try:
            sat_status=decode_satellite_status(st.sat_raw)
            if sat_status["sat"] and not sat_status["main_downlink"]:
                orientation="SAT ON · MAIN=UPLINK / SUB=DOWNLINK (orientação inversa)"
                self.cat_sat_orientation.setStyleSheet("font-size:12px;font-weight:800;color:#ffbd73")
            elif sat_status["sat"]:
                orientation="SAT ON · MAIN=DOWNLINK (RX) / SUB=UPLINK (TX)"
                self.cat_sat_orientation.setStyleSheet("font-size:12px;font-weight:800;color:#85f2c2")
            else:
                orientation="SAT OFF no retorno CAT"
                self.cat_sat_orientation.setStyleSheet("font-size:12px;font-weight:800;color:#ffbd73")
            self.cat_sat_orientation.setText(orientation)
        except ValueError as exc:
            self.cat_sat_orientation.setText("SA não interpretável: "+str(exc))
        self.map_radio_label.setText(f"CAT · {st.model} · SAT {'ON' if st.sat else 'OFF'} · RX {self.radio_freq(st.downlink)} · TX {self.radio_freq(st.uplink)} · Modo {st.mode} · {self.last_cat_success.astimezone():%H:%M:%S}")
        self.map_radio_label.setStyleSheet("font-size:13px;color:#69e3bc;font-weight:700")
        self.cat_status.setText(f"● Conectado · {st.model} · SAT {'ON' if st.sat else 'OFF'}")
        self.cat_status.setStyleSheet("color:#69e3bc;font-size:12px")
        self.cat_rx.setText(f"MAIN RX / FA (CAT)\n{self.radio_freq(st.downlink)}")
        self.cat_tx.setText(f"SAT UPLINK / FB (CAT)\n{self.radio_freq(st.uplink)}")
        self.cat_details.setText(f"SAT {'ON' if st.sat else 'OFF'} · MAIN {st.mode} · FC SUB independente {self.radio_freq(st.sub_receiver)} · Última leitura {self.last_cat_success.astimezone():%H:%M:%S} local")
        for widget,value,scale in ((self.smeter_main,st.signal_main,30),(self.smeter_sub,st.signal_sub,15)):
            widget.setValue(value if value is not None else 0)
            widget.setFormat(f"{value:02d}/{scale}" if value is not None else "sem leitura")
        watts=f"{st.power_set_w} W (ajuste)" if st.power_set_w is not None else "—"
        meter=f"{st.meter_type} {st.meter_value}/30" if st.meter_value is not None else "—"
        telemetry_age=(
            (now_utc()-self.last_cat_telemetry).total_seconds()
            if self.last_cat_telemetry is not None else None)
        telemetry_status=(
            f"há {telemetry_age:.0f} s" if telemetry_age is not None
            else "aguardando leitura periódica CAT")
        self.cat_telemetry.setText(
            f"Potência configurada: {watts} · Medidor CAT: {meter} · "
            f"Telemetria {telemetry_status}")
        try:
            current=decode_satellite_status(st.sat_raw)
            self.cat_operating_detail.setText(
                f"CTRL {'SUB' if current['ctrl_sub'] else 'MAIN'} · "
                f"TRACE {'ON' if current['trace'] else 'OFF'} · "
                f"{'MEMÓRIA' if current['memory_mode'] else 'VFO'} · "
                f"SUB RX [FC] {self.radio_freq(st.sub_receiver)} · "
                f"MD MAIN {st.mode}")
        except (TypeError,ValueError):
            self.cat_operating_detail.setText(
                "Estado operacional SA/MD: aguardando leitura válida do rádio")

    def tle_bg_text(self):
        from .i18n import translated
        return translated("Atualizando TLE em segundo plano…", self.ui_language() if hasattr(self, "ui_language") else "pt-BR")

    def startup_refresh_catalog(self):
        self.refresh_catalog(quiet=True)

    def refresh_catalog(self,force=False,quiet=False):
        groups=self.config.values.get("orbit_groups",list(DEFAULT_GROUPS))
        age=age_hours(self.config.dir,"amateur_omm.json")
        missing=any(age_hours(self.config.dir,"group_"+g+".json") is None for g in groups)
        if age is not None and age<2 and not force and not missing:
            # v1.8.1 (pedido do operador): cache recente não mostra aviso na tela, só no log
            self.log(f"TLE/OMM: cache de {age:.1f} h ainda válido (intervalo de 2 h da CelesTrak); sem download")
            return
        if "omm" in self.pending_jobs:return
        self.orbit_started_at=time.monotonic()
        def notify(index,total,group,count,errors):
            self.events.result.emit("omm-stage",(index,total,group,count,errors))
        self.orbit_quiet=quiet
        if quiet:   # v1.8.1: download transparente, nada na tela (só no log)
            self.orbit_progress_dialog=None
            self.log("TLE/OMM: atualização em segundo plano iniciada")
            self.background("omm",lambda:refresh_orbits(self.config.dir,groups=groups,progress=notify))
            return
        dlg=QProgressDialog("Baixando catálogo orbital por categorias…","",0,len(groups),self)
        dlg.setWindowTitle("Atualização TLE / OMM")
        dlg.setMinimumDuration(0)
        dlg.setAutoClose(False)
        dlg.setAutoReset(False)
        dlg.setWindowModality(Qt.WindowModal)
        dlg.resize(540,150)
        dlg.move(self.frameGeometry().center()-dlg.rect().center())
        dlg.show()
        self.orbit_progress_dialog=dlg
        self.summary.setText("Atualizando elementos orbitais…")
        self.background("omm",lambda:refresh_orbits(self.config.dir,groups=groups,progress=notify))

    def populate_catalog(self, objects):
        self._operation_modes_cache={}
        old=self.sat_combo.currentData() or self.config.values.get('selected_norad')
        # v1.10.1: satélites cadastrados à mão (lançamento recente) entram no catálogo
        objects=manual_sats.merge_into(list(objects or []),manual_sats.load(self.config.dir))
        self.omm={str(o['NORAD_CAT_ID']):o for o in objects if o.get('NORAD_CAT_ID')}
        self.apply_named_defaults()
        self.plan_satellites.clear()
        self._active_satellite_id=None  # Reload orbital elements even for the same NORAD
        self.track_cache_key=None
        self.filter_sats(self.search.text())
        if old:
            idx=self.sat_combo.findData(str(old))
            if idx>=0:self.sat_combo.setCurrentIndex(idx)
        self.summary.setText(f"{len(self.omm):,} satélites · OMM/TLE".replace(",","."))
        self.summary.setToolTip(f"{len(self.omm)} satélites no catálogo de múltiplas categorias · CelesTrak OMM/TLE")
        self.refresh_satellite_table()
        self.refresh_tracked_table()
        self.refresh_passes()

    def open_manual_satellites(self):
        from .manual_sat_dialog import ManualSatelliteDialog
        dialog=ManualSatelliteDialog(self.config.dir,self)
        dialog.saved.connect(self.manual_satellite_saved)
        dialog.removed.connect(self.manual_satellite_removed)
        dialog.exec()

    def manual_satellite_saved(self,norad):
        selection=self.config.values.get("satellite_selection")
        if selection is None:   # seleção automática: passa a explícita, com o que já está marcado
            selection=list(self.enabled_satellite_ids())
        if str(norad) not in [str(n) for n in selection]:
            self.config.values["satellite_selection"]=[str(n) for n in selection]+[str(norad)]
            self.config.save()
        self.populate_catalog(load_orbits(self.config.dir))
        self.log(f"Satélite manual salvo: NORAD {norad}")

    def manual_satellite_removed(self,norad):
        self.populate_catalog(load_orbits(self.config.dir))
        self.log(f"Satélite manual apagado: NORAD {norad}")

    def catalog_filtered_ids(self):
        """Full search result including off-screen rows, not just the first page."""
        return list(getattr(self,"_catalog_filtered_ids",[]))

    def bulk_catalog_selection(self,select):
        """Explicit marked NORAD IDs work even before their frequency data exists."""
        updated,affected=change_selection(self.omm,self.catalog_filtered_ids(),
            self.enabled_satellite_ids(),select,self.scope_filtered.isChecked())
        if not affected:
            self.catalog_progress.setText("Nenhum satélite corresponde à pesquisa")
            return
        self.config.values["satellite_selection"]=updated
        self.config.save()
        self.refresh_satellite_table()
        self.refresh_tracked_table()
        self.filter_sats(self.search.text())
        self.refresh_passes()
        self.catalog_progress.setText(f"Seleção salva: {len(updated)} de {len(self.omm)} satélites · ação em {len(affected)} registros")
        self.log(f"Seleção: {'marcados' if select else 'desmarcados'} {len(affected)} satélites (sem CAT)")

    def refresh_catalog_transmitters(self):
        """Execute download without requiring a double-click on an individual satellite."""
        ids=transmitter_batch_ids(3,None,[],[],self.omm)
        if not ids:
            self.catalog_progress.setText("Catálogo orbital vazio: atualize as órbitas antes das frequências")
            return
        if "tx-batch" in self.pending_jobs:
            self.catalog_progress.setText("Já existe atualização em execução")
            return
        # v1.9.5: uma única consulta com todos os transmissores do SatNOGS (antes: uma por satélite, horas)
        self.freq_update_cancel=False
        self.frequency_started_at=time.monotonic()
        self.refresh_catalog_freq.setEnabled(False)
        self.stop_catalog_freq.setEnabled(True)
        self.catalog_progress.setText("SatNOGS: baixando a lista de transmissores…")
        self.frequency_progress_dialog=QProgressDialog(
            "Baixando a lista de transmissores do SatNOGS (uma única consulta)…", "Cancelar",0,0,self)
        self.frequency_progress_dialog.setWindowTitle("Atualizar frequências dos satélites")
        self.frequency_progress_dialog.setMinimumDuration(0)
        self.frequency_progress_dialog.setAutoClose(False)
        self.frequency_progress_dialog.setAutoReset(False)
        self.frequency_progress_dialog.setWindowModality(Qt.WindowModal)
        self.frequency_progress_dialog.resize(520,142)
        center=self.frameGeometry().center()
        self.frequency_progress_dialog.move(center-self.frequency_progress_dialog.rect().center())
        self.frequency_progress_dialog.canceled.connect(self.cancel_catalog_transmitters)
        self.frequency_progress_dialog.show()
        data_dir=self.config.dir
        def work():
            def progress(page,count):
                self.events.result.emit("tx-batch-page",(page,count))
            try:
                return refresh_all_transmitters(data_dir,ids,progress=progress,cancel=lambda:self.freq_update_cancel)
            except InterruptedError:
                return {"total":len(ids),"ok":0,"no_data":0,"failed":[],"cancelled":True,"rows":{}}
        self.background("tx-batch",work)

    def cancel_catalog_transmitters(self):
        if "tx-batch" not in self.pending_jobs:return
        self.freq_update_cancel=True
        self.catalog_progress.setText("Cancelamento solicitado; aguardando consulta atual")
        if self.frequency_progress_dialog:
            self.frequency_progress_dialog.setLabelText(
                "Cancelamento solicitado; aguardando a consulta SatNOGS atual…")

    def change_catalog_categories(self,*args):
        selected=[name for name,action in self.catalog_category_actions.items() if action.isChecked()]
        self.config.values["catalog_category_filter"]=selected
        self.config.save()
        self.catalog_category.setText(f"Categorias: {len(selected)}/{len(self.catalog_category_actions)}")
        self.refresh_satellite_table()

    def set_catalog_categories(self,checked):
        for action in self.catalog_category_actions.values():
            action.blockSignals(True)
            action.setChecked(bool(checked))
            action.blockSignals(False)
        self.change_catalog_categories()
    def refresh_satellite_table(self, text=None):
        """Virtualized search: thousands of cached satellites must not freeze Qt."""
        query=normalized_satellite_search(
            text if isinstance(text,str) else self.catalog_search.text())
        old_row=self.catalog_table.currentRow()
        previous=self.catalog_table.item(old_row,0) if old_row>=0 else None
        previous_id=str(previous.data(Qt.UserRole)) if previous is not None else None
        checked=set(self.enabled_satellite_ids())
        categories={name for name,action in self.catalog_category_actions.items()
                    if action.isChecked()} if hasattr(self,"catalog_category_actions") else set(DEFAULT_GROUPS)
        only_in_use=self.in_use_filter_active("catalog_in_use")
        catalog_modes=self.mode_filter("catalog_mode_actions")
        ids=[]
        for ident,obj in self.omm.items():
            # v1.9.7: marcados e satélites padrão buscados pelo NORAD ("defaults", ex.: IO-86 fora dos grupos)
            # aparecem com qualquer filtro de categoria; antes sumiam da lista
            cats=obj.get("CATEGORIES",["amateur"])
            if (not categories.intersection(cats) and ident not in checked and "defaults" not in cats
                    and manual_sats.CATEGORY not in cats):
                continue
            if query and query not in satellite_search_text(ident,obj):
                continue
            if only_in_use and not self.satellite_in_use(ident):
                continue
            if catalog_modes and not catalog_modes.intersection(self.satellite_modes(ident)):
                continue
            ids.append(ident)
        ids.sort(key=lambda ident:str(self.omm[ident].get("OBJECT_NAME",ident)).casefold())
        self._catalog_filtered_ids=ids
        shown=ids[:350]
        self._loading_catalog=True
        try:
            self.catalog_table.setSortingEnabled(False)
            self.catalog_table.setRowCount(len(shown))
            for row,ident in enumerate(shown):
                obj=self.omm[ident]
                orb=orbital_characteristics(obj)
                info=operational_characteristics(load_transmitters(self.config.dir,int(ident)))
                cols=[orb["name"],ident,
                      f"{orb['inclination_deg']:.1f}°" if orb["inclination_deg"] is not None else "—",
                      f"{orb['period_min']:.1f} min" if orb["period_min"] is not None else "—",
                      ", ".join(info["modes"]) or "—",
                      ", ".join(f"{n:.3f}" for n in info["downlinks_mhz"][:3]) or "—",
                      info["status"]]
                in_use=self.in_use_text(ident)
                if in_use:cols[6]=f"{in_use} · {info['status']}" if info["status"] else in_use
                for column,value in enumerate(cols):
                    cell=QTableWidgetItem(str(value))
                    cell.setFlags(cell.flags()&~Qt.ItemIsEditable)
                    cell.setData(Qt.UserRole,ident)
                    if ident in checked:
                        cell.setBackground(QBrush(QColor("#ffe36a")))
                        cell.setForeground(QBrush(QColor("#111111")))
                    if in_use and column in (0,6):   # v1.10.3: marca verde de "em uso" (AMSAT, 30 d)
                        cell.setForeground(QBrush(QColor("#0b6b2b" if ident in checked else "#4be08a")))
                        cell.setToolTip(self.in_use_tooltip(ident))
                    self.catalog_table.setItem(row,column,cell)
            self.catalog_table.setSortingEnabled(True)
            if previous_id is not None:
                for row in range(self.catalog_table.rowCount()):
                    item=self.catalog_table.item(row,0)
                    if item is not None and str(item.data(Qt.UserRole))==previous_id:
                        self.catalog_table.selectRow(row)
                        break
        finally:
            self._loading_catalog=False
        self.catalog_note.setText(
            f"Exibindo {len(shown)} de {len(ids)} resultados · "
            f"{len(self.omm)} órbitas em cache · {len(checked)} selecionados. "
            "Pesquise por nome, NORAD ou apelido para refinar.")

    def queue_catalog_single_click(self,row,col):
        """Delay a single click so a double click does not toggle twice."""
        if self._loading_catalog or time.monotonic()<self.catalog_ignore_clicks_until:return
        item=self.catalog_table.item(row,0)
        if item is None:return
        self.catalog_click_norad=str(item.data(Qt.UserRole))
        self.catalog_click_timer.start(QApplication.doubleClickInterval()+40)

    def commit_catalog_single_click(self):
        ident=self.catalog_click_norad
        self.catalog_click_norad=None
        if ident:self.toggle_catalog_favorite(ident)

    def toggle_catalog_satellite_selection(self,row,col):
        """Compatible single-row action for programmatic use."""
        item=self.catalog_table.item(row,0)
        if item is not None:self.toggle_catalog_favorite(str(item.data(Qt.UserRole)))

    def toggle_catalog_favorite(self,ident):
        """Persist favorite state; repaint the row, stay on Satélites."""
        if self._loading_catalog or ident not in self.omm:return
        enabled=set(self.enabled_satellite_ids())
        updated,_=change_selection(self.omm,[ident],enabled,ident not in enabled,True)
        self.config.values["satellite_selection"]=updated
        self.config.save()
        selected=ident in updated
        for row in range(self.catalog_table.rowCount()):
            item=self.catalog_table.item(row,0)
            if item is None or str(item.data(Qt.UserRole))!=ident:continue
            for col in range(self.catalog_table.columnCount()):
                cell=self.catalog_table.item(row,col)
                if cell is not None:
                    cell.setBackground(QBrush(QColor("#ffe36a" if selected else "#0b1b2e")))
                    cell.setForeground(QBrush(QColor("#111111" if selected else "#e8edf5")))
            break
        self.refresh_tracked_table()
        self.filter_sats(self.search.text())
        self.refresh_passes()
        self.catalog_progress.setText(
            f"NORAD {ident}: {'favorito marcado' if selected else 'favorito desmarcado'} · "
            f"{len(updated)} de {len(self.omm)} satélites selecionados")

    def select_catalog_satellite(self,row,col):
        """Double click toggles the favorite; never navigates to Operação."""
        self.catalog_ignore_clicks_until=time.monotonic()+0.45
        self.catalog_click_timer.stop()
        self.catalog_click_norad=None
        item=self.catalog_table.item(row,0)
        if item is not None:self.toggle_catalog_favorite(str(item.data(Qt.UserRole)))

    def filter_sats(self,text):
        selected=self.sat_combo.currentData() or self.config.values.get('selected_norad')
        self.sat_combo.blockSignals(True)
        self.sat_combo.clear()
        search=text.casefold().strip()
        enabled=set(self.enabled_satellite_ids())
        only_in_use=self.in_use_filter_active("sat_in_use")
        sat_modes=self.mode_filter("sat_mode_actions")
        for ident,o in sorted(self.omm.items(),key=lambda item:item[1].get('OBJECT_NAME','')):
            if ident not in enabled:continue
            # v1.10.3: o satélite em operação continua na lista mesmo sem confirmação de uso
            if only_in_use and ident!=str(selected) and not self.satellite_in_use(ident):continue
            # v1.10.4: o satélite em operação também não some pelo filtro de modo
            if sat_modes and ident!=str(selected) and not sat_modes.intersection(self.satellite_modes(ident)):continue
            name=o.get('OBJECT_NAME',ident)
            if normalized_satellite_search(search) in satellite_search_text(ident,o):
                self.sat_combo.addItem(f"{name}  ·  {ident}"+("  ·  ●" if self.satellite_in_use(ident) else ""),ident)
        if selected:
            idx=self.sat_combo.findData(str(selected))
            if idx>=0:self.sat_combo.setCurrentIndex(idx)
        self.sat_combo.blockSignals(False)
        if hasattr(self,"sat_list"):
            self.sat_list.blockSignals(True)
            self.sat_list.setRowCount(self.sat_combo.count())
            for row_index in range(self.sat_combo.count()):
                ident=str(self.sat_combo.itemData(row_index))
                sat_obj=self.omm.get(ident,{})
                name=str(sat_obj.get("OBJECT_NAME",ident))
                in_use=self.in_use_text(ident)
                item=QTableWidgetItem(name[:28]+"\nNORAD "+ident+(f" · ● {in_use}" if in_use else ""))
                item.setData(Qt.UserRole,ident)
                if in_use:
                    item.setForeground(QBrush(QColor("#4be08a")))
                    item.setToolTip(self.in_use_tooltip(ident))
                mode=self.suggested_mode_text(ident)
                self.sat_list.setItem(row_index,0,item)
                self.sat_list.setItem(row_index,1,QTableWidgetItem(mode))
                self.sat_list.setRowHeight(row_index,46)
            self.sat_list.blockSignals(False)
        self.choose_satellite()

    def select_list_satellite(self,row,column):
        if 0 <= row < self.sat_combo.count():
            self.sat_combo.setCurrentIndex(row)
            self.arm_cat_tracking()  # table click is an explicit operator selection

    def choose_satellite(self):
        ident=self.sat_combo.currentData()
        if hasattr(self,"amsat_status"):
            QTimer.singleShot(0,self.update_amsat_status)
        swapped=bool(self.config.values.get("main_sub_swapped",{}).get(str(ident or ""),False))
        self.radio.main_downlink_expected=not swapped
        if hasattr(self,"lcd"):
            self.lcd.set_state(swapped=swapped)
        if ident and str(ident) in self.omm:
            self.request_satinfo(str(ident),self.omm[str(ident)].get("OBJECT_NAME",str(ident)))
        if ident==self._active_satellite_id and self.sat is not None:
            return  # The same satellite must not interrupt CAT.
        self.last_freqs=(None,None)
        self.cat_autotune_requested_generation=-1
        self.cat_retry_after=0.0
        self.cat_consecutive_failures=0
        self.cat_last_requested=(None,None)
        self._mode_catalog_sat_id=None
        if self.aos_alarm_dialog is not None:
            self.aos_alarm_dialog.close()
            self.aos_alarm_dialog=None
            self.aos_alarm_target=None
        self.cat_selection_generation+=1
        self._active_satellite_id=ident
        if hasattr(self,"sat_list") and self.sat_combo.currentIndex()>=0 and self.sat_list.rowCount():
            self.sat_list.selectRow(self.sat_combo.currentIndex())
        if not ident or ident not in self.omm:
            self.sat=None;self.sat_detail.setText("Nenhum satélite selecionado");return
        item=self.omm[ident]
        try:
            self.sat=make_satellite(item,self.ts)
        except Exception as exc:
            self.log(f"Erro OMM {ident}: {exc}")
            self.sat=None;return
        self.track_cache_key=None
        self.config.values['selected_norad']=ident
        self.config.save()
        age=(now_utc()-self.sat.epoch.utc_datetime().replace(tzinfo=timezone.utc)).total_seconds()/86400
        self.photo.setHtml(photo_html(None))
        photo_name=str(item.get("OBJECT_NAME",ident))
        self.background('photo:'+str(ident),lambda:find_photo(self.config.dir,photo_name,ident))
        self.sat_detail.setText(
            characteristics_text(item,load_transmitters(self.config.dir,int(ident))) +
            f"\nÉpoca {'TLE' if item.get('TLE_LINE1') else 'OMM'}: {self.sat.epoch.utc_strftime('%d/%m/%Y %H:%M UTC')} ({age:+.1f} d)")
        self.options=[]
        self.choose_cached_modes(int(ident))
        self.refresh_modes(force=False)
        self.update_map()
        self.preview_doppler()
        self.refresh_passes()
        self.update_next_indicator()

    def refresh_modes(self,force=False):
        ident=self.sat_combo.currentData()
        if not ident:return
        hours=age_hours(self.config.dir,f"tx_{ident}.json")
        if force or hours is None or hours>24:
            self.background('tx:'+str(ident),lambda:refresh_transmitters(self.config.dir,int(ident)))

    def choose_cached_modes(self,ident):
        # The API might list telemetry/obsolete entries before FM voice.
        # Preserve explicitly selected mode on background catalog refresh.
        old_choice=self.mode_combo.currentData() if self._mode_catalog_sat_id==str(ident) else None
        old_uuid=(self.options[old_choice].get("uuid")
                  if isinstance(old_choice,int) and 0<=old_choice<len(self.options)
                  else None)
        manual_was_selected=(old_choice==-1 and bool(self.options))
        self._mode_catalog_sat_id=str(ident)
        self.options=prioritized_transponders(ident,
                transponder_options(load_transmitters(self.config.dir,ident)))
        self.mode_combo.blockSignals(True);self.mode_combo.clear()
        self.mode_combo.addItem("Manual (frequências customizadas)",-1)
        for i, opt in enumerate(self.options):
            info='RX apenas' if opt['receive_only'] else 'RX/TX'
            self.mode_combo.addItem(f"{opt['name'][:43]} · {opt['mode']} · {info}",i)
        index=1 if self.options else 0
        if manual_was_selected:
            index=0
        elif old_uuid:
            for pos,item in enumerate(self.options,1):
                if item.get("uuid")==old_uuid:
                    index=pos
                    break
        self.mode_combo.setCurrentIndex(index)
        self.mode_combo.blockSignals(False)
        self.choose_mode()
        self.refresh_satellite_table()

    def choose_mode(self):
        self.last_freqs=(None,None)
        self.cat_autotune_requested_generation=-1
        self.cat_retry_after=0.0
        self.cat_consecutive_failures=0
        i=self.mode_combo.currentData()
        if not isinstance(i,int) or i<0 or i>=len(self.options):
            self.mode_note.setText("Modo manual: confira cada frequência e modo antes de usar.")
            self.preview_doppler()
            self.cat_selection_generation+=1
            if self.cat_tracking_armed:
                self.auto_tune_selected_satellite()
            return
        opt=self.options[i]
        low,high=opt['downlink'],opt['downlink_high']
        center=round((low+high)/2)
        self.down_edit.setText(f"{center/1e6:.6f}")
        if opt['uplink'] is not None:
            ul=paired_linear_uplink(center,low,high,opt['uplink'],opt['uplink_high'],opt['inverted']) if (high>low and opt['uplink_high']>opt['uplink']) else opt['uplink']
            self.up_edit.setText(f"{ul/1e6:.6f}")
        else:self.up_edit.clear()
        mode=opt['mode'].replace('FMN','FM').replace('AFSK','FM')
        if mode in ('USB','LSB','FM','CW','AM','FSK'):
            self.rx_mode.setCurrentText(mode)
            self.tx_mode.setCurrentText('LSB' if mode=='USB' and opt['inverted'] else 'USB' if mode=='LSB' and opt['inverted'] else mode)
        source=opt.get("source","SatNOGS")
        self.mode_note.setText(f"{source} · {'Inversor' if opt['inverted'] else 'Não inversor'} · {'somente recepção (sem TX CAT)' if opt['receive_only'] else 'uplink/downlink'} · confira a situação operacional do satélite")
        self.preview_doppler()
        self.cat_selection_generation+=1
        if self.cat_tracking_armed:
            self.auto_tune_selected_satellite()

    def on_cat_operator_changed(self,*args):
        """Explicit changes to RX mode/frequency must immediately rearm Auto CAT."""
        if not self.config.values.get("cat_auto_select",False):
            return
        if not self.radio.connected or not self.sat:
            return
        self.cat_selection_generation+=1
        self.arm_cat_tracking()

    def arm_cat_tracking(self,*args):
        """Called only for an explicit user selection, not session restoration."""
        if not self.config.values.get("cat_auto_select",True):
            self.cat_tune_status.setText("Auto CAT desativado pelo operador")
            return
        self.cat_tracking_armed=True
        self.last_freqs=(None,None)
        self.cat_autotune_requested_generation=-1
        self.cat_retry_after=0.0
        self.cat_consecutive_failures=0
        self.last_tracking_write=0.0
        self.cat_tune_status.setText("Auto CAT online · sintonizando seleção e acompanhando em tempo real…")
        self.auto_tune_selected_satellite()

    def save_complete_logs(self):
        """Export retained CAT and SAT logs to an operator-chosen local ZIP."""
        suggested="PT2VHF-Sat-Tool-LOGs-"+datetime.now().strftime("%Y-%m-%d_%H-%M-%S")+".zip"
        path,_=QFileDialog.getSaveFileName(self,"Baixar log completo",
                        str(Path.home()/suggested),"Arquivo ZIP (*.zip)")
        if not path:return
        self.export_logs.setEnabled(False)
        self.log("Exportação local solicitada: "+str(path))
        visible=self.log_view.toPlainText()
        self.background("logs-export",lambda:self.journal.export(
            Path(path),visible_log=visible,diagnostics_dir=diagnostic_dir(),version=__version__))

    def is_safe_crossband(self,ul,dl):
        """Validate the selected CAT channel rather than an assumed band pair."""
        return cat_pair_diagnostic(ul,dl)[0]

    def selected_cat_pair_info(self,ul,dl):
        """Detailed evidence for CAT block, without writing any PTT commands."""
        safe,reason=cat_pair_diagnostic(ul,dl)
        norad=str(self.sat_combo.currentData() or "não selecionado")
        selection=self.mode_combo.currentText()
        rx="—" if dl is None else f"{dl/1e6:.6f}"
        tx="—" if ul is None else f"{ul/1e6:.6f}"
        if not safe:
            self.log(f"CAT PERFIL BLOQUEADO: NORAD={norad}; transponder={selection}; "
                     f"RX={rx} MHz; TX={tx} MHz; avaliação={reason}")
        hint=(" Para SO-50, selecione 'SO-50 · repetidor FM V/U (AMSAT)' "
              "e confira RX 436,795 / TX 145,850 MHz.") if norad=="27607" else ""
        return safe,(f"{reason}. NORAD {norad} · transponder: {selection} · "
                     f"RX {rx} MHz / TX {tx} MHz."+hint)

    def cat_tracking_gate(self,reason):
        """Journal only transitions/repeated diagnostics every 20 seconds."""
        moment=time.monotonic()
        if reason!=self.cat_last_gate or moment-self.cat_last_gate_time>=20.0:
            self.cat_last_gate=reason
            self.cat_last_gate_time=moment
            self.log("Auto CAT ciclo · "+reason)

    def _track_rx_only(self,note=None):
        """Somente RX (v1.6.0): acompanha só o downlink pelo CAT; nunca escreve uplink nem PTT."""
        try:
            from .operations import frequency_prediction
            _,dl=self.nominal_hz()
            dl=int(frequency_prediction({"downlink_hz":dl,"uplink_hz":None},self.last_pos["radial_m_s"])["rx_hz"])
            threshold=max(1,int(self.threshold.value()))
            last=self.last_freqs[1] if self.last_freqs else None
            observed=self.radio.state.downlink
            if (last is not None and abs(dl-last)<threshold and observed is not None and abs(dl-observed)<threshold):
                if callable(note):note("Doppler RX dentro do limiar")
                return False
            generation=self.cat_selection_generation
            self.last_tracking_write=time.monotonic()
            started=self.last_tracking_write
            def task():
                if generation!=self.cat_selection_generation or not self.radio.connected:
                    return generation,None,None,None,0.0
                return generation,self.radio.set_rx_only(dl),None,dl,time.monotonic()-started
            self.background("cat-track",task)
            return True
        except Exception as exc:
            self.cat_tune_status.setText("CAT (somente RX) aguardando: "+str(exc))
            return False

    def toggle_cat_details(self,shown):
        self.cat_details_box.setVisible(bool(shown))
        self.cat_details_toggle.setText("Detalhes CAT ▾" if shown else "Detalhes CAT ▸")
        self.config.values["cat_details_visible"]=bool(shown)
        self.config.save()

    def show_cat_port_error(self,message):
        """v1.7.1: falha de porta CAT com causa clara, orientação e atalho para Configurações → Rádio."""
        from .cat import port_error_text
        title,advice=port_error_text(message,str(self.config.values.get("port","") or ""))
        box=QMessageBox(QMessageBox.Warning,title,f"{title}.\n\n{advice}\n\nDetalhe técnico: {message[:300]}",parent=self)
        settings=box.addButton("Abrir Configurações → Rádio",QMessageBox.AcceptRole)
        box.addButton(QMessageBox.Close)
        box.exec() if hasattr(box,"exec") else box.exec_()
        if box.clickedButton() is settings:
            self.open_settings("Rádio")

    def open_settings(self,page="Rádio"):
        """Abre Configurações direto na aba pedida (Apresentação, Estação, Rádio, Rotores, Geral)."""
        page={"Rotor":"Rotores","Apresentação":"Aparência"}.get(page,page)  # nomes até a v1.7.0
        self.tabs.setCurrentIndex(2)
        widget=getattr(self,"settings_pages",{}).get(page)
        if widget is not None:
            self.settings_tabs.setCurrentWidget(widget)

    def build_presentation_settings(self,layout):
        """v1.7.1: aba Aparência — tema do programa + display (tipo, fonte, cores e prévia ao vivo)."""
        from .lcd import LcdDisplay, MODELS, FONTS, THEMES
        self.build_theme_settings(layout)
        box,bv=group("DISPLAY DE RÁDIO")
        grid=QGridLayout();grid.setColumnStretch(1,1)
        self.display_model=QComboBox()
        for code,name in MODELS.items():
            self.display_model.addItem(name,code)
        self.display_font=QComboBox()
        for code,name in FONTS.items():
            self.display_font.addItem(name,code)
        self.display_theme=QComboBox()
        from .lcd import THEME_ORDER
        for name in THEME_ORDER:
            self.display_theme.addItem(name.capitalize(),name)
        for row,(txt,widget) in enumerate((("Tipo de display",self.display_model),
                                           ("Fonte (matriz de pontos)",self.display_font),
                                           ("Cor",self.display_theme))):
            grid.addWidget(label(txt),row,0);grid.addWidget(widget,row,1)
        # v1.9.2: moldura de rádio realista; a etiqueta é texto livre do operador (sem logotipos de fabricantes)
        self.display_bezel=QCheckBox("Moldura de rádio (painel realista)")
        self.display_bezel.setToolTip("Desenha o display dentro de um painel de rádio com teclas, LEDs e botões")
        self.display_label=QLineEdit();self.display_label.setMaxLength(24)
        self.display_label.setPlaceholderText("ex.: PT2VHF")
        self.display_sublabel=QLineEdit();self.display_sublabel.setMaxLength(40)
        self.display_sublabel.setPlaceholderText("ex.: 144 / 440 MHz · SATELLITE")
        for w in (self.display_label,self.display_sublabel):
            w.setMaximumWidth(260)
        base=grid.rowCount()
        grid.addWidget(self.display_bezel,base,0,1,2)
        for i,(txt,widget) in enumerate((("Etiqueta da moldura",self.display_label),("Subtítulo da moldura",self.display_sublabel))):
            grid.addWidget(label(txt),base+1+i,0);grid.addWidget(widget,base+1+i,1)
        c=self.config.values
        self.display_bezel.setChecked(bool(c.get("display_bezel",False)))
        self.display_label.setText(str(c.get("display_label","") or ""))
        self.display_sublabel.setText(str(c.get("display_sublabel","") or ""))
        self.display_bezel.toggled.connect(self.change_display_settings)
        self.display_label.textChanged.connect(self.change_display_settings)
        self.display_sublabel.textChanged.connect(self.change_display_settings)
        bv.addLayout(grid)
        self.display_preview=LcdDisplay()
        self.display_preview.setMinimumHeight(132)
        self.display_preview.set_state(rx_hz=436_795_120,tx_hz=145_850_340,rx_mode="FM",tx_mode="FM",signal=18,
                                       power_w=25,swr=1.2,sat_on=True,link="CAT",auto=True,doppler_hz=-6800,
                                       visible=True,elevation=38,los_s=342)
        bv.addWidget(label("Prévia (dados de exemplo):"))
        bv.addWidget(self.display_preview)
        bv.addWidget(label("A troca vale na hora, sem reiniciar. As teclas A/B e RX ONLY funcionam em todos os modelos."))
        for combo,key,default in ((self.display_model,"display_model","matriz"),
                                  (self.display_font,"display_font","normal"),
                                  (self.display_theme,"lcd_theme","âmbar")):
            idx=combo.findData(str(self.config.values.get(key,default)))
            combo.setCurrentIndex(max(0,idx))
            combo.currentIndexChanged.connect(self.change_display_settings)
        layout.addWidget(box)
        self.change_display_settings(save=False)

    def build_theme_settings(self,layout):
        """Tema do programa: pronto + ajustes finos, prévia ao vivo (aplica na hora) e Restaurar padrão."""
        from .appearance import PRESETS, ACCENT_HUES, DEFAULTS
        box,bv=group("TEMA DO PROGRAMA")
        grid=QGridLayout()
        c=self.config.values
        self.theme_preset=QComboBox()
        for code,name in PRESETS.items():
            self.theme_preset.addItem(name,code)
        self.theme_accent=QComboBox()
        for name,hue in ACCENT_HUES.items():
            self.theme_accent.addItem(name,hue)
        def spin(lo,hi,suffix):
            w=QDoubleSpinBox();w.setRange(lo,hi);w.setDecimals(0);w.setSingleStep(5 if hi>50 else 1);w.setSuffix(suffix);return w
        self.theme_brightness=spin(50,150," %");self.theme_contrast=spin(50,160," %")
        self.theme_saturation=spin(0,150," %");self.theme_font=spin(9,18," px")
        from . import ui_scale
        self.ui_scale_combo=QComboBox()
        for value,name in ui_scale.CHOICES:
            self.ui_scale_combo.addItem(name,value)
        current=c.get("ui_scale","auto")
        idx=next((i for i in range(self.ui_scale_combo.count())
                  if str(self.ui_scale_combo.itemData(i))==str(current)),0)
        self.ui_scale_combo.setCurrentIndex(idx)
        self.ui_scale_combo.setToolTip("Reduz o programa inteiro na mesma proporção para caber em telas baixas sem rolar. "
                                       "Automática: pela altura da tela, nunca abaixo de 80 %. Vale ao reabrir o programa.")
        self.ui_scale_combo.currentIndexChanged.connect(self.change_ui_scale)
        self.theme_follow_display=QCheckBox("Display acompanha o brilho")
        self.theme_follow_map=QCheckBox("Mapa acompanha o brilho")
        rows=(("Tema",self.theme_preset),("Cor de destaque",self.theme_accent),("Brilho",self.theme_brightness),
              ("Contraste",self.theme_contrast),("Saturação",self.theme_saturation),("Tamanho da fonte",self.theme_font),
              ("Escala da interface",self.ui_scale_combo))
        for i,(txt,w) in enumerate(rows):
            grid.addWidget(label(txt),i,0);grid.addWidget(w,i,1)
        bv.addLayout(grid)
        follow=QHBoxLayout();follow.addWidget(self.theme_follow_display);follow.addWidget(self.theme_follow_map)
        self.theme_reset=QPushButton("Restaurar padrão")
        follow.addWidget(self.theme_reset)
        bv.addLayout(follow)
        self.theme_status=label("")
        self.theme_status.setStyleSheet("font-size:11px")
        bv.addWidget(self.theme_status)
        layout.addWidget(box)
        self.load_theme_controls()
        for w in (self.theme_preset,self.theme_accent):
            w.currentIndexChanged.connect(self.change_theme)
        for w in (self.theme_brightness,self.theme_contrast,self.theme_saturation,self.theme_font):
            w.valueChanged.connect(self.change_theme)
        for w in (self.theme_follow_display,self.theme_follow_map):
            w.toggled.connect(self.change_theme)
        self.theme_reset.clicked.connect(self.reset_theme)

    def change_ui_scale(self,*_):
        from . import ui_scale
        value=self.ui_scale_combo.currentData()
        self.config.values["ui_scale"]=value
        if value!="auto":
            self.config.values["ui_scale_learned"]={}
        self.config.save()
        self.theme_status.setText(f"Escala da interface: {self.ui_scale_combo.currentText()} (agora "
                                  f"{ui_scale.current_scale()*100:.0f} %). Vale ao reabrir o programa.")

    def theme_options(self):
        from .appearance import DEFAULTS
        return {k:self.config.values.get(k,v) for k,v in DEFAULTS.items()}

    def load_theme_controls(self):
        o=self.theme_options()
        widgets=(self.theme_preset,self.theme_accent,self.theme_brightness,self.theme_contrast,self.theme_saturation,
                 self.theme_font,self.theme_follow_display,self.theme_follow_map)
        for w in widgets:w.blockSignals(True)
        self.theme_preset.setCurrentIndex(max(0,self.theme_preset.findData(o["theme_preset"])))
        self.theme_accent.setCurrentIndex(max(0,self.theme_accent.findData(int(o["theme_accent_hue"]))))
        self.theme_brightness.setValue(o["theme_brightness"]);self.theme_contrast.setValue(o["theme_contrast"])
        self.theme_saturation.setValue(o["theme_saturation"]);self.theme_font.setValue(o["theme_font_px"])
        self.theme_follow_display.setChecked(bool(o["theme_follow_display"]))
        self.theme_follow_map.setChecked(bool(o["theme_follow_map"]))
        for w in widgets:w.blockSignals(False)

    def change_theme(self,*_):
        self.config.values.update(
            theme_preset=self.theme_preset.currentData() or "escuro",
            theme_accent_hue=int(self.theme_accent.currentData() if self.theme_accent.currentData() is not None else -1),
            theme_brightness=int(self.theme_brightness.value()),theme_contrast=int(self.theme_contrast.value()),
            theme_saturation=int(self.theme_saturation.value()),theme_font_px=int(self.theme_font.value()),
            theme_follow_display=self.theme_follow_display.isChecked(),theme_follow_map=self.theme_follow_map.isChecked())
        self.config.save()
        self.apply_appearance()

    def reset_theme(self):
        from .appearance import DEFAULTS
        self.config.values.update(DEFAULTS)
        self.config.save()
        self.load_theme_controls()
        self.apply_appearance()

    def apply_appearance(self):
        """Gera a folha de estilo do tema e aplica na hora em toda a janela, painéis, janelas destacadas e diálogos."""
        QTimer.singleShot(0,self.align_top_controls)   # v1.8.0: fonte nova → botões do topo e medidor na mesma altura
        from .appearance import transform_qss, text_contrast, display_dim
        o=self.theme_options()
        app=QApplication.instance()
        if app is not None:
            app.setStyleSheet(transform_qss(STYLE,o))
            identity=o==THEME_DEFAULTS
            for w in app.allWidgets():
                original=w.property("pt2vhf_qss")
                if original is None:
                    current=w.styleSheet()
                    if not current:
                        continue
                    w.setProperty("pt2vhf_qss",current)
                    original=current
                w.setStyleSheet(original if identity else transform_qss(original,o))
        ratio=text_contrast(o)
        if hasattr(self,"theme_status"):
            ok=ratio>=4.5
            self.theme_status.setText(f"Contraste do texto: {ratio:.1f}:1 · "+("OK (WCAG AA)" if ok else
                                      "abaixo de 4,5:1 — texto pode ficar ilegível; reduza o brilho/ajuste o contraste"))
            from .appearance import transform
            self.theme_status.setProperty("pt2vhf_qss",None)
            self.theme_status.setStyleSheet("font-size:11px;font-weight:700;color:"+
                                            (transform("#2fae5f" if o["theme_preset"]=="claro" else "#5af08a",o) if ok else "#d93030"))
        dim=display_dim(o)
        for lcd in (getattr(self,"lcd",None),getattr(self,"display_preview",None)):
            if lcd is not None:
                lcd.set_dim(dim if o["theme_follow_display"] else 1.0)
        try:
            self.map.page().runJavaScript("document.documentElement.style.filter="+
                                          json.dumps(f"brightness({dim:.2f})" if o["theme_follow_map"] else "none"))
        except Exception:
            pass

    def change_display_settings(self,*_,save=True):
        model=self.display_model.currentData() or "matriz"
        font=self.display_font.currentData() or "normal"
        theme=self.display_theme.currentData() or "âmbar"
        bezel=self.display_bezel.isChecked()
        tag=self.display_label.text().strip();sub=self.display_sublabel.text().strip()
        self.display_font.setEnabled(model=="matriz")
        for w in (self.display_label,self.display_sublabel):
            w.setEnabled(bezel)
        for widget in (getattr(self,"lcd",None),getattr(self,"display_preview",None)):
            if widget is not None:
                widget.set_model(model);widget.set_font_style(font);widget.set_theme(theme)
                widget.set_bezel(bezel,tag,sub)
        if getattr(self,"display_preview",None) is not None:
            self.display_preview.setMinimumHeight(self.display_preview.docked_heights()[0])
            self.display_preview.setMaximumHeight(16777215)
        if save:
            self.config.values.update(display_model=model,display_font=font,lcd_theme=theme,
                                      display_bezel=bezel,display_label=tag,display_sublabel=sub)
            self.config.save()

    def toggle_display_detached(self):
        """Destaca o display numa janela própria (outro monitor) ou o devolve à aba Operação."""
        from .display_window import DisplayWindow, MAX_HEIGHT_DOCKED
        if self.display_window is None:
            self.display_window=DisplayWindow(self.lcd,self.config,self._dock_display)
            self.display_placeholder.setVisible(True)
            if self.config.values.get("display_window_fullscreen",False):
                self.display_window.showFullScreen()
            else:
                self.display_window.show()
            self.config.values["display_detached"]=True
            self.config.save()
            self.log("Display destacado em janela própria (F11 tela cheia; fechar a janela devolve o display)")
        else:
            self.display_window.close()

    def _dock_display(self):
        window,self.display_window=self.display_window,None
        self.lcd.detached=False
        lo,hi=self.lcd.docked_heights()
        self.lcd.setMinimumHeight(lo)
        self.lcd.setMaximumHeight(hi)
        self.display_cards.insertWidget(0,self.lcd,1)
        self.lcd.show()
        self.display_placeholder.setVisible(False)
        if not getattr(self,"_closing_app",False):
            self.config.values["display_detached"]=False
            self.config.save()

    def set_display_choice(self,model=None,theme=None):
        """Escolhe modelo/cor do display pelas mesmas caixas de Apresentação (salva e aplica na hora)."""
        for combo,value in ((self.display_model,model),(self.display_theme,theme)):
            if value is not None:
                index=combo.findData(value)
                if index>=0:
                    combo.setCurrentIndex(index)

    def display_scope_tune(self,frac):
        """Clique no escopo do display: mesma regra do clique no waterfall do painel SDR."""
        wf=getattr(getattr(self,"sdr_panel",None),"waterfall",None)
        if wf is None or not self.lcd.state.scope:
            return
        wf.on_click((float(frac)-0.5)*2*wf.span_hz)

    def cycle_display(self,what):
        """Teclas TIPO (modelo) e LUZ (cor do backlight) do display: passam para o próximo item."""
        from .lcd import MODELS, next_in
        if what=="model":
            self.set_display_choice(model=next_in(MODELS,self.display_model.currentData()))
            self.log("Display: "+self.display_model.currentText())
        else:
            from .lcd import themes_for
            model=self.display_model.currentData()
            self.set_display_choice(theme=next_in(themes_for(model),self.display_theme.currentData()))
            self.log("Display: backlight "+self.display_theme.currentText())

    def toggle_rx_only(self):
        enabled=not bool(self.config.values.get("rx_only",False))
        self.config.values["rx_only"]=enabled
        self.config.save()
        self.last_freqs=(None,None)
        self.cat_selection_generation+=1
        self.lcd.set_state(rx_only=enabled)
        self.log("Modo Somente RX "+("ligado: nenhum uplink/TX é calculado ou enviado" if enabled else "desligado"))
        self.preview_doppler()
        if self.cat_tracking_armed:
            self.auto_tune_selected_satellite()

    def toggle_main_sub(self):
        """Botão A/B do display: inverte MAIN↔SUB (TX/RX) no TS-2000 (SA P3), com confirmação."""
        ident=str(self.sat_combo.currentData() or "")
        swaps=self.config.values.setdefault("main_sub_swapped",{})
        target=not bool(swaps.get(ident,False))
        if not self.config.values.get("main_sub_confirmed",False):
            if QMessageBox.question(self,"Inverter MAIN↔SUB",
                "Trocar os papéis das bandas do TS-2000: "+("MAIN transmite e SUB recebe" if target else
                "MAIN recebe e SUB transmite")+"?\n\nSó com SAT ligado e fora de transmissão; o programa confere "
                "pela leitura SA/FA/FB e nunca aciona PTT. A escolha fica salva para este satélite.")!=QMessageBox.Yes:
                return
            self.config.values["main_sub_confirmed"]=True
        if not self.radio.connected:
            swaps[ident]=target;self.config.save()
            self.radio.main_downlink_expected=not target
            self.lcd.set_state(swapped=target)
            self.cat_tune_status.setText("A/B: "+("MAIN TX / SUB RX" if target else "MAIN RX / SUB TX")+
                                         " salvo para este satélite · aplicado ao conectar o TS-2000")
            self.log("MAIN↔SUB salvo para este satélite; será aplicado ao conectar o TS-2000")
            return
        if "cat-swap" in self.pending_jobs:
            self.cat_tune_status.setText("A/B: inversão MAIN↔SUB em andamento…")
            return
        if bool((self.radio.state.extras or {}).get("if",{}).get("tx")):
            QMessageBox.information(self,"Inverter MAIN↔SUB","O rádio está transmitindo. Solte o PTT e clique A/B de novo.")
            return
        self.cat_tune_status.setText("A/B: pedindo ao TS-2000 "+("MAIN TX / SUB RX" if target else "MAIN RX / SUB TX")+"…")
        def task():
            return self.radio.set_orientation(main_downlink=not target),ident,target
        self.background("cat-swap",task)

    def track_cat_frequencies(self,now):
        """Prioritize changed Doppler frequencies over optional CAT telemetry."""
        note=getattr(self,"cat_tracking_gate",None)
        if not self.cat_tracking_armed or not self.config.values.get("cat_auto_select",True):
            if callable(note):note("desabilitado")
            return False
        rx_only=bool(self.config.values.get("rx_only",False))
        if not self.radio.connected or (not self.radio.state.sat and not rx_only):
            if callable(note):note("desconectado ou SAT OFF")
            self.cat_tune_status.setText("CAT: rastreamento pausado · desconectado ou SAT OFF")
            return False
        if not self.sat or not self.last_pos or not self.omm_fresh():
            if callable(note):note("aguardando satélite/posição/OMM válido")
            return False
        if (self.last_freqs==(None,None)
                and time.monotonic()>=self.cat_retry_after
                and self.down_edit.text().strip()
                and "cat-autotune" not in self.pending_jobs):
            # When a saved/updated catalog becomes ready, initiate once.
            if callable(note):note("sintonia inicial pendente")
            self.auto_tune_selected_satellite()
            return False
        if self.last_freqs==(None,None):
            if callable(note):note("aguardando primeira confirmação CAT/backoff")
            return False
        busy=tuple(k for k in ("cat-autotune","cat-track","cat-readback","cat-connect","cat-diagnostic")
                   if k in self.pending_jobs)
        if busy:
            if callable(note):note("worker pendente: "+",".join(busy))
            return False
        # Operator-enabled Auto CAT tracks Doppler regardless of elevation.
        # The initial preset must not succeed below the horizon while later
        # corrections are silently blocked by a legacy visibility preference.
        # Readback FA/FB remains authoritative for hardware confirmation.
        if time.monotonic()<getattr(self,"cat_retry_after",0.0):
            if callable(note):note("aguardando backoff de falha CAT")
            return False
        if time.monotonic()-self.last_tracking_write < max(0.25,float(
                self.interval.value())):
            if callable(note):note("aguardando intervalo de atualização CAT")
            return False
        if rx_only:
            return self._track_rx_only(note)
        try:
            ul,dl=self.corrected()
            safe,reason=self.selected_cat_pair_info(ul,dl)
            if not safe:
                self.cat_tracking_armed=False
                self.cat_tune_status.setText("CAT: acompanhamento bloqueado · "+reason)
                if callable(note):note("perfil CAT inseguro: "+reason)
                return False
            threshold=max(1,int(self.threshold.value()))
            # v1.3.11: 'last_freqs' is only what this program previously
            # requested. Real FA/FB may change by physical tuning, another
            # CAT client, or an incomplete CAT write. Reconcile against the
            # last *actual* SA/FA/FB readback as well, never just the request.
            last_request_delta=max(abs(ul-self.last_freqs[0]),
                                   abs(dl-self.last_freqs[1]))
            observed=self.radio.state
            observed_delta=(
                max(abs(ul-observed.uplink),abs(dl-observed.downlink))
                if observed.uplink is not None and observed.downlink is not None
                else None)
            if (last_request_delta<threshold
                    and observed_delta is not None and observed_delta<threshold):
                if callable(note):note("Doppler dentro do limiar: "+str(threshold)+" Hz")
                return False
            generation=self.cat_selection_generation
            self.last_tracking_write=time.monotonic()
            self.cat_last_requested=(ul,dl)
            started=self.last_tracking_write
            self.cat_tune_status.setText("Auto CAT · corrigindo Doppler no TS-2000…")
            self.log(f"Auto CAT Doppler · elevação {self.last_pos.get('elevation', float('nan')):+.1f}°"
                     f" · RX {dl} Hz · TX {ul} Hz · diferença CAT {observed_delta} Hz")
            def task():
                if generation!=self.cat_selection_generation or not self.radio.connected:
                    return generation,None,None,None,0.0
                state=self.radio.set_frequencies(ul,dl)
                return generation,state,ul,dl,time.monotonic()-started
            if callable(note):note("enviando novo setpoint Doppler FA/FB")
            self.cat_tracking_commands=getattr(self,"cat_tracking_commands",0)+1
            self.background("cat-track",task)
            return True
        except (ValueError,TypeError,KeyError) as exc:
            self.cat_tune_status.setText("CAT rastreio aguardando: "+str(exc))
            if callable(note):note("falha no cálculo Doppler: "+str(exc))
            return False

    def cat_live_tick(self):
        """High-priority CAT scheduler, independent of full GUI/map refresh.

        Update orbital Doppler even when the main map is rendering. One write
        worker at a time; the radio readback always determines SYNC status.
        """
        if (not self.cat_tracking_armed
                or not self.config.values.get("cat_auto_select",False)
                or not self.radio.connected or not self.sat):
            return
        try:
            now=now_utc()
            self.last_pos=position(self.sat,self.saved_station(),when=now,ts=self.ts)
            # Do not update Qt widgets at the 250 ms CAT scheduler cadence.
            moment=time.monotonic()
            if moment-getattr(self,"cat_last_preview_time",0.0)>=1.0:
                self.preview_doppler(pos=self.last_pos,when=now)
                self.cat_last_preview_time=moment
            if any(k in self.pending_jobs for k in
                   ("cat-readback","cat-autotune","cat-track","cat-connect","cat-diagnostic")):
                return
            # A fresh prediction that differs from FA/FB has priority over a
            # routine readback: the old readback-first path could delay writes.
            self.track_cat_frequencies(now)
            if "cat-track" in self.pending_jobs or "cat-autotune" in self.pending_jobs:
                return
            if (self.last_freqs!=(None,None)
                    and moment-max(getattr(self,"last_cat_readback_requested",0.0),
                                   self.last_cat_frequency_readback)>=1.0):
                self.last_cat_readback_requested=moment
                self.background("cat-readback",self.radio.poll_tracking)
        except Exception as exc:
            self.cat_sync_status.setText("CAT SYNC · previsão indisponível: "+str(exc)[:105])
            note=getattr(self,"cat_tracking_gate",None)
            if callable(note):note("exceção no ciclo CAT: "+str(exc)[:100])

    def update_cat_sync_status(self,state):
        """Compare current Doppler calculation with read FA/FB, not old TX intent."""
        if not hasattr(self,"pred_cat_status"):
            # Minimal test fixtures or older UI embedding may omit this label.
            self.pred_cat_status=self.cat_sync_status
        if not state.sat:
            message="CAT INATIVO · modo SAT OFF no TS-2000; Auto CAT não pode sintonizar"
            self.cat_sync_status.setText(message)
            self.pred_cat_status.setText(message)
            return
        if state.uplink is None or state.downlink is None:
            message="CAT SEM LEITURA · aguardando resposta FA/FB"
            self.cat_sync_status.setText(message)
            self.pred_cat_status.setText(message)
            return
        try:
            ul,dl=self.corrected()
        except (ValueError,TypeError,KeyError) as exc:
            message="CAT · frequência prevista indisponível: "+str(exc)
            self.cat_sync_status.setText(message)
            self.pred_cat_status.setText(message)
            return
        rx_delta=dl-state.downlink
        tx_delta=ul-state.uplink
        lag="—" if self.cat_last_roundtrip_ms is None else str(self.cat_last_roundtrip_ms)+" ms"
        threshold=max(1,int(self.threshold.value()))
        synced=max(abs(rx_delta),abs(tx_delta))<threshold
        # The status is specific to the *current* selected transponder, not
        # the last frequency that was sent or an old "sync" result.
        status=("SINCRONIZADO" if synced else "DIVERGENTE")
        age=time.monotonic()-getattr(self,"last_cat_frequency_readback",0.0)
        fresh=age<2.5
        if not fresh:
            status="AGUARDANDO READBACK FA/FB"
        summary=(
            f"CAT {status} · previsto menos rádio: RX {rx_delta:+d} Hz · "
            f"TX {tx_delta:+d} Hz")
        self.pred_cat_status.setText(summary)
        self.pred_cat_status.setStyleSheet(
            "font-size:12px;font-weight:700;color:"+
            ("#69e3bc" if synced and fresh else "#efc17b"))
        self.cat_sync_status.setText(
            summary+f" · FA {state.downlink/1e6:.6f} / FB {state.uplink/1e6:.6f} MHz "
            f"· último comando {lag}")


    def diagnose_cat(self):
        """Operator-initiated read-only TS-2000 serial CAT probe."""
        if not self.radio.connected:
            QMessageBox.warning(self,"Diagnóstico CAT","Rádio não conectado.")
            return
        if "cat-diagnostic" in self.pending_jobs:
            return
        self.cat_diagnose.setEnabled(False)
        self.cat_tune_status.setText("CAT: consultando somente ID / SA / FA / FB / FC / MD…")
        self.log("Diagnóstico CAT: início da leitura de ID, SA, FA, FB, FC e MD; sem comandos de escrita")
        self.background("cat-diagnostic",self.radio.read_diagnostics)

    def show_cat_diagnostic(self,diag):
        """Show exact protocol evidence without claiming hardware compatibility."""
        raw=diag["raw"]
        errors=diag["errors"]
        status=diag["sat"]
        freq=diag["frequency_hz"]
        parts=["TESTE CAT SOMENTE LEITURA · TS-2000",
               "Porta COM: "+self.ports.currentText().strip(),
               "Nenhuma alteração de frequência, modo SAT ou PTT foi enviada.",
               "",
               "RESPOSTAS BRUTAS:"]
        for command in ("ID","SA","FA","FB","FC","MD"):
            parts.append(command+"; → "+str(raw.get(command,"SEM RESPOSTA")))
        parts.append("")
        if status:
            parts.append("SAT: "+("ON" if status["sat"] else "OFF"))
            parts.append("Direção: "+("MAIN=RX/downlink · SUB=TX/uplink" if status["main_downlink"]
                                     else "MAIN=TX/uplink · SUB=RX/downlink (inverso)"))
            parts.append("Canal SAT: "+str(status["channel"]))
            parts.append("TRACE: "+("ON" if status["trace"] else "OFF"))
            if status["sat"] and not status["main_downlink"]:
                parts.append("ALERTA: SA P3=0; Auto CAT bloqueado por orientação inversa.")
        else:
            parts.append("SA não interpretável; conferir comunicação CAT.")
        if "FA" in freq:
            parts.append("FA real: "+self.radio_freq(freq["FA"]))
        if "FB" in freq:
            parts.append("FB · uplink SAT / VFO B: "+self.radio_freq(freq["FB"]))
        if "FC" in freq:
            parts.append("FC · VFO do sub-receptor (não é uplink SAT): "+self.radio_freq(freq["FC"]))
        parts.append("Modo MAIN: "+str(diag["main_mode"] or "indisponível"))
        if errors:
            parts.extend(["","ERROS DE LEITURA:"]+[k+": "+v for k,v in errors.items()])
        report="\n".join(parts)
        self.log("CAT diagnóstico resultado:\n"+report)
        self.cat_tune_status.setText(
            "CAT: diagnóstico com falhas · veja LOGs / CAT" if errors else
            ("CAT: SAT ON, orientação MAIN/SUB inversa · leia diagnóstico"
             if status.get("sat") and not status.get("main_downlink") else
             "CAT: leitura FA/FB/FC/MD concluída · veja LOGs / CAT"))
        QMessageBox.information(self,"Diagnóstico CAT · somente leitura",report)

    def auto_tune_selected_satellite(self,force=False):
        """Set the selected satellite frequency once, then track Doppler each second.

        Persisted Auto CAT preference authorizes writes only under SAT and safety gates.
        """
        if not force and not self.config.values.get("cat_auto_select",False):
            return False
        def blocked(reason):
            self.cat_tune_status.setText("CAT: "+reason)
            self.log("CAT não sintonizado: "+reason)
            if force:
                QMessageBox.warning(self,"Sintonia CAT indisponível",reason)
            return False
        if not self.radio.connected:
            return blocked("rádio desconectado")
        if not self.sat or not self.sat_combo.currentData():
            return blocked("selecione um satélite no menu superior")
        if not self.radio.state.sat and not self.config.values.get("rx_only",False):
            return blocked("SAT está OFF no TS-2000; ative em Configurações → Conexão CAT")
        if not self.omm_fresh():
            return blocked("OMM/TLE vencido; atualize elementos orbitais antes de sintonizar")
        if "cat-autotune" in self.pending_jobs:
            self.cat_tune_status.setText("CAT: nova seleção aguardando sintonia anterior…")
            return False
        if time.monotonic()<self.cat_retry_after:
            return False
        try:
            ul,dl=self.nominal_hz()
            safe,reason=self.selected_cat_pair_info(ul,dl)
            if not safe:
                return blocked("Perfil não sintonizado: "+reason)
            station=self.saved_station()
            pos=position(self.sat,station,ts=self.ts)
            if ul is not None:
                ul_new,dl_new=doppler_frequencies(ul,dl,pos["radial_m_s"])
            else:
                ul_new=None
                dl_new=frequency_prediction(
                    {"downlink_hz":dl,"uplink_hz":None},pos["radial_m_s"])["rx_hz"]
            mode=self.rx_mode.currentText()
            if mode not in ("FM","USB","LSB","CW","AM","FSK"):
                return blocked("modo RX não suportado pelo TS-2000")
            generation=self.cat_selection_generation
            self.cat_autotune_requested_generation=generation
            self.cat_tune_manual_request=bool(force)
            self.cat_tune_status.setText("CAT: sintonizando RX/TX e modo MAIN…")
            self.log(f"Auto CAT: solicitação NORAD {self.sat_combo.currentData()} "
                     f"RX {dl_new} TX {ul_new or 'somente RX'} MAIN {mode}")
            def task():
                if generation!=self.cat_selection_generation or not self.radio.connected:
                    return generation,None
                if self.config.values.get("rx_only",False):
                    return generation,self.radio.set_rx_only(dl_new,mode)
                return generation,self.radio.set_satellite_channel(dl_new,ul_new,mode)
            self.background("cat-autotune",task)
            return True
        except Exception as exc:
            return blocked(str(exc))

    def pair_linear(self):
        i=self.mode_combo.currentData()
        if not isinstance(i,int) or i<0 or i>=len(self.options):return
        opt=self.options[i]
        if opt['uplink'] is None or opt['downlink_high']<=opt['downlink'] or opt['uplink_high']<=opt['uplink']:return
        try:
            dl=round(float(self.down_edit.text().replace(',','.'))*1e6)
            ul=paired_linear_uplink(dl,opt['downlink'],opt['downlink_high'],opt['uplink'],opt['uplink_high'],opt['inverted'])
            self.up_edit.setText(f"{ul/1e6:.6f}")
            self.preview_doppler()
        except ValueError:pass

    def radio_freq(self,hz):
        return frequency_label(hz,self.config.values.get("frequency_style","radio10"))

    def suspend_cat_doppler(self,reason):
        """Selection changes may update predictions but never silently retune VFOs."""
        if self.doppler_checkbox.isChecked():
            self.doppler_checkbox.blockSignals(True)
            self.doppler_checkbox.setChecked(False)
            self.doppler_checkbox.blockSignals(False)
            self.log("Doppler CAT suspenso: "+reason+"; nova autorização necessária")
            self.mode_note.setText("CAT Doppler suspenso: "+reason+" · reative após conferir RX/TX")

    def preview_doppler(self,pos=None,when=None):
        """Continuous RX/TX prediction, including below horizon, never writes CAT."""
        try:
            if not self.sat:
                raise ValueError("Selecione um satélite")
            when=when or now_utc()
            p=pos if pos is not None else position(self.sat,self.saved_station(),when=when,ts=self.ts)
            self.last_pos=p
            ul,dl=self.nominal_hz()
            from .operations import frequency_prediction
            calc=frequency_prediction({"downlink_hz":dl,"uplink_hz":ul},p["radial_m_s"])
            age=abs((when-self.sat.epoch.utc_datetime().replace(tzinfo=timezone.utc)).total_seconds())/86400
            if age>7:
                self.pred_rx.setText("RX / DOWNLINK\nTLE/OMM antigo\nAtualize órbitas")
                self.pred_tx.setText("TX / UPLINK\nTLE/OMM antigo\nAtualize órbitas")
                self.corrected_label.setText(f"Previsão indisponível: efeméride antiga ({age:.1f} dias)")
                return
            rx_mode=self.rx_mode.currentText()
            tx_mode=self.tx_mode.currentText()
            self.pred_rx.setText(
                f"RX / DOWNLINK · {rx_mode}\n{self.radio_freq(calc['rx_hz'])}")
            self.pred_tx.setText(
                f"TX / UPLINK · {tx_mode}\n{self.radio_freq(calc['tx_hz'])}"
                if ul is not None else "TX / UPLINK\nSOMENTE RECEPÇÃO\nSem frequência TX")
            self.lcd.set_state(rx_hz=int(calc['rx_hz']),rx_mode=rx_mode,
                               tx_hz=int(calc['tx_hz']) if ul is not None else None,tx_mode=tx_mode,
                               doppler_hz=int(calc['rx_offset_hz']),elevation=float(p['elevation']),
                               visible=bool(p['visible']),auto=bool(self.cat_tracking_armed),
                               rx_only=bool(self.config.values.get("rx_only",False)),
                               sat_name=self.sat_combo.currentText())
            self.lcd.setToolTip(f"RX nominal {self.radio_freq(dl)}"
                                +(f" · TX nominal {self.radio_freq(ul)}" if ul is not None else " · somente recepção")
                                +" · A/B inverte MAIN↔SUB · RX ONLY opera só em recepção")
            self.pred_rx.setToolTip("Frequência nominal: "+self.radio_freq(dl))
            self.pred_tx.setToolTip("Frequência nominal: "+self.radio_freq(ul) if ul is not None else "Canal somente recepção")
            tx=("TX "+self.radio_freq(calc["tx_hz"])+f" ({calc['tx_offset_hz']:+d} Hz)") if ul is not None else "RX apenas"
            self.corrected_label.setText(
                f"PREVISÃO · RX nominal {self.radio_freq(dl)} | "
                f"{'TX nominal '+self.radio_freq(ul) if ul is not None else 'sem uplink'} · "
                f"{'EM PASSAGEM' if p['visible'] else 'FORA DA VISADA'} · "
                f"{when.astimezone():%H:%M:%S} · CAT independente")
        except (ValueError,TypeError,KeyError) as exc:
            self.pred_rx.setText("RX / DOWNLINK\nAguardando frequência")
            self.pred_tx.setText("TX / UPLINK\nAguardando frequência")
            self.corrected_label.setText("Previsão Doppler: "+str(exc))
        except Exception as exc:
            self.pred_rx.setText("RX / DOWNLINK\nPrevisão indisponível")
            self.pred_tx.setText("TX / UPLINK\nPrevisão indisponível")
            self.corrected_label.setText("Previsão Doppler indisponível")
            self.log("Previsão Doppler: "+str(exc))

    def nominal_hz(self):
        try:dl=parse_mhz_input(self.down_edit.text())
        except ValueError:raise ValueError('Informe a frequência nominal de RX')
        try:ul=parse_mhz_input(self.up_edit.text()) if self.up_edit.text().strip() else None
        except ValueError:raise ValueError('Frequência nominal de TX inválida')
        if not (100000<=dl<=1_299_999_999):raise ValueError("Downlink fora do intervalo CAT")
        if ul is not None and not (100000<=ul<=1_299_999_999):raise ValueError("Uplink fora do intervalo CAT")
        if self.config.values.get("rx_only",False):
            ul=None  # v1.6.0: Somente RX — nenhum uplink é calculado nem enviado
        return ul,dl

    def corrected(self):
        ul,dl=self.nominal_hz()
        if ul is None:raise ValueError('Não há uplink definido; modo somente recepção')
        if not self.last_pos:raise ValueError('Aguardando cálculo Doppler / localização')
        return doppler_frequencies(ul,dl,self.last_pos['radial_m_s'])

    def apply_freqs(self, silent=False):
        try:
            if not self.radio.connected:raise ConnectionError('Conecte o TS-2000')
            uplink,downlink=self.corrected()
            if not silent:
                msg=f"Programar RX {downlink/1e6:.6f} MHz / TX {uplink/1e6:.6f} MHz, sem transmitir?"
                if QMessageBox.question(self,"Aplicar CAT",msg)!=QMessageBox.Yes:return
            st=self.radio.set_frequencies(uplink,downlink)
            self.last_freqs=(uplink,downlink)
            self.render_radio_state(st)
        except Exception as exc:
            if silent:
                self.doppler_checkbox.setChecked(False)
                self.log('Doppler interrompido: '+str(exc))
            else:QMessageBox.warning(self,'CAT - frequências',str(exc))

    def apply_rx_mode(self):
        try:
            if QMessageBox.question(self,'CAT modo','Alterar o modo atual da banda MAIN (RX)?')!=QMessageBox.Yes:return
            self.render_radio_state(self.radio.set_main_mode(self.rx_mode.currentText()))
        except Exception as exc:QMessageBox.warning(self,'CAT modo',str(exc))

    def doppler_state_changed(self):
        if self.doppler_checkbox.isChecked():
            try:
                rx_only=bool(self.config.values.get("rx_only",False))
                self.saved_station()
                if not rx_only:self.corrected()
                if not self.radio.connected or (not self.radio.state.sat and not rx_only):
                    raise ValueError("Conecte ao TS-2000 e ative SAT antes de habilitar o Doppler")
                if not self.omm_fresh():
                    raise ValueError('OMM antigo: atualize antes de controlar o rádio automaticamente')
                if QMessageBox.question(self,'Ativar Doppler','Permitir alterar periodicamente FA/FB, inclusive fora da visada?') != QMessageBox.Yes:
                    raise ValueError('Operação cancelada')
                self.log('Doppler automático habilitado pelo operador')
            except Exception as exc:
                self.doppler_checkbox.blockSignals(True);self.doppler_checkbox.setChecked(False)
                self.doppler_checkbox.blockSignals(False)
                self.log(f'Doppler não habilitado: {exc}')
                if str(exc)!='Operação cancelada':QMessageBox.warning(self,'Doppler indisponível',str(exc))
        else:
            self.log('Doppler automático desabilitado')

    def omm_fresh(self):
        if self.sat is None:return False
        age=abs((now_utc()-self.sat.epoch.utc_datetime().replace(tzinfo=timezone.utc)).total_seconds()/86400)
        return age<=7

    def trail_changed(self,*args):
        period=self.trail_period.currentData()
        self.trail_custom.setVisible(period=="Personalizado")
        self.config.values.update({
            "trail_period":period,"trail_direction":self.trail_direction.currentData(),
            "trail_custom_hours":float(self.trail_custom.value())})
        self.config.save()
        self.track_cache_key=None
        self.update_map()

    def requested_track_period(self):
        period=self.trail_period.currentData()
        direction=self.trail_direction.currentData()
        hours=float(self.trail_custom.value()) if period=="Personalizado" else float(period.split()[0]) if period!="Última passagem" else 2.0
        return hours, ("Última passagem" if period=="Última passagem" else direction)

    def refresh_track_async(self):
        if self.sat is None:return
        ident=str(self.sat_combo.currentData())
        span,direction=self.requested_track_period()
        timestamp=now_utc()
        key=(ident,span,direction,int(timestamp.timestamp()//300))
        if key==self.track_cache_key or "trail" in self.pending_jobs:return
        self.track_pending_key=key
        sat=self.sat
        try:site=self.saved_station()
        except Exception:return
        def work():
            last_pass=None
            if direction=="Última passagem":
                recent=predict_passes(sat,site,now=timestamp-timedelta(hours=26),hours=26,ts=self.ts)
                completed=[p for p in recent if p["los"]<=timestamp]
                last_pass=completed[-1] if completed else None
            old_bounds,future_bounds=track_period_bounds(timestamp,span,direction,last_pass)
            past=ground_track_between(sat,*old_bounds,ts=self.ts) if old_bounds else []
            future=ground_track_between(sat,*future_bounds,ts=self.ts) if future_bounds else []
            caption="Última passagem reconstruída" if last_pass is not None else "Histórico reconstruído + previsão por OMM"
            return key,past,future,caption
        self.background("trail",work)

    def open_forecast(self):
        from .forecast import open_forecast
        return open_forecast(self)

    def select_next_candidate(self):
        event=self.next_candidate
        if not event:return
        ident=str(event["id"])
        self.search.clear()
        index=self.sat_combo.findData(ident)
        if index<0:return
        self.sat_combo.setCurrentIndex(index)
        self.arm_cat_tracking()
        ch=event["channel"]
        for i,option in enumerate(self.options):
            # Match the operating service without applying any CAT command.
            if option.get("downlink")==ch["downlink_hz"] or (
                    option.get("downlink",0)<=ch["downlink_hz"]<=option.get("downlink_high",0)):
                self.mode_combo.setCurrentIndex(i+1)
                break

    def update_next_indicator(self):
        now=now_utc()
        try:site=self.saved_station()
        except Exception:
            self.next_candidate=None
            self.next_select.setEnabled(False)
            self.next_event_label.setText("Cadastre latitude/longitude e escolha os modos da estação")
            self.next_countdown.setText("--:--:--")
            self.next_times.setText("AOS — · TCA — · LOS —")
            self.next_frequencies.setText("RX/TX: aguardando localização")
            self.pass_progress.setValue(0)
            return
        selected=str(self.sat_combo.currentData() or "")
        try:
            uplink,downlink=self.nominal_hz()
        except ValueError:
            uplink,downlink=None,None
        channel={"downlink_hz":downlink,"uplink_hz":uplink,
                 "rx_only":uplink is None,"mode":self.rx_mode.currentText(),
                 "name":self.mode_combo.currentText()}
        event=select_selected_satellite_pass(self.passes,selected,channel,now) if selected else None
        self.next_candidate=event
        # v1.7.0: contagem da passagem no display (mesmo AOS/LOS da tabela de passagens).
        if event is None:
            self.lcd.set_state(los_s=None,aos_s=None)
        elif event["in_progress"]:
            self.lcd.set_state(los_s=(event["los"]-now).total_seconds(),aos_s=None)
        else:
            self.lcd.set_state(los_s=None,aos_s=(event["aos"]-now).total_seconds())
        self.next_select.setEnabled(event is not None)
        if event is None:
            self.next_event_label.setText("Sem passagem compatível para o satélite selecionado")
            self.next_countdown.setText("--:--:--")
            self.next_times.setText("Consulte seleção FM/SSB/CW, bandas, elevação e dados SatNOGS")
            self.next_frequencies.setText("Sem dados de frequências compatíveis · não inferir uplink")
            self.pass_progress.setValue(0)
            return
        status,countdown=status_at(event,now)
        channel=event["channel"]
        self.next_event_label.setText(f'{status} · {event["name"]} · {channel["mode"]}'+
                                      (" · RX apenas" if channel["rx_only"] else " · RX/TX"))
        self.next_countdown.setText(countdown)
        if event["in_progress"]:
            self.next_event_label.setStyleSheet("font-size:14px;font-weight:800;color:#69e3bc")
        else:
            self.next_event_label.setStyleSheet("font-size:14px;font-weight:800;color:#70d8ed")
        fmt=lambda dt:dt.astimezone().strftime("%d/%m %H:%M:%S") if dt else "—"
        self.next_times.setText(f'AOS {fmt(event["aos"])} · TCA {fmt(event.get("tca"))} · LOS {fmt(event["los"])} · Máx {event["max_el"]:.0f}° (hora local)')
        progress=(now-event["aos"]).total_seconds()/max(1,(event["los"]-event["aos"]).total_seconds())
        self.pass_progress.setValue(round(max(0,min(1,progress))*1000))
        try:
            ident=event["id"]
            sat=self.plan_satellites.get(ident)
            if sat is None:
                sat=make_satellite(self.omm[ident],self.ts)
                self.plan_satellites[ident]=sat
            age=orbital_age_days(sat.epoch.utc_datetime().replace(tzinfo=timezone.utc),now)
            if age>7:
                self.next_frequencies.setText(f"OMM/TLE antigo ({age:.1f} dias); previsão Doppler indisponível. Atualize dados.")
                return
            if channel["downlink_hz"] is None:
                self.next_frequencies.setText(
                    "AOS/TCA/LOS calculados para o satélite selecionado · "
                    "informe downlink para previsão Doppler")
                return
            when=now if event["in_progress"] else event["aos"]
            radial=position(sat,site,when=when,ts=self.ts)["radial_m_s"]
            f=frequency_prediction(channel,radial)
            rx=f'RX {f["rx_hz"]/1e6:.6f} MHz ({f["rx_offset_hz"]:+d} Hz)'
            tx=f'TX {f["tx_hz"]/1e6:.6f} MHz ({f["tx_offset_hz"]:+d} Hz)' if f["tx_hz"] is not None else "TX indisponível (RX apenas)"
            moment="AGORA" if event["in_progress"] else "PREVISTO NO AOS"
            self.next_frequencies.setText(f'{moment} · {rx} · {tx} · TLE/OMM {age:.1f} d · apenas cálculo (CAT não acionado)')
        except Exception as exc:
            self.next_frequencies.setText(f"Doppler indisponível: {exc}")

    def update_pass_banner(self,pos,now):
        """v1.11.0: elevação atual e tempo restante da passagem em destaque (TELEMETRIA ORBITAL e painel Web)."""
        from .pass_banner import banner,text
        event=self.next_candidate if isinstance(getattr(self,"next_candidate",None),dict) else None
        b=banner(pos['elevation'],event,now,bool(pos['visible']))
        self.pass_banner=b
        self.visibility.setText(b['title']+("\n"+b['detail'] if b['detail'] else ""))
        self.visibility.setAccessibleName(text(b))
        self.visibility.setAlignment(Qt.AlignCenter)
        if b['in_pass']:
            self.visibility.setStyleSheet(f"font-size:22px;font-weight:800;color:#0b1720;background:{b['color']};"
                                          "border-radius:6px;padding:4px 6px")
        else:
            self.visibility.setStyleSheet(f"font-size:16px;font-weight:800;color:{b['color']};padding:2px 4px")

    def drop_ended_passes(self,now):
        """v1.11.0 (como o Android 0.6.1): a passagem sai da lista no instante do LOS, sem esperar o recálculo."""
        rows=[p for p in self.passes if p.get('los') is None or p['los']>now]
        if len(rows)!=len(self.passes):
            self.passes=rows
            self.render_pass_table()

    def refresh_passes(self):
        """Recalculate selected satellite passes in background; countdown is live.

        Refresh on satellite selection and every five minutes to avoid blocking
        the GUI. Ignore stale results when the selected NORAD changes.
        """
        if "passes" in self.pending_jobs:
            self._passes_refresh_again=True
            return
        try:
            station=self.saved_station()
        except Exception:
            self.pass_table.setRowCount(0)
            return
        ident=str(self.sat_combo.currentData() or "")
        if not ident or ident not in self.omm:
            self.pass_table.setRowCount(0)
            self.passes=[]
            self.next_candidate=None
            return
        self._pass_refresh_sat=ident
        self._pass_refresh_last=time.monotonic()
        self.pass_enabled={ident}
        self.pass_rows={ident:load_transmitters(self.config.dir,int(ident))}
        obj=dict(self.omm[ident])
        window=int(self.config.values.get("pass_window_hours",36) or 36)
        rows_tx=self.pass_rows[ident]
        alive=(True if any(r.get("alive") for r in rows_tx) else (False if rows_tx else None))
        mode=self.rx_mode.currentText()
        try:
            downlink=self.nominal_hz()[1]
        except Exception:
            downlink=None
        def task():
            try:
                from .quality import pass_quality
                sat=make_satellite(obj,self.ts)
                end=now_utc()+timedelta(hours=window)
                rows=predict_passes(sat,station,now=now_utc()-timedelta(hours=3),hours=window+3,ts=self.ts)
                out=[]
                for p in rows:
                    if p["los"]<=now_utc() or p["aos"]>end:
                        continue
                    item=dict(p,id=ident,name=obj.get("OBJECT_NAME",ident))
                    try:
                        item["quality"]=pass_quality(sat,station,p,self.ts,norad=ident,mode=mode,
                                                     downlink_hz=downlink,alive=alive)
                    except Exception:
                        item["quality"]=None
                    try:
                        item["naked_eye"]=naked_eye_visible(sat,station,p,self.ts)
                    except Exception:
                        item["naked_eye"]=False
                    out.append(item)
                    if len(out)>=100:
                        break
                return out
            except Exception as exc:
                self.log("Agenda órbita "+ident+": "+str(exc))
                return []
        self.background("passes",task)

    def prefetch_upcoming_modes(self):
        """Download a small, bounded group of transmitter catalogs (not TLE) in background."""
        count=0
        for p in self.passes:
            sid=str(p["id"])
            if sid in self.tx_prefetch_started:
                continue
            # Respect local cache and avoid hammering SatNOGS (3 network queries per session).
            if age_hours(self.config.dir,f"tx_{sid}.json") is not None and age_hours(self.config.dir,f"tx_{sid}.json")<24:
                continue
            if count>=3 or len(self.tx_prefetch_started)>=6:
                break
            self.tx_prefetch_started.add(sid)
            count+=1
            self.background("tx:"+sid,lambda sid=sid:refresh_transmitters(self.config.dir,int(sid)))

    # ------------------------------------------------ popup de informações do satélite (v1.5.0)
    def request_satinfo(self,ident,name):
        ident=str(ident)
        if not hasattr(self,"satinfo"):
            self.satinfo={}
        if ident in self.satinfo or f"satinfo:{ident}" in self.pending_jobs:
            return
        from .satinfo import fetch_info, load_cached
        cached=load_cached(self.config.dir,ident)
        if cached:
            self.satinfo[ident]=cached
        lang=self.ui_language().split("-")[0]
        self.background(f"satinfo:{ident}",lambda:fetch_info(self.config.dir,ident,name,lang))

    def satinfo_html(self,ident,for_qt=True):
        from .satinfo import info_html
        ident=str(ident)
        info=getattr(self,"satinfo",{}).get(ident)
        obj=self.omm.get(ident,{})
        name=obj.get("OBJECT_NAME",ident)
        live=None;next_pass=None;transponders=None
        if self.sat is not None and ident==str(self.sat_combo.currentData() or ""):
            live=self.last_pos
            transponders=self.options
            upcoming=[p for p in self.passes if p["los"]>now_utc()]
            if upcoming:
                p=upcoming[0];q=p.get("quality")
                next_pass=(f"{p['aos'].astimezone():%d/%m %H:%M} · máx {p['max_el']:.0f}° · "
                           f"{format_duration(int((p['los']-p['aos']).total_seconds()))}"+(f" · {q.label}" if q else ""))
        else:
            try:
                transponders=transponder_options(load_transmitters(self.config.dir,int(ident)))
            except Exception:
                transponders=None
        return info_html(info,name=name,norad=ident,live=live,transponders=transponders,
                         next_pass=next_pass,for_qt=for_qt)

    def refresh_satinfo_tooltips(self,ident=None):
        current=str(self.sat_combo.currentData() or "")
        if current and (ident is None or ident==current):
            self.sat_combo.setToolTip(self.satinfo_html(current))
        if ident is not None:
            html=self.satinfo_html(ident)
            for row in range(self.catalog_table.rowCount()):
                item=self.catalog_table.item(row,0)
                if item is not None and str(item.data(Qt.UserRole))==ident:
                    for col in range(self.catalog_table.columnCount()):
                        cell=self.catalog_table.item(row,col)
                        if cell is not None:
                            cell.setToolTip(html)

    def catalog_item_hovered(self,item):
        ident=str(item.data(Qt.UserRole) or "")
        if ident and ident in self.omm:
            if ident in getattr(self,"satinfo",{}):
                self.refresh_satinfo_tooltips(ident)
            self.request_satinfo(ident,self.omm[ident].get("OBJECT_NAME",ident))

    def change_pass_window(self,*args):
        hours=int(self.pass_window.currentData() or 36)
        self.config.values["pass_window_hours"]=hours
        self.config.save()
        self.pass_group.setTitle(f"PASSAGENS DO SATÉLITE SELECIONADO · {hours} H" if hours<168 else
                                 "PASSAGENS DO SATÉLITE SELECIONADO · 7 DIAS")
        self.log(f"Janela de passagens: {hours} h")
        self.refresh_passes()

    def render_pass_table(self):
        """Preenche a tabela (cronológica ou por qualidade) sem recalcular as passagens."""
        from .passfmt import aos_label, time_label, full_tooltip
        from .alerts import find_alert
        rows=list(self.passes)
        if self.pass_sort.isChecked():
            rows.sort(key=lambda p:-(p.get("quality").score if p.get("quality") else -1))
        self._pass_rows_view=rows
        lang=self.ui_language()
        alerts=self.config.values.get("pass_alerts",[])
        self.pass_table.setRowCount(len(rows))
        for i,p in enumerate(rows):
            bell="🔔 " if find_alert(alerts,p['id'],p['aos']) else ""
            aos=bell+aos_label(p['aos'],lang=lang)
            peak=time_label(p.get('tca'),p['aos'])
            los=time_label(p['los'],p['aos'])
            modes=self.suggested_mode_text(p['id'])
            seconds=max(0,int((p['los']-p['aos']).total_seconds()))
            duration=format_duration(seconds)
            q=p.get("quality")
            stars=q.label if q else "—"
            tips=(full_tooltip(p['aos']),full_tooltip(p.get('tca')),full_tooltip(p['los']))
            peak_el=f"{p['max_el']:.0f}°"+(" 👁" if p.get("naked_eye") else "")
            for j,value in enumerate((aos,peak,los,duration,peak_el,stars,modes)):
                cell=QTableWidgetItem(value)
                cell.setTextAlignment(Qt.AlignVCenter | (Qt.AlignLeft if j in (5,6) else Qt.AlignCenter))
                cell.setToolTip(q.tooltip if (j==5 and q) else tips[j] if j<3 else
                                ("Visível a olho nu: satélite iluminado pelo Sol com o céu escuro na estação"
                                 if (j==4 and p.get("naked_eye")) else value))
                if j==5:
                    cell.setForeground(QBrush(QColor("#f2c94c")))
                if j==0:
                    cell.setData(Qt.UserRole,str(p['id']))
                self.pass_table.setItem(i,j,cell)
        self.pass_table.resizeRowsToContents()
        for i in range(self.pass_table.rowCount()):
            self.pass_table.setRowHeight(i,max(self.pass_table.rowHeight(i),
                self.pass_table.fontMetrics().height()+12))
        self.fit_pass_columns()

    def fit_pass_columns(self):
        """Cada coluna recebe a largura do conteúdo e a sobra é repartida entre todas (sem rolagem lateral)."""
        table=self.pass_table
        header=table.horizontalHeader()
        avail=table.viewport().width()
        if avail<=0 or table.columnCount()==0:
            return
        fm=header.fontMetrics()
        need=[]
        for col in range(table.columnCount()):
            title=table.horizontalHeaderItem(col).text() if table.horizontalHeaderItem(col) else ""
            content=table.sizeHintForColumn(col) if table.rowCount() else 0
            need.append(max(content,fm.horizontalAdvance(title)+18,header.minimumSectionSize()))
        total=sum(need)
        # v1.7.0: a tabela nunca rola na horizontal; a largura mínima do bloco é a soma das colunas e,
        # se faltar espaço, o mapa (à esquerda do divisor) é que cede largura.
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        minimum=total+table.verticalScrollBar().sizeHint().width()+2*table.frameWidth()+4
        if table.minimumWidth()!=minimum:
            table.setMinimumWidth(minimum)
        extra=max(0,avail-total)
        widths=[w+extra*w//max(1,total) for w in need]
        widths[-1]+=avail-sum(widths) if extra else 0
        if avail<total:   # transição antes do relayout: comprime proporcionalmente, sem rolagem
            widths=[max(header.minimumSectionSize(),w*avail//total) for w in need]
        for col,w in enumerate(widths):
            header.resizeSection(col,int(w))

    def eventFilter(self,obj,event):
        from PySide6.QtCore import QEvent
        if obj is self and event.type()==QEvent.Resize and getattr(self,"welcome_overlay",None) is not None:
            self.welcome_overlay.setGeometry(self.rect())
        if obj is self and event.type()==QEvent.Resize and getattr(self,"android_overlay",None) is not None:
            self.android_overlay.setGeometry(self.rect())
        if obj is getattr(getattr(self,"pass_table",None),"viewport",lambda:None)() and event.type()==QEvent.Resize:
            QTimer.singleShot(0,self.fit_pass_columns)
        return super().eventFilter(obj,event)

    def pass_context_menu(self,pos):
        """Clique direito numa passagem: agendar avisos 30 min / 30 s antes do AOS."""
        from .alerts import add_alert, remove_alert, find_alert
        from PySide6.QtWidgets import QMenu
        row=self.pass_table.rowAt(pos.y())
        view=getattr(self,"_pass_rows_view",self.passes)
        if not 0<=row<len(view):
            return
        p=view[row]
        alerts=self.config.values.setdefault("pass_alerts",[])
        menu=QMenu(self)
        title=menu.addAction(f"{p.get('name','')} · AOS {p['aos'].astimezone():%d/%m %H:%M}")
        title.setEnabled(False)
        a30m=menu.addAction("🔔 Avisar 30 minutos antes")
        a30s=menu.addAction("🔔 Avisar 30 segundos antes (contagem com som)")
        both=menu.addAction("🔔 Avisar nos dois")
        existing=find_alert(alerts,p['id'],p['aos'])
        remove=menu.addAction("Remover avisos desta passagem") if existing else None
        chosen=menu.exec(self.pass_table.viewport().mapToGlobal(pos)) if hasattr(menu,"exec") else menu.exec_(self.pass_table.viewport().mapToGlobal(pos))
        if chosen is None:
            return
        if chosen is remove:
            remove_alert(alerts,p['id'],p['aos'])
            self.log(f"Avisos removidos: {p.get('name','')} {p['aos'].astimezone():%d/%m %H:%M}")
        elif chosen in (a30m,a30s,both):
            leads={a30m:(1800,),a30s:(30,),both:(1800,30)}[chosen]
            add_alert(alerts,p,leads)
            self.log(f"Aviso agendado: {p.get('name','')} AOS {p['aos'].astimezone():%d/%m %H:%M} · "
                     +", ".join("30 min" if x==1800 else f"{x} s" for x in leads))
        else:
            return
        self.config.save()
        self.render_pass_table()

    def check_pass_alerts(self,now):
        """Dispara os avisos agendados pelo clique direito (qualquer satélite, uma vez cada)."""
        from .alerts import due_alerts
        alerts=self.config.values.get("pass_alerts",[])
        if not alerts:
            return
        before=len(alerts)
        fired=due_alerts(alerts,now)
        if fired or len(alerts)!=before:
            self.config.save()
        for alert,lead in fired:
            aos=datetime.fromisoformat(alert["aos"])
            if self.amsat_hidden(alert.get("norad")):
                self.log(f'Aviso de passagem silenciado: {alert.get("name")} só "Não ouvido" à AMSAT em 24 h')
                continue
            if lead<=120:
                if self.aos_alarm_dialog is None:
                    row={"name":alert["name"],"id":alert["norad"],"aos":aos,"max_el":alert.get("max_el",0)}
                    self._open_aos_countdown(row,(aos-now).total_seconds())
            else:
                minutes=max(0,round((aos-now).total_seconds()/60))
                text=(f"{alert['name']} passa em {minutes} min · AOS {aos.astimezone():%H:%M} · "
                      f"máx {alert.get('max_el',0):.0f}°")
                self.log("Aviso de passagem: "+text)
                self._notify_pass(alert,text)
            if fired:
                self.render_pass_table()

    def _notify_pass(self,alert,text):
        try:
            from PySide6.QtWidgets import QSystemTrayIcon
            if QSystemTrayIcon.isSystemTrayAvailable():
                if getattr(self,"_tray",None) is None:
                    self._tray=QSystemTrayIcon(self.windowIcon(),self);self._tray.show()
                self._tray.showMessage("PT2VHF Sat Tool · passagem",text)
        except Exception:
            pass
        box=QMessageBox(self)
        box.setWindowTitle("Aviso de passagem")
        box.setIcon(QMessageBox.Information)
        box.setText(text)
        box.setWindowModality(Qt.NonModal)
        box.setAttribute(Qt.WA_ShowWithoutActivating,True)
        go=box.addButton("Selecionar satélite",QMessageBox.AcceptRole)
        box.addButton("Fechar",QMessageBox.RejectRole)
        def chosen(button):
            if button is go:
                idx=self.sat_combo.findData(alert["norad"])
                if idx>=0:self.sat_combo.setCurrentIndex(idx)
                self.tabs.setCurrentIndex(0)
        box.buttonClicked.connect(chosen)
        box.show()

    def select_pass_satellite(self,row,col):
        view=getattr(self,"_pass_rows_view",self.passes)
        if 0<=row<len(view):
            ident=view[row]['id']
            self.search.clear()
            index=self.sat_combo.findData(ident)
            if index>=0:
                self.sat_combo.setCurrentIndex(index)
                self.arm_cat_tracking()

    @Slot(object,int)
    def load_map_page(self):
        """map.html com os textos fixos no idioma da interface (recarregado quando o idioma muda)."""
        from . import i18n_runtime
        map_file=Path(__file__).with_name("map.html")
        self._map_page_locale=i18n_runtime.locale()
        self.map.setHtml(i18n_runtime.translate_page(map_file.read_text(encoding="utf-8")),
                         QUrl.fromLocalFile(str(map_file.resolve())))

    def web_renderer_terminated(self,status,exit_code):
        report_event(f"QtWebEngine renderer terminated: status={status}, code={exit_code}")
        self.log("Falha no processo do mapa (QtWebEngine); a página será recarregada")
        try:self.map.reload()
        except Exception as exc:report_exception("QtWebEngine reload",exc)

    def update_map(self):
        if self.sat is None:return
        try:
            station=self.saved_station()
            pos=position(self.sat,station,ts=self.ts)
            self.last_pos=pos
            self.refresh_track_async()
            circle=footprint(pos["sat_lat"],pos["sat_lon"],pos["footprint_radius_deg"])
            payload={"name":self.sat.name,
                     "satellite":{"lat":pos["sat_lat"],"lon":pos["sat_lon"],"height_km":pos["height_km"]},
                     "station":{"lat":station.lat,"lon":station.lon,"callsign":station.callsign},
                     "track_past":self.track_cache["past"] if self.track_cache_key and self.track_cache_key[0]==str(self.sat_combo.currentData()) else [],
                     "track_future":self.track_cache["future"] if self.track_cache_key and self.track_cache_key[0]==str(self.sat_combo.currentData()) else [],
                     "footprint":circle,
                     "label":i18n_runtime.tr(f"{self.sat.name} · elevação {pos['elevation']:.1f}° · alcance {pos['range_km']:.0f} km · órbita TLE/OMM"),
                     "info":i18n_runtime.tr(self.satinfo_html(str(self.sat_combo.currentData() or ""),for_qt=False)),
                     "antenna":self.rotor_map_payload(station)}
            self.sat_combo.setToolTip(self.satinfo_html(str(self.sat_combo.currentData() or "")))
            self.map.page().runJavaScript('window.updateOrbit && window.updateOrbit('+json.dumps(payload)+');')
            # A past error banner must not survive a successful map render.
            self.map_desc.setText("Trajetória passada reconstruída · futuro previsto por OMM/TLE · Natural Earth offline")
        except (ValueError,TypeError) as exc:
            self.map_desc.setText(f"Cadastre uma estação válida para calcular a órbita: {exc}")
        except Exception as exc:
            self.map_desc.setText(f"Erro ao atualizar a órbita: {exc}")
            self.log(f"Mapa/órbita: {exc}")

    def save_aos_lead(self,value):
        self.config.values['aos_alarm_lead_seconds']=int(value)
        self.config.save()

    def play_aos_sound(self,critical=False):
        '''Short synthetic WAV alarm; QtMultimedia on all platforms, Windows fallback.'''
        if not self.config.values.get('aos_alarm_sound',True):
            return
        try:
            path=self.config.dir/('aos_start.wav' if critical else 'aos_tick.wav')
            if not path.exists():
                rate=22050
                duration=0.32 if critical else 0.12
                freq=1100 if critical else 680
                samples=int(rate*duration)
                frames=bytearray()
                for i in range(samples):
                    envelope=min(1.0,i/250,(samples-i)/350)
                    value=int(14000*max(0,envelope)*math.sin(2*math.pi*freq*i/rate))
                    frames.extend(struct.pack('<h',value))
                with wave.open(str(path),'wb') as f:
                    f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(frames)
            try:
                from PySide6.QtMultimedia import QSoundEffect
                if self._alarm_sound_effect is None:
                    self._alarm_sound_effect=QSoundEffect(self)
                    self._alarm_sound_effect.setVolume(0.85)
                self._alarm_sound_effect.stop()
                self._alarm_sound_effect.setSource(QUrl.fromLocalFile(str(path)))
                self._alarm_sound_effect.play()
            except (ImportError,RuntimeError,OSError):
                if sys.platform=='win32':
                    import winsound
                    winsound.PlaySound(str(path),winsound.SND_FILENAME|winsound.SND_ASYNC)
                else:
                    QApplication.beep()
        except Exception as exc:
            self.log('AOS áudio indisponível: '+str(exc))
            QApplication.beep()

    def _clear_aos_dialog(self):
        self.aos_alarm_dialog=None
        self.aos_alarm_target=None
        self.aos_alarm_title=None
        self.aos_alarm_count=None
        self.aos_alarm_detail=None

    def _update_aos_countdown(self,now):
        """v1.7.2: só a contagem regressiva até o AOS; a janela fecha sozinha quando chega a zero."""
        if self.aos_alarm_dialog is None or self.aos_alarm_target is None:
            return
        _,row,_=self.aos_alarm_target
        remaining=math.ceil((row['aos']-now).total_seconds())
        if remaining != self.aos_alarm_last_second:
            if not self.aos_alarm_silenced and remaining>=0:
                self.play_aos_sound(critical=(remaining<=0))
            self.aos_alarm_last_second=remaining
        if remaining <= 0:
            self.log(f"AOS {row.get('name','Satélite')}: contagem encerrada, janela fechada")
            dialog=self.aos_alarm_dialog
            self._clear_aos_dialog()
            dialog.close()
            return
        if self.aos_alarm_title is not None:
            self.aos_alarm_title.setText(f"{row.get('name','Satélite')} · AOS em")
        if self.aos_alarm_count is not None:
            m,sec=divmod(remaining,60)
            self.aos_alarm_count.setText(f"{m}:{sec:02d}")
        if self.aos_alarm_detail is not None:
            self.aos_alarm_detail.setText(
                f"AOS {row['aos'].astimezone():%H:%M:%S} local · UTC {row['aos']:%H:%M:%S} · "
                f"Máx {row.get('max_el',0):.0f}°")

    def _open_aos_countdown(self,row,remaining,key=None):
        """Janela não modal só com a contagem regressiva até o AOS (sem perguntas nem botões); fecha no AOS.
        Depois do AOS não abre (a passagem já começou)."""
        if remaining<=0 or row['aos']<=now_utc():
            return
        found=(key or f"{row.get('id')}@{row['aos'].isoformat()}",row,remaining)
        self.aos_alarm_target=found
        self.aos_alarm_silenced=False
        self.aos_alarm_last_second=None
        dialog=QDialog(self)
        dialog.setWindowTitle('Contagem regressiva para o AOS')
        dialog.setWindowModality(Qt.NonModal)
        dialog.setAttribute(Qt.WA_ShowWithoutActivating,True)
        layout=QVBoxLayout(dialog)
        self.aos_alarm_title=QLabel()
        self.aos_alarm_title.setAlignment(Qt.AlignCenter)
        self.aos_alarm_title.setStyleSheet('font-size:17px;font-weight:800;color:#73eac9')
        self.aos_alarm_count=QLabel()
        self.aos_alarm_count.setAlignment(Qt.AlignCenter)
        self.aos_alarm_count.setStyleSheet('font-size:54px;font-weight:900;color:#f5c542;'
                                           'font-family:Consolas,"DejaVu Sans Mono",monospace')
        self.aos_alarm_detail=QLabel()
        self.aos_alarm_detail.setAlignment(Qt.AlignCenter)
        self.aos_alarm_detail.setWordWrap(True)
        self.aos_alarm_detail.setStyleSheet('color:#9fc3d6')
        for w in (self.aos_alarm_title,self.aos_alarm_count,self.aos_alarm_detail):
            layout.addWidget(w)
        dialog.setMinimumWidth(300)
        dialog.finished.connect(lambda *_:self._clear_aos_dialog())
        self.aos_alarm_dialog=dialog
        self._update_aos_countdown(now_utc())
        if self.aos_alarm_dialog is dialog:
            dialog.show()

    def check_selected_aos_alarm(self,now):
        '''Read-only audible AOS countdown; never commands radio or CAT.'''
        if not self.config.values.get('aos_alarm_enabled',True):
            if self.aos_alarm_dialog is not None:
                self.aos_alarm_dialog.close()
                self._clear_aos_dialog()
            return
        if self.aos_alarm_dialog is not None:
            self._update_aos_countdown(now)
            return
        selected=self.sat_combo.currentData()
        seen=set(self.config.values.get('aos_alarm_fired',[]))
        lead=int(self.config.values.get('aos_alarm_lead_seconds',10))
        found=selected_aos_alarm(self.passes,selected,now,seen,lead)
        if found is None:
            return
        key,row,remaining=found
        if self.amsat_hidden(selected):
            self.config.values['aos_alarm_fired']=(list(seen)+[key])[-160:]
            self.log(f'Alarme AOS silenciado: NORAD {selected} só teve relatos "Não ouvido" à AMSAT em 24 h')
            return
        self.config.values['aos_alarm_fired']=(list(seen)+[key])[-160:]
        self.config.save()
        self._open_aos_countdown(row,remaining,key)
        self.log(f'Alarme AOS: NORAD {selected} em {remaining:.0f} s')

    def tick(self):
        # No network calls in the GUI tick; asynchronous check respects the configured period.
        if int(now_utc().timestamp()) % 60 == 0:
            self.check_for_updates()
        if getattr(self,"_cat_scan_progress",""):
            self.cat_tune_status.setText(self._cat_scan_progress)
        now=now_utc();self.utc.setText(now.strftime('UTC · %d/%m %H:%M:%S'))
        self.utc.setToolTip(now.strftime('DATA/HORA UTC · %d/%m/%Y %H:%M:%S'))
        self.update_next_indicator()
        if (self.sat is not None and time.monotonic()-self._pass_refresh_last>=300
                and "passes" not in self.pending_jobs):
            self.refresh_passes()
        self.drop_ended_passes(now)
        if int(now.timestamp())%15==0:
            self.update_amsat_status()
        self.check_selected_aos_alarm(now)
        self.check_pass_alerts(now)
        try:
            self.rotor_tick(now)
        except Exception as exc:
            report_exception("rotor_tick",exc)
        self.poll_station_map()
        if self.sat:
            try:
                station=self.saved_station()
                pos=position(self.sat,station,ts=self.ts)
                self.last_pos=pos
                formats={'elevation':f"{pos['elevation']:.1f}°",'azimuth':f"{pos['azimuth']:.1f}°",
                         'range_km':f"{pos['range_km']:.0f} km",'radial_m_s':radial_kmh_text(pos['radial_m_s']),
                         'height_km':f"{pos['height_km']:.0f} km"}
                for k,v in formats.items():self.orbit_metrics[k].setText(v)
                self.orbit_metrics['radial_m_s'].setToolTip(
                    f"{pos['radial_m_s']:+.1f} m/s · positivo = afastando, negativo = aproximando")
                self.update_pass_banner(pos,now)
                self.preview_doppler(pos=pos,when=now)
                if (self.last_map_time is None or (now-self.last_map_time).total_seconds()>=12):
                    self.update_map();self.last_map_time=now
            except Exception as exc:
                self.visibility.setText('Cadastre a estação')
                self.log("Falha ao atualizar órbita/Doppler da interface: "+str(exc))
        # Fast Auto CAT worker owns the COM port; full meter/FC polls are
        # independent and must not interleave with the live tuning loop.
        if self.radio.connected:
            active=self.cat_tracking_armed and self.config.values.get("cat_auto_select",False)
            interval=2.0 if active else max(1,int(self.config.values.get("poll_interval_s",1)))
            if (time.monotonic()-self.last_cat_poll_started>=interval
                    and not any(k in self.pending_jobs for k in (
                        "cat-connect","cat-autotune","cat-track","cat-readback","cat-diagnostic","cat-poll"))):
                self.last_cat_poll_started=time.monotonic()
                self.background("cat-poll",self.radio.poll_telemetry if active else self.radio.poll)
        if self.radio.connected and self.last_cat_success:
            age=(now-self.last_cat_success).total_seconds()
            if age>10:
                self.map_radio_label.setText(f"CAT sem leitura há {age:.0f}s · valores desatualizados")
                self.map_radio_label.setStyleSheet("color:#e3ad61;font-weight:700")
                self.cat_indicator.setText("CAT")
                self.cat_indicator.setToolTip(f"CAT sem resposta há {age:.0f}s · confira a porta")
                self.cat_indicator.setStyleSheet(top_button_style("color:#ffead3;background:#755225;border:1px solid #e0aa55"))
                self.cat_status.setText(f"● CAT desatualizado há {age:.0f}s")
                self.cat_status.setStyleSheet("color:#efc17b;font-size:12px")
                self.cat_details.setText("Leitura CAT vencida · conferir cabo e porta COM")
                self.cat_live_label.setText(f"RÁDIO REAL (CAT) · última leitura há {age:.0f}s, não confirmada")
                self.cat_sat_orientation.setText("SAT: resposta CAT desatualizada")
                self.cat_telemetry.setText("Potência/medidores: dados desatualizados")
                for widget in (self.smeter_main,self.smeter_sub):
                    widget.setValue(0);widget.setFormat("sem leitura")

        self.publish_web_snapshot()

    def background_result(self,key,data):
        self.pending_jobs.discard(key)
        if str(key).startswith("tx"):
            self._operation_modes_cache={}   # v1.10.4: frequências novas mudam os modos do satélite
        if self.rotor_result(key,data):
            return
        if key=="amsat-activity":
            self.amsat_activity_loaded(data)
            return
        if key=="web-firewall":
            self._web_firewall=data
            self.web_refresh_diagnostics()
            return
        if key=="web-firewall-add":
            ok,msg,present=data
            self._web_firewall=present
            self.web_status.setText(msg)
            self.log('Web: '+msg)
            self.web_refresh_diagnostics()
            return
        if key=="rig":
            self.sdr_panel.rig_result(data)
            return
        if key=="cat-scan":
            self.cat_scan_finished(data)
            return
        if key=="cat-swap":
            state,ident,target=data
            self.config.values.setdefault("main_sub_swapped",{})[ident]=target
            self.config.save()
            self.lcd.set_state(swapped=target)
            self.last_freqs=(None,None)
            self.cat_selection_generation+=1
            self.radio.main_downlink_expected=not target
            self.cat_tune_status.setText("A/B: "+("MAIN TX / SUB RX" if target else "MAIN RX / SUB TX")+" confirmado pelo TS-2000")
            self.log("TS-2000: "+("MAIN TX / SUB RX" if target else "MAIN RX / SUB TX")+" confirmado")
            if self.cat_tracking_armed:
                self.auto_tune_selected_satellite()
            return
        if key.startswith("satinfo:"):
            ident=key.split(":",1)[1]
            self.satinfo[ident]=data
            self.refresh_satinfo_tooltips(ident)
            if ident==str(self.sat_combo.currentData() or ""):
                self.update_map()
            return
        if key.startswith('photo:'):
            if key.split(':')[1]==str(self.sat_combo.currentData()):
                self.photo.setHtml(photo_html(data),QUrl("https://commons.wikimedia.org/"))
            return
        if key in ("geo-ip","geo-gps"):
            self.apply_location_fix(data)
            return
        if key=='trail':
            track_key,past,future,description=data
            self.track_cache_key=track_key
            self.track_cache={"past":past,"future":future}
            self.map_desc.setText(description+" · Natural Earth offline")
            self.update_map()
            return
        if key=="omm-stage":
            index,total,group,count,errors=data
            dlg=self.orbit_progress_dialog
            if dlg:
                elapsed=time.monotonic()-(self.orbit_started_at or time.monotonic())
                eta=format_duration(eta_seconds(index,total,elapsed))
                dlg.setLabelText(
                    f"Categoria {index}/{total} · {group.upper()} · {count} satélites\n"
                    f"{round(index*100/max(total,1))}% · Tempo restante estimado: {eta}\n"
                    f"Tempo decorrido: {format_duration(elapsed)} · falhas {errors}")
                dlg.setValue(index)
            elif not getattr(self,"orbit_quiet",False):
                self.summary.setText(f"{self.tle_bg_text()} {index}/{total}")
            else:
                self.log(f"TLE/OMM: categoria {index}/{total} {group} · {count} satélites")
            return
        if key=="tx-batch-page":
            page,count=data
            text=f"SatNOGS: {count} transmissores recebidos (página {page})"
            self.catalog_progress.setText(text)
            if self.frequency_progress_dialog:
                elapsed=time.monotonic()-(self.frequency_started_at or time.monotonic())
                self.frequency_progress_dialog.setLabelText(text+f"\nDecorrido: {format_duration(elapsed)}")
            return
        if key=="tx-batch-item":
            ident,rows,index,total=data
            if rows is not None:
                self.pass_rows[ident]=rows
                if str(self.sat_combo.currentData())==ident:
                    self.choose_cached_modes(int(ident))
            status="falha" if rows is None else "sem dados" if not rows else "recebido"
            self.catalog_progress.setText(f"SatNOGS: {index}/{total} · {status} NORAD {ident}")
            if self.frequency_progress_dialog:
                elapsed=time.monotonic()-(self.frequency_started_at or time.monotonic())
                eta=format_duration(eta_seconds(index,total,elapsed))
                self.frequency_progress_dialog.setLabelText(
                    f"SatNOGS: {index} de {total} satélites · {round(100*index/total)}%\n"
                    f"NORAD {ident} · {status}\n"
                    f"Restante estimado: {eta} · Decorrido: {format_duration(elapsed)}")
                self.frequency_progress_dialog.setValue(index)
            return
        if key=="cat-connect":
            self._cat_after_scan=False
            self.cat_connecting=False
            self.cat_indicator.setEnabled(True)
            self.connection.setEnabled(True)
            self.connection.setText("Desconectar")
            self.cat_diagnose.setEnabled(True)
            self.last_cat_telemetry=now_utc()
            self.render_radio_state(data)
            self.cat_tune_status.setText("CAT conectado · verificando Auto CAT online")
            self.config.values.update({"port":self.radio.port.port,
                "baud":int(self.baud_combo.currentText()),
                "stopbits":int(self.stops_combo.currentText())})
            self.config.save()
            self.log("CAT: conectado e conferido por ID/SA/FA/FB/FC/MD")
            self.cat_tracking_armed=bool(self.config.values.get("cat_auto_select",False))
            self.last_freqs=(None,None)
            self.cat_autotune_requested_generation=-1
            if self.cat_tracking_armed and self.radio.state.sat and self.sat is not None:
                self.auto_tune_selected_satellite()
            elif not self.cat_tracking_armed:
                self.cat_tune_status.setText("Auto CAT desativado em Configurações")
            else:
                self.cat_tune_status.setText("Auto CAT aguardando SAT ON e satélite válido")
            return
        if key=="cat-track":
            generation,state,ul,dl,elapsed=data
            if state is not None and generation==self.cat_selection_generation:
                self.last_freqs=(ul,dl)
                self.last_cat_frequency_readback=time.monotonic()
                self.cat_consecutive_failures=0
                self.cat_retry_after=0.0
                self.last_cat_track_completed=time.monotonic()
                self.cat_tracking_confirmed=getattr(self,"cat_tracking_confirmed",0)+1
                self.log(f"Auto CAT confirmado · ajustes {self.cat_tracking_confirmed} · "
                         f"RX {dl} Hz · TX {ul} Hz")
                self.cat_last_roundtrip_ms=round(elapsed*1000)
                self.render_radio_state(state)
                self.update_cat_sync_status(state)
                self.cat_tune_status.setText("Auto CAT ONLINE · FA/FB confirmados · "
                                             +str(self.cat_last_roundtrip_ms)+" ms")
            return
        if key=="cat-readback":
            if self.radio.connected:
                self.last_cat_frequency_readback=time.monotonic()
                self.render_radio_state(data)
                self.update_cat_sync_status(data)
                if self.cat_tracking_armed and self.config.values.get("cat_auto_select",False):
                    # Immediately correct drift detected at the dial, even if
                    # predicted Doppler changed by less than the normal limit.
                    self.track_cat_frequencies(now_utc())
            return
        if key=="logs-export":
            path,count=data
            self.export_logs.setEnabled(True)
            self.log("Log local exportado: "+str(path))
            QMessageBox.information(self,"Exportação concluída",
                f"Arquivo salvo em:\\n{path}\\n\\n{count} arquivo(s) de histórico incluídos. "
                "O pacote pode conter indicativo, posição e comandos CAT; revise antes de compartilhar.")
            return
        if key=="cat-autotune":
            self.cat_tune_manual_request=False
            generation,state=data
            if generation==self.cat_selection_generation and state is not None:
                self.last_freqs=(state.uplink,state.downlink)
                self.last_cat_frequency_readback=time.monotonic()
                self.cat_consecutive_failures=0
                self.cat_retry_after=0.0
                self.cat_last_requested=(state.uplink,state.downlink)
                self.last_cat_track_completed=time.monotonic()
                self.last_tracking_write=0.0
                self.render_radio_state(state)
                self.update_cat_sync_status(state)
                self.cat_tune_status.setText("Auto CAT ONLINE · nova seleção confirmada · MAIN "+state.mode)
            elif (self.config.values.get("cat_auto_select",False) and self.radio.connected
                  and generation!=self.cat_selection_generation):
                self.auto_tune_selected_satellite()
            return
        if key=="tx-batch":
            self.refresh_catalog_freq.setEnabled(True)
            self.stop_catalog_freq.setEnabled(False)
            if self.frequency_progress_dialog:
                self.frequency_progress_dialog.close()
                self.frequency_progress_dialog=None
            for ident,rows in (data.get("rows") or {}).items():
                self.pass_rows[ident]=rows
            current=self.sat_combo.currentData()
            if current is not None and str(current) in (data.get("rows") or {}):
                self.choose_cached_modes(int(current))
            self.refresh_satellite_table()
            self.refresh_tracked_table()
            self.refresh_passes()
            self.update_next_indicator()
            self.catalog_progress.setText(
                f"SatNOGS: {data['ok']}/{data['total']} com canais · "
                f"{data['no_data']} sem dados · {len(data['failed'])} falhas"
                +(" · cancelado" if data["cancelled"] else ""))
            for error in data["failed"][:20]:self.log("SatNOGS: "+error)
            QMessageBox.information(self,"Atualização de frequências concluída",
                self.catalog_progress.text()+"\nDetalhes das falhas na aba LOGs / CAT.")
            return
        if key=='cat-diagnostic':
            self.cat_diagnose.setEnabled(self.radio.connected)
            if self.radio.connected:
                self.show_cat_diagnostic(data)
            return
        if key=='cat-poll':
            if self.radio.connected and not any(
                    k in self.pending_jobs for k in ("cat-autotune","cat-track")):
                self.last_cat_telemetry=now_utc()
                self.render_radio_state(data)
                self.update_cat_sync_status(data)
            return
        if key=='update-check':
            start_download=self.manual_update_requested
            self.manual_update_requested=False
            self.available_update=data
            if data:
                self.version_btn.setText(f'Nova versão {data.version} · instalar')
                self.version_btn.setStyleSheet('background:#ae6616;color:white;border:1px solid #eda847')
                if start_download:
                    self.request_update(manual=True)
                elif (self.config.values.get('auto_update',True) and self.update_distribution
                      and self.update_distribution[1]!='Manual'):
                    self.try_auto_update(data)
                else:
                    self.maybe_prompt_update(data)
            else:
                self.version_btn.setText('Última versão')
                self.version_btn.setStyleSheet('background:#145a3d;color:#e6ffee')
            return
        if key=='update-download':
            self.update_ready(data)
            return
        if key=='omm':
            if self.orbit_progress_dialog:
                self.orbit_progress_dialog.close()
                self.orbit_progress_dialog=None
            self.orbit_quiet=False
            self.populate_catalog(data)
            self.refresh_passes()
            self.log(f'Catálogo atualizado: {len(data)} objetos OMM')
        elif key.startswith('tx:'):
            ident=key.split(':')[1]
            if ident==self.sat_combo.currentData():
                self.choose_cached_modes(int(ident))
            self.refresh_tracked_table()
            if self.config.values.get("satellite_selection") is None:self.refresh_passes()
            self.log(f'Transponders SatNOGS atualizados para NORAD {ident}: {len(data)}')
            self.pass_rows[ident]=data
            self.update_next_indicator()
        elif key=='passes':
            if self._pass_refresh_sat!=str(self.sat_combo.currentData() or ""):
                self._passes_refresh_again=False
                self.refresh_passes()
                return
            self.passes=data[:100]
            from .alerts import sync_with_passes
            sync_with_passes(self.config.values.get("pass_alerts",[]),self.passes)
            self.render_pass_table()
            window=int(self.config.values.get("pass_window_hours",36) or 36)
            self.log(f'Previsão: {len(data)} passagens nas próximas {window} h (lista limitada a 100)')
            self.update_next_indicator()
            self.prefetch_upcoming_modes()
            if self._passes_refresh_again:
                self._passes_refresh_again=False
                self.refresh_passes()

    def background_error(self,key,message):
        self.pending_jobs.discard(key)
        self.log(f'Falha {key}: {message}')
        if key=="rig" and getattr(self,"sdr_panel",None) is not None:
            self.sdr_panel.rig_failed(message)
        if self.rotor_failed(key,message):
            return
        if key in ("geo-ip","geo-gps"):
            self.location_status.setText(f"Localização não obtida: {message}. Coordenadas preservadas.")
            return
        if key=="tx-batch":
            self.refresh_catalog_freq.setEnabled(True)
            self.stop_catalog_freq.setEnabled(False)
            if self.frequency_progress_dialog:
                self.frequency_progress_dialog.close()
                self.frequency_progress_dialog=None
            self.catalog_progress.setText("SatNOGS: falha, cache anterior preservado")
            return
        if key=="cat-swap":
            self.cat_tune_status.setText("A/B não aplicado: "+message[:200])
            QMessageBox.warning(self,"Inverter MAIN↔SUB",message)
            return
        if key=="cat-connect":
            self.cat_connecting=False
            self.cat_indicator.setEnabled(True)
            self.connection.setEnabled(True)
            self.connection.setText("Conectar")
            self.cat_diagnose.setEnabled(False)
            self.cat_indicator.setText("CAT")
            self.cat_indicator.setToolTip("CAT indisponível · "+message[:160])
            self.cat_indicator.setStyleSheet(top_button_style("color:#ffe7e7;background:#783437;border:1px solid #db565e"))
            from .cat import port_error_text
            friendly,advice=port_error_text(message,str(self.config.values.get("port","") or ""))
            friendly+=". "+("Confira COM, cabo, driver e Configurações." if "indisponível" in friendly else "Veja LOGs / CAT.")
            self.cat_tune_status.setText(friendly)
            self.cat_tune_status.setToolTip(message)
            self.log("CAT: falha ao conectar: "+message)
            if not self.cat_connect_was_startup:
                if not getattr(self,"_cat_after_scan",False):
                    # v1.5.0: porta salva falhou → procura o rádio nas demais portas
                    self.cat_tune_status.setText("Porta salva não respondeu · procurando o rádio…")
                    QTimer.singleShot(0,self.start_cat_scan)
                else:
                    self.show_cat_port_error(message)
            self._cat_after_scan=False
            return
        if key=="cat-readback":
            self.cat_consecutive_failures+=1
            self.cat_retry_after=time.monotonic()+min(
                8.0,0.5*2**min(4,self.cat_consecutive_failures))
            self.last_freqs=(None,None)
            self.cat_tune_status.setText(
                "CAT: leitura FA/FB falhou · reconecte a porta se necessário · "
                "tentativa automática em instantes")
            self.pred_cat_status.setText("CAT · leitura FA/FB não confirmada: "+message[:105])
            return
        if key=="cat-track":
            # A CAT timeout/readback mismatch must not silently turn off
            # automatic tracking forever. Back off, read current SAT/FA/FB
            # and reinitialize with fresh satellite/mode if still authorized.
            self.cat_consecutive_failures+=1
            self.cat_retry_after=time.monotonic()+min(8.0,0.5*2**min(4,self.cat_consecutive_failures))
            self.last_freqs=(None,None)
            self.cat_autotune_requested_generation=-1
            self.cat_tune_status.setText(
                f"CAT: resposta não confirmada · nova tentativa automática em "
                f"{max(1,round(self.cat_retry_after-time.monotonic()))} s · "+message[:110])
            self.log("CAT contínuo: falha recuperável, reconsultando SAT/FA/FB: "+message)
            if self.radio.connected and "cat-poll" not in self.pending_jobs:
                self.background("cat-poll",self.radio.poll_tracking)
            return
        if key=="logs-export":
            self.export_logs.setEnabled(True)
            QMessageBox.warning(self,"Erro ao exportar log",message)
            return
        if key=="cat-autotune":
            was_manual=self.cat_tune_manual_request
            self.cat_tune_manual_request=False
            # A failed write/readback is not a failed *connection*.  The radio
            # can still answer ID/SA/FA/FC after rejecting a requested tune.
            # Keep the connection indicator independent of tune status.
            self.cat_tune_status.setText("SINTONIA NÃO APLICADA: "+message)
            self.cat_tune_status.setToolTip(
                "O erro de sintonia não significa que a porta CAT desconectou. "
                "Detalhes: "+message)
            if self.radio.connected:
                self.log("CAT: verificando comunicação após falha de sintonia (somente leitura)")
                # Verify an actual response before changing any connection LED.
                # background() safely coalesces requests if polling is in progress.
                self.background("cat-poll",self.radio.poll)
            else:
                self.last_cat_success=None
                self.cat_indicator.setText("CAT")
                self.cat_indicator.setToolTip("CAT desconectado · clique para conectar")
                self.cat_indicator.setStyleSheet(top_button_style("color:#ffe7e7;background:#783437;border:1px solid #db565e"))
            if was_manual:
                QMessageBox.warning(self,"Falha ao sintonizar TS-2000",
                                    "O rádio não confirmou a sintonia solicitada. "
                                    "Isso não significa, necessariamente, perda da conexão CAT.\n\n"
                                    +message+"\n\nVeja também LOGs / CAT.")
            self.cat_consecutive_failures+=1
            self.cat_retry_after=time.monotonic()+min(
                8.0,0.5*2**min(4,self.cat_consecutive_failures))
            self.last_freqs=(None,None)
            self.cat_autotune_requested_generation=-1
            if self.cat_tracking_armed and self.radio.connected:
                self.cat_tune_status.setText(
                    "CAT: sintonia pendente · tentando novamente automaticamente · "+message[:110])
            return
        if key=="cat-diagnostic":
            self.cat_diagnose.setEnabled(self.radio.connected)
            self.cat_tune_status.setText("CAT: diagnóstico falhou · "+message)
            QMessageBox.warning(self,"Falha no diagnóstico CAT",message)
            return
        if key=="cat-poll":
            self.cat_live_label.setText("RÁDIO REAL (CAT) · erro de leitura")
            self.cat_sat_orientation.setText("SAT: sem resposta atual")
            self.cat_indicator.setText("CAT")
            self.cat_indicator.setToolTip("CAT sem resposta atual · ver LOGs / CAT")
            self.cat_indicator.setStyleSheet(top_button_style("color:#ffead3;background:#755225;border:1px solid #e0aa55"))
            self.map_radio_label.setText("CAT erro de leitura · dados desatualizados")
            self.map_radio_label.setStyleSheet("color:#e98b81;font-weight:700")
            self.cat_status.setText("● Erro de leitura CAT")
            self.cat_status.setStyleSheet("color:#e98b81;font-size:12px")
            self.cat_rx.setText("RX / DOWNLINK (CAT)\n—")
            self.cat_tx.setText("TX / UPLINK (CAT)\n—")
            self.cat_details.setText("Leitura falhou · confira LOGs / CAT")
        if key.startswith('update-'):
            self.version_btn.setText('Verificação indisponível')
            if self.update_dialog:
                self.update_dialog.close()
                self.update_dialog=None
            if key=='update-download' and getattr(self,'_auto_update_running',False):
                # v1.7.0: falha no OTA automático não repete em laço (nova tentativa em 6 h) nem bloqueia o uso.
                self._auto_update_running=False
                self._auto_update_failed={'version':getattr(self.available_update,'version',''),'at':time.time()}
                self.version_btn.setText('Atualização automática falhou · clique para tentar')
                self.log('Atualização automática falhou: '+message)
            elif key=='update-download' or self.manual_update_requested:
                QMessageBox.warning(self,'Falha de atualização',message)
            self.manual_update_requested = False
        if key=='passes' and self._passes_refresh_again:
            self._passes_refresh_again=False
            self.refresh_passes()
        if key=='trail':
            self.map_desc.setText(f"Falha no cálculo da trajetória: {message}")
        if key=='omm':
            if self.orbit_progress_dialog:
                self.orbit_progress_dialog.close()
                self.orbit_progress_dialog=None
            if getattr(self,"orbit_quiet",False):   # v1.8.1: falha em segundo plano só no log
                self.orbit_quiet=False
                return
            self.summary.setText('Sem atualização: usando cache OMM, se existente')
        if key.startswith('photo:') and key.split(':')[1]==str(self.sat_combo.currentData()):
            self.photo.setHtml(photo_html(None))

    def apply_named_defaults(self):
        """v1.9.7: marca uma única vez os satélites padrão conhecidos só pelo nome (ex.: HADES-E2)."""
        c=self.config.values
        applied=list(c.get("named_defaults_applied") or [])
        changed=False
        for name in DEFAULT_SATELLITE_NAMES:
            if name in applied:
                continue
            key=normalized_satellite_search(name)
            found=[ident for ident,obj in self.omm.items()
                   if key in {normalized_satellite_search(n) for n in
                              [obj.get("OBJECT_NAME","")]+list(obj.get("ALT_NAMES",[]))}]
            if not found:
                continue          # ainda não está no catálogo: tenta de novo na próxima atualização
            selection=c.get("satellite_selection")
            if selection is not None and found[0] not in [str(n) for n in selection]:
                c["satellite_selection"]=[str(n) for n in selection]+[found[0]]
            applied.append(name)
            changed=True
            self.log(f"Satélite padrão {name} (NORAD {found[0]}) marcado")
        if changed:
            c["named_defaults_applied"]=applied
            self.config.save()

    # v1.10.3: satélites confirmados em uso nos últimos 30 dias (AMSAT) ------------------------------------
    def satellite_in_use(self,ident):
        obj=self.omm.get(str(ident),{})
        return self.amsat.in_use(ident,str(obj.get("OBJECT_NAME","")))

    def in_use_text(self,ident):
        """'em uso hoje' / 'em uso há 3 d' quando há relato Heard/Crew Active em 30 dias; vazio sem confirmação."""
        if not self.satellite_in_use(ident):return ""
        obj=self.omm.get(str(ident),{})
        age=amsat_activity.age_text(self.amsat.last_in_use(ident,str(obj.get("OBJECT_NAME",""))))
        return "em uso hoje" if age=="hoje" else "em uso "+age

    def in_use_tooltip(self,ident):
        obj=self.omm.get(str(ident),{})
        when=self.amsat.last_in_use(ident,str(obj.get("OBJECT_NAME","")))
        stamp=datetime.fromtimestamp(when,timezone.utc).strftime("%d/%m/%Y %H:%M UTC") if when else "—"
        return f"Último relato Heard/Crew Active à AMSAT: {stamp}"

    def in_use_filter_active(self,name):
        """Sem dado de 30 dias (primeira leitura ainda não feita) o filtro não esconde nada."""
        box=getattr(self,name,None)
        return bool(box is not None and box.isChecked() and self.amsat.available)

    def in_use_summary(self):
        if not self.amsat.available:
            return "AMSAT: sem dados de uso ainda; o filtro Em uso (30 d) não esconde nada até a primeira leitura."
        return f"AMSAT: {self.amsat.count_in_use()} satélites confirmados em uso nos últimos 30 dias"

    def update_in_use_tooltips(self):
        for box in (getattr(self,"sat_in_use",None),getattr(self,"catalog_in_use",None)):
            if box is not None:box.setToolTip(IN_USE_TIP+"\n"+self.in_use_summary())

    def change_in_use_filter(self,*args):
        self.config.values["sat_in_use_filter"]=self.sat_in_use.isChecked()
        self.config.values["catalog_in_use_filter"]=self.catalog_in_use.isChecked()
        self.config.save()
        self.update_in_use_tooltips()
        self.filter_sats(self.search.text())
        self.refresh_satellite_table()

    # v1.11.0: status AMSAT das últimas 24 h, como no Android -----------------------------------------------
    def amsat_entries(self,ident):
        obj=self.omm.get(str(ident),{})
        return self.amsat.entries_for(ident,str(obj.get("OBJECT_NAME","")))

    def amsat_badge(self,ident,tx_text=None):
        if tx_text is None and str(ident)==str(self.sat_combo.currentData() or ""):
            tx_text=f"{self.mode_combo.currentText()} {self.rx_mode.currentText()}"
        return amsat_activity.badge(self.amsat_entries(ident),tx_text or "")

    def amsat_badge_text(self,badge):
        if badge is None:
            return ""
        from .i18n_runtime import tr
        label_=tr(amsat_activity.STATUS_LABELS.get(badge["status"],"Sem relatos"))
        age=tr(amsat_activity.hours_text(badge["last"]))
        mode=badge["entry"].get("mode","")
        return "● "+label_+(" "+age if age else "")+(f" ({mode})" if mode else "")

    def amsat_hidden(self,ident):
        """Opção "Esconder satélites não ouvidos": só com dado recente e todos os relatos de 24 h "Not Heard"."""
        if not self.config.values.get("hide_not_heard",False) or not self.amsat.fresh():
            return False
        return amsat_activity.only_not_heard(self.amsat_entries(ident))

    def update_amsat_status(self):
        ident=str(self.sat_combo.currentData() or "")
        badge=self.amsat_badge(ident) if ident else None
        if badge is None:
            self.amsat_status.setText("AMSAT —")
            self.amsat_status.setStyleSheet("font-size:12px;font-weight:700;color:#9aa9b5")
            from .i18n_runtime import tr
            self.amsat_status.setToolTip("AMSAT 24 h: "+tr("sem dados deste satélite")+"\n"+amsat_activity.ATTRIBUTION)
            self.amsat_report_button.setEnabled(False)
            return
        color=amsat_activity.STATUS_COLORS.get(badge["status"],"#9aa9b5")
        self.amsat_status.setText("AMSAT "+self.amsat_badge_text(badge))
        self.amsat_status.setStyleSheet(f"font-size:12px;font-weight:700;color:{color}")
        lines=[]
        for e in self.amsat_entries(ident):
            lines.append(f"{e['display']}: {amsat_activity.STATUS_LABELS.get(e['status'],'Sem relatos')}"
                         +(" "+amsat_activity.hours_text(e['last']) if e['last'] else ""))
        self.amsat_status.setToolTip("\n".join(["AMSAT 24 h"]+lines+["",amsat_activity.ATTRIBUTION]))
        self.amsat_report_button.setEnabled(True)

    def open_amsat_report(self):
        ident=str(self.sat_combo.currentData() or "")
        entries=self.amsat_entries(ident)
        if not entries:
            QMessageBox.information(self,"Relatar à AMSAT","A AMSAT não lista este satélite.")
            return
        from .amsat_report_dialog import AmsatReportDialog
        AmsatReportDialog(self,entries,self.sat_combo.currentText()).exec()

    def open_qso_log(self):
        from .qso_dialog import QsoDialog
        dlg=getattr(self,"_qso_dialog",None)
        if dlg is None:
            dlg=self._qso_dialog=QsoDialog(self)
        if not dlg.call.text().strip():
            dlg.prefill()
        dlg.show();dlg.raise_();dlg.activateWindow()

    def refresh_amsat_activity(self):
        data_dir=self.config.dir
        self.background("amsat-activity",lambda:amsat_activity.fetch(data_dir))

    def amsat_activity_loaded(self,activity):
        self.amsat=activity
        self.update_amsat_status()
        self.update_in_use_tooltips()
        self.log(self.in_use_summary())
        self.filter_sats(self.search.text())
        self.refresh_satellite_table()

    def enabled_satellite_ids(self):
        c=self.config.values
        manual=c.get("satellite_selection")
        if manual is not None:
            return [str(n) for n in manual if str(n) in self.omm]
        # Never scan tens of thousands of SatNOGS files for automatic suggestions.
        rows={ident:load_transmitters(self.config.dir,int(ident))
              for ident in self.omm if ident in CANDIDATES}
        suggested=choose_satellites(self.omm,rows,c.get("radio_modes",[]),
                                    c.get("radio_bands",[]),c.get("satellite_selection"))
        # Seleção automática sempre inclui os satélites padrão presentes no catálogo.
        return list(dict.fromkeys([n for n in DEFAULT_SATELLITES if n in self.omm]+suggested))

    # v1.10.4: escolher satélites pelo tipo de operação (FM, SSB, CW, dados, SSTV, APRS)
    def build_mode_filter(self,config_key,catalog):
        button=QPushButton("Modos: todos")
        button.setToolTip(MODE_FILTER_TIP)
        menu=QMenu(button)
        actions={}
        initial={str(m).upper() for m in (self.config.values.get(config_key) or [])}
        for mode in OPERATION_MODES:
            action=menu.addAction(OPERATION_LABELS[mode])
            action.setCheckable(True)
            action.setChecked(mode in initial)
            action.toggled.connect(self.change_mode_filter)
            actions[mode]=action
        menu.addSeparator()
        every=menu.addAction("Todos os modos")
        every.triggered.connect(lambda checked=False,a=actions:self.clear_mode_filter(a))
        if catalog:
            mark=menu.addAction("Marcar os satélites destes modos")
            mark.setToolTip("Marca para rastreio todos os satélites que aparecem com o filtro atual")
            mark.triggered.connect(self.mark_mode_satellites)
        button.setMenu(menu)
        button.setText(self.mode_button_text(actions))
        return button,actions

    def mode_filter(self,name):
        actions=getattr(self,name,None) or {}
        return {mode for mode,action in actions.items() if action.isChecked()}

    def mode_button_text(self,actions):
        chosen=[OPERATION_LABELS[m] for m,a in actions.items() if a.isChecked()]
        if not chosen:return "Modos: todos"
        return "Modos: "+" · ".join(chosen)

    def satellite_modes(self,ident):
        cache=getattr(self,"_operation_modes_cache",None)
        if cache is None:
            cache=self._operation_modes_cache={}
        ident=str(ident)
        if None not in cache:
            # só quem tem tx_<norad>.json ou cadastro manual pode ter canal: evita abrir milhares de arquivos
            try:
                names={p.name for p in Path(self.config.dir).glob("tx_*.json")}
            except OSError:
                names=set()
            cache[None]=names|{f"tx_{r['norad']}.json" for r in manual_sats.load(self.config.dir)}
        if ident not in cache:
            if f"tx_{ident}.json" not in cache[None]:
                cache[ident]=set()
                return cache[ident]
            try:
                rows=load_transmitters(self.config.dir,int(ident))
            except Exception:
                rows=[]
            cache[ident]=satellite_operation_modes(rows)
        return cache[ident]

    def change_mode_filter(self,*args):
        for key,name,button in (("sat_mode_filter","sat_mode_actions","sat_mode_button"),
                                ("catalog_mode_filter","catalog_mode_actions","catalog_mode_button")):
            actions=getattr(self,name,None)
            if actions is None:continue
            self.config.values[key]=[m for m in OPERATION_MODES if actions[m].isChecked()]
            getattr(self,button).setText(self.mode_button_text(actions))
        self.config.save()
        if hasattr(self,"sat_list"):self.filter_sats(self.search.text())
        if hasattr(self,"catalog_table"):self.refresh_satellite_table()

    def clear_mode_filter(self,actions):
        for action in actions.values():
            action.blockSignals(True)
            action.setChecked(False)
            action.blockSignals(False)
        self.change_mode_filter()

    def mark_mode_satellites(self):
        """Marca para rastreio, de uma vez, todos os satélites que o filtro de modo mostra."""
        if not self.mode_filter("catalog_mode_actions"):
            self.catalog_progress.setText("Escolha ao menos um modo para marcar os satélites")
            return
        updated,affected=change_selection(self.omm,self.catalog_filtered_ids(),
            self.enabled_satellite_ids(),True,True)
        if not affected:
            self.catalog_progress.setText("Nenhum satélite corresponde à pesquisa")
            return
        self.config.values["satellite_selection"]=updated
        self.config.save()
        self.refresh_satellite_table()
        self.refresh_tracked_table()
        self.filter_sats(self.search.text())
        self.refresh_passes()
        self.catalog_progress.setText(f"Seleção salva: {len(updated)} de {len(self.omm)} satélites · ação em {len(affected)} registros")
        self.log(f"Seleção por modo: marcados {len(affected)} satélites (sem CAT)")

    def suggested_mode_text(self,ident):
        c=self.config.values
        info=capability(ident,load_transmitters(self.config.dir,int(ident)),
                        c.get("radio_modes",[]),c.get("radio_bands",[]))
        return render_service(info["modes"])

    def filter_tracked_satellites(self,*args):
        """Hide only nonmatching rows; never modify stored checked NORAD IDs."""
        if not hasattr(self,"tracked_table"):return
        text=self.tracked_search.text() if hasattr(self,"tracked_search") else ""
        normalize=lambda value: "".join(c for c in unicodedata.normalize("NFKD",str(value).casefold())
                                         if not unicodedata.combining(c))
        query=normalize(text).strip()
        count=0
        for index in range(self.tracked_table.rowCount()):
            name=self.tracked_table.item(index,1)
            row_text=name.text() if name is not None else ""
            show=query in normalize(row_text)
            self.tracked_table.setRowHidden(index,not show)
            count+=int(show)
        enabled=len(self.enabled_satellite_ids()) if self.omm else 0
        if hasattr(self,"tracked_search_summary"):
            self.tracked_search_summary.setText(
                f"{count} resultados de {self.tracked_table.rowCount()} satélites · {enabled} habilitados")

    def refresh_tracked_table(self):
        if not hasattr(self,"tracked_table"):return
        self._loading_satellites=True
        try:
            selected=set(self.enabled_satellite_ids())
            query=normalized_satellite_search(self.tracked_search.text())
            rows=[(sid,obj) for sid,obj in self.omm.items()
                  if not query or query in satellite_search_text(sid,obj)]
            rows.sort(key=lambda p:p[1].get("OBJECT_NAME",""))
            self._tracked_result_count=len(rows)
            rows=rows[:350]
            self.tracked_table.setRowCount(len(rows))
            for i,(ident,obj) in enumerate(rows):
                checkbox=QTableWidgetItem("")
                checkbox.setFlags(checkbox.flags()|Qt.ItemIsUserCheckable)
                checkbox.setData(Qt.UserRole,ident)
                checkbox.setCheckState(Qt.Checked if ident in selected else Qt.Unchecked)
                self.tracked_table.setItem(i,0,checkbox)
                self.tracked_table.setItem(i,1,QTableWidgetItem(f'{obj.get("OBJECT_NAME",ident)} ({ident})'))
                info=capability(ident,load_transmitters(self.config.dir,int(ident)),
                                self.config.values.get("radio_modes",[]),
                                self.config.values.get("radio_bands",[]))
                self.tracked_table.setItem(i,2,QTableWidgetItem(f'{render_service(info["modes"])} · {info["notice"]}'))
        finally:
            self._loading_satellites=False
        self.filter_tracked_satellites()

    def satellite_checked(self,row,col):
        if self._loading_satellites or col!=0:return
        # Only the edited checkbox changes. Hidden/paged satellite selections
        # must never be erased by rebuilding the table from visible rows.
        item=self.tracked_table.item(row,0)
        if item is None:return
        ident=str(item.data(Qt.UserRole))
        ids=set(self.enabled_satellite_ids())
        if item.checkState()==Qt.Checked:ids.add(ident)
        else:ids.discard(ident)
        self.config.values["satellite_selection"]=sorted(ids)
        self.config.save()
        self.filter_sats(self.search.text())
        self.refresh_passes()
        self.filter_tracked_satellites()

    def bulk_select_satellites(self,select):
        self.config.values["satellite_selection"]=list(self.omm) if select else []
        self.config.save();self.refresh_tracked_table();self.filter_sats(self.search.text());self.refresh_passes()

    def restore_auto_selection(self):
        self.config.values["satellite_selection"]=None
        self.config.save();self.refresh_tracked_table();self.filter_sats(self.search.text());self.refresh_passes()

    def save_profile(self):
        modes=[name for name,w in self.station_modes.items() if w.isChecked()]
        bands=[name for name,w in self.station_bands.items() if w.isChecked()]
        if not modes or not bands:
            QMessageBox.warning(self,"Perfil inválido","Escolha ao menos um modo e uma banda.");return
        self.config.values.update({"radio_modes":modes,"radio_bands":bands})
        self.config.save();self.refresh_tracked_table();self.filter_sats(self.search.text());self.refresh_passes()

    def fill_radio_models(self,brand=None):
        brand=brand or self.radio_brand.currentText()
        current=self.radio_model.currentText()
        self.radio_model.blockSignals(True)
        self.radio_model.clear()
        self.radio_model.addItems(RADIO_MODELS.get(brand,["TS-2000"]))
        if self.radio_model.findText(current)>=0:
            self.radio_model.setCurrentText(current)
        self.radio_model.blockSignals(False)
        self.radio_model_changed(self.radio_model.currentText())

    def radio_model_changed(self,model):
        hint=RADIO_MODEL_HINTS.get(model,"")
        if hasattr(self,"radio_model_hint"):
            self.radio_model_hint.setText(hint)
            self.radio_model_hint.setVisible(bool(hint))
        if model and model in RADIO_RIG_KEYS:   # velocidade de fábrica sugerida
            self.baud_combo.setCurrentText(RADIO_DEFAULT_BAUD.get(model,self.baud_combo.currentText()))

    def connect_external_radio(self,model,port):
        """v1.11.2: IC-9700 / FTX-1 escolhidos em Configurações → Rádio. Usa os drivers do painel de equipamentos
        (mesmo rádio no RX e no TX) e pede a autorização do Doppler automático, sem PTT."""
        panel=getattr(self,"sdr_panel",None)
        if panel is None:
            QMessageBox.warning(self,"CAT",f"Painel de equipamentos indisponível para o {model}.");return
        key=RADIO_RIG_KEYS[model]
        baud=int(self.baud_combo.currentText())
        self.config.values.update({"radio_brand":self.radio_brand.currentText(),"radio_model":model,"port":port,
                                   "rx_device":key,"tx_device":key,"ft817_port":port,"ft817_baud":baud})
        if model=="IC-9700":
            self.config.values["icom_address"]=0xA2
        self.config.save()
        for combo,value in ((panel.rx_dev,key),(panel.tx_dev,key)):
            panel._select(combo,value)
        panel.ft_port.setCurrentText(port)
        panel.ft_baud.setCurrentText(str(baud))
        if model=="IC-9700":
            panel._select(panel.icom_model,0xA2)
        panel.connect_rigs()
        rig=panel.rx_rig
        if rig is None:
            QMessageBox.warning(self,"CAT",f"{model} não respondeu em {port} {baud}.\n\n{panel.rig_status.text()}");return
        self.radio_label.setText(f"CAT: {rig.name} em {port} {baud} · Doppler pelo painel de equipamentos")
        self.log(f"{model} conectado pela aba Configurações → Rádio ({port} {baud})")
        if (model=="IC-9700" and self.config.values.get("frequency_style","radio10")=="radio10"
                and not self.config.values.get("freq_1hz_auto_done")):
            # v1.11.3 (sugestão do PY2LGR): o IC-9700 mostra 1 Hz; uma vez só, para respeitar a escolha do operador
            self.config.values["freq_1hz_auto_done"]=True
            self.freq_style_combo.setCurrentIndex(max(0,self.freq_style_combo.findData("radio1")))
            self.log("Formato de frequência: 1 Hz, igual ao display do IC-9700 (Configurações → Aparência)")
        if not panel.rig_doppler.isChecked():
            panel.rig_doppler.setChecked(True)   # pede a confirmação do operador

    def connect_from_settings(self):
        port=self.ports.currentText().strip()
        if not port:
            QMessageBox.warning(self,"Porta CAT","Selecione ou digite a porta COM.");return
        model=self.radio_model.currentText()
        if model in RADIO_RIG_KEYS:
            self.connect_external_radio(model,port);return
        if self.radio.connected:
            QMessageBox.information(self,"CAT","Rádio já conectado; desconecte antes de alterar a porta.");return
        self.config.values.update({"radio_brand":"Kenwood","radio_model":"TS-2000","port":port})
        self.config.save()
        if self.ports.findText(port)<0:self.ports.addItem(port)
        self.ports.setCurrentText(port)
        self.toggle_connection()

    def set_alarm_option(self,name,enabled):
        self.config.values[name]=bool(enabled)
        self.config.save()

    def save_orbit_groups(self):
        chosen=[g for g,w in self.orbit_group_checks.items() if w.isChecked()]
        if not chosen:
            QMessageBox.warning(self,"Categorias","Selecione pelo menos uma categoria.")
            return
        self.config.values["orbit_groups"]=chosen
        self.config.save()
        self.refresh_catalog(force=True)

    def change_auto_cat(self,enabled):
        if enabled and QMessageBox.question(
            self,"Autorizar CAT automático",
            "O aplicativo acompanhará continuamente as frequências FA/FB conforme o Doppler, aproximadamente a cada segundo, enquanto conectado e com SAT ativo. Não transmite nem aciona PTT. Habilitar?",
            QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:
            self.auto_cat.blockSignals(True)
            self.auto_cat.setChecked(False)
            self.auto_cat.blockSignals(False)
            enabled=False
        self.config.values["cat_auto_select"]=bool(enabled)
        self.config.save()
        if enabled:
            self.cat_tracking_armed=True
            self.last_freqs=(None,None)
            self.cat_autotune_requested_generation=-1
            self.auto_tune_selected_satellite()
        else:
            self.cat_tracking_armed=False
            self.cat_selection_generation+=1
            self.cat_tune_status.setText("Auto CAT desligado · frequências não serão alteradas automaticamente")

    def save_tle_settings(self):
        self.config.values["tle_update_hours"]=int(self.tle_hours.value())
        self.config.save();self.log("Intervalo de atualização orbital salvo.")

    def change_web_settings(self,*args):
        self.config.values['web_enabled']=self.web_enabled.isChecked()
        self.config.values['web_allow_lan']=self.web_lan.isChecked()
        self.config.values['web_port']=int(self.web_port.value())
        self.config.values['web_session_hours']=int(self.web_session_hours.value())
        controls=self.web_controls.isChecked()
        if controls and not self.config.values.get('web_pin_hash'):
            self.web_controls.blockSignals(True);self.web_controls.setChecked(False);self.web_controls.blockSignals(False)
            controls=False
            self.web_status.setText('Defina o PIN da estação antes de permitir controle pela rede.')
        self.config.values['web_controls']=controls
        self.config.save()
        self.stop_web_server()
        if self.web_enabled.isChecked():
            self.start_web_server()
        else:
            self.web_status.setText('Interface Web desativada')
            self.web_refresh_diagnostics()

    def web_save_pin(self):
        from .web_ui import pin_hash, valid_pin
        import secrets as _secrets
        pin=self.web_pin.text().strip()
        if not valid_pin(pin):
            self.web_status.setText('PIN inválido: use de 4 a 12 dígitos.')
            return
        salt=_secrets.token_hex(16)
        self.config.values['web_pin_salt']=salt
        self.config.values['web_pin_hash']=pin_hash(pin,salt)
        self.config.save()
        self.web_pin.clear()
        self.web_pin.setPlaceholderText('definido')
        if self.web_server is not None:
            self.web_server.pin_salt=salt
            self.web_server.pin_hash_value=self.config.values['web_pin_hash']
        self.web_status.setText('PIN da estação salvo.')
        self.log('Web: PIN da estação alterado')

    def stop_web_server(self):
        if self.web_server is not None:
            self.web_server.stop()
            self.web_server=None
        timer=getattr(self,'web_timer',None)
        if timer is not None:
            timer.stop()

    def start_web_server(self):
        if self.web_server is not None:
            return True
        c=self.config.values
        try:
            server=LocalStatusServer(
                lan=bool(c.get('web_allow_lan',False)),
                port=int(c.get('web_port',8094)),
                map_path=Path(__file__).with_name('map.html'),
                controls=bool(c.get('web_controls',False)) and bool(c.get('web_pin_hash')),
                pin_hash_value=c.get('web_pin_hash',''),pin_salt=c.get('web_pin_salt',''),
                session_hours=int(c.get('web_session_hours',8)))
            server.start()
            self.web_server=server
            self._web_events_seen=0
            if getattr(self,'web_timer',None) is None:
                self.web_timer=QTimer(self)
                self.web_timer.timeout.connect(self.web_tick)
            self.web_timer.start(500)
            self._web_firewall=None
            if server.lan and sys.platform=='win32':
                from .web_ui import firewall_rule_present
                self.background('web-firewall',lambda port=server.port:firewall_rule_present(port))
            self.publish_web_snapshot(force=True)
            access=server.url
            if not access:
                access=f'http://IP-DA-REDE:{server.port}/?key={server.key}'
            self.web_status.setText('Interface Web ativa · '+access)
            self.web_status.setToolTip('Link de acesso LAN com chave; não compartilhe fora da rede.')
            self.log('Painel Web iniciado · LAN habilitada' if server.lan else 'Painel Web local iniciado')
            if server.controls:
                self.log('Painel Web: controle pela rede habilitado (com PIN; PTT/TX nunca)')
            self.web_refresh_diagnostics()
            return True
        except (OSError,ValueError) as exc:
            self.web_server=None
            self.web_status.setText('Falha ao iniciar Web: '+str(exc))
            self.log('Falha ao iniciar painel Web: '+str(exc))
            return False

    def web_tick(self):
        """Thread da janela: aplica pedidos do navegador, copia eventos para o log e atualiza o diagnóstico."""
        server=self.web_server
        if server is None:
            return
        events=list(server.events)
        seen=min(getattr(self,'_web_events_seen',0),len(events))
        if len(events)==server.events.maxlen and seen==len(events):
            seen=len(events)
        for line in events[seen:]:
            self.log('Web: '+line)
        self._web_events_seen=len(events)
        for cmd in server.drain_commands():
            self.apply_web_command(cmd)
        self._web_diag_tick=getattr(self,'_web_diag_tick',0)+1
        if self._web_diag_tick%4==0:
            self.web_refresh_diagnostics()

    def apply_web_command(self,cmd):
        """Executa um pedido validado do navegador. Nunca há PTT/TX aqui."""
        server=self.web_server
        if server is None or not server.controls:
            return False
        action,value,ip=cmd.get('action'),cmd.get('value'),cmd.get('ip','?')
        who=f'Web ({ip})'
        if action=='select_satellite':
            idx=self.sat_combo.findData(value)
            if idx<0:
                idx=self.sat_combo.findText(str(value))
            if idx<0:
                self.log(who+': satélite não encontrado na lista: '+str(value));return False
            self.sat_combo.setCurrentIndex(idx)
            self.log(who+': satélite '+self.sat_combo.currentText())
        elif action=='auto_cat':
            self.auto_cat.setChecked(bool(value))
            self.log(who+': Auto CAT '+('ligado' if value else 'desligado'))
        elif action=='ab':
            self.log(who+': A/B')
            self.toggle_main_sub()
        elif action=='rx_only':
            if bool(value)!=bool(self.config.values.get('rx_only',False)):
                self.toggle_rx_only()
            self.log(who+': RX ONLY '+('ligado' if value else 'desligado'))
        elif action in ('rotor_track','rotor_park','rotor_stop'):
            if not self.rotor_cfg('rotor_enabled'):
                self.log(who+': rotor desativado nas Configurações');return False
            if action=='rotor_track':
                self.rotor_set_auto(bool(value),'rastreamento pausado pela rede, '+str(ip))
                self.log(who+': rastreamento do rotor '+('pedido' if value else 'desligado'))
            elif action=='rotor_park':
                self.log(who+': estacionar rotor');self.rotor_park_manual()
            else:
                self.rotor_set_auto(False,'PARAR pela rede, '+str(ip))
        else:
            return False
        self.publish_web_snapshot(force=True)
        return True

    def web_refresh_diagnostics(self):
        label=getattr(self,'web_diag',None)
        combo=getattr(self,'web_addresses',None)
        server=self.web_server
        if label is None:
            return
        if server is None:
            label.setText('Servidor: parado')
            if combo is not None:combo.clear()
            return
        d=server.diagnostics()
        if combo is not None:
            current=[combo.itemText(i) for i in range(combo.count())]
            if current!=d['addresses']:
                combo.clear();combo.addItems(d['addresses'])
                fm=combo.fontMetrics()
                widest=max([fm.horizontalAdvance(a) for a in d['addresses']]+[fm.horizontalAdvance('http://192.168.100.100:8094/')])
                combo.setFixedWidth(widest+48)
        parts=[f"Servidor: escutando na porta {d['port']}" if d['listening'] else 'Servidor: parado']
        if d['lan']:
            fw=getattr(self,'_web_firewall',None)
            if sys.platform=='win32':
                parts.append('Firewall: '+('regra presente' if fw else 'regra ausente' if fw is False else 'verificando…'))
            if not d['addresses']:
                parts.append('Nenhum IPv4 de rede local encontrado')
        parts.append('Último acesso remoto: '+(d['last_remote'] or 'nenhum'))
        active=d['remote_active']
        parts.append('Navegador remoto ativo agora: '+(', '.join(active) if active else 'não'))
        if d['controls']:
            parts.append('Controle pela rede: LIGADO')
        label.setText(' · '.join(parts))

    def web_request_firewall(self):
        from .web_ui import request_windows_firewall_rule, firewall_rule_present
        port=int(self.web_port.value())
        self.web_status.setText('Pedindo ao Windows para liberar a porta TCP '+str(port)+'…')
        def task():
            ok,msg=request_windows_firewall_rule(port)
            return ok,msg,firewall_rule_present(port)
        self.background('web-firewall-add',task)

    def web_rotate_key(self):
        if self.web_server is None:
            self.web_status.setText('Interface Web desativada');return
        self.web_server.rotate_key()
        self.log('Web: chave de acesso renovada; links antigos e sessões abertas perderam o acesso')
        self.web_status.setText('Nova chave · '+(self.web_server.url or 'IP da LAN não detectado'))
        self.web_refresh_diagnostics()

    def open_web_dashboard(self):
        if not self.start_web_server():
            QMessageBox.warning(self,'Interface Web','Não foi possível iniciar o servidor. Confira a porta TCP nas Configurações.')
            return
        import webbrowser
        url=self.web_server.url
        if not url:
            self.web_status.setText('IP da LAN não detectado · use o IP local do computador e o link com chave')
            return
        webbrowser.open(url)

    def copy_web_url(self):
        if not self.start_web_server():
            return
        combo=getattr(self,'web_addresses',None)
        url=combo.currentText() if combo is not None and combo.currentText() else self.web_server.url
        if not url:
            url=f'http://IP-DA-REDE:{self.web_server.port}/?key={self.web_server.key}'
        QApplication.clipboard().setText(url)
        self.web_status.setText('Endereço copiado: '+url)

    def web_display_png(self):
        """Imagem do display (mesmo modelo/tema da janela) em PNG, feita no thread da janela."""
        from .qt_compat import QBuffer, QByteArray, QIODevice
        lcd=getattr(self,'lcd',None)
        if lcd is None:
            return b''
        w,h=max(lcd.width(),600),max(lcd.height(),90)
        img,_=lcd.render_image(w,h,1.0)
        data=QByteArray()
        buf=QBuffer(data)
        mode=getattr(QIODevice,'WriteOnly',None) or QIODevice.OpenModeFlag.WriteOnly
        buf.open(mode)
        img.save(buf,'PNG')
        buf.close()
        return bytes(data.data())

    def publish_web_snapshot(self,force=False):
        server=self.web_server
        if server is None:
            return
        stamp=time.monotonic()
        if not force and stamp-self._web_last_push<2.5:
            return
        self._web_last_push=stamp
        def txt(name):
            item=getattr(self,name,None)
            return item.text() if item is not None else '—'
        state='desconectado'
        if self.radio.connected:
            if self.last_cat_success is None:
                state='degradado'
            else:
                age=(now_utc()-self.last_cat_success).total_seconds()
                state='conectado' if age<=10 else 'degradado'
        passes=[]
        for i in range(min(self.pass_table.rowCount(),75)):
            cells=[self.pass_table.item(i,j) for j in range(7)]
            items=[x.text() if x is not None else '—' for x in cells]
            passes.append(dict(zip(('aos','tca','los','duration','max_el','quality','modes'),items)))
        names={'elevation':'Elevação','azimuth':'Azimute','range_km':'Distância',
               'radial_m_s':'Velocidade radial','height_km':'Altitude orbital'}
        metrics={names[k]:w.text() for k,w in self.orbit_metrics.items()}
        orbit=None
        try:
            pos=self.last_pos
            station=self.saved_station()
            if pos and station:
                orbit={
                    'name':self.sat_combo.currentText(),
                    'satellite':{'lat':pos['sat_lat'],'lon':pos['sat_lon'],
                                 'height_km':pos.get('height_km',0)},
                    'station':{'lat':station.lat,'lon':station.lon,'callsign':station.callsign},
                    'track_past':self.track_cache.get('past',[]),
                    'track_future':self.track_cache.get('future',[]),
                    'footprint':footprint(pos['sat_lat'],pos['sat_lon'],pos['footprint_radius_deg']),
                    'label':self.sat_combo.currentText()+' · elevação '+str(round(pos['elevation'],1))+'°'}
        except (KeyError,ValueError,TypeError,AttributeError):
            pass
        server.publish({
            'version':__version__,
            'utc':now_utc().strftime('UTC · %d/%m/%Y %H:%M:%S'),
            'satellite':self.sat_combo.currentText(),
            'catalog_count':len(self.omm),
            'cat_state':state,
            'cat_detail':txt('cat_tune_status'),
            'rx':txt('pred_rx').replace('\n',' · '),
            'tx':txt('pred_tx').replace('\n',' · '),
            'nextpass':txt('next_countdown'),
            'metrics':metrics,
            'visibility':(__import__('sat_tool.pass_banner',fromlist=['text']).text(self.pass_banner)
                          if getattr(self,'pass_banner',None) else txt('visibility')),
            'pass_banner':{k:v for k,v in (getattr(self,'pass_banner',None) or {}).items()
                           if k in ('in_pass','title','detail','color','trend')},
            'passes':passes,
            'orbit':orbit,
            **self.web_extra_snapshot(server),
        })

    def web_extra_snapshot(self,server):
        """Rotor, APRS, lista de satélites, Auto CAT/RX ONLY e a imagem do display para o painel Web."""
        def txt(name):
            item=getattr(self,name,None)
            return item.text() if item is not None else ''
        rotor={'enabled':bool(self.rotor_cfg('rotor_enabled'))}
        if rotor['enabled']:
            connected=bool(getattr(getattr(self,'rotor',None),'connected',False))
            rotor.update(connected=connected,tracking=bool(getattr(self,'rotor_tracking',False)),auto=bool(getattr(self,'rotor_auto',True)),
                         state='rastreando' if getattr(self,'rotor_tracking',False) else ('conectado' if connected else 'desconectado'),
                         position=txt('rotor_pos_label'),target=txt('rotor_target_label'),status=txt('rotor_label'))
        aprs=[]
        for rec in list(getattr(getattr(self,'sdr_panel',None),'records',[]) or [])[:15]:
            aprs.append({'utc':str(rec.get('utc',''))[11:19],'source':str(rec.get('source','')),
                         'text':str(rec.get('aprs') or rec.get('ax25') or rec.get('hex') or '')[:160]})
        extra={'rotor':rotor,'aprs':aprs,'auto_cat':bool(self.auto_cat.isChecked()),
               'rx_only':bool(self.config.values.get('rx_only',False)),'display':''}
        if server.controls:
            sats=[]
            for i in range(min(self.sat_combo.count(),500)):
                data=self.sat_combo.itemData(i)
                sats.append({'id':str(data if data is not None else self.sat_combo.itemText(i)),'name':self.sat_combo.itemText(i)})
            current=self.sat_combo.currentData()
            extra.update(satellites=sats,satellite_id=str(current if current is not None else self.sat_combo.currentText()))
        if server.browser_recent():
            try:
                png=self.web_display_png()
                if png:
                    server.publish_display(png)
                    extra['display']=str(int(time.time()*1000))
            except Exception as exc:
                report_exception('Web display',exc)
        return extra
    def closeEvent(self,event):
        self.rotor_shutdown()
        self._closing_app=True
        if getattr(self,"display_window",None) is not None:
            self.display_window.close()   # lembra posição/monitor; display_detached continua True
        try:
            if self.sdr_dock.isVisible() and not self.sdr_dock.isFloating():
                self.config.values["sdr_dock_height"]=int(self.sdr_dock.height())
        except Exception:
            pass
        if getattr(self,"sdr_panel",None) is not None:
            self.sdr_panel.shutdown()
        # v1.6.0: desmonta o mapa para os processos QtWebEngine encerrarem junto com o app.
        try:
            for timer in (self.tick_timer,self.cat_live_timer,self.diagnostic_timer):
                timer.stop()
            self.map.stop()
            self.map.setHtml("")
            self.map.close()
            self.map.deleteLater()
        except Exception:
            pass
        self.config.save()
        if self.web_server is not None:
            self.web_server.stop()
            self.web_server=None
        self.doppler_checkbox.setChecked(False)
        self.radio.disconnect()
        event.accept()


def _single_instance_mutex():
    """Mutex nomeado: o instalador (AppMutex) detecta o app aberto e pede/força o fechamento."""
    if sys.platform!="win32":
        return None
    try:
        import ctypes
        return ctypes.windll.kernel32.CreateMutexW(None,False,"PT2VHF_Sat_Tool_Running")
    except Exception:
        return None


def main():
    # v1.9.2: ajuste proporcional (telas baixas sem rolagem) precisa ser definido antes da QApplication
    try:
        from . import ui_scale
        ui_scale.apply_before_qt(Config().values)
    except Exception:
        pass
    app=QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setStyleSheet(STYLE)
    app.setQuitOnLastWindowClosed(True)
    # v1.9.9 (operador, 02/12/2026): uma cópia só; abrir de novo traz a janela aberta para a frente
    instance=None
    try:
        from .single_instance import SingleInstance
        instance=SingleInstance()
        # OTA: a cópia antiga larga o canal ao sair do laço de eventos, antes de fechar o processo
        if not instance.acquire():
            os._exit(0)
    except Exception:
        instance=None
    mutex=_single_instance_mutex()
    try:  # v1.7.2: EXE portátil com a versão no nome, também depois de um OTA
        from .updater import rename_portable_to_version
        from . import __version__ as _ver
        rename_portable_to_version(_ver)
    except Exception:
        pass
    window=MainWindow()
    window.show_fitted()
    if instance is not None:
        from .single_instance import bring_to_front
        instance.on_activate=lambda:bring_to_front(window)
    QTimer.singleShot(2500,window.show_last_update_result)
    # v1.9.4: teste do CI — o programa real instalado aplica a si mesmo um Setup local pelo caminho do OTA
    if os.environ.get("PT2VHF_SELFTEST_OTA"):
        QTimer.singleShot(int(os.environ.get("PT2VHF_SELFTEST_OTA_DELAY_MS","15000")),window.selftest_ota)
    code=qt_exec(app)
    if instance is not None:
        instance.release()
    del mutex
    # Threads de serial/SDR/rede são daemon; sai imediatamente para não deixar processos órfãos.
    try:
        from .crash_diagnostics import clean_shutdown
        clean_shutdown()
    except Exception:
        pass
    try:
        sys.stdout.flush();sys.stderr.flush()
    except Exception:
        pass
    os._exit(int(code or 0))
