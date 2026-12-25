"""v1.10.4: escolher satélites pelo tipo de operação (FM, SSB, CW, dados, SSTV, APRS)."""
import json
import os
import subprocess
import sys
import textwrap

from sat_tool.profile import operation_modes, satellite_operation_modes


def test_classification_of_satnogs_rows():
    assert operation_modes({"mode": "FM", "description": "FM Voice Repeater", "type": "Transceiver"}) == {"FM"}
    assert operation_modes({"mode": "AFSK", "description": "APRS digipeater"}) == {"APRS", "DATA"}
    assert operation_modes({"mode": "FM", "description": "SSTV"}) == {"SSTV"}
    assert operation_modes({"mode": "USB", "description": "Mode V/U linear", "type": "Transponder"}) == {"SSB"}
    assert operation_modes({"mode": "LSB", "type": "Transponder"}) == {"SSB"}
    assert operation_modes({"mode": "CW", "description": "CW beacon"}) == {"CW"}
    assert operation_modes({"mode": "BPSK", "description": "Telemetry"}) == {"DATA"}
    assert operation_modes({"mode": "GMSK", "description": "9k6"}) == {"DATA"}
    # um repetidor FM que também faz APRS conta nos dois
    assert operation_modes({"mode": "FM", "description": "APRS / Voice Repeater"}) == {"APRS", "FM"}
    # beacon AFSK não vira repetidor FM
    assert "FM" not in operation_modes({"mode": "AFSK", "description": "1k2 AFSK telemetry"})


def test_inactive_channels_do_not_count():
    rows = [{"mode": "FM", "description": "FM repeater", "status": "inactive"},
            {"mode": "CW", "description": "beacon", "alive": False},
            {"mode": "USB", "description": "linear", "status": "active"}]
    assert satellite_operation_modes(rows) == {"SSB"}
    assert satellite_operation_modes([]) == set()


def test_mode_filter_in_main_window():
    source = textwrap.dedent(r'''
        import json, tempfile
        from pathlib import Path
        from sat_tool import app as gui
        from sat_tool.config import Config
        class FakeWeb(gui.QWidget):
            def setHtml(self,*a,**k):pass
            def page(self):return self
            def runJavaScript(self,*a,**k):pass
            def reload(self):pass
        gui.QWebEngineView=FakeWeb
        gui.load_orbits=lambda d:[]
        gui.MainWindow.background=lambda self,key,fn:None
        gui.MainWindow.check_for_updates=lambda self:None
        with tempfile.TemporaryDirectory() as d:
            gui.Config=lambda:Config(Path(d))
            app=gui.QApplication([])
            w=gui.MainWindow(); app.processEvents()
            dd=Path(w.config.dir)
            (dd/"tx_27607.json").write_text(json.dumps([{"mode":"FM","description":"FM repeater","downlink_low":436795000}]))
            (dd/"tx_44909.json").write_text(json.dumps([{"mode":"USB","description":"linear","downlink_low":435640000},
                                                       {"mode":"CW","description":"beacon","downlink_low":435605000}]))
            (dd/"tx_25544.json").write_text(json.dumps([{"mode":"FM","description":"SSTV","downlink_low":145800000},
                                                       {"mode":"AFSK","description":"APRS digipeater","downlink_low":145825000}]))
            w._operation_modes_cache={}
            w.omm={"27607":{"OBJECT_NAME":"SO-50","CATEGORIES":["amateur"]},
                   "44909":{"OBJECT_NAME":"RS-44","CATEGORIES":["amateur"]},
                   "25544":{"OBJECT_NAME":"ISS (ZARYA)","CATEGORIES":["amateur"]},
                   "11111":{"OBJECT_NAME":"SEM DADOS","CATEGORIES":["amateur"]}}
            w.config.values["satellite_selection"]=["27607"]
            assert w.catalog_mode_button.text()=="Modos: todos" and w.sat_mode_button.text()=="Modos: todos"
            w.refresh_satellite_table()
            assert w.catalog_table.rowCount()==4
            w.catalog_mode_actions["SSB"].setChecked(True)
            names=[w.catalog_table.item(r,0).text() for r in range(w.catalog_table.rowCount())]
            assert names==["RS-44"], names
            assert w.catalog_mode_button.text()=="Modos: SSB"
            assert w.config.values["catalog_mode_filter"]==["SSB"]
            w.catalog_mode_actions["SSTV"].setChecked(True)
            names=sorted(w.catalog_table.item(r,0).text() for r in range(w.catalog_table.rowCount()))
            assert names==["ISS (ZARYA)","RS-44"], names
            assert w.catalog_mode_button.text()=="Modos: SSB · SSTV"
            # marcar todos destes modos: entram ISS e RS-44, o SO-50 já marcado fica
            w.mark_mode_satellites()
            assert sorted(w.config.values["satellite_selection"])==["25544","27607","44909"], w.config.values["satellite_selection"]
            # Operação: só FM; o satélite em operação não some
            w.sat_combo.setCurrentIndex(w.sat_combo.findData("44909"))
            w.sat_mode_actions["FM"].setChecked(True)
            ids=sorted(str(w.sat_combo.itemData(i)) for i in range(w.sat_combo.count()))
            assert ids==["27607","44909"], ids
            w.sat_mode_actions["APRS"].setChecked(True)
            ids=sorted(str(w.sat_combo.itemData(i)) for i in range(w.sat_combo.count()))
            assert ids==["25544","27607","44909"], ids
            w.clear_mode_filter(w.catalog_mode_actions)
            assert w.catalog_table.rowCount()==4 and w.config.values["catalog_mode_filter"]==[]
            assert w.config.values["sat_mode_filter"]==["FM","APRS"]
    ''')
    result = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, timeout=120,
                            env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "LANG": "pt_BR.UTF-8"})
    assert result.returncode == 0, result.stdout + result.stderr
