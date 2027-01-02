"""v1.11.2 (pedido 02/01/2027): "deixe tudo relacionado a rádio na aba CAT rádio", "SDR podia ficar ali também, mesmo
que só seja rx". IC-9700 e FTX-1 escolhidos em Configurações → Rádio; outros rádios e ajustes do SDR na mesma página."""
import os
import subprocess
import sys
import textwrap


def test_radio_settings_page_holds_every_radio_and_connects_ic9700_and_ftx1():
    source = textwrap.dedent(r'''
        import tempfile
        from pathlib import Path
        from sat_tool import app as gui, rigs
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
        gui.MainWindow.show_official_site_notice=lambda self:None
        calls=[]
        def fake_connect(self,port,baud=0,serial_factory=None):
            calls.append((type(self).__name__,port,int(baud))); self.ser=object()
        rigs.Icom.connect=fake_connect; rigs.FTX1.connect=fake_connect
        rigs.Icom.disconnect=rigs.FTX1.disconnect=lambda self: setattr(self,'ser',None)
        gui.QMessageBox.question=staticmethod(lambda *a,**k: gui.QMessageBox.Yes)
        gui.QMessageBox.warning=staticmethod(lambda *a,**k: None)
        with tempfile.TemporaryDirectory() as d:
            gui.Config=lambda:Config(Path(d))
            app=gui.QApplication([])
            w=gui.MainWindow(); w.show(); app.processEvents()
            page=w.settings_pages["Rádio"].widget()
            panel=w.sdr_panel
            # tudo de rádio e do SDR na mesma página (e não mais numa aba do painel de baixo)
            for widget in (panel.rx_dev, panel.tx_dev, panel.ft_port, panel.rig_doppler, panel.gain, panel.ppm):
                assert page.isAncestorOf(widget), widget
            assert w.radio_equipment_group is not None
            assert panel.rx_dev.findData("SDR")>=0 and panel.tx_dev.findData("SDR")<0      # SDR só no RX
            brands=[w.radio_brand.itemText(i) for i in range(w.radio_brand.count())]
            assert brands==["Kenwood","ICOM","Yaesu"] and w.radio_model.currentText()=="TS-2000"
            w.radio_brand.setCurrentText("ICOM"); app.processEvents()
            assert w.radio_model.currentText()=="IC-9700" and w.baud_combo.currentText()=="115200"
            assert "SUB" in w.radio_model_hint.text()
            w.ports.setEditText("COM7")
            w.connect_from_settings(); app.processEvents()
            assert calls[-1]==("Icom","COM7",115200) and panel.rx_rig is panel.tx_rig and panel.rx_rig.dual_band
            assert panel.rig_doppler.isChecked() and not w.radio.connected
            c=w.config.values
            assert c["radio_model"]=="IC-9700" and c["rx_device"]=="IC-9700" and c["icom_address"]==0xA2
            assert c["frequency_style"]=="radio1" and c["freq_1hz_auto_done"]      # v1.11.3: 1 Hz como o IC-9700
            panel.disconnect_rigs()
            w.radio_brand.setCurrentText("Yaesu"); app.processEvents()
            assert w.radio_model.currentText()=="FTX-1" and w.baud_combo.currentText()=="38400"
            w.connect_from_settings(); app.processEvents()
            assert calls[-1]==("FTX1","COM7",38400) and isinstance(panel.rx_rig, rigs.FTX1)
            panel.disconnect_rigs()
            # configuração salva volta na próxima abertura, e o TS-2000 não tenta conectar sozinho
            w2=gui.MainWindow(); app.processEvents()
            assert w2.radio_brand.currentText()=="Yaesu" and w2.radio_model.currentText()=="FTX-1"
            assert w2.baud_combo.currentText()=="38400"
            asked=[]; w2.request_cat_connection=lambda startup=False: asked.append(startup)
            w2.startup_cat_connect(); assert asked==[]
            w2.radio_brand.setCurrentText("Kenwood"); app.processEvents()
            assert w2.radio_model.currentText()=="TS-2000"
    ''')
    r = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, timeout=180,
                       env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "LANG": "pt_BR.UTF-8"})
    assert r.returncode == 0, r.stdout + r.stderr
