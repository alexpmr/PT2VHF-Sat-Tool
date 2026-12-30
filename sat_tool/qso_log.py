"""v1.11.0: log de QSOs via satélite, exportação ADIF (LoTW/TQSL) e envio ao logbook do QRZ.com.

Paridade com o SAT Tool Android (``core/Adif.kt``, ``QrzClient.kt``): mesmos campos, ADIF 3.1.4 com
``PROP_MODE=SAT`` e ``SAT_NAME``, ``BAND``/``BAND_RX`` pela frequência e envio ao QRZ só quando o operador manda
(``ACTION=INSERT`` em https://logbook.qrz.com/api, com a chave da API do logbook dele).
O log fica em ``<configuração>/qso_log.json`` (gravação atômica).
"""
from __future__ import annotations

import json
import os
import time
import urllib.parse
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

QRZ_ENDPOINT = "https://logbook.qrz.com/api"
FILE_NAME = "qso_log.json"

BANDS = ((28.0, 29.7, "10m"), (50.0, 54.0, "6m"), (144.0, 148.0, "2m"), (222.0, 225.0, "1.25m"),
         (420.0, 450.0, "70cm"), (902.0, 928.0, "33cm"), (1240.0, 1300.0, "23cm"), (2300.0, 2450.0, "13cm"),
         (3300.0, 3500.0, "9cm"), (5650.0, 5925.0, "6cm"), (10000.0, 10500.0, "3cm"),
         (24000.0, 24250.0, "1.25cm"))


@dataclass
class Qso:
    callsign: str
    satellite: str
    mode: str = "FM"
    utc: str = ""                   # ISO 8601 UTC
    tx_hz: int | None = None        # subida (FREQ)
    rx_hz: int | None = None        # descida (FREQ_RX)
    rst_sent: str = "59"
    rst_rcvd: str = "59"
    grid: str = ""
    my_grid: str = ""
    comment: str = ""
    id: int = field(default_factory=lambda: int(time.time() * 1000))
    qrz: str = ""                   # "", "ok" ou o erro do último envio

    def when(self) -> datetime:
        try:
            dt = datetime.fromisoformat(self.utc.replace("Z", "+00:00"))
        except ValueError:
            dt = datetime.now(timezone.utc)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def band_for(hz) -> str:
    if not hz:
        return ""
    mhz = float(hz) / 1e6
    for lo, hi, name in BANDS:
        if lo <= mhz <= hi:
            return name
    return ""


def _field(name: str, value) -> str:
    value = "" if value is None else str(value)
    return f"<{name}:{len(value.encode('utf-8'))}>{value} " if value else ""


def record(q: Qso, station_callsign: str) -> str:
    t = q.when().astimezone(timezone.utc)
    out = [_field("CALL", q.callsign.upper()), _field("QSO_DATE", f"{t:%Y%m%d}"), _field("TIME_ON", f"{t:%H%M%S}"),
           _field("MODE", (q.mode or "FM").upper())]
    if q.tx_hz:
        out += [_field("FREQ", f"{q.tx_hz / 1e6:.6f}"), _field("BAND", band_for(q.tx_hz))]
    if q.rx_hz:
        out += [_field("FREQ_RX", f"{q.rx_hz / 1e6:.6f}"), _field("BAND_RX", band_for(q.rx_hz))]
    out += [_field("PROP_MODE", "SAT"), _field("SAT_NAME", q.satellite.upper()), _field("RST_SENT", q.rst_sent),
            _field("RST_RCVD", q.rst_rcvd), _field("GRIDSQUARE", q.grid.upper()),
            _field("MY_GRIDSQUARE", q.my_grid.upper()), _field("STATION_CALLSIGN", station_callsign.upper()),
            _field("COMMENT", q.comment), "<EOR>\n"]
    return "".join(out)


def export(qsos, station_callsign: str, version: str) -> str:
    head = ("PT2VHF Sat Tool ADIF export\n" + _field("ADIF_VER", "3.1.4") + _field("PROGRAMID", "PT2VHF Sat Tool")
            + _field("PROGRAMVERSION", version) + "<EOH>\n")
    return head + "".join(record(q, station_callsign) for q in qsos)


def sat_name_for_lotw(name: str) -> str:
    """'ISS (ZARYA)' → 'ISS'; 'RS-44 & BREEZE-KM R/B' → 'RS-44'; 'SO-50 (SAUDISAT 1C)' → 'SO-50'."""
    base = str(name or "").split("(")[0].split("&")[0].strip()
    return base or str(name or "")


class QsoLog:
    def __init__(self, folder):
        self.path = Path(folder) / FILE_NAME
        self.items: list[Qso] = []
        self.load()

    def load(self):
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raw = []
        names = set(Qso.__dataclass_fields__)
        self.items = [Qso(**{k: v for k, v in r.items() if k in names}) for r in raw
                      if isinstance(r, dict) and r.get("callsign") and r.get("satellite")]
        self.items.sort(key=lambda q: q.utc, reverse=True)

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps([asdict(q) for q in self.items], ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)

    def add(self, q: Qso) -> Qso:
        if not q.utc:
            q.utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
        used = {x.id for x in self.items}
        while q.id in used:          # dois QSOs no mesmo milissegundo
            q.id += 1
        self.items.insert(0, q)
        self.save()
        return q

    def remove(self, qso_id: int):
        self.items = [q for q in self.items if q.id != qso_id]
        self.save()


def qrz_insert(api_key: str, adif_record: str, session=None, version: str = "") -> str:
    """Envia um registro ao logbook do QRZ.com. Devolve '' se deu certo, ou o motivo do erro."""
    import requests
    http = session or requests
    body = {"KEY": api_key.strip(), "ACTION": "INSERT", "ADIF": adif_record}
    try:
        resp = http.post(QRZ_ENDPOINT, data=body, timeout=20,
                         headers={"User-Agent": f"PT2VHF-Sat-Tool/{version}".rstrip("/")})
        text = resp.text
    except Exception as exc:
        return str(exc) or exc.__class__.__name__
    fields = dict(urllib.parse.parse_qsl(text, keep_blank_values=True))
    if fields.get("RESULT") in ("OK", "REPLACE"):
        return ""
    return fields.get("REASON") or text[:200] or f"HTTP {getattr(resp, 'status_code', '?')}"
