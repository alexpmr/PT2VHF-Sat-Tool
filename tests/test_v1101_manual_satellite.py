"""v1.10.1: satélite cadastrado à mão (nome, TLE e frequências) para lançamentos recentes (operador, 12/12/2026)."""
import json
import os
import subprocess
import sys
import textwrap

import pytest

from sat_tool import manual_sats
from sat_tool.catalog import load_transmitters
from sat_tool.core import transponder_options

L1 = "1 25544U 98067A   08264.51782528 -.00002182  00000-0 -11606-4 0  2927"
L2 = "2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537"


def test_checksum_and_parse():
    assert manual_sats.tle_checksum(L1) == 7 and manual_sats.tle_checksum(L2) == 7
    rec = manual_sats.parse_manual_tle("NOVO SAT\n" + L1 + "\n" + L2)
    assert rec == {"name": "NOVO SAT", "line1": L1, "line2": L2, "norad": "25544"}
    assert manual_sats.parse_manual_tle(L1 + "\n" + L2, "Meu nome")["name"] == "Meu nome"
    with pytest.raises(ValueError, match="verificação"):
        manual_sats.parse_manual_tle(L1[:-1] + "0\n" + L2, "x")
    with pytest.raises(ValueError, match="nome"):
        manual_sats.parse_manual_tle(L1 + "\n" + L2)
    with pytest.raises(ValueError, match="duas linhas"):
        manual_sats.parse_manual_tle(L1, "x")


def test_record_frequencies_and_transmitters(tmp_path):
    rec = manual_sats.make_record("NOVO", L1 + "\n" + L2, "436,888", "145.925", "fm", "67,0")
    assert rec["downlink_mhz"] == "436.888" and rec["uplink_mhz"] == "145.925" and rec["ctcss"] == "67.0"
    with pytest.raises(ValueError, match="Descida"):
        manual_sats.make_record("NOVO", L1 + "\n" + L2, "abc")
    with pytest.raises(ValueError, match="subida"):
        manual_sats.make_record("NOVO", L1 + "\n" + L2, "", "145.925")
    manual_sats.upsert(tmp_path, rec)
    (tmp_path / "tx_25544.json").write_text(json.dumps([{"downlink_low": 437800000, "mode": "FM"}]), encoding="utf-8")
    rows = load_transmitters(tmp_path, 25544)
    assert rows[0]["manual"] and rows[0]["downlink_low"] == 436888000 and rows[0]["uplink_low"] == 145925000
    assert len(rows) == 2
    option = transponder_options(rows)[0]
    assert option["downlink"] == 436888000 and option["uplink"] == 145925000 and option["mode"] == "FM"
    assert "CTCSS 67.0 Hz" in option["name"]
    manual_sats.remove(tmp_path, 25544)
    assert manual_sats.load(tmp_path) == [] and len(load_transmitters(tmp_path, 25544)) == 1


def test_merge_with_official_catalog():
    rec = manual_sats.make_record("NOVO", L1 + "\n" + L2)
    merged = {str(o["NORAD_CAT_ID"]): o for o in manual_sats.merge_into([], [rec])}
    assert merged["25544"]["MANUAL"] and merged["25544"]["CATEGORIES"] == ["manual"]
    assert merged["25544"]["TLE_LINE1"] == L1
    older = {"NORAD_CAT_ID": 25544, "OBJECT_NAME": "ISS (ZARYA)", "EPOCH": "2008-01-01T00:00:00.000000",
             "CATEGORIES": ["stations"]}
    row = manual_sats.merge_into([older], [rec])[0]
    assert row["MANUAL"] and "ISS (ZARYA)" in row["ALT_NAMES"] and set(row["CATEGORIES"]) == {"stations", "manual"}
    newer = dict(older, EPOCH="2026-12-01T00:00:00.000000")
    row = manual_sats.merge_into([newer], [rec])[0]
    assert row["MANUAL_SUPERSEDED"] and row["OBJECT_NAME"] == "ISS (ZARYA)" and "NOVO" in row["ALT_NAMES"]


def test_dialog_and_main_window():
    source = textwrap.dedent(r'''
        import tempfile
        from pathlib import Path
        from sat_tool import app as gui, manual_sats
        from sat_tool.config import Config
        from sat_tool.manual_sat_dialog import ManualSatelliteDialog
        class FakeWeb(gui.QWidget):
            def setHtml(self,*a,**k):pass
            def page(self):return self
            def runJavaScript(self,*a,**k):pass
            def reload(self):pass
        gui.QWebEngineView=FakeWeb
        gui.load_orbits=lambda d:[]
        gui.MainWindow.background=lambda self,key,fn:None
        gui.MainWindow.check_for_updates=lambda self:None
        L1=%r; L2=%r
        with tempfile.TemporaryDirectory() as d:
            gui.Config=lambda:Config(Path(d))
            app=gui.QApplication([])
            w=gui.MainWindow(); app.processEvents()
            assert w.manual_sat_btn.text()=="Satélite manual…"
            dlg=ManualSatelliteDialog(w.config.dir,w)
            dlg.saved.connect(w.manual_satellite_saved)
            dlg.name.setText("NOVO-SAT 1"); dlg.tle.setPlainText(L1+"\n"+L2); dlg.downlink.setText("436.888")
            dlg.save()
            assert "TLE válido" in dlg.status.text(), dlg.status.text()
            assert dlg.list.count()==1
            assert "25544" in w.omm and w.omm["25544"]["OBJECT_NAME"]=="NOVO-SAT 1"
            assert "25544" in w.config.values["satellite_selection"]
            dlg.tle.setPlainText("lixo"); dlg.save()
            assert "duas linhas" in dlg.status.text()
    ''' % (L1, L2))
    result = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, timeout=120,
                            env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "LANG": "pt_BR.UTF-8"})
    assert result.returncode == 0, result.stdout + result.stderr
