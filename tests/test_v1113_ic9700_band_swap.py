"""v1.11.3 (teste do PY2LGR no IC-9700, 02/01/2027): ao trocar de satélite, o Doppler não ia ao rádio.

MAIN e SUB do IC-9700 não ficam na mesma faixa. Depois de um satélite U/V (MAIN 435 TX, SUB 145 RX), um V/U
(AO-27: SUB 436 RX, MAIN 145 TX) fazia o rádio recusar o 05 (NG) e nada mudava. Agora o programa troca as faixas
de MAIN e SUB (07 B0) e repete o comando.
"""
from sat_tool import rigs
from test_v194_cat_icom_yaesu import DualCiv, _ptt_frames


def _band_of(hz):
    return 0 if hz < 300_000_000 else 1 if hz < 1_000_000_000 else 2


class BandLockedCiv(DualCiv):
    """IC-9700 que recusa (NG) a frequência cuja faixa está na outra banda, e troca MAIN/SUB no 07 B0."""

    def __init__(self):
        super().__init__()
        self.bands = {"MAIN": [435_117_000, 0x03], "SUB": [145_862_000, 0x03]}
        self.sat = True

    def write(self, frame):
        cmd, payload = frame[4], frame[5:-1]
        if frame[2] == self.address and cmd == 0x07 and payload == b"\xB0":
            self.bands["MAIN"], self.bands["SUB"] = self.bands["SUB"], self.bands["MAIN"]
        if frame[2] == self.address and cmd == 0x05:
            other = "SUB" if self.band == "MAIN" else "MAIN"
            if _band_of(rigs.parse_civ_frequency(payload)) == _band_of(self.bands[other][0]):
                self.written.append(bytes(frame))
                self.out += bytes(frame) + bytes([0xFE, 0xFE, 0xE0, self.address, 0xFA, 0xFD])
                return
        super().write(frame)


def test_ic9700_swaps_main_and_sub_when_the_new_satellite_uses_the_other_bands():
    bus = BandLockedCiv()
    rig = rigs.Icom(address=rigs.ICOM_ADDRESSES["IC-9700"], model="IC-9700")
    rig.connect("COM9", 38400, serial_factory=lambda: bus)
    rig.use_same_rig(True)
    # JO-97 (U/V): funciona sem troca
    assert rig.set_rx(145_862_350, "CW") and rig.set_tx(435_117_860, "CW", same_rig_rx=True)
    assert not any(f[4] == 0x07 and f[5:-1] == b"\xB0" for f in bus.written)
    # AO-27 (V/U): downlink 436 na SUB, uplink 145 na MAIN
    assert rig.set_rx(436_801_890, "FM") and rig.set_tx(145_847_700, "FM", same_rig_rx=True)
    assert bus.bands["SUB"] == [436_801_890, 0x05] and bus.bands["MAIN"] == [145_847_700, 0x05]
    assert len([f for f in bus.written if f[4] == 0x07 and f[5:-1] == b"\xB0"]) == 1
    assert not _ptt_frames(bus.written)


def test_other_icom_errors_are_not_hidden():
    bus = BandLockedCiv()
    rig = rigs.Icom(address=rigs.ICOM_ADDRESSES["IC-9700"], model="IC-9700")
    rig.connect("COM9", 38400, serial_factory=lambda: bus)   # sem use_same_rig: não troca bandas
    try:
        rig.set_rx(435_000_000, "FM")
    except RuntimeError:
        pass
    assert not any(f[4] == 0x07 and f[5:-1] == b"\xB0" for f in bus.written)


def test_lost_serial_port_disconnects_equipment_after_three_errors():
    import types
    from sat_tool.sdr_panel import SdrPanel
    calls = []
    panel = types.SimpleNamespace(rx_rig=object(), tx_rig=None, PORT_ERRORS=SdrPanel.PORT_ERRORS,
                                  disconnect_rigs=lambda: calls.append("off"),
                                  rig_status=types.SimpleNamespace(setText=lambda t: calls.append(t)),
                                  w=types.SimpleNamespace(log=lambda t: None))
    fail = lambda m: SdrPanel.rig_failed(panel, m)
    fail("ICOM recusou o comando 05h (NG)")      # NG do rádio não conta
    fail("WriteFile failed (PermissionError(13, 'The device does not recognize the command.', None, 22))")
    fail("WriteFile failed (PermissionError(13, 'The device does not recognize the command.', None, 22))")
    assert not calls
    fail("WriteFile failed (PermissionError(13, 'The device does not recognize the command.', None, 22))")
    assert calls[0] == "off" and "Porta do rádio perdida" in calls[1]


def test_frequency_outside_ic9700_bands_is_not_sent_and_bands_are_not_swapped():
    """SO-50 "V FM RX Only" mandava ~149,023 MHz; o IC-9700 vai só até 148 MHz (relato do PY2LGR)."""
    import pytest
    bus = BandLockedCiv()
    rig = rigs.Icom(address=rigs.ICOM_ADDRESSES["IC-9700"], model="IC-9700")
    rig.connect("COM9", 38400, serial_factory=lambda: bus)
    rig.use_same_rig(True)
    assert not rig.supports(149_023_000) and rig.supports(145_850_000) and rig.supports(436_795_000)
    before = len(bus.written)
    with pytest.raises(ValueError):
        rig.set_rx(149_023_000, "FM")
    assert not any(f[4] in (0x05, 0x06) or (f[4] == 0x07 and f[5:-1] == b"\xB0") for f in bus.written[before:])


def test_swap_is_undone_when_the_retry_is_also_refused():
    class Stubborn(BandLockedCiv):
        def write(self, frame):
            if frame[2] == self.address and frame[4] == 0x05 and rigs.parse_civ_frequency(frame[5:-1]) == 437_000_000:
                self.written.append(bytes(frame))
                self.out += bytes(frame) + bytes([0xFE, 0xFE, 0xE0, self.address, 0xFA, 0xFD])
                return
            super().write(frame)
    import pytest
    bus = Stubborn()
    rig = rigs.Icom(address=rigs.ICOM_ADDRESSES["IC-9700"], model="IC-9700")
    rig.connect("COM9", 38400, serial_factory=lambda: bus)
    rig.use_same_rig(True)
    with pytest.raises(RuntimeError):
        rig.set_rx(437_000_000, "FM")
    assert bus.bands["MAIN"][0] == 435_117_000 and bus.bands["SUB"][0] == 145_862_000   # voltou como estava
