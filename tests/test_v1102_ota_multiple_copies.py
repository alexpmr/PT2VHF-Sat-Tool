"""v1.10.2: OTA com várias cópias abertas (relato do operador, 14/12/2026: código 1, "Got EAbort exception")."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _iss():
    return (ROOT / "installer" / "setup.iss").read_text(encoding="utf-8")


def test_ota_setup_closes_leftover_copies_before_appmutex_check():
    iss = _iss()
    assert "AppMutex=PT2VHF_Sat_Tool_Running" in iss
    init = iss.split("function InitializeSetup(): Boolean;", 1)[1].split("end;\n\n", 1)[0]
    # só no OTA; a instalação manual continua perguntando
    assert "if not IsOta then" in init
    assert "WaitAppClosed(" in init and "CloseOtherCopies(False)" in init and "CloseOtherCopies(True)" in init
    close = iss.split("procedure CloseOtherCopies", 1)[1].split("end;", 1)[0]
    # só o Sat Tool, nunca o próprio Setup nem outros programas PT2VHF
    assert "''PT2VHF-Sat-Tool*''" in close and "-notlike ''*Setup*''" in close


def test_only_one_updater_runs_at_a_time():
    ps1 = (ROOT / "scripts" / "apply-update.ps1").read_text(encoding="utf-8")
    assert "System.Threading.Mutex($false, 'PT2VHF_Sat_Tool_Updater')" in ps1
    gate = ps1.index("PT2VHF_Sat_Tool_Updater")
    assert gate < ps1.index("Get-Descendants $WaitPid")   # antes de esperar, instalar ou reabrir
    assert "outro atualizador ja esta rodando" in ps1
    # o Setup não cria mutex próprio: no CI, o segundo Setup nem iniciava (mesmo /LOG aberto pelo primeiro)
    assert "OTA_Setup" not in _iss()


def test_ci_reproduces_two_updaters_with_another_copy_open():
    wf = (ROOT / ".github" / "workflows" / "windows.yml").read_text(encoding="utf-8")
    assert "OTA com outra cópia aberta e dois atualizadores ao mesmo tempo" in wf
    assert "OTA duplo: o Setup abortou com código 1" in wf
