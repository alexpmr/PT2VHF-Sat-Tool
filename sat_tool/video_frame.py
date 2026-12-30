"""v1.11.0: quadro do vídeo da passagem (960×540): waterfall do RTL-SDR e os dados da passagem por cima.

Só o que interessa (pedido do operador em 30/12/2026: "grave só o que precisa e não a tela inteira"): nada da área de
trabalho, de outras janelas ou dados pessoais além do indicativo e do locator de 4 caracteres que a estação já mostra.
"""
from __future__ import annotations

from datetime import datetime, timezone

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen

from .media_export import VIDEO_SIZE

BG = QColor(8, 16, 26)
CYAN = QColor(126, 229, 212)
WHITE = QColor(232, 242, 250)
MUTED = QColor(150, 190, 210)


def _font(px: int, bold: bool = True) -> QFont:
    f = QFont("Segoe UI")
    f.setPixelSize(px)
    f.setBold(bold)
    f.setStyleHint(QFont.SansSerif)
    return f


def compose(waterfall: QImage | None, info: dict, now: datetime | None = None, size=VIDEO_SIZE) -> QImage:
    """``info``: satellite, mode, rx_hz, doppler_hz, elevation, azimuth, banner_title, banner_detail,
    banner_color, callsign, grid, version."""
    now = now or datetime.now(timezone.utc)
    w, h = size
    img = QImage(w, h, QImage.Format.Format_RGB32)
    img.fill(BG)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    top, bottom = 92, 44
    # waterfall
    if waterfall is not None and not waterfall.isNull():
        p.drawImage(QRectF(0, top, w, h - top - bottom), waterfall)
    else:
        p.setPen(MUTED)
        p.setFont(_font(20, False))
        from .i18n_runtime import tr
        p.drawText(QRectF(0, top, w, h - top - bottom), Qt.AlignCenter, tr("Receptor RTL-SDR desligado"))
    # faixa superior: satélite, modo e frequência
    p.fillRect(0, 0, w, top, QColor(8, 16, 26, 235))
    p.setPen(WHITE)
    p.setFont(_font(30))
    p.drawText(QRectF(14, 4, w * 0.62, 44), Qt.AlignLeft | Qt.AlignVCenter, str(info.get("satellite") or "—"))
    p.setPen(CYAN)
    p.setFont(_font(20))
    rx = info.get("rx_hz")
    freq = f"RX {rx / 1e6:.5f} MHz" if rx else "RX —"
    dop = info.get("doppler_hz")
    if dop is not None:
        freq += f"  ·  Doppler {int(dop):+d} Hz"
    p.drawText(QRectF(14, 48, w * 0.7, 36), Qt.AlignLeft | Qt.AlignVCenter,
               f"{info.get('mode') or ''}  ·  {freq}".strip(" ·"))
    # destaque: elevação e tempo para o LOS
    color = QColor(str(info.get("banner_color") or "#5ae1a6"))
    box = QRectF(w * 0.62, 6, w * 0.38 - 8, top - 12)
    p.setPen(Qt.NoPen)
    p.setBrush(color)
    p.drawRoundedRect(box, 8, 8)
    p.setPen(QColor(11, 23, 32))
    p.setFont(_font(26))
    p.drawText(QRectF(box.x(), box.y() + 2, box.width(), box.height() / 2), Qt.AlignCenter,
               str(info.get("banner_title") or ""))
    p.setFont(_font(17))
    p.drawText(QRectF(box.x(), box.y() + box.height() / 2, box.width(), box.height() / 2 - 2), Qt.AlignCenter,
               str(info.get("banner_detail") or ""))
    # faixa inferior: az/el, estação e hora
    p.fillRect(0, h - bottom, w, bottom, QColor(8, 16, 26, 235))
    p.setPen(QPen(WHITE))
    p.setFont(_font(18))
    az, el = info.get("azimuth"), info.get("elevation")
    azel = f"AZ {az:.0f}°  EL {el:.0f}°" if az is not None and el is not None else ""
    p.drawText(QRectF(14, h - bottom, w * 0.4, bottom), Qt.AlignLeft | Qt.AlignVCenter, azel)
    station = " · ".join(x for x in (info.get("callsign"), info.get("grid")) if x)
    p.setPen(MUTED)
    p.setFont(_font(16, False))
    p.drawText(QRectF(0, h - bottom, w, bottom), Qt.AlignCenter,
               f"{station}  ·  {now:%Y-%m-%d %H:%M:%S} UTC" if station else f"{now:%Y-%m-%d %H:%M:%S} UTC")
    p.drawText(QRectF(w * 0.6, h - bottom, w * 0.4 - 14, bottom), Qt.AlignRight | Qt.AlignVCenter,
               f"PT2VHF Sat Tool {info.get('version') or ''}".strip())
    p.end()
    return img
