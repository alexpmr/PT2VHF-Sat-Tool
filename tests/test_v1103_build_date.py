"""Data do build entre parênteses, em fonte menor, ao lado da versão."""
import importlib
import subprocess
import sys
from pathlib import Path

from sat_tool import build_info

ROOT = Path(__file__).resolve().parents[1]


def test_format_and_fallback():
    assert build_info.build_date_text("2026-12-25") == "25/12/2026"
    assert build_info.build_date_text("") == ""
    assert build_info.build_date_text("lixo") == ""
    assert build_info.version_with_date("1.10.3", "2026-12-25") == "v1.10.3 (25/12/2026)"
    assert build_info.version_with_date("1.10.3", "") == "v1.10.3"
    html = build_info.version_date_html("2026-12-25")
    assert "(25/12/2026)" in html and "font-size:13px" in html
    assert build_info.version_date_html("") == ""


def test_stamp_script_writes_module(tmp_path):
    target = ROOT / "sat_tool" / "_build_date.py"
    old = target.read_text(encoding="utf-8") if target.exists() else None
    try:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "stamp_build_date.py"), "2026-12-25"], check=True)
        importlib.reload(build_info)
        assert build_info.BUILD_DATE == "2026-12-25"
        assert build_info.version_with_date("1.0") == "v1.0 (25/12/2026)"
    finally:
        if old is None:
            target.unlink(missing_ok=True)
        else:
            target.write_text(old, encoding="utf-8")
        sys.modules.pop("sat_tool._build_date", None)
        importlib.reload(build_info)


def test_build_steps_stamp_before_pyinstaller():
    wf = (ROOT / ".github" / "workflows" / "windows.yml").read_text(encoding="utf-8")
    assert wf.count("python scripts/stamp_build_date.py") == 2
    ps = (ROOT / "scripts" / "Build-Windows.ps1").read_text(encoding="utf-8")
    assert ps.index("stamp_build_date.py") < ps.index("PyInstaller','--noconfirm")
    app = (ROOT / "sat_tool" / "app.py").read_text(encoding="utf-8")
    assert "version_date_html()" in app and "version_with_date(__version__)" in app
