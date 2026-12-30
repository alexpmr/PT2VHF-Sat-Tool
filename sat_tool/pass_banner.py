"""v1.11.0: elevação atual e tempo restante da passagem em destaque.

Pedido do operador (29/12/2026): "informar com clareza qual a elevação corrente e quanto tempo restante da passagem".
Antes a elevação atual ficava numa linha da TELEMETRIA ORBITAL e a contagem para o LOS só no display. Agora o quadro
de visibilidade vira um destaque único, em duas linhas:

* em passagem: "▲ 34° subindo" / "Faltam 05:12 para o LOS", com cor pelo tempo que resta
  (verde > 3 min, âmbar até 3 min, vermelho no último minuto);
* fora da passagem: "Abaixo do horizonte" / "AOS em 1:02:33 · máx 45°".

Sem Qt aqui: a janela e o painel Web usam o mesmo texto.
"""
from __future__ import annotations

from datetime import datetime

GREEN, AMBER, RED, IDLE = "#5ae1a6", "#f2c94c", "#ff6b6b", "#e1c27c"


def clock(seconds: float) -> str:
    """mm:ss abaixo de 1 h, h:mm:ss acima."""
    s = max(0, int(seconds))
    h, rest = divmod(s, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def color_for_remaining(seconds: float) -> str:
    if seconds <= 60:
        return RED
    if seconds <= 180:
        return AMBER
    return GREEN


def banner(elevation: float | None, event: dict | None, now: datetime, above: bool) -> dict:
    """Texto do destaque.

    ``event`` é a passagem do satélite selecionado (aos, tca, los, max_el, in_progress), como em
    ``select_selected_satellite_pass``; ``above`` diz se o satélite está acima da elevação mínima agora.
    Devolve ``{"in_pass", "elevation", "trend", "title", "detail", "color", "remaining_s"}``.
    """
    out = {"in_pass": False, "elevation": elevation, "trend": "", "title": "", "detail": "",
           "color": IDLE, "remaining_s": None}
    if elevation is None:
        out["title"] = "Aguardando localização"
        return out
    in_pass = bool(above and event and event.get("in_progress") and event.get("los") and event["los"] > now)
    if in_pass:
        tca = event.get("tca")
        rising = bool(tca and now < tca)
        remaining = (event["los"] - now).total_seconds()
        out.update(in_pass=True, trend="subindo" if rising else "descendo", remaining_s=remaining,
                   color=color_for_remaining(remaining))
        arrow = "▲" if rising else "▼"
        out["title"] = f"{arrow} {elevation:.0f}° {out['trend']}"
        out["detail"] = f"Faltam {clock(remaining)} para o LOS"
        return out
    out["title"] = "Abaixo do horizonte" if elevation < 0 else f"Elevação {elevation:.0f}°"
    if event and event.get("aos") and event["aos"] > now:
        wait = (event["aos"] - now).total_seconds()
        out["detail"] = f"AOS em {clock(wait)} · máx {float(event.get('max_el') or 0):.0f}°"
        out["remaining_s"] = None
    else:
        out["detail"] = "Sem passagem prevista"
    return out


def text(b: dict) -> str:
    """Uma linha para o painel Web e para leitores de tela."""
    return f"{b['title']} · {b['detail']}" if b.get("detail") else b.get("title", "")
