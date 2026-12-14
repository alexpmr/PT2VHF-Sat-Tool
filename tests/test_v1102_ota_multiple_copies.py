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


def test_ota_setups_install_one_at_a_time():
    iss = _iss()
    assert "OtaSetupMutexName = 'PT2VHF_Sat_Tool_OTA_Setup'" in iss
    init = iss.split("function InitializeSetup(): Boolean;", 1)[1]
    assert "DLLGetLastError = ERROR_ALREADY_EXISTS" in init
    # espera o primeiro sumir e segue; ExitProcess(0) virava código 1 no Setup.exe (CI de 14/12/2026)
    assert "while CheckForMutexes(OtaSetupMutexName)" in init
    assert init.index("while CheckForMutexes(OtaSetupMutexName)") < init.index("CreateMutex(")
    # chamadas a ExitProcess/CloseHandle/WaitForSingleObject derrubavam o Setup no CI (código 1)
    for fn in ("ExitProcess@", "CloseHandle@", "WaitForSingleObject@"):
        assert fn not in iss


def test_ci_reproduces_two_updaters_with_another_copy_open():
    wf = (ROOT / ".github" / "workflows" / "windows.yml").read_text(encoding="utf-8")
    assert "OTA com outra cópia aberta e dois atualizadores ao mesmo tempo" in wf
    assert "OTA duplo: o Setup abortou com código 1" in wf
