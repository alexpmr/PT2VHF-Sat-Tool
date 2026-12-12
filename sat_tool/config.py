from __future__ import annotations
from pathlib import Path
import json, os, sys

# v1.9.6: LUČA-1 (RS90S, NORAD 67287, SSTV) entra nos padrões por decisão do operador (22/11/2026).
LUCA1_NORAD = "67287"
# SO-131 = UNNE-1B = HADES-E2 (AMSAT-EA, NORAD 101101, repetidor FM 145,925 ↑ / 436,888 ↓ MHz) entra pelo NORAD
# (operador, 07/12/2026): o nome na CelesTrak é "UNNE-1B (HADES-E2)", que a marcação pelo nome da v1.9.7 não achava.
SO131_NORAD = "101101"
DEFAULT_SATELLITES = ("25544", "27607", "40931", "7530", "24278", "44909", "59112", LUCA1_NORAD, SO131_NORAD)
# v1.9.7 (operador, 22/11/2026): padrões conhecidos pelo nome; o NORAD é achado no catálogo baixado e o satélite
# é marcado uma única vez (desmarcar depois é respeitado)
DEFAULT_SATELLITE_NAMES = ("HADES-E2",)

DEFAULTS = {
    # v1.4.0: SDR, equipamentos RX/TX separados e telemetria.
    "rx_device": "TS-2000", "tx_device": "TS-2000",
    "ft817_port": "", "ft817_baud": 9600, "rigctld_host": "127.0.0.1:4532",
    "rtl_tcp": "", "sdr_ppm": 0, "sdr_bias_tee": False, "sdr_gain_db": None,
    "sdr_audio_device": "", "sdr_record": False, "sdr_record_iq": False,
    "sdr_volume": 0.8, "sdr_squelch_db": -120, "sdr_squelch_pct": 0, "sdr_user_stopped": False,
    "sdr_filters": {}, "wf_rows_per_s": 20, "wf_average": 0, "wf_height": 90, "detached_geometry": {}, "aprs_on_map": True, "sdr_autostart": True, "sdr_dock_visible": False,
    "sdr_dock_height": 200, "sdr_dock_floating": False, "right_splitter_sizes": None,
    "pass_window_hours": 36, "pass_alerts": [],
    "rx_only": False, "main_sub_swapped": {}, "main_sub_confirmed": False, "lcd_theme": "âmbar", "display_model": "matriz", "display_font": "normal", "cat_details_visible": False, "auto_update": True,
    "kiss_enabled": False, "kiss_host": "127.0.0.1:8100", "satnogs_upload": False,
    "callsign": "PT2VHF", "lat": "", "lon": "", "altitude_m": 0,
    "min_elevation": 10, "port": "", "baud": 9600, "stopbits": 1,
    "update_interval_s": 1, "tune_threshold_hz": 1,
    "auto_doppler": False, "selected_norad": "",
    "version_check_minutes": 15, "include_prereleases": True, "share_callsign": True,
    # v1.10.0: escolhas feitas no instalador (privacidade) aplicadas uma única vez por instalação
    "installer_choices_applied": "",
    # Versão adiada pelo botão "Depois" do aviso de nova versão: {"version", "at"}.
    "update_prompt_snooze": {},
    "last_update_notice": "",
    "radio_brand": "Kenwood", "radio_model": "TS-2000",
    "radio_modes": ["FM", "SSB", "CW"], "radio_bands": ["VHF", "UHF"],
    # Satélites habilitados por padrão (v1.3.16): ISS, SO-50, IO-86, AO-7, FO-29,
    # RS-44 e SONATE-2. Instalações existentes recebem os mesmos uma única vez.
    "satellite_selection": list(DEFAULT_SATELLITES), "tle_update_hours": 4,
    "poll_interval_s": 1, "tle_source": "CelesTrak",
    "orbit_groups": ["amateur","stations","cubesat","starlink","oneweb","weather","science","visual","amsat","r4uab"],
    "catalog_category_filter": ["amateur","stations","cubesat","starlink","oneweb","weather","science","visual","amsat","r4uab"],
    "tle_sources_v181_migrated": True,
    "cat_auto_select": True, "cat_auto_connect_startup": True,
    "cat_tracking_interval_s": 1, "cat_doppler_out_of_view": True,
    "cat_live_v137_migrated": True,
    "default_satellites_v1316_migrated": True, "luca1_default_v196_migrated": True,
    "so131_default_migrated": True,
    "named_defaults_applied": [],
    "aos_alarm_enabled": True, "aos_alarm_sound": True,
    "aos_alarm_lead_seconds": 10, "aos_alarm_fired": [],
    "web_enabled": False, "web_allow_lan": False, "web_port": 8094,
    "web_controls": False, "web_pin_hash": "", "web_pin_salt": "", "web_session_hours": 8,
    "language": "", "frequency_style": "radio10",
    "gps_port": "", "gps_baud": 9600,
    "ui_scale": "auto", "ui_scale_learned": {},
    "trail_period": "2 h", "trail_direction": "Ambos", "trail_ambos_v160_migrated": True, "trail_custom_hours": 3.0,
}


def application_dir() -> Path:
    if getattr(sys, 'frozen', False):
        exe = Path(sys.executable).resolve().parent
        if (exe / "portable.flag").exists() or exe.stem.casefold().endswith("-portable"):
            return exe / "data"
    base = os.environ.get("APPDATA") if sys.platform == "win32" else os.environ.get("XDG_CONFIG_HOME")
    return Path(base) / "PT2VHF" / "SatTool" if base else Path.home() / ".config" / "PT2VHF" / "SatTool"


def installer_choices_file() -> Path | None:
    """Arquivo gravado pelo instalador do Windows ao lado do EXE (só na versão instalada, não na portátil)."""
    override = os.environ.get("PT2VHF_INSTALLER_CHOICES")
    if override:
        return Path(override)
    if not getattr(sys, 'frozen', False):
        return None
    exe = Path(sys.executable).resolve().parent
    if (exe / "portable.flag").exists() or exe.stem.casefold().endswith("-portable"):
        return None
    return exe / "installer-choices.json"


# v1.9.2: configurações gravadas por telas mais novas (rotor, aparência, display destacado, painel SDR)
# eram descartadas ao reabrir porque não estavam em DEFAULTS. Ficam aqui, com o mesmo padrão de antes.
ROTOR_DEFAULTS = {
    "rotor_enabled": False, "rotor_port": "", "rotor_baud": 9600, "rotor_protocol": "gs232",
    "rotor_rotctld": "127.0.0.1:4533", "rotor_profile": "g5400b",
    "rotor_az_max": 450.0, "rotor_el_max": 180.0, "rotor_north_offset": 0.0, "rotor_park_az": 0.0,
    "rotor_park_el": 0.0, "rotor_tolerance": 4.0, "rotor_min_interval": 2.0, "rotor_prepos_s": 180.0,
    "rotor_min_el": 0.0, "rotor_preference": "auto", "rotor_jog_step": 5.0,
    # v1.9.4: bloco do rotor aberto/fechado pelo ícone ROTOR (None = segue "rotor habilitado", instalações antigas)
    "rotor_bar_visible": None,
}
DEFAULTS.update(ROTOR_DEFAULTS)
DEFAULTS.update({"display_detached": False, "display_window_aspect": None, "display_window_fullscreen": False,
                 "display_window_rect": None, "display_window_screen": "", "sdr_dock_user_hidden": False,
                 # v1.9.2: moldura de rádio realista com etiqueta do operador
                 "display_bezel": False, "display_label": "", "display_sublabel": ""})
try:
    from .appearance import DEFAULTS as _THEME_DEFAULTS
    DEFAULTS.update(_THEME_DEFAULTS)
except Exception:  # pragma: no cover - appearance é puro Python; só por segurança
    pass


# v1.9.8: arquivos de configuração ilegíveis recuperados nesta execução (a janela avisa no log ao abrir).
RECOVERIES: list = []


class Config:
    def __init__(self, path: Path | None = None):
        self.dir = path or application_dir()
        self.dir.mkdir(parents=True, exist_ok=True)
        self.file = self.dir / "settings.json"
        self.values = dict(DEFAULTS)
        self.recovered_from = None
        data = self._read_settings()
        if data is not None:
            self.values.update({k:v for k,v in data.items() if k in DEFAULTS})
            # Auto CAT always follows Doppler outside the horizon. Older
            # versions could persist False and allow only the initial tune.
            if self.values["cat_doppler_out_of_view"] is not True:
                self.values["cat_doppler_out_of_view"] = True
                self.save()
            # Migrate v1.3.6 default 2s/20Hz to responsive 1s/1Hz without
            # overriding custom intervals or a disabled Auto CAT preference.
            if not data.get("cat_live_v137_migrated",False):
                if self.values["update_interval_s"] == 2:
                    self.values["update_interval_s"] = 1
                if self.values["tune_threshold_hz"] == 20:
                    self.values["tune_threshold_hz"] = 1
                self.values["cat_live_v137_migrated"] = True
                self.save()
            # v1.6.0: o padrão antigo "Futuro" escondia a trajetória passada; passa a "Ambos" uma única vez.
            if not data.get("trail_ambos_v160_migrated", False):
                if self.values.get("trail_direction") == "Futuro":
                    self.values["trail_direction"] = "Ambos"
                self.values["trail_ambos_v160_migrated"] = True
                self.save()
            # v1.8.1: fontes AMSAT (nasabare.txt) e R4UAB (satonline.txt) entram ligadas uma única vez
            if not data.get("tle_sources_v181_migrated", False):
                for key in ("orbit_groups", "catalog_category_filter"):
                    current = self.values.get(key)
                    if isinstance(current, list):
                        self.values[key] = current + [g for g in ("amsat", "r4uab") if g not in current]
                self.values["tle_sources_v181_migrated"] = True
                self.save()
            # v1.9.6: LUČA-1 marcado uma única vez nas seleções existentes; desmarcar depois não é revertido.
            if not data.get("luca1_default_v196_migrated", False):
                current = self.values.get("satellite_selection")
                if isinstance(current, list) and LUCA1_NORAD not in [str(n) for n in current]:
                    self.values["satellite_selection"] = [str(n) for n in current] + [LUCA1_NORAD]
                self.values["luca1_default_v196_migrated"] = True
                self.save()
            # SO-131 (UNNE-1B/HADES-E2) marcado uma única vez nas seleções existentes; desmarcar depois não é revertido.
            if not data.get("so131_default_migrated", False):
                current = self.values.get("satellite_selection")
                if isinstance(current, list) and SO131_NORAD not in [str(n) for n in current]:
                    self.values["satellite_selection"] = [str(n) for n in current] + [SO131_NORAD]
                # a marcação pelo nome "HADES-E2" (v1.9.7) é o mesmo satélite: não repetir depois
                applied = [str(n) for n in (self.values.get("named_defaults_applied") or [])]
                if "HADES-E2" not in applied:
                    self.values["named_defaults_applied"] = applied + ["HADES-E2"]
                self.values["so131_default_migrated"] = True
                self.save()
            # v1.3.16: soma os satélites padrão à seleção existente uma única vez,
            # sem desmarcar nada; desmarcar depois não é revertido.
            if not data.get("default_satellites_v1316_migrated", False):
                current = self.values.get("satellite_selection")
                # None (seleção automática) já inclui os padrões em enabled_satellite_ids.
                if current is not None:
                    merged = [str(n) for n in current]
                    merged += [n for n in DEFAULT_SATELLITES if n not in merged]
                    self.values["satellite_selection"] = merged
                self.values["default_satellites_v1316_migrated"] = True
                self.save()
        self._apply_installer_choices(data is not None)

    def _apply_installer_choices(self, persist: bool) -> None:
        """v1.10.0: a tarefa de privacidade do instalador ("Informar meu indicativo…") vale uma vez por instalação.

        O Setup grava installer-choices.json ao lado do EXE com um id novo a cada instalação manual (o OTA não grava);
        depois disso vale o que o operador marcar em Configurações.
        """
        choices = installer_choices_file()
        if choices is None or not choices.exists():
            return
        try:
            data = json.loads(choices.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, UnicodeDecodeError):
            return
        if not isinstance(data, dict):
            return
        ident = str(data.get("id") or "")
        if not ident or ident == self.values.get("installer_choices_applied"):
            return
        if isinstance(data.get("share_callsign"), bool):
            self.values["share_callsign"] = data["share_callsign"]
        self.values["installer_choices_applied"] = ident
        if persist:
            self.save()

    def _read_settings(self):
        """v1.9.8: settings.json ilegível (JSON quebrado, arquivo truncado) não impede mais o programa de abrir.

        O arquivo ruim é guardado como settings.corrompido-<data>.json e o programa abre com os padrões.
        """
        if not self.file.exists():
            return None
        try:
            data = json.loads(self.file.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("settings.json não é um objeto JSON")
            return data
        except (ValueError, UnicodeDecodeError) as exc:
            from datetime import datetime
            backup = self.dir / f"settings.corrompido-{datetime.now():%Y%m%d-%H%M%S}.json"
            try:
                self.file.replace(backup)
                self.recovered_from = backup
            except OSError:
                self.recovered_from = self.file
            self.recovery_error = str(exc)
            RECOVERIES.append((self.recovered_from, self.recovery_error))
            return None

    def save(self):
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.values, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.file)
