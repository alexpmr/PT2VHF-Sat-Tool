"""v1.11.0: recursos que só existiam no SAT Tool Android levados ao Windows (log de QSOs com ADIF/QRZ, status AMSAT
de 24 h com relato e opção de esconder não ouvidos, passagem visível a olho nu, passagem sai da lista no LOS)."""
import os
import subprocess
import sys
import textwrap
from datetime import datetime, timedelta, timezone

from sat_tool import amsat_activity as aa, core, qso_log

NOW = datetime(2026, 12, 30, 21, 0, tzinfo=timezone.utc)


def test_adif_matches_the_android_export_and_lotw_fields():
    q = qso_log.Qso(callsign="py2xyz", satellite="SO-50", mode="fm", utc="2026-12-30T21:03:07+00:00",
                    tx_hz=145_850_000, rx_hz=436_795_000, grid="gg66", my_grid="GH64ab", comment="1º QSO")
    rec = qso_log.record(q, "pt2vhf")
    for part in ("<CALL:6>PY2XYZ ", "<QSO_DATE:8>20261230 ", "<TIME_ON:6>210307 ", "<MODE:2>FM ",
                 "<FREQ:10>145.850000 ", "<BAND:2>2m ", "<FREQ_RX:10>436.795000 ", "<BAND_RX:4>70cm ",
                 "<PROP_MODE:3>SAT ", "<SAT_NAME:5>SO-50 ", "<GRIDSQUARE:4>GG66 ", "<MY_GRIDSQUARE:6>GH64AB ",
                 "<STATION_CALLSIGN:6>PT2VHF ", "<COMMENT:7>1º QSO ", "<EOR>"):
        assert part in rec, part
    doc = qso_log.export([q], "PT2VHF", "1.11.0")
    assert "<ADIF_VER:5>3.1.4" in doc and "<PROGRAMVERSION:6>1.11.0" in doc and "<EOH>" in doc
    assert qso_log.sat_name_for_lotw("ISS (ZARYA)") == "ISS" and qso_log.sat_name_for_lotw("RS-44 & BREEZE-KM R/B") == "RS-44"
    assert qso_log.band_for(1_268_000_000) == "23cm" and qso_log.band_for(None) == ""


def test_qso_log_persists_and_qrz_insert_reads_the_result(tmp_path):
    log = qso_log.QsoLog(tmp_path)
    log.add(qso_log.Qso(callsign="PY2XYZ", satellite="ISS"))
    log.add(qso_log.Qso(callsign="LU1ABC", satellite="AO-7", mode="SSB"))
    again = qso_log.QsoLog(tmp_path)
    assert sorted(q.callsign for q in again.items) == ["LU1ABC", "PY2XYZ"] and len({q.id for q in again.items}) == 2
    again.remove(again.items[0].id)
    assert len(qso_log.QsoLog(tmp_path).items) == 1

    class Resp:
        def __init__(self, text): self.text, self.status_code = text, 200

    class Http:
        def __init__(self, text): self.text, self.sent = text, None
        def post(self, url, data, timeout, headers):
            self.sent = (url, data); return Resp(self.text)
    ok = Http("RESULT=OK&LOGID=123&COUNT=1")
    assert qso_log.qrz_insert("KEY-1", "<CALL:4>TEST <EOR>", session=ok) == ""
    assert ok.sent[0] == "https://logbook.qrz.com/api" and ok.sent[1]["ACTION"] == "INSERT"
    bad = Http("RESULT=FAIL&REASON=invalid+api+key")
    assert qso_log.qrz_insert("x", "r", session=bad) == "invalid api key"


DOC = {"schema": 1, "hours": 24, "hours_long": 720, "updated": "2026-12-30T20:57:39Z", "stale": False, "satellites": [
    {"name": "AO-7_[U/v]", "display": "AO-7 [U/v]", "norad": 7530, "keys": ["AO7"], "mode": "U/v", "status": "Heard",
     "last": "2026-12-30T19:16:00Z", "counts": {"Heard": 1, "Not Heard": 7}, "active30": "2026-12-30T19:16:00Z"},
    {"name": "AO-7_[V/a]", "display": "AO-7 [V/a]", "norad": 7530, "keys": ["AO7"], "mode": "V/a", "status": None,
     "last": None, "counts": {}},
    {"name": "ISS_[FM]", "display": "ISS [FM]", "norad": 25544, "keys": ["ISS"], "mode": "FM", "status": "Not Heard",
     "last": "2026-12-30T18:00:00Z", "counts": {"Not Heard": 5}},
    {"name": "ISS_[Crew]", "display": "ISS [Crew]", "norad": 25544, "keys": ["ISS"], "mode": "Crew", "status": None,
     "last": None, "counts": {}},
    {"name": "XW-2A_[U/v]", "display": "XW-2A [U/v]", "norad": None, "keys": ["XW2A"], "mode": "U/v",
     "status": "Telemetry Only", "last": "2026-12-30T10:00:00Z", "counts": {"Telemetry Only": 2}},
]}


def test_amsat_24h_badge_follows_the_selected_mode_and_hide_rule():
    act = aa.Activity(DOC)
    ao7 = act.entries_for(7530, "OSCAR 7 (AO-7)")
    b = aa.badge(ao7, "Mode U/v linear transponder USB")
    assert b["status"] == aa.HEARD and b["entry"]["mode"] == "U/v"
    iss = act.entries_for(25544, "ISS (ZARYA)")
    assert aa.badge(iss, "FM voice repeater")["status"] == aa.NOT_HEARD and aa.only_not_heard(iss)
    assert not aa.only_not_heard(ao7)
    xw = act.entries_for(40903, "CAS-3H (XW-2A)")
    assert len(xw) == 1 and aa.badge(xw, "")["status"] == aa.TELEMETRY
    assert aa.badge(act.entries_for(22825, "AO-27"), "FM") is None
    now = aa.parse_time("2026-12-30T21:00:00Z")
    assert act.fresh(now) and not act.fresh(now + 7 * 3600)
    assert aa.hours_text(now - 300, now) == "há 5 min" and aa.hours_text(now - 7300, now) == "há 2 h"


def test_amsat_report_body_and_submit_only_on_request():
    body = aa.report_json("AO-7_[U/v]", aa.HEARD, " pt2vhf ", "gh64", NOW)
    assert body == {"name": "AO-7_[U/v]", "report": "Heard", "callsign": "PT2VHF", "grid_square": "GH64",
                    "observation_time": "2026-12-30T21:00:00Z"}

    class Resp:
        status_code, text = 200, '{"correction": true}'

    class Http:
        def post(self, url, json, timeout, headers):
            self.url, self.json, self.headers = url, json, headers
            return Resp()
    http = Http()
    ok, msg = aa.submit_report(body, session=http)
    assert ok and "corrigido" in msg and http.url.endswith("/api/v1/reports.php")
    assert http.headers["User-Agent"].startswith("PT2VHF-Sat-Tool/")
    try:
        aa.report_json("AO-7_[U/v]", "Talvez", "PT2VHF", "", NOW)
        assert False
    except ValueError:
        pass


def test_sun_shadow_and_naked_eye_visibility():
    sun = core.sun_unit_vector(2461040.5)        # 30/12/2026: Sol perto do solstício (dec ≈ −23°)
    assert abs(sun[2] - (-0.39)) < 0.03
    far_side = (-sun[0] * 7000, -sun[1] * 7000, -sun[2] * 7000)
    assert not core.sunlit(far_side, sun) and core.sunlit((sun[0] * 7000, sun[1] * 7000, sun[2] * 7000), sun)
    beside = (-sun[0] * 3000 + 0, -sun[1] * 3000, -sun[2] * 3000)
    assert not core.sunlit(beside, sun)


def test_ended_pass_leaves_the_list_at_los_and_naked_eye_mark_in_table():
    source = textwrap.dedent(r'''
        import tempfile
        from datetime import timedelta
        from pathlib import Path
        from sat_tool import app as gui
        from sat_tool.core import now_utc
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
            w=gui.MainWindow(); w.show(); app.processEvents()
            n=now_utc()
            mk=lambda a,l,v:{"id":"25544","name":"ISS","aos":n+timedelta(minutes=a),"tca":n+timedelta(minutes=(a+l)/2),
                             "los":n+timedelta(minutes=l),"max_el":40.0,"quality":None,"naked_eye":v}
            w.passes=[mk(-10,-0.01,False),mk(90,100,True)]
            w.render_pass_table()
            assert w.pass_table.rowCount()==2
            w.drop_ended_passes(n)
            assert w.pass_table.rowCount()==1 and w.pass_table.item(0,4).text().endswith("👁")
            assert "olho nu" in w.pass_table.item(0,4).toolTip()
            # log de QSOs e relato: abrem sem satélite e sem travar
            w.open_qso_log(); dlg=w._qso_dialog
            dlg.call.setText("PY2XYZ"); dlg.sat.setText("SO-50"); dlg.save_qso()
            assert dlg.table.rowCount()==1 and (Path(d)/"qso_log.json").exists()
            assert not w.amsat_report_button.isEnabled() or w.amsat_entries(w.sat_combo.currentData())
            w.config.values["hide_not_heard"]=True
            assert w.amsat_hidden("99999") is False
            assert w.hide_not_heard.text()=="Esconder satélites não ouvidos (AMSAT)"
    ''')
    result = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, timeout=180,
                            env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
    assert result.returncode == 0, result.stdout + result.stderr
