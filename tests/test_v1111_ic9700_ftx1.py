"""v1.11.1 (pedido 02/01/2027, testes do PY2LGR): CAT do IC-9700 e do Yaesu FTX-1 na lista de equipamentos.

- IC-9700: atalho próprio (CI-V A2h), modo satélite lido antes de ligar, banda MAIN/SUB sempre escolhida antes da
  frequência e o modo (06) só quando muda, para não reiniciar o filtro a cada passo do Doppler.
- FTX-1: CAT texto 8N2; RX na MAIN (FA/MD0), TX na SUB (FT1 + FB/MD1), nunca o SPLIT (ST) nem PTT;
  nada muda durante o câmbio; ao desconectar o TX volta à MAIN (FT0).
"""
from sat_tool import rigs
from test_v194_cat_icom_yaesu import DualCiv, _ptt_frames


class SatCiv(DualCiv):
    """IC-9700 que responde à leitura do modo satélite (16 5A → 16 5A 0x)."""

    def __init__(self, sat=False):
        super().__init__()
        self.sat = sat

    def write(self, frame):
        if frame[2] == self.address and frame[4] == 0x16 and frame[5:-1] == b"\x5A":
            self.written.append(bytes(frame))
            self.out += bytes(frame)
            self.out += bytes([0xFE, 0xFE, 0xE0, self.address, 0x16, 0x5A, 1 if self.sat else 0, 0xFD])
            return
        super().write(frame)


def _connect_9700(bus):
    rig = rigs.Icom(address=rigs.ICOM_ADDRESSES["IC-9700"], model="IC-9700")
    rig.connect("COM7", 115200, serial_factory=lambda: bus)
    rig.use_same_rig(True)
    return rig


def test_ic9700_does_not_turn_sat_mode_on_goes_to_vfo_and_sends_mode_once():
    """Pedido de 02/01/2027: o programa não liga mais o modo satélite do IC-9700; ao conectar, VFO (07 00)."""
    bus = SatCiv(sat=False)
    rig = _connect_9700(bus)
    vfo = [f for f in bus.written if f[4] == 0x07 and f[5:-1] == b"\x00"]
    assert len(vfo) == 2                                                   # MAIN e SUB
    for step in range(5):   # cinco passos de Doppler numa passagem FM
        assert rig.set_rx(435_795_000 + step * 100, "FM")
        assert rig.set_tx(145_850_000 - step * 30, "FM", same_rig_rx=True)
    assert not bus.sat and bus.bands["SUB"] == [435_795_400, 0x05] and bus.bands["MAIN"] == [145_849_880, 0x05]
    assert not [f for f in bus.written if f[4] == 0x16 and f[5:-1] == b"\x5A\x01"]
    assert len([f for f in bus.written if f[4] == 0x06]) == 2            # um por banda, não um por passo
    assert len([f for f in bus.written if f[4] == 0x07 and f[5:-1] in (b"\xD0", b"\xD1")]) == 12
    assert not _ptt_frames(bus.written) and not any(f[4] == 0x0F for f in bus.written)
    n = len(bus.written)
    rig.new_satellite()                                                    # troca de satélite: VFO de novo
    assert len([f for f in bus.written[n:] if f[4] == 0x07 and f[5:-1] == b"\x00"]) == 2


def test_ic9700_already_in_sat_mode_is_left_alone_and_mode_change_is_sent():
    bus = SatCiv(sat=True)
    rig = _connect_9700(bus)
    rig.set_rx(145_960_000, "USB"); rig.set_tx(435_640_000, "LSB", same_rig_rx=True)
    assert not any(f[4] == 0x16 and f[5:-1] == b"\x5A\x01" for f in bus.written)
    rig.set_rx(145_960_100, "CW")
    assert bus.bands["MAIN"] == [145_960_100, 0x03] and bus.bands["SUB"] == [435_640_000, 0x00]   # modo satélite: RX na MAIN


def test_ic9700_and_ftx1_are_offered_in_the_equipment_list():
    assert {"IC-9700", "FTX-1", "ICOM", "YAESU"} <= set(rigs.RIG_MODELS)
    keys = list(rigs.RIG_MODELS)
    assert keys.index("IC-9700") < keys.index("SDR") and keys.index("FTX-1") < keys.index("SDR")


class FakeFTX1:
    def __init__(self, tx="0"):
        self.out, self.sent, self.tx = b"", "", tx
        self.fa, self.fb, self.md0, self.md1, self.ft = 145_800_000, 0, "4", "4", "0"

    def reset_input_buffer(self):
        self.out = b""

    def write(self, data):
        text = data.decode(); self.sent += text
        for cmd in filter(None, text.split(";")):
            if cmd == "FA":
                self.out += f"FA{self.fa:09d};".encode()
            elif cmd in ("MD0", "MD1"):
                self.out += f"{cmd}{self.md0 if cmd == 'MD0' else self.md1};".encode()
            elif cmd == "ID":
                self.out += b"ID0840;"
            elif cmd == "TX":
                self.out += f"TX{self.tx};".encode()
            elif cmd.startswith("FA"):
                self.fa = int(cmd[2:])
            elif cmd.startswith("FB"):
                self.fb = int(cmd[2:])
            elif cmd.startswith("MD0"):
                self.md0 = cmd[3]
            elif cmd.startswith("MD1"):
                self.md1 = cmd[3]
            elif cmd.startswith("FT"):
                self.ft = cmd[2]

    def read(self, n):
        d, self.out = self.out[:n], self.out[n:]
        return d

    def close(self):
        pass


def test_ftx1_rx_on_main_tx_on_sub_without_split_or_ptt():
    radio = FakeFTX1()
    rig = rigs.FTX1()
    rig.connect("COM8", 38400, serial_factory=lambda: radio)
    assert rig.name == "FTX-1" and rig.rig_id == "0840" and "VM000;" in radio.sent
    rig.use_same_rig(True)
    assert rig.set_rx(435_795_120, "FM") and rig.set_tx(145_850_340, "FM", same_rig_rx=True)
    assert radio.fa == 435_795_120 and radio.md0 == "4"
    assert radio.fb == 145_850_340 and radio.md1 == "4" and radio.ft == "1"
    rig.set_tx(145_850_400, "FM", same_rig_rx=True)
    assert radio.sent.count("FT1;") == 1 and radio.sent.count("MD1") == 1  # modo igual: não reenvia
    rig.set_rx(145_960_000, "USB"); rig.set_tx(435_640_000, "LSB", same_rig_rx=True)
    assert radio.md0 == "2" and radio.md1 == "1"
    assert "SV;" not in radio.sent and "ST1;" not in radio.sent            # sem troca A/B e sem SPLIT
    for ptt in ("TX1;", "TX2;"):
        assert ptt not in radio.sent
    rig.disconnect()
    assert radio.ft == "0"                                                 # TX de volta à MAIN


def test_ftx1_waits_while_transmitting():
    radio = FakeFTX1(tx="1"); rig = rigs.FTX1()
    rig.connect("COM8", 38400, serial_factory=lambda: radio)
    rig.use_same_rig(True)
    assert rig.set_rx(435_000_000, "FM") is False and rig.set_tx(145_900_000, "FM", same_rig_rx=True) is False
    assert radio.fa == 145_800_000 and radio.fb == 0


def test_ftx1_alone_tunes_main_only():
    radio = FakeFTX1(); rig = rigs.FTX1()
    rig.connect("COM8", 38400, serial_factory=lambda: radio)
    assert rig.set_tx(145_900_000, "FM")
    assert radio.fa == 145_900_000 and radio.fb == 0 and "FT1;" not in radio.sent


def test_android_notice_after_welcome_links_the_site_and_can_be_turned_off():
    """v1.11.1 (pedido 02/01/2027): aviso ao entrar de que existe a versão Android, com download em www.pt2vhf.com/sat."""
    import os, subprocess, sys, textwrap
    source = textwrap.dedent(r'''
        import tempfile, time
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
        opened=[]
        from PySide6.QtGui import QDesktopServices
        QDesktopServices.openUrl=staticmethod(lambda u: opened.append(u.toString()) or True)
        assert gui.ANDROID_DOWNLOAD_URL.startswith('https://www.pt2vhf.com/sat')
        with tempfile.TemporaryDirectory() as d:
            gui.Config=lambda:Config(Path(d))
            app=gui.QApplication([])
            w=gui.MainWindow(); w.resize(1000,700); w.show(); app.processEvents()
            ov=w.show_official_site_notice()
            ov.findChild(gui.QPushButton,'welcomeClose').click()
            end=time.monotonic()+3
            while getattr(w,'android_overlay',None) is None and time.monotonic()<end:
                app.processEvents(); time.sleep(0.05)
            a=w.android_overlay
            assert a is not None and a.isVisible() and not a.isWindow() and a.geometry()==w.rect()
            assert 'www.pt2vhf.com/sat' in a.findChild(gui.QLabel,'androidLink').text()
            a.findChild(gui.QPushButton,'androidDownload').click(); app.processEvents()
            assert opened==[gui.ANDROID_DOWNLOAD_URL] and w.android_overlay is None
            assert not w.config.values.get('android_notice_hidden')
            b=w.show_android_notice()
            b.findChild(gui.QCheckBox,'androidNever').setChecked(True)
            b.findChild(gui.QPushButton,'androidClose').click(); app.processEvents()
            assert w.config.values.get('android_notice_hidden') is True
            assert w.show_android_notice() is None           # desligado: não aparece mais
    ''')
    r = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, timeout=120,
                       env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "LANG": "pt_BR.UTF-8"})
    assert r.returncode == 0, r.stdout + r.stderr


def test_ic9700_with_sat_mode_on_in_the_radio_puts_rx_on_main_and_tx_on_sub():
    """Manual CI-V do IC-9700: no modo satélite MAIN = downlink, SUB = uplink (relato do Alex: TX e RX invertidos)."""
    bus = SatCiv(sat=True)
    rig = _connect_9700(bus)
    rig.set_rx(145_960_000, "USB"); rig.set_tx(435_640_000, "LSB", same_rig_rx=True)
    assert bus.bands["MAIN"] == [145_960_000, 0x01] and bus.bands["SUB"] == [435_640_000, 0x00]
    assert not any(f[4] == 0x16 and f[5:-1] == b"\x5A\x00" for f in bus.written)   # não desliga o que o operador ligou
