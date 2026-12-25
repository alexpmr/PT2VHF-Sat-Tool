"""Tela "Apoie o projeto" (PT2VHF Support): contribuição voluntária por Pix, Buy Me a Coffee e GitHub Sponsors.

v1.10.3: mesma tela do PT2VHF APRS Client (v2.0.10), a pedido do Alex: o Pix mostra em cima a imagem fixa
(marca Pix + QR Code + chave) com o beneficiário esperado e o aviso; embaixo, "Outras formas de contribuir" com
Buy Me a Coffee e GitHub Sponsors. O programa não gera valores nem código de pagamento.

O Sat Tool continua 100% gratuito, sem publicidade, sem assinatura obrigatória e sem nenhuma diferença de funções
entre quem contribui e quem não contribui. Nenhuma outra parte do programa consulta este módulo.

Regras seguidas aqui (contrato do Mesh Analyzer v0.7.0, docs/support/):

* nada é consultado até o usuário abrir a tela; a consulta roda em segundo plano (``SupportService.status``) e a
  janela só acompanha o andamento com um temporizador, sem travar o programa;
* o bloco Pix só aparece com o Pix ligado na configuração assinada (desligar no site esconde a imagem);
* todo dado recebido aparece como texto puro (``Qt.PlainText``);
* os links são conferidos de novo na hora de abrir (``SupportService.url``) e abrem no navegador padrão, com o nome
  do servidor de destino no bloco;
* em qualquer falha a tela mostra "Contribuições temporariamente indisponíveis" e o programa segue normal.
"""
from __future__ import annotations

import logging

from .qt_compat import (QDialog, QGridLayout, QHBoxLayout, QLabel, QPixmap, QPushButton, QScrollArea, Qt, QTimer,
                        QUrl, QVBoxLayout, QWidget)

from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QFrame

LOG = logging.getLogger("pt2vhf.sattool")

TITLE = "Apoie o projeto"
BUTTON_TEXT = "♥ Apoie o projeto"
BUTTON_TIP = ("Apoie o projeto: contribuição voluntária. O programa é 100% gratuito e continua igual para todos, "
              "contribuindo ou não.")
INTRO_HEAD = ("Todos os aplicativos PT2VHF são 100% gratuitos, sem publicidade, assinaturas obrigatórias ou limitações "
              "de funcionalidades.")
INTRO_BODY = ("Sua contribuição voluntária ajuda a manter a infraestrutura, os equipamentos de teste e o "
              "desenvolvimento de novas funcionalidades.")
WARNING = "Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco."
BENEFICIARY = "Beneficiário esperado:"
OTHER = "Outras formas de contribuir"
LINKS_NOTE = ("Os links abrem no navegador padrão do sistema. O pagamento é feito no site do serviço, nunca dentro "
              "do aplicativo.")
UNAVAILABLE = "Contribuições temporariamente indisponíveis. As demais funcionalidades permanecem operacionais."
LOADING = "Verificando os meios de contribuição..."
THANKS = "Obrigado pelo apoio! 73 de PT2VHF"
# (meio, ícone, nome, descrição, servidor): Buy Me a Coffee primeiro, como no APRS Client.
LINKS = (("buy_me_a_coffee", "☕", "Buy Me a Coffee", "contribuição internacional", "buymeacoffee.com"),
         ("github_sponsors", "♥", "GitHub Sponsors", "contribuição avulsa ou recorrente", "github.com"))
HEART = "#e5484d"
PIX_GREEN = "#77b6a8"
PIX_WIDTH = 280          # largura da imagem do Pix na tela, como no APRS Client (QR legível pela câmera)

STYLE = """
QDialog#supportDialog, QWidget#supportContent { background:#101a26; color:#e6edf3; }
QLabel { color:#e6edf3; }
QLabel[muted="true"] { color:#9fb0c2; }
QFrame#supportPix { background:rgba(119,182,168,15); border:1px solid #2a3a4c; border-left:4px solid %(pix)s;
                    border-radius:10px; }
QFrame#supportPix QLabel { background:transparent; border:none; }
QFrame#supportPix QLabel#supportPixImage { background:#ffffff; border-radius:8px; }
QFrame#supportPix QLabel#supportWarning { background:#3a3220; border:none; border-left:3px solid #f4bd50;
                                         border-radius:4px; padding:6px 10px; font-weight:700; }
QLabel#supportStatus { color:#9fb0c2; }
QPushButton[supportLink="true"] { background:#16222f; border:1px solid #2a3a4c; border-radius:9px; text-align:left;
                                  padding:0; min-height:64px; }
QPushButton[supportLink="true"]:hover, QPushButton[supportLink="true"]:focus { border-color:#4ea1ff; }
QPushButton[supportLink="true"] QLabel { background:transparent; }
QFrame#supportFooterLine { color:#2a3a4c; background:#2a3a4c; max-height:1px; border:none; }
QPushButton#supportSite { background:transparent; border:none; color:#4ea1ff; text-decoration:underline; padding:0; }
QPushButton#supportClose { background:#1f6feb; border:1px solid #388bfd; color:#ffffff; font-weight:700;
                           padding:6px 18px; border-radius:6px; }
""" % {"pix": PIX_GREEN}


def create_service(directory):
    """Serviço de apoio com as âncoras embutidas, ou None se o módulo não puder ser carregado (falha segura)."""
    try:
        from .support import SupportService
        return SupportService(directory)
    except Exception as exc:  # ex.: biblioteca de criptografia ausente: contribuições indisponíveis, nada mais
        LOG.info("PT2VHF Support: módulo indisponível (%s)", type(exc).__name__)
        return None


def unavailable_status():
    return {"success": True, "available": False, "state": "unavailable", "reason": "unconfigured",
            "message": UNAVAILABLE, "site": "https://www.pt2vhf.com",
            "methods": {name: {"enabled": False} for name in ("pix", "buy_me_a_coffee", "github_sponsors")}}


def pix_pixmap():
    """Imagem do Pix (marca + QR Code + chave) embutida no programa, ou um QPixmap vazio se não puder ser lida."""
    pixmap = QPixmap()
    try:
        from .support_pix_image import PIX_PNG
        pixmap.loadFromData(PIX_PNG, "PNG")
    except Exception as exc:  # falha segura: sem imagem, o bloco Pix não aparece
        LOG.info("PT2VHF Support: imagem do Pix indisponível (%s)", type(exc).__name__)
    return pixmap


def _label(text="", *, muted=False, plain=False, bold=False, size=None, name=None):
    label = QLabel(text)
    label.setWordWrap(True)
    if plain:
        label.setTextFormat(Qt.PlainText)
    if muted:
        label.setProperty("muted", "true")
    style = []
    if bold:
        style.append("font-weight:700")
    if size:
        style.append("font-size:%dpx" % size)
    if style:
        label.setStyleSheet(";".join(style))
    if name:
        label.setObjectName(name)
    return label


class SupportDialog(QDialog):
    """Janela de contribuição. ``service`` é um ``SupportService`` (ou None: contribuições indisponíveis)."""

    POLL_MS = 400

    def __init__(self, service, parent=None, *, open_url=None):
        super().__init__(parent)
        self.service = service
        self._open_url = open_url or (lambda url: QDesktopServices.openUrl(QUrl(url, QUrl.StrictMode)))
        self._status = None
        self.setWindowTitle(TITLE)
        self.setObjectName("supportDialog")
        self.setStyleSheet(STYLE)
        self.setMinimumWidth(620)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QScrollArea.NoFrame)
        outer.addWidget(self.scroll)
        content = QWidget()
        content.setObjectName("supportContent")
        self.scroll.setWidget(content)
        root = QVBoxLayout(content)
        root.setContentsMargins(22, 20, 22, 18)
        root.setSpacing(8)

        # Título: coração vermelho + "PT2VHF Support"
        heading = QHBoxLayout()
        heading.setSpacing(8)
        heart = QLabel("♥")
        heart.setStyleSheet("color:%s;font-size:20px;font-weight:800" % HEART)
        heading.addWidget(heart)
        title = QLabel("PT2VHF Support")
        title.setStyleSheet("font-size:20px;font-weight:800")
        heading.addWidget(title)
        heading.addStretch(1)
        root.addLayout(heading)
        root.addWidget(_label(INTRO_HEAD, bold=True, size=15))
        root.addWidget(_label(INTRO_BODY, muted=True))

        self.state_label = _label(LOADING, name="supportStatus")
        root.addWidget(self.state_label)

        # Pix (em cima): imagem fixa com QR Code e chave, beneficiário esperado e aviso.
        self.pix_group = QFrame()
        self.pix_group.setObjectName("supportPix")
        pix = QVBoxLayout(self.pix_group)
        pix.setContentsMargins(16, 14, 16, 12)
        pix.setSpacing(8)
        self.pix_image = QLabel()
        self.pix_image.setObjectName("supportPixImage")
        self.pix_image.setAlignment(Qt.AlignCenter)
        self.pix_image.setAccessibleName("QR Code Pix")
        source = pix_pixmap()
        self._has_image = not source.isNull()
        if self._has_image:
            ratio = self.devicePixelRatioF() if hasattr(self, "devicePixelRatioF") else 1.0
            scaled = source.scaledToWidth(int(PIX_WIDTH * ratio), Qt.SmoothTransformation)
            scaled.setDevicePixelRatio(ratio)
            self.pix_image.setPixmap(scaled)
            self.pix_image.setFixedSize(PIX_WIDTH, int(round(scaled.height() / ratio)))
        image_row = QHBoxLayout()
        image_row.addStretch(1)
        image_row.addWidget(self.pix_image)
        image_row.addStretch(1)
        pix.addLayout(image_row)
        beneficiary_row = QHBoxLayout()
        beneficiary_row.setSpacing(6)
        beneficiary_row.addWidget(_label(BENEFICIARY, bold=True), 0)
        self.beneficiary = _label(plain=True, name="supportBeneficiary")
        beneficiary_row.addWidget(self.beneficiary, 1)
        pix.addLayout(beneficiary_row)
        self.warning_label = _label(WARNING, name="supportWarning")
        pix.addWidget(self.warning_label)
        root.addWidget(self.pix_group)

        # Outras formas de contribuir (embaixo): blocos lado a lado, abrem no navegador padrão.
        self.links_group = QWidget()
        links = QGridLayout(self.links_group)
        links.setContentsMargins(0, 8, 0, 0)
        links.setHorizontalSpacing(8)
        links.setVerticalSpacing(6)
        links.addWidget(_label(OTHER, bold=True, size=15), 0, 0, 1, len(LINKS))
        self.link_buttons = {}
        self.link_hosts = {}
        for column, (method, icon, name, description, host) in enumerate(LINKS):
            button = QPushButton()
            button.setProperty("supportLink", "true")
            button.setCursor(Qt.PointingHandCursor)
            button.setAccessibleName(name)
            button.setToolTip("Abre no navegador padrão do sistema")
            inside = QHBoxLayout(button)
            inside.setContentsMargins(12, 10, 12, 10)
            inside.setSpacing(12)
            icon_label = QLabel(icon)
            icon_label.setFixedWidth(28)
            icon_label.setAlignment(Qt.AlignCenter)
            icon_label.setStyleSheet("font-size:22px" + (";color:%s" % HEART if icon == "♥" else ""))
            inside.addWidget(icon_label)
            texts = QVBoxLayout()
            texts.setSpacing(1)
            texts.addWidget(_label(name, bold=True))
            texts.addWidget(_label(description, size=13))
            host_label = _label(host, muted=True, plain=True, size=11)
            texts.addWidget(host_label)
            inside.addLayout(texts, 1)
            for child in (icon_label,) + tuple(button.findChildren(QLabel)):
                child.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            button.clicked.connect(lambda _=False, m=method: self.open_method(m))
            links.addWidget(button, 1, column)
            self.link_buttons[method] = button
            self.link_hosts[method] = host_label
        links.addWidget(_label(LINKS_NOTE, muted=True, size=12), 2, 0, 1, len(LINKS))
        root.addWidget(self.links_group)

        line = QFrame()
        line.setObjectName("supportFooterLine")
        line.setFrameShape(QFrame.HLine)
        root.addSpacing(6)
        root.addWidget(line)
        footer = QHBoxLayout()
        footer.addWidget(_label(THANKS), 1)
        self.site_button = QPushButton("www.pt2vhf.com")
        self.site_button.setObjectName("supportSite")
        self.site_button.setCursor(Qt.PointingHandCursor)
        self.site_button.clicked.connect(self.open_site)
        footer.addWidget(self.site_button)
        root.addLayout(footer)
        bottom = QHBoxLayout()
        bottom.addStretch(1)
        self.close_button = QPushButton("Fechar")
        self.close_button.setObjectName("supportClose")
        self.close_button.clicked.connect(self.close)
        bottom.addWidget(self.close_button)
        root.addLayout(bottom)

        self.timer = QTimer(self)
        self.timer.setInterval(self.POLL_MS)
        self.timer.timeout.connect(self.refresh)
        self.refresh()
        self._fit_to_screen()

    def _fit_to_screen(self):
        """Do tamanho do conteúdo, sem passar da área livre da tela (em telas baixas, rola por dentro)."""
        content = self.scroll.widget()
        layout = content.layout()
        layout.activate()
        width = max(620, content.sizeHint().width() + 24)
        height = (layout.totalHeightForWidth(width) if layout.hasHeightForWidth() else content.sizeHint().height()) + 8
        screen = self.screen() if hasattr(self, "screen") else None
        area = screen.availableGeometry() if screen is not None else None
        if area is not None:
            width, height = min(width, int(area.width() * 0.95)), min(height, int(area.height() * 0.92))
        self.resize(max(self.width(), width), max(self.height(), height))

    # --- situação -----------------------------------------------------------------------------

    def _read_status(self):
        if self.service is None:
            return unavailable_status()
        try:
            return self.service.status()
        except Exception as exc:  # falha segura: nunca derruba o programa
            LOG.info("PT2VHF Support: situação indisponível (%s)", type(exc).__name__)
            return unavailable_status()

    def refresh(self):
        status = self._read_status()
        self._status = status
        state = status.get("state")
        if state == "loading":
            self.state_label.setText(LOADING)
            self.state_label.show()
            if not self.timer.isActive():
                self.timer.start()
        else:
            self.timer.stop()
            if state == "ok":
                self.state_label.hide()
            else:
                self.state_label.setText(UNAVAILABLE)
                self.state_label.show()
        before = self.pix_group.isVisibleTo(self), self.links_group.isVisibleTo(self)
        self._apply_methods(status.get("methods") or {})
        if (self.pix_group.isVisibleTo(self), self.links_group.isVisibleTo(self)) != before:
            self._fit_to_screen()

    def _apply_methods(self, methods):
        pix = methods.get("pix") or {}
        enabled = bool(pix.get("enabled")) and self._has_image
        self.pix_group.setVisible(enabled)
        self.beneficiary.setText("%s — %s" % (pix.get("merchant_name", ""), pix.get("merchant_city", ""))
                                 if enabled else "")
        any_link = False
        for method, button in self.link_buttons.items():
            on = bool((methods.get(method) or {}).get("enabled"))
            button.setEnabled(on)
            button.setVisible(on)
            any_link = any_link or on
        self.links_group.setVisible(any_link)

    # --- links --------------------------------------------------------------------------------

    def open_method(self, method):
        """Abre o endereço validado do meio (conferido de novo agora) no navegador padrão."""
        try:
            url = self.service.url(method) if self.service is not None else None
        except Exception:
            url = None
        if not url:
            self.refresh()
            return False
        return bool(self._open_url(url))

    def open_site(self):
        try:
            from .support import trust, urls
            url = urls.validate("site", trust.SITE_URL)
        except Exception:
            return False
        return bool(self._open_url(url))

    def closeEvent(self, event):
        self.timer.stop()
        super().closeEvent(event)
