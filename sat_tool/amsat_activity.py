"""v1.10.3: satélites de radioamador confirmados em uso nos últimos 30 dias, pela AMSAT.

Pedido do operador (25/12/2026): "adicione alguma forma de indicar ou poder filtrar os satélites usáveis por
radioamadores que foram confirmados em uso nos últimos 30 dias". Mesma regra do SAT Tool Android (v0.8.0):

* "em uso" = algum relato "Heard" ou "Crew Active" à AMSAT (status.amsat.org) em 30 dias, em qualquer modo;
  "Telemetry Only" não conta;
* a leitura é pela cópia em cache do site (https://www.pt2vhf.com/amsat-status.php, campo ``active30``), porque a
  AMSAT pede que apps com muitos usuários não consultem a API dela diretamente;
* satélite fora do catálogo da AMSAT (ex.: AO-27, IO-117) fica sem marca: falta de dado não quer dizer inativo,
  só não há confirmação.

Casamento com o catálogo orbital: pelo NORAD; quando a AMSAT não informa NORAD daquela entrada, pelo nome
normalizado (mesma normalização da AMSAT e do app Android).
"""
from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests

from . import __version__

URL = "https://www.pt2vhf.com/amsat-status.php"
HEADERS = {"User-Agent": f"PT2VHF-Sat-Tool/{__version__} (radio amateur tracking tool)", "Accept": "application/json"}
CACHE_NAME = "amsat-status.json"
WINDOW_S = 30 * 24 * 3600
REFRESH_S = 3600          # o site relê a AMSAT a cada 1 h
MAX_BYTES = 512 * 1024    # resposta típica ~25 KB
ATTRIBUTION = "Satellite status data: AMSAT, https://status.amsat.org"


def key(name: str) -> str:
    """Normalização da AMSAT: só letras/dígitos, maiúsculas, sem zeros à esquerda nos números."""
    s = re.sub(r"[^A-Z0-9]", "", str(name or "").upper())
    return re.sub(r"[0-9]+", lambda m: m.group(0).lstrip("0") or "0", s)


def tle_keys(name: str) -> set:
    """Chaves de um nome CelesTrak: 'ISS (ZARYA)' → ISSZARYA, ZARYA, ISS; 'RS-44 & BREEZE-KM R/B' → …, RS44."""
    name = str(name or "")
    out = {key(name)}
    out.update(key(m) for m in re.findall(r"\(([^)]*)\)", name))
    out.add(key(name.split("(")[0].split("&")[0].split("/")[0]))
    return {k for k in out if k}


def parse_time(value) -> Optional[float]:
    """ISO 8601 UTC ('2026-12-24T13:26:28Z') → epoch em segundos; None se inválido."""
    if not isinstance(value, str) or not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


class Activity:
    """Índice do documento do site: último 'em uso' por NORAD e por nome (entradas sem NORAD)."""

    def __init__(self, doc: Optional[dict] = None, fetched: float = 0.0):
        self.by_norad: dict = {}     # norad -> epoch do último Heard/Crew Active em 30 d
        self.by_key: dict = {}       # chave do nome -> epoch (só entradas sem NORAD)
        self.listed_norad: set = set()
        self.listed_keys: set = set()
        self.updated: Optional[float] = None
        self.fetched = fetched
        self.has_30_days = False
        self.entries: list = []      # v1.11.0: uma entrada por satélite+modo (status das últimas 24 h)
        self.stale = False
        if not isinstance(doc, dict):
            return
        self.stale = bool(doc.get("stale"))
        self.updated = parse_time(doc.get("updated"))
        try:
            self.has_30_days = int(doc.get("hours_long") or 0) >= 720
        except (TypeError, ValueError):
            self.has_30_days = False
        for sat in doc.get("satellites") or []:
            if not isinstance(sat, dict):
                continue
            norad = sat.get("norad")
            when = parse_time(sat.get("active30"))
            self.entries.append(_entry(sat))
            if isinstance(norad, int) and not isinstance(norad, bool) and norad > 0:
                self.listed_norad.add(norad)
                if when is not None:
                    self.by_norad[norad] = max(when, self.by_norad.get(norad, 0.0))
                continue
            keys = [k for k in (sat.get("keys") or []) if isinstance(k, str) and k]
            keys.append(key(str(sat.get("name", "")).split("_")[0]))
            for k in keys:
                self.listed_keys.add(k)
                if when is not None:
                    self.by_key[k] = max(when, self.by_key.get(k, 0.0))

    @property
    def available(self) -> bool:
        """Há dado de 30 dias para usar (documento lido e com a janela longa)."""
        return self.has_30_days and (bool(self.listed_norad) or bool(self.listed_keys))

    def last_in_use(self, norad, name: str = "") -> Optional[float]:
        """Último relato Heard/Crew Active (epoch) ou None. Pelo NORAD; sem entrada por NORAD, pelo nome."""
        try:
            norad = int(norad)
        except (TypeError, ValueError):
            norad = 0
        if norad in self.listed_norad:
            return self.by_norad.get(norad)
        hits = [self.by_key[k] for k in tle_keys(name) if k in self.by_key]
        return max(hits) if hits else None

    def in_use(self, norad, name: str = "", now: Optional[float] = None) -> bool:
        if not self.has_30_days:
            return False
        when = self.last_in_use(norad, name)
        now = time.time() if now is None else now
        return when is not None and now - when <= WINDOW_S

    def count_in_use(self, now: Optional[float] = None) -> int:
        """Quantos satélites (NORAD ou nome) têm relato Heard/Crew Active em 30 dias."""
        now = time.time() if now is None else now
        return sum(1 for v in list(self.by_norad.values()) + list(self.by_key.values()) if now - v <= WINDOW_S)


    # v1.11.0: status AMSAT das últimas 24 h, como no SAT Tool Android (v0.6.0) ---------------------------------
    def entries_for(self, norad, name: str = "") -> list:
        """Entradas (modos) de um satélite: pelo NORAD; sem NORAD na AMSAT, pelo nome normalizado."""
        try:
            norad = int(norad)
        except (TypeError, ValueError):
            norad = 0
        by_id = [e for e in self.entries if e["norad"] == norad]
        if by_id:
            return by_id
        keys = tle_keys(name)
        return [e for e in self.entries if not e["norad"] and any(k in keys for k in e["keys"])]

    def fresh(self, now: Optional[float] = None) -> bool:
        """Dado com até 6 h (o filtro de não ouvidos só vale com dado recente)."""
        now = time.time() if now is None else now
        return self.updated is not None and now - self.updated <= 6 * 3600 and not self.stale


HEARD, TELEMETRY, NOT_HEARD, CREW = "Heard", "Telemetry Only", "Not Heard", "Crew Active"
STATUS_LABELS = {HEARD: "Ouvido", TELEMETRY: "Só telemetria", NOT_HEARD: "Não ouvido", CREW: "Tripulação ativa",
                 None: "Sem relatos"}
STATUS_COLORS = {HEARD: "#5ae1a6", TELEMETRY: "#f2c94c", NOT_HEARD: "#ff6b6b", CREW: "#64b5f6", None: "#9aa9b5"}
_PRIORITY = [CREW, HEARD, TELEMETRY, NOT_HEARD]
REPORT_URL = "https://status.amsat.org/api/v1/reports.php"


def _entry(sat: dict) -> dict:
    status = sat.get("status") if sat.get("status") in _PRIORITY else None
    norad = sat.get("norad") if isinstance(sat.get("norad"), int) and not isinstance(sat.get("norad"), bool) else 0
    counts = sat.get("counts") if isinstance(sat.get("counts"), dict) else {}
    keys = [k for k in (sat.get("keys") or []) if isinstance(k, str) and k]
    keys.append(key(str(sat.get("name", "")).split("_")[0]))
    return {"name": str(sat.get("name", "")), "display": str(sat.get("display") or sat.get("name", "")),
            "norad": norad, "keys": keys, "mode": str(sat.get("mode", "")), "status": status,
            "last": parse_time(sat.get("last")), "counts": {k: v for k, v in counts.items() if isinstance(v, int)}}


def _mode_matches(amsat_mode: str, tx_text: str) -> bool:
    m, t = amsat_mode.lower(), tx_text.lower()
    if m == "crew":
        return False
    if "sstv" in m:
        return "sstv" in t
    if "ssdv" in m:
        return "ssdv" in t
    if "digi" in m or "aprs" in m:
        return bool(re.search(r"aprs|digi|packet|afsk", t))
    if "datv" in m or "dvb" in m:
        return bool(re.search(r"datv|dvb", t))
    if m == "fm":
        return bool(re.search(r"\bfm\b|repeater|repetidor|voice|voz", t)) and "sstv" not in t
    if "/" in m:
        return bool(re.search(r"linear|transponder|ssb|usb|lsb|cw", t))
    if "tlm" in m or "telemetry" in m:
        return bool(re.search(r"telemetry|beacon|tlm", t))
    return m in t


def badge(entries: list, tx_text: str = "") -> Optional[dict]:
    """Status mostrado para um satélite: o do modo que casa com o transmissor escolhido, se tiver relato;
    senão o melhor entre os modos. None quando a AMSAT não lista o satélite."""
    if not entries:
        return None
    matched = [e for e in entries if _mode_matches(e["mode"], tx_text)] if tx_text else []
    pool = [e for e in matched if e["status"]] or [e for e in entries if e["status"]]
    if not pool:
        first = (matched or entries)[0]
        return {"status": None, "last": None, "entry": first}
    best = min(pool, key=lambda e: (_PRIORITY.index(e["status"]), -(e["last"] or 0)))
    return {"status": best["status"], "last": best["last"], "entry": best}


def only_not_heard(entries: list) -> bool:
    """Todos os modos com relato nas 24 h só tiveram "Not Heard" (opção de esconder/silenciar)."""
    reported = [e for e in entries if e["status"]]
    return bool(reported) and all(e["status"] == NOT_HEARD and all(k == NOT_HEARD for k in e["counts"])
                                  for e in reported)


def hours_text(when: Optional[float], now: Optional[float] = None) -> str:
    """'há 5 min', 'há 2 h', 'há 1 d'."""
    if when is None:
        return ""
    now = time.time() if now is None else now
    s = max(0.0, now - when)
    if s < 3600:
        return f"há {max(1, int(s // 60))} min"
    if s < 86400:
        return f"há {int(s // 3600)} h"
    return f"há {int(s // 86400)} d"


def report_json(name: str, status: str, callsign: str, grid: str, when: datetime) -> dict:
    """Corpo do relato à AMSAT (POST /reports.php). Só enviar depois do clique do operador em Enviar."""
    if status not in _PRIORITY:
        raise ValueError("status AMSAT inválido")
    call = str(callsign or "").strip().upper()
    if len(call) < 3:
        raise ValueError("indicativo inválido")
    when = when.astimezone(timezone.utc).replace(microsecond=0)
    return {"name": name, "report": status, "callsign": call, "grid_square": str(grid or "").strip().upper()[:6],
            "observation_time": when.strftime("%Y-%m-%dT%H:%M:%SZ")}


def submit_report(body: dict, session=None, timeout: float = 20.0) -> tuple:
    """Envia o relato direto à AMSAT. Devolve (ok, mensagem)."""
    http = session or requests
    try:
        resp = http.post(REPORT_URL, json=body, timeout=timeout,
                         headers={**HEADERS, "Content-Type": "application/json"})
    except Exception as exc:
        return False, str(exc) or exc.__class__.__name__
    text = resp.text or ""
    if 200 <= resp.status_code < 300:
        return True, ("Relato corrigido (mesmo quarto de hora)" if '"correction":true' in text.replace(" ", "")
                      else "Relato enviado à AMSAT")
    m = re.search(r'"message"\s*:\s*"((?:[^"\\]|\\.)*)"', text)
    return False, (m.group(1) if m else f"HTTP {resp.status_code}")


def age_text(when: Optional[float], now: Optional[float] = None) -> str:
    """'hoje', 'há 1 d', 'há 12 d'."""
    if when is None:
        return ""
    now = time.time() if now is None else now
    days = int(max(0.0, now - when) // 86400)
    return "hoje" if days == 0 else f"há {days} d"


def _valid(doc) -> bool:
    return isinstance(doc, dict) and isinstance(doc.get("satellites"), list)


def load_cache(data_dir) -> Activity:
    path = Path(data_dir) / CACHE_NAME
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        return Activity(doc, fetched=path.stat().st_mtime) if _valid(doc) else Activity()
    except (OSError, ValueError):
        return Activity()


def fetch(data_dir, session=None, timeout: float = 12.0) -> Activity:
    """Baixa do site e grava o cache (gravação atômica). Em falha levanta exceção; o cache antigo fica."""
    http = session or requests
    resp = http.get(URL, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    raw = resp.content
    if len(raw) > MAX_BYTES:
        raise ValueError("resposta AMSAT grande demais")
    doc = json.loads(raw.decode("utf-8"))
    if not _valid(doc):
        raise ValueError("resposta AMSAT sem lista de satélites")
    folder = Path(data_dir)
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / (CACHE_NAME + ".tmp")
    tmp.write_bytes(raw)
    os.replace(tmp, folder / CACHE_NAME)
    return Activity(doc, fetched=time.time())
