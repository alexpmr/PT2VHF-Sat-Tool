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
        if not isinstance(doc, dict):
            return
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
