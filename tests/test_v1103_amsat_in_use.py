"""v1.10.3: satélites confirmados em uso nos últimos 30 dias (AMSAT, via www.pt2vhf.com/amsat-status.php)."""
import json
import os
import subprocess
import sys
import textwrap
import time

from sat_tool import amsat_activity as aa

NOW = aa.parse_time("2026-12-25T04:00:00Z")
DOC = {
    "schema": 1, "hours": 24, "hours_long": 720, "updated": "2026-12-25T03:50:00Z",
    "satellites": [
        {"name": "SO-50_[FM]", "norad": 27607, "keys": ["SO50"], "status": "Heard", "active30": "2026-12-22T10:00:00Z"},
        {"name": "SO-50_[TLM]", "norad": 27607, "keys": ["SO50"], "status": None, "active30": None},
        {"name": "AO-129_[U/u_Digi]", "norad": None, "keys": ["AO129"], "active30": "2026-12-24T21:25:29Z"},
        {"name": "RS-44_[V/u]", "norad": 44909, "keys": ["RS44"], "active30": "2026-11-01T00:00:00Z"},  # > 30 d
        {"name": "XW-2A_[TLM]", "norad": 40903, "keys": ["XW2A"], "status": "Telemetry Only", "active30": None},
    ],
}


def test_key_and_tle_keys():
    assert aa.key("SO-050") == "SO50" and aa.key("ao-07") == "AO7"
    assert {"ISSZARYA", "ZARYA", "ISS"} <= aa.tle_keys("ISS (ZARYA)")
    assert "RS44" in aa.tle_keys("RS-44 & BREEZE-KM R/B")


def test_in_use_rules():
    a = aa.Activity(DOC)
    assert a.available
    assert a.in_use(27607, "SO-50", now=NOW)                    # Heard em 3 dias, por NORAD
    assert a.in_use("99999", "AO-129", now=NOW)                 # sem NORAD na AMSAT: pelo nome
    assert not a.in_use(44909, "RS-44", now=NOW)                # último relato com mais de 30 dias
    assert not a.in_use(40903, "XW-2A", now=NOW)                # só telemetria não conta
    assert not a.in_use(23439, "AO-27", now=NOW)                # fora do catálogo da AMSAT: sem confirmação
    assert a.count_in_use(now=NOW) == 2
    assert aa.age_text(a.last_in_use(27607), now=NOW) == "há 2 d"
    assert aa.age_text(NOW - 60, now=NOW) == "hoje"


def test_without_long_window_nothing_is_in_use():
    doc = dict(DOC, hours_long=None)
    a = aa.Activity(doc)
    assert not a.available and not a.in_use(27607, "SO-50", now=NOW)
    assert not aa.Activity(None).available


def test_fetch_writes_cache_and_failure_keeps_it(tmp_path):
    class Resp:
        def __init__(self, body, code=200):
            self.content, self.code = body, code
        def raise_for_status(self):
            if self.code != 200:
                raise RuntimeError(self.code)
    class Session:
        def __init__(self, resp):
            self.resp, self.calls = resp, []
        def get(self, url, headers=None, timeout=None):
            self.calls.append((url, headers))
            return self.resp
    s = Session(Resp(json.dumps(DOC).encode()))
    a = aa.fetch(tmp_path, session=s)
    assert a.available and s.calls[0][0] == "https://www.pt2vhf.com/amsat-status.php"
    assert s.calls[0][1]["User-Agent"].startswith("PT2VHF-Sat-Tool/")
    assert aa.load_cache(tmp_path).in_use(27607, "SO-50", now=NOW)
    for bad in (Resp(b"<html>", 200), Resp(b"{}", 200), Resp(b"", 503)):
        try:
            aa.fetch(tmp_path, session=Session(bad))
            raise AssertionError("deveria falhar")
        except AssertionError:
            raise
        except Exception:
            pass
    assert aa.load_cache(tmp_path).in_use(27607, "SO-50", now=NOW)   # cache antigo continua


def test_filter_and_marks_in_main_window():
    doc = json.loads(json.dumps(DOC))
    recent = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3 * 86400))
    doc["satellites"][0]["active30"] = recent
    source = textwrap.dedent(r'''
        import json, tempfile
        from pathlib import Path
        from sat_tool import app as gui, amsat_activity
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
        DOC=json.loads(%r)
        with tempfile.TemporaryDirectory() as d:
            gui.Config=lambda:Config(Path(d))
            app=gui.QApplication([])
            w=gui.MainWindow(); app.processEvents()
            assert w.sat_in_use.text()=="Em uso (30 d)" and w.catalog_in_use.text()=="Em uso (30 d)"
            assert not w.amsat.available
            w.omm={"27607":{"OBJECT_NAME":"SO-50","CATEGORIES":["amateur"]},
                   "23439":{"OBJECT_NAME":"AO-27","CATEGORIES":["amateur"]}}
            w.config.values["satellite_selection"]=["27607","23439"]
            # sem dados: o filtro ligado não esconde nada
            w.catalog_in_use.setChecked(True)
            assert w.catalog_table.rowCount()==2
            w.amsat_activity_loaded(amsat_activity.Activity(DOC))
            assert w.catalog_table.rowCount()==1
            assert w.catalog_table.item(0,0).text()=="SO-50"
            assert w.catalog_table.item(0,6).text().startswith("em uso há 3 d"), w.catalog_table.item(0,6).text()
            assert "Último relato" in w.catalog_table.item(0,6).toolTip()
            w.catalog_in_use.setChecked(False)
            assert w.catalog_table.rowCount()==2
            texts=[w.sat_combo.itemText(i) for i in range(w.sat_combo.count())]
            assert any(t.startswith("SO-50") and t.endswith("●") for t in texts), texts
            assert any(t.startswith("AO-27") and "●" not in t for t in texts), texts
            assert w.config.values["catalog_in_use_filter"] is False
            w.sat_combo.setCurrentIndex(w.sat_combo.findData("27607"))
            w.sat_in_use.setChecked(True)
            ids=[w.sat_combo.itemData(i) for i in range(w.sat_combo.count())]
            assert ids==["27607"], ids
            assert "● em uso há 3 d" in w.sat_list.item(0,0).text()
            assert "satélites confirmados em uso" in w.sat_in_use.toolTip()
    ''' % json.dumps(doc))
    result = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, timeout=120,
                            env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "LANG": "pt_BR.UTF-8"})
    assert result.returncode == 0, result.stdout + result.stderr
