"""PT2VHF Support no Sat Tool: tela Qt, ligações no programa, traduções, dependências e segredos.

As chaves são DESCARTÁVEIS (geradas em memória, nunca gravadas), a "rede" é simulada e o navegador nunca é aberto
de verdade. Nenhum pagamento é feito. A tela roda num processo à parte com QT_QPA_PLATFORM=offscreen, como os outros
testes de interface do projeto.
"""
import json
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from sat_tool import i18n_runtime  # noqa: F401  (carrega o catálogo dinâmico, como o programa faz)
from sat_tool.i18n import LANGUAGES, TRANSLATIONS
from sat_tool.support import trust

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "sat_tool" / "app.py").read_text(encoding="utf-8")
DIALOG = (ROOT / "sat_tool" / "support_dialog.py").read_text(encoding="utf-8")
WEB = (ROOT / "sat_tool" / "web_ui.py").read_text(encoding="utf-8")
SUPPORT_SOURCES = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / "sat_tool" / "support").glob("*.py")}
WARNING = "Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco."
UNAVAILABLE = "Contribuições temporariamente indisponíveis. As demais funcionalidades permanecem operacionais."

# Script comum: serviço com chave descartável e configuração assinada servida por uma rede simulada.
PRELUDE = r'''
import base64, json, tempfile, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from sat_tool.support import SupportService, crypto, trust

NOW = 1_800_000_000  # 2027-01-15T08:00:00Z

def signed_service(directory, fail=False, **pix):
    private = Ed25519PrivateKey.generate()   # TEST-ONLY: chave descartável, não é de produção
    public = private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    key_id = crypto.key_id(public)
    document = {"schema_version": 1, "config_version": 1, "issued_at": "2027-01-15T07:00:00Z",
                "expires_at": "2027-02-15T07:00:00Z", "enabled": True,
                "pix": dict({"enabled": True, "key": "teste-nao-usar@example.invalid",
                             "merchant_name": "TESTE NAO USAR", "merchant_city": "BRASILIA", "currency": "BRL",
                             "suggested_amounts": [10, 25, 50, 100]}, **pix),
                "buy_me_a_coffee": {"enabled": True, "url": "https://buymeacoffee.com/pt2vhf"},
                "github_sponsors": {"enabled": True, "url": "https://github.com/sponsors/alexpmr"}}
    raw = json.dumps(document).encode()
    files = {trust.CONFIG_URL: raw, trust.SIGNATURE_URL: crypto.build_signature_file(key_id, private.sign(raw))}
    calls = []
    def fetch(url, limit):
        calls.append(url)
        if fail:
            from sat_tool.support import TransportError
            raise TransportError("timeout")
        return files[url]
    service = SupportService(directory, fetch=fetch, now=lambda: NOW, spawn=lambda fn: fn(),
                             trusted={key_id: base64.b64encode(public).decode()}, revoked=frozenset())
    return service, calls
'''


def run_qt(source, timeout=120, lang="pt_BR.UTF-8"):
    result = subprocess.run([sys.executable, "-c", PRELUDE + textwrap.dedent(source)], capture_output=True, text=True,
                            timeout=timeout, cwd=str(ROOT),
                            env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "LANG": lang})
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def test_dialog_shows_pix_image_on_top_and_links_below_like_the_aprs_client():
    out = run_qt(r"""
        from sat_tool.qt_compat import QApplication
        from sat_tool.support_dialog import SupportDialog, WARNING, PIX_WIDTH
        app = QApplication([])
        opened = []
        with tempfile.TemporaryDirectory() as d:
            service, calls = signed_service(Path(d) / "support")
            dialog = SupportDialog(service, open_url=lambda url: opened.append(url) or True)
            dialog.show(); app.processEvents()
            assert calls == [trust.CONFIG_URL, trust.SIGNATURE_URL], calls
            assert dialog.state_label.isHidden()
            assert dialog.pix_group.isVisible()
            pixmap = dialog.pix_image.pixmap()
            assert pixmap is not None and not pixmap.isNull() and dialog.pix_image.width() == PIX_WIDTH
            assert dialog.beneficiary.text() == "TESTE NAO USAR — BRASILIA"
            assert dialog.beneficiary.textFormat() == Qt.PlainText
            assert dialog.warning_label.text() == WARNING and dialog.warning_label.isVisible()
            # QR Code em cima, Buy Me a Coffee embaixo (primeiro bloco), GitHub Sponsors ao lado
            assert dialog.pix_group.geometry().bottom() < dialog.links_group.geometry().top()
            assert list(dialog.link_buttons) == ["buy_me_a_coffee", "github_sponsors"]
            assert [dialog.link_hosts[m].text() for m in dialog.link_buttons] == ["buymeacoffee.com", "github.com"]
            assert all(b.isVisible() for b in dialog.link_buttons.values())
            dialog.link_buttons["buy_me_a_coffee"].click()
            dialog.link_buttons["github_sponsors"].click()
            dialog.site_button.click()
            assert opened == ["https://buymeacoffee.com/pt2vhf", "https://github.com/sponsors/alexpmr",
                              "https://www.pt2vhf.com"], opened
            # sem geração de valores nem código de pagamento no programa
            assert not hasattr(dialog, "generate") and not hasattr(dialog, "copy_payload")
            # Pix desligado na configuração assinada: a imagem some
            off, _ = signed_service(Path(d) / "off", enabled=False)
            hidden = SupportDialog(off); hidden.show(); app.processEvents()
            assert not hidden.pix_group.isVisible() and hidden.link_buttons["buy_me_a_coffee"].isVisible()
            dialog.close(); app.processEvents()
        print("OK")
    """.replace("Qt.PlainText", "__import__('sat_tool.qt_compat').qt_compat.Qt.PlainText"))
    assert "OK" in out


def test_embedded_pix_image_is_the_aprs_client_qr_code():
    import hashlib
    from sat_tool.support_pix_image import PIX_PNG
    assert PIX_PNG[:8] == b"\x89PNG\r\n\x1a\n" and len(PIX_PNG) == 159513
    assert hashlib.sha256(PIX_PNG).hexdigest() == "45ece6affc7ea43b41d1b74a777fd772efbddcec797aa3de2a54bd9a44200ea0"


def test_dialog_failures_show_unavailable_and_never_raise():
    out = run_qt(r"""
        from sat_tool.qt_compat import QApplication
        from sat_tool.support_dialog import SupportDialog, UNAVAILABLE
        app = QApplication([])
        with tempfile.TemporaryDirectory() as d:
            # rede fora do ar, sem cache
            service, calls = signed_service(Path(d) / "a", fail=True)
            dialog = SupportDialog(service, open_url=lambda url: (_ for _ in ()).throw(AssertionError(url)))
            dialog.show(); app.processEvents()
            assert dialog.state_label.text() == UNAVAILABLE and dialog.state_label.isVisible()
            assert not dialog.pix_group.isVisible() and not dialog.links_group.isVisible()
            assert not any(b.isVisible() for b in dialog.link_buttons.values())
            assert dialog.open_method("github_sponsors") is False
            # módulo indisponível (ex.: biblioteca de criptografia ausente)
            none = SupportDialog(None); none.show(); app.processEvents()
            assert none.state_label.text() == UNAVAILABLE and not none.pix_group.isVisible()
            # serviço que explode: a tela continua de pé
            class Broken:
                def status(self): raise RuntimeError("boom")
                def url(self, method): raise RuntimeError("boom")
            broken = SupportDialog(Broken()); broken.show(); app.processEvents()
            assert broken.state_label.text() == UNAVAILABLE and broken.open_method("github_sponsors") is False
        print("OK")
    """)
    assert "OK" in out


def test_main_window_button_about_tab_and_no_automatic_fetch():
    out = run_qt(r'''
        from sat_tool import app as gui
        from sat_tool.config import Config
        from sat_tool import support_dialog
        class FakeWeb(gui.QWidget):
            def setHtml(self,*a,**k):pass
            def page(self):return self
            def runJavaScript(self,*a,**k):pass
            def reload(self):pass
        gui.QWebEngineView=FakeWeb
        gui.load_orbits=lambda d:[]
        gui.MainWindow.background=lambda self,key,fn:None
        gui.MainWindow.check_for_updates=lambda self:None
        created = []
        def fake_service(directory):
            service, calls = signed_service(directory)
            created.append((directory, calls))
            return service
        support_dialog.create_service = fake_service
        with tempfile.TemporaryDirectory() as d:
            gui.Config=lambda:Config(Path(d))
            app=gui.QApplication([])
            w=gui.MainWindow(); w.show(); app.processEvents()
            assert w.support_button.text()=="♥ Apoie o projeto" and w.support_button.isVisible()
            assert created == []                                   # nada é consultado antes de abrir a tela
            assert w.about_support_button.text()=="♥ Apoie o projeto"
            w.support_button.click(); app.processEvents()
            assert created and created[0][0] == Path(d) / "support", created
            assert created[0][1] == [trust.CONFIG_URL, trust.SIGNATURE_URL], created
            dialog = w.support_dialog
            assert dialog.isVisible() and dialog.pix_group.isVisible()
            dialog.close(); app.processEvents()
            w.about_support_button.click(); app.processEvents()
            assert w.support_dialog is dialog and dialog.isVisible() and len(created) == 1   # mesmo serviço
            # idioma: a tela acompanha a troca, sem reiniciar
            w.set_language("en"); app.processEvents()
            assert w.support_button.text()=="♥ Support the project", w.support_button.text()
            assert dialog.warning_label.text().startswith("Before confirming the Pix"), dialog.warning_label.text()
            assert dialog.beneficiary.text()=="TESTE NAO USAR — BRASILIA"          # dado recebido não é traduzido
            assert dialog.links_group.findChildren(gui.QLabel)[0].text()=="Other ways to contribute"
            w.set_language("pt-BR"); app.processEvents()
            # falha do módulo nunca derruba o programa
            support_dialog.create_service = lambda directory: (_ for _ in ()).throw(RuntimeError("boom"))
            w.support_service = None; w.support_dialog = None
            w.open_support(); app.processEvents()
            assert w.support_dialog.state_label.text().startswith("Contribuições temporariamente indisponíveis")
        print("OK")
    ''')
    assert "OK" in out


def test_support_opens_only_by_click_and_no_feature_depends_on_it():
    assert APP.count("self.open_support") == 2                       # botão do topo + botão da aba Sobre
    assert "def open_support" in APP
    assert not re.search(r"singleShot\([^)]*open_support", APP)
    users = sorted(p.name for p in (ROOT / "sat_tool").glob("*.py")
                   if re.search(r"from \.support\b|from \.support import|import support\b|sat_tool\.support\b|"
                                r"support_dialog", p.read_text(encoding="utf-8")))
    # diagnostics.py só confere, no autoteste do binário, que Ed25519 e QR Code foram empacotados.
    assert users == ["app.py", "diagnostics.py", "support_dialog.py"], users


def test_remote_web_panel_has_no_support_routes():
    # O painel web (acesso por outro aparelho da rede) não tem tela nem rotas de apoio: só o acesso local.
    found = re.findall(r"(?i)\b(?:support|apoie|pix|sponsors|buymeacoffee|contribui\w*)\b", WEB)
    assert not found, found


def test_dialog_texts_and_no_sensitive_prompts():
    assert WARNING in DIALOG and "Obrigado pelo apoio! 73 de PT2VHF" in DIALOG
    assert UNAVAILABLE in DIALOG
    for forbidden in ("EchoMode", "Password", "senha:", "cartão:", "QWebEngine", "setHtml", "RichText",
                      "openUrl(QUrl(self.", "toPlainText()"):
        assert forbidden not in DIALOG, forbidden


def test_translations_cover_every_language():
    texts = ["♥ Apoie o projeto", "Apoie o projeto", WARNING, UNAVAILABLE, "Verificando os meios de contribuição...",
             "Obrigado pelo apoio! 73 de PT2VHF", "Beneficiário esperado:", "Outras formas de contribuir", "Fechar",
             "contribuição internacional", "contribuição avulsa ou recorrente", "Abre no navegador padrão do sistema"]
    from sat_tool import support_dialog
    texts += [support_dialog.INTRO_HEAD, support_dialog.INTRO_BODY, support_dialog.LINKS_NOTE, support_dialog.BUTTON_TIP]
    for code in LANGUAGES:
        if code == "pt-BR":
            continue
        missing = [t for t in texts if t not in TRANSLATIONS[code]]
        assert not missing, (code, missing)
        assert TRANSLATIONS[code][WARNING] != WARNING or code == "pt-BR"
    assert TRANSLATIONS["en"]["Apoie o projeto"] == "Support the project"
    assert TRANSLATIONS["es"]["Apoie o projeto"] == "Apoya el proyecto"


def test_no_tracking_external_qr_or_weakened_tls():
    sources = "\n".join(SUPPORT_SOURCES.values()) + DIALOG
    for forbidden in ("qrserver", "chart.googleapis", "google-analytics", "gtag(", "verify=False", "CERT_NONE",
                      "_create_unverified_context", "check_hostname = False", "check_hostname=False",
                      "os.environ", "getenv", "DEBUG", "SKIP_VERIFY", "allow_unsigned"):
        assert forbidden not in sources, forbidden
    found = set(re.findall(r"https?://[A-Za-z0-9.-]+[A-Za-z0-9/._-]*", "\n".join(SUPPORT_SOURCES.values())))
    assert found == {"https://www.pt2vhf.com/api/support.json", "https://www.pt2vhf.com",
                     "https://github.com/sponsors/alexpmr", "https://buymeacoffee.com/pt2vhf"}, found


def test_dependencies_are_declared_and_pinned():
    requirements = (ROOT / "requirements-win11.txt").read_text(encoding="utf-8")
    assert re.search(r"(?m)^cryptography==\d+\.\d+\.\d+", requirements)
    assert re.search(r"(?m)^segno==\d+\.\d+\.\d+", requirements)
    build = (ROOT / "scripts" / "Build-Windows.ps1").read_text(encoding="utf-8")
    assert "segno" in build and "cryptography" in build


def test_published_example_and_schema_match_the_application():
    from sat_tool.support import schema
    folder = ROOT / "docs" / "support"
    example = schema.validate_config(schema.parse_strict((folder / "support.example.json").read_bytes(),
                                                         trust.MAX_CONFIG_BYTES))
    assert all(not method["enabled"] for method in example["methods"].values())
    described = json.loads((folder / "support.schema.json").read_text(encoding="utf-8"))
    assert tuple(described["required"]) == schema._ROOT
    for name, keys in schema._METHODS.items():
        assert tuple(described["properties"][name]["required"]) == keys
    assert (folder / "README.md").is_file()


def test_production_trust_anchor_only_and_no_private_keys_in_the_repository():
    # Só a chave PÚBLICA de produção (a mesma de todos os programas PT2VHF), lista de revogadas vazia.
    assert trust.TRUSTED_KEYS == {"c166fd0e203c8a4c": "wq5Jb4iLSJ4G1O1eb8aH+rUFa2HTVQFMLYbb8PUE9GQ="}
    assert trust.REVOKED_KEY_IDS == frozenset()
    import base64
    import hashlib
    raw = base64.b64decode(trust.TRUSTED_KEYS["c166fd0e203c8a4c"], validate=True)
    assert len(raw) == 32 and hashlib.sha256(raw).hexdigest()[:16] == "c166fd0e203c8a4c"
    assert trust.BUYMEACOFFEE_URL == "https://buymeacoffee.com/pt2vhf"
    assert trust.GITHUB_SPONSORS_URL == "https://github.com/sponsors/alexpmr" and trust.SITE_URL == "https://www.pt2vhf.com"
    tracked = subprocess.run(["git", "ls-files"], cwd=str(ROOT), capture_output=True, text=True).stdout.split()
    for name in tracked:
        path = ROOT / name
        if path.suffix in (".py", ".md", ".json", ".pem", ".key", ".txt", ".yml", ".yaml", ".ps1", ".cmd", ".iss",
                           ".toml", ".cfg", ".ini") and path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            assert "PRIVATE " + "KEY-----" not in text, name
        assert not name.endswith((".pem", ".key")), name
