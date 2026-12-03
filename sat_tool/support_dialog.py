"""Tela "Apoie o projeto" (PT2VHF Support): contribuição voluntária por Pix, Buy Me a Coffee e GitHub Sponsors.

O Sat Tool continua 100% gratuito, sem publicidade, sem assinatura obrigatória e sem nenhuma diferença de funções
entre quem contribui e quem não contribui. Nenhuma outra parte do programa consulta este módulo.

Regras seguidas aqui (contrato do Mesh Analyzer v0.7.0, docs/support/):

* nada é consultado até o usuário abrir a tela; a consulta roda em segundo plano (``SupportService.status``) e a
  janela só acompanha o andamento com um temporizador, sem travar o programa;
* todo dado recebido aparece como texto puro, em campos só de leitura (``QLineEdit``/``QPlainTextEdit``);
* o código Pix copiado é o guardado em memória, nunca o texto do campo da tela;
* os links são conferidos de novo na hora de abrir (``SupportService.url``) e abrem no navegador padrão, com o nome
  do servidor de destino ao lado do botão;
* em qualquer falha a tela mostra "Contribuições temporariamente indisponíveis" e o programa segue normal.
"""
from __future__ import annotations

import logging

from .qt_compat import (QApplication, QDialog, QFileDialog, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                        QPixmap, QPlainTextEdit, QPushButton, QScrollArea, Qt, QTimer, QUrl, QVBoxLayout, QWidget)

try:
    from PySide6.QtGui import QColor, QDesktopServices, QImage, QPainter
except ImportError:  # pragma: no cover - PySide2
    from PySide2.QtGui import QColor, QDesktopServices, QImage, QPainter

LOG = logging.getLogger("pt2vhf.sattool")

TITLE = "Apoie o projeto"
BUTTON_TEXT = "♥ Apoie o projeto"
BUTTON_TIP = ("Apoie o projeto: contribuição voluntária. O programa é 100% gratuito e continua igual para todos, "
              "contribuindo ou não.")
INTRO = ("Todos os aplicativos PT2VHF são 100% gratuitos, sem publicidade, assinaturas obrigatórias ou limitações de "
         "funcionalidades. Sua contribuição voluntária ajuda a manter a infraestrutura, os equipamentos de teste e o "
         "desenvolvimento de novas funcionalidades.")
WARNING = "Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco."
NOTICE = ("O programa nunca pede senha de banco, token, código de autenticação ou dados de cartão, não acompanha "
          "pagamentos e não confirma pagamento. Copiar o código não é pagar: o pagamento é feito e confirmado só no "
          "aplicativo do seu banco.")
UNAVAILABLE = "Contribuições temporariamente indisponíveis. As demais funcionalidades permanecem operacionais."
LOADING = "Carregando os meios de contribuição…"
THANKS = "Obrigado pelo apoio! 73 de PT2VHF"
LINKS = (("github_sponsors", "GitHub Sponsors", "github.com"), ("buy_me_a_coffee", "Buy Me a Coffee", "buymeacoffee.com"))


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


def qr_image(rows, scale=6, border=4):
    """QImage do QR Code a partir da matriz "0"/"1" (gerada no aparelho), com margem branca."""
    size = len(rows)
    side = (size + 2 * border) * scale
    image = QImage(side, side, QImage.Format_RGB32)
    image.fill(QColor("#ffffff"))
    painter = QPainter(image)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#000000"))
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            if cell == "1":
                painter.drawRect((x + border) * scale, (y + border) * scale, scale, scale)
    painter.end()
    return image


def _read_only_line():
    field = QLineEdit()
    field.setReadOnly(True)
    return field


class SupportDialog(QDialog):
    """Janela de contribuição. ``service`` é um ``SupportService`` (ou None: contribuições indisponíveis)."""

    POLL_MS = 400

    def __init__(self, service, parent=None, *, open_url=None, clipboard=None):
        super().__init__(parent)
        self.service = service
        self._open_url = open_url or (lambda url: QDesktopServices.openUrl(QUrl(url, QUrl.StrictMode)))
        self._clipboard = clipboard
        self._payload = ""          # Pix Copia e Cola gerado, guardado só em memória
        self._qr = None
        self._status = None
        self.setWindowTitle(TITLE)
        self.setObjectName("supportDialog")
        self.setMinimumWidth(600)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QScrollArea.NoFrame)
        outer.addWidget(self.scroll)
        content = QWidget()
        self.scroll.setWidget(content)
        root = QVBoxLayout(content)

        heading = QLabel("PT2VHF Support")
        heading.setStyleSheet("font-size:18px;font-weight:800")
        root.addWidget(heading)
        intro = QLabel(INTRO)
        intro.setWordWrap(True)
        root.addWidget(intro)

        self.state_label = QLabel(LOADING)
        self.state_label.setWordWrap(True)
        self.state_label.setStyleSheet("font-weight:700;color:#ffd27a;background:#2d2410;padding:6px;border-radius:4px")
        root.addWidget(self.state_label)

        # Pix
        self.pix_group = QGroupBox("Pix")
        pix = QVBoxLayout(self.pix_group)
        pix.addWidget(QLabel("Beneficiário (nome · cidade):"))
        self.beneficiary = _read_only_line()
        self.beneficiary.setObjectName("supportBeneficiary")
        pix.addWidget(self.beneficiary)
        pix.addWidget(QLabel("Escolha um valor:"))
        self.amounts_row = QHBoxLayout()
        pix.addLayout(self.amounts_row)
        self.amount_buttons = []
        custom = QHBoxLayout()
        custom.addWidget(QLabel("Outro valor (R$ 1,00 a R$ 10.000,00):"))
        self.custom_amount = QLineEdit()
        self.custom_amount.setMaxLength(10)
        self.custom_amount.setPlaceholderText("ex.: 25,00")
        self.custom_amount.returnPressed.connect(self.generate_custom)
        custom.addWidget(self.custom_amount)
        self.custom_button = QPushButton("Gerar Pix")
        self.custom_button.clicked.connect(self.generate_custom)
        custom.addWidget(self.custom_button)
        self.free_button = QPushButton("Valor livre")
        self.free_button.setToolTip("Gera um código sem valor: você informa o valor no aplicativo do banco.")
        self.free_button.clicked.connect(lambda: self.generate(None))
        custom.addWidget(self.free_button)
        pix.addLayout(custom)
        self.pix_error = QLabel("")
        self.pix_error.setStyleSheet("color:#ff9a8a")
        pix.addWidget(self.pix_error)
        code_row = QHBoxLayout()
        self.qr_label = QLabel()
        self.qr_label.setObjectName("supportQr")
        self.qr_label.setFixedSize(228, 228)
        self.qr_label.setAlignment(Qt.AlignCenter)
        code_row.addWidget(self.qr_label)
        code_side = QVBoxLayout()
        self.amount_label = QLabel("")
        self.amount_label.setStyleSheet("font-weight:700")
        code_side.addWidget(self.amount_label)
        code_side.addWidget(QLabel("Pix Copia e Cola:"))
        self.payload_view = QPlainTextEdit()
        self.payload_view.setReadOnly(True)
        self.payload_view.setObjectName("supportPayload")
        self.payload_view.setMaximumHeight(90)
        code_side.addWidget(self.payload_view)
        buttons = QHBoxLayout()
        self.copy_button = QPushButton("Copiar código Pix")
        self.copy_button.clicked.connect(self.copy_payload)
        buttons.addWidget(self.copy_button)
        self.save_button = QPushButton("Salvar QR Code (PNG)")
        self.save_button.clicked.connect(self.save_qr)
        buttons.addWidget(self.save_button)
        code_side.addLayout(buttons)
        self.copy_feedback = QLabel("")
        code_side.addWidget(self.copy_feedback)
        code_side.addStretch(1)
        code_row.addLayout(code_side, 1)
        pix.addLayout(code_row)
        root.addWidget(self.pix_group)

        # Aviso sempre visível, fora do grupo Pix (vale mesmo com o Pix indisponível).
        self.warning_label = QLabel(WARNING)
        self.warning_label.setObjectName("supportWarning")
        self.warning_label.setWordWrap(True)
        self.warning_label.setStyleSheet("font-weight:800;color:#ffe08a;background:#3a2c00;padding:6px;border-radius:4px")
        root.addWidget(self.warning_label)
        notice = QLabel(NOTICE)
        notice.setWordWrap(True)
        notice.setStyleSheet("font-size:11px")
        root.addWidget(notice)

        # Links externos validados
        self.links_group = QGroupBox("Outros meios")
        grid = QGridLayout(self.links_group)
        self.link_buttons = {}
        for row, (method, name, host) in enumerate(LINKS):
            button = QPushButton(name)
            button.clicked.connect(lambda _=False, m=method: self.open_method(m))
            grid.addWidget(button, row, 0)
            host_label = QLabel(host)
            host_label.setTextFormat(Qt.PlainText)
            host_label.setToolTip("Abre no navegador padrão do sistema")
            grid.addWidget(host_label, row, 1)
            self.link_buttons[method] = button
        site = QPushButton("Site oficial")
        site.clicked.connect(self.open_site)
        grid.addWidget(site, len(LINKS), 0)
        grid.addWidget(QLabel("www.pt2vhf.com"), len(LINKS), 1)
        root.addWidget(self.links_group)

        bottom = QHBoxLayout()
        bottom.addWidget(QLabel(THANKS))
        bottom.addStretch(1)
        self.close_button = QPushButton("Fechar")
        self.close_button.clicked.connect(self.close)
        bottom.addWidget(self.close_button)
        root.addLayout(bottom)
        self._fit_to_screen()

        self.timer = QTimer(self)
        self.timer.setInterval(self.POLL_MS)
        self.timer.timeout.connect(self.refresh)
        self._clear_pix()
        self.refresh()

    def _fit_to_screen(self):
        """Do tamanho do conteúdo, sem passar da área livre da tela (em telas baixas, rola por dentro)."""
        hint = self.scroll.widget().sizeHint()
        screen = self.screen() if hasattr(self, "screen") else None
        area = screen.availableGeometry() if screen is not None else None
        width, height = max(600, hint.width() + 24), hint.height() + 8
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
        self._apply_methods(status.get("methods") or {})

    def _apply_methods(self, methods):
        pix = methods.get("pix") or {}
        enabled = bool(pix.get("enabled"))
        self.pix_group.setEnabled(enabled)
        self.pix_group.setVisible(enabled)
        if enabled:
            self.beneficiary.setText("%s · %s" % (pix.get("merchant_name", ""), pix.get("merchant_city", "")))
            amounts = [str(a) for a in pix.get("amounts", [])]
            if [b.property("amount") for b in self.amount_buttons] != amounts:
                for button in self.amount_buttons:
                    self.amounts_row.removeWidget(button)
                    button.deleteLater()
                self.amount_buttons = []
                for amount in amounts:
                    button = QPushButton("R$ " + amount.replace(".", ","))
                    button.setProperty("amount", amount)
                    button.clicked.connect(lambda _=False, a=amount: self.generate(a))
                    self.amounts_row.addWidget(button)
                    self.amount_buttons.append(button)
        else:
            self._clear_pix()
        for method, button in self.link_buttons.items():
            on = bool((methods.get(method) or {}).get("enabled"))
            button.setEnabled(on)
            button.setVisible(on)
            # rótulo com o nome do servidor ao lado do botão
            layout = self.links_group.layout()
            index = layout.indexOf(button)
            if index >= 0:
                row = layout.getItemPosition(index)[0]
                item = layout.itemAtPosition(row, 1)
                if item and item.widget():
                    item.widget().setVisible(on)

    # --- Pix ----------------------------------------------------------------------------------

    def _clear_pix(self):
        self._payload = ""
        self._qr = None
        self.payload_view.setPlainText("")
        self.qr_label.clear()
        self.amount_label.setText("")
        self.copy_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.copy_feedback.setText("")

    def generate_custom(self):
        self.generate(self.custom_amount.text().strip())

    def generate(self, amount):
        """Gera o Pix (valor sugerido, digitado ou None = valor livre) a partir da configuração validada."""
        self.pix_error.setText("")
        if self.service is None:
            self._clear_pix()
            self.pix_error.setText(UNAVAILABLE)
            return False
        try:
            out = self.service.pix(amount)
        except ValueError as exc:
            self._clear_pix()
            message = str(exc)
            self.pix_error.setText(message if message in ("Valor inválido.", "Valor fora da faixa permitida.")
                                   else UNAVAILABLE)
            if message not in ("Valor inválido.", "Valor fora da faixa permitida."):
                self.refresh()
            return False
        except Exception as exc:  # falha segura
            LOG.info("PT2VHF Support: Pix não gerado (%s)", type(exc).__name__)
            self._clear_pix()
            self.pix_error.setText(UNAVAILABLE)
            return False
        self._payload = out["payload"]
        self._qr = qr_image(out["qr"])
        self.payload_view.setPlainText(self._payload)
        pixmap = QPixmap.fromImage(self._qr).scaled(220, 220, Qt.KeepAspectRatio, Qt.FastTransformation)
        self.qr_label.setPixmap(pixmap)
        if out["amount"] is None:
            self.amount_label.setText("Valor livre: informe o valor no aplicativo do banco.")
        else:
            self.amount_label.setText("Valor: R$ " + out["amount"].replace(".", ","))
        self.copy_button.setEnabled(True)
        self.save_button.setEnabled(True)
        self.copy_feedback.setText("")
        self._fit_to_screen()
        return True

    def copy_payload(self):
        """Copia o código guardado em memória (não o texto do campo). Copiar não é pagar."""
        if not self._payload:
            return False
        clipboard = self._clipboard or QApplication.clipboard()
        clipboard.setText(self._payload)
        self.copy_feedback.setText("Código copiado. Cole no aplicativo do seu banco e confira o beneficiário.")
        return True

    def save_qr(self, path=None):
        if self._qr is None:
            return False
        if path is None:
            path, _ = QFileDialog.getSaveFileName(self, "Salvar QR Code (PNG)", "PT2VHF-Pix-QRCode.png",
                                                  "PNG (*.png)")
        if not path:
            return False
        return bool(self._qr.save(str(path), "PNG"))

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
        self._clear_pix()          # o código Pix não fica guardado depois de fechar
        super().closeEvent(event)
