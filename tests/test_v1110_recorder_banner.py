"""v1.11.0: gravador do SDR (a qualquer momento, lista, salvar como, compartilhar, M4A e vídeo MP4) e elevação atual
com tempo restante da passagem em destaque."""
import os
import subprocess
import sys
import textwrap
import wave
from datetime import datetime, timedelta, timezone

import numpy as np

from sat_tool import pass_banner, recordings

NOW = datetime(2026, 12, 30, 21, 0, tzinfo=timezone.utc)


def _event(aos_min, tca_min, los_min, in_progress, max_el=45.0):
    return {"aos": NOW + timedelta(minutes=aos_min), "tca": NOW + timedelta(minutes=tca_min),
            "los": NOW + timedelta(minutes=los_min), "max_el": max_el, "in_progress": in_progress}


def test_banner_in_pass_shows_elevation_trend_and_time_left_with_colour():
    b = pass_banner.banner(34.4, _event(-3, 2, 5.2, True), NOW, True)
    assert b["in_pass"] and b["title"] == "▲ 34° subindo" and b["detail"] == "Faltam 05:12 para o LOS"
    assert b["color"] == pass_banner.GREEN
    b = pass_banner.banner(12.0, _event(-8, -2, 2.5, True), NOW, True)
    assert b["title"] == "▼ 12° descendo" and b["color"] == pass_banner.AMBER
    b = pass_banner.banner(3.0, _event(-9, -4, 0.5, True), NOW, True)
    assert b["color"] == pass_banner.RED and b["detail"] == "Faltam 00:30 para o LOS"
    assert pass_banner.text(b) == "▼ 3° descendo · Faltam 00:30 para o LOS"


def test_banner_outside_pass_shows_next_aos():
    b = pass_banner.banner(-20.0, _event(62.55, 68, 74, False, 51), NOW, False)
    assert not b["in_pass"] and b["title"] == "Abaixo do horizonte" and b["detail"] == "AOS em 1:02:33 · máx 51°"
    assert pass_banner.banner(None, None, NOW, False)["title"] == "Aguardando localização"
    assert pass_banner.banner(-5.0, None, NOW, False)["detail"] == "Sem passagem prevista"


def _wav(path, seconds=1.0):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
        t = np.arange(int(48000 * seconds))
        w.writeframes((5000 * np.sin(2 * np.pi * 700 * t / 48000)).astype("<i2").tobytes())


def test_recordings_list_rename_delete_and_names(tmp_path):
    stem = recordings.base_name(25544, "ISS (ZARYA)", NOW, manual=True)
    assert stem == "20261230_210000_25544_ISSZARYA_manual"
    _wav(tmp_path / f"{stem}.wav", 2.0)
    (tmp_path / f"{stem}.mp4").write_bytes(b"\0\0\0\x18ftypisom....avc1")
    recordings.write_meta(tmp_path, stem, {"satellite": "ISS (ZARYA)", "mode": "FM", "manual": True})
    rows = recordings.list_recordings(tmp_path)
    assert len(rows) == 1 and rows[0]["wav"] and rows[0]["mp4"] and round(rows[0]["seconds"]) == 2
    assert rows[0]["satellite"] == "ISS (ZARYA)" and rows[0]["manual"]
    new = recordings.rename(tmp_path, stem, 'ISS: contato "PY2XX"')
    assert new == "ISS_ contato _PY2XX_"
    assert {p.name for p in tmp_path.iterdir()} == {f"{new}.wav", f"{new}.mp4", f"{new}.json"}
    assert recordings.delete(tmp_path, new) == 3 and recordings.list_recordings(tmp_path) == []
    assert recordings.duration_text(3725) == "1:02:05" and recordings.duration_text(65) == "01:05"
    big = tmp_path / "x.mp4"
    with open(big, "wb") as f:
        f.truncate(70 * 1048576)
    assert "Documento" in recordings.whatsapp_note(big)


def _run(source, timeout=180):
    result = subprocess.run([sys.executable, "-c", textwrap.dedent(source)], capture_output=True, text=True,
                            timeout=timeout, env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def test_wav_converts_to_m4a_for_whatsapp(tmp_path):
    _wav(tmp_path / "a.wav", 3.0)
    out = _run(rf'''
        from PySide6.QtGui import QGuiApplication
        app=QGuiApplication([])
        from sat_tool import media_export as me
        enc=me.convert_wav(r"{tmp_path / 'a.wav'}")
        err=me.wait(enc)
        assert err=="",err
        data=open(r"{tmp_path / 'a.m4a'}","rb").read()
        assert b"ftyp" in data[:16] and b"mp4a" in data, data[:64]
        print("ok",len(data))
    ''')
    assert "ok" in out
    assert (tmp_path / "a.m4a").stat().st_size < (tmp_path / "a.wav").stat().st_size / 4


def test_manual_recording_with_video_from_the_sdr_panel_and_share(tmp_path):
    _run(r'''
        import tempfile, time, numpy as np
        from pathlib import Path
        from sat_tool import app as gui, sdr, dsp, recordings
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
        sdr.detect_devices=lambda:([],"sem dongle")
        class Paced(sdr.SimulatedSource):
            def read(self,n):
                time.sleep(n/dsp.SDR_RATE); return super().read(n)
        with tempfile.TemporaryDirectory() as d:
            gui.Config=lambda:Config(Path(d))
            app=gui.QApplication([])
            w=gui.MainWindow(); w.show(); app.processEvents()
            panel=w.sdr_panel
            panel.receiver=sdr.SdrReceiver(lambda:Paced(fm_tone=1000),on_audio=panel._on_audio,
                                           on_spectrum=panel._on_spectrum)
            panel.receiver.start()
            for _ in range(20):
                app.processEvents(); time.sleep(0.02)
            panel.rec_video.setChecked(True)
            panel.toggle_manual_recording()
            assert panel.recorder.kind=="manual" and panel.recorder.encoder is not None
            t0=time.time()
            while time.time()-t0<3:
                app.processEvents(); time.sleep(0.02)
            assert panel.rec_btn.text().startswith("■ Parar 00:0"), panel.rec_btn.text()
            panel.toggle_manual_recording()
            assert not panel.recorder.active and panel.rec_btn.text()=="● Gravar"
            t0=time.time()
            while panel.recorder._closing and time.time()-t0<30:
                app.processEvents(); time.sleep(0.05)
            rows=recordings.list_recordings(Path(d)/"gravacoes")
            assert len(rows)==1 and rows[0]["wav"] and rows[0]["mp4"] and rows[0]["manual"], rows
            assert 1.0<rows[0]["seconds"]<6.0, rows[0]   # o simulador atrasa em runners lentos (macOS: 1,9 s em 3 s)
            assert rows[0]["mp4"].stat().st_size>5000
            # lista: compartilhar áudio converte para M4A e põe o arquivo na área de transferência
            recordings.reveal=lambda p:True
            panel.open_recordings(); dlg=panel._rec_dialog
            assert dlg.table.rowCount()==1 and "WAV · MP4" in dlg.table.item(0,5).text()
            dlg.share("audio")
            t0=time.time()
            while dlg._converting is not None and time.time()-t0<30:
                app.processEvents(); time.sleep(0.05)
            m4a=Path(d)/"gravacoes"/(rows[0]["stem"]+".m4a")
            assert m4a.exists() and m4a.stat().st_size>1000
            urls=app.clipboard().mimeData().urls()
            assert urls and Path(urls[0].toLocalFile()).resolve()==m4a.resolve(), urls
            assert "Ctrl+V" in dlg.status.text()
            dlg.share("video")
            assert app.clipboard().mimeData().urls()[0].toLocalFile().endswith(".mp4")
            app.clipboard().clear()   # a área de transferência da plataforma offscreen cai no fim sem isso
            panel.receiver.stop()
    ''')


def test_pass_banner_replaces_the_visibility_line_and_reaches_the_web_panel():
    import inspect
    from sat_tool import app, web_ui
    src = inspect.getsource(app.MainWindow.tick)
    assert "self.update_pass_banner(pos,now)" in src and "self.drop_ended_passes(now)" in src
    assert "'pass_banner':" in inspect.getsource(app.MainWindow.publish_web_snapshot)
    assert 'id="passbanner"' in web_ui.INDEX_HTML if hasattr(web_ui, "INDEX_HTML") else "passbanner" in \
        inspect.getsource(web_ui)
