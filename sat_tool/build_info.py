"""Data em que esta versão foi gerada.

O build (CI e scripts/Build-Windows.ps1) roda scripts/stamp_build_date.py, que grava
sat_tool/_build_date.py com o dia do build no horário de Brasília. Rodando do código-fonte,
sem esse arquivo, não há data e nada é mostrado.
"""
from __future__ import annotations

import re

try:
    from ._build_date import BUILD_DATE  # gerado no build; não versionado
except Exception:  # pragma: no cover - código-fonte sem build
    BUILD_DATE = ""


def build_date_text(iso: str | None = None) -> str:
    """AAAA-MM-DD → DD/MM/AAAA; vazio quando não há data válida."""
    iso = BUILD_DATE if iso is None else iso
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", iso or "")
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else ""


def version_with_date(version: str, iso: str | None = None) -> str:
    """'v1.10.2 (25/12/2026)' em texto simples (barra de título, Sobre)."""
    date = build_date_text(iso)
    return f"v{version} ({date})" if date else f"v{version}"


def version_date_html(iso: str | None = None, size_px: int = 13) -> str:
    """Trecho HTML ' (25/12/2026)' em fonte menor, para pôr ao lado da versão num QLabel."""
    date = build_date_text(iso)
    return f' <span style="font-size:{size_px}px;font-weight:600;letter-spacing:0">({date})</span>' if date else ""
