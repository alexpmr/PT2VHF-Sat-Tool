"""v1.10.0: política de privacidade no instalador, opção de não informar o indicativo e aviso do certificado do RTL-SDR."""
import json
from pathlib import Path

from sat_tool import config as config_mod
from sat_tool.config import Config

ROOT = Path(__file__).resolve().parents[1]


def test_installer_shows_privacy_and_offers_callsign_opt_out():
    iss = (ROOT / "installer" / "setup.iss").read_text(encoding="utf-8")
    assert "InfoBeforeFile=privacidade.txt" in iss
    assert 'Name: "sharecallsign"' in iss
    assert "installer-choices.json" in iss and "WizardIsTaskSelected('sharecallsign')" in iss
    # o OTA não grava a escolha (não desfaz o que o operador mudou em Configurações)
    assert "(CurStep = ssPostInstall) and not IsOta" in iss
    rtl = next(line for line in iss.splitlines() if line.startswith('Name: "rtlsdr"'))
    assert "certificado autoassinado" in rtl
    text = (ROOT / "installer" / "privacidade.txt").read_text(encoding="utf-8-sig")
    for needle in ("update.php", "indicativo", "callsign", "autoassinado", "self-signed certificate",
                   "https://www.pt2vhf.com/privacidade-sat", "Configurações > Geral"):
        assert needle in text


def _write_choices(tmp_path, ident, share):
    f = tmp_path / "installer-choices.json"
    f.write_text(json.dumps({"id": ident, "share_callsign": share}), encoding="utf-8")
    return f


def test_installer_choice_applies_once_per_installation(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    (data / "settings.json").write_text(json.dumps({"callsign": "PT2VHF", "share_callsign": True}), encoding="utf-8")
    monkeypatch.setenv("PT2VHF_INSTALLER_CHOICES", str(_write_choices(tmp_path, "20261212120000", False)))
    cfg = Config(data)
    assert cfg.values["share_callsign"] is False
    assert json.loads((data / "settings.json").read_text(encoding="utf-8"))["share_callsign"] is False
    # o operador religa em Configurações: a mesma instalação não desfaz
    cfg.values["share_callsign"] = True
    cfg.save()
    assert Config(data).values["share_callsign"] is True
    # nova instalação manual com a tarefa desmarcada vale de novo
    _write_choices(tmp_path, "20261213080000", False)
    assert Config(data).values["share_callsign"] is False


def test_new_install_and_missing_or_bad_file(tmp_path, monkeypatch):
    monkeypatch.setenv("PT2VHF_INSTALLER_CHOICES", str(_write_choices(tmp_path, "1", False)))
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    assert Config(fresh).values["share_callsign"] is False
    bad = tmp_path / "bad.json"
    bad.write_text("{quebrado", encoding="utf-8")
    monkeypatch.setenv("PT2VHF_INSTALLER_CHOICES", str(bad))
    other = tmp_path / "other"
    other.mkdir()
    assert Config(other).values["share_callsign"] is True
    monkeypatch.delenv("PT2VHF_INSTALLER_CHOICES")
    assert config_mod.installer_choices_file() is None  # fora do EXE (desenvolvimento) não há arquivo
