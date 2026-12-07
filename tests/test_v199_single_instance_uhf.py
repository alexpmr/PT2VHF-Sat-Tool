"""v1.9.9 (operador, 02/12/2026): uma cópia só do programa e faixa de 70 cm a partir de 400 MHz."""
import os
import subprocess
import sys
import textwrap

from sat_tool.profile import freq_band
from sat_tool.transponder import cat_band


def test_uhf_starts_at_400_mhz():
    for hz in (400_000_000, 401_000_000, 437_000_000, 450_000_000):
        assert freq_band(hz) == "UHF" and cat_band(hz) == "70 cm"
    assert freq_band(399_999_999) == "other" and cat_band(399_999_999) is None
    assert freq_band(145_925_000) == "VHF"


def test_second_copy_brings_first_to_front_and_quits():
    # a segunda cópia roda em outro processo, como no uso real
    source = textwrap.dedent('''
        import subprocess, sys, uuid
        from PySide6.QtCore import QCoreApplication, QTimer
        from sat_tool.single_instance import SingleInstance, server_name
        app = QCoreApplication([])
        name = server_name("t" + uuid.uuid4().hex[:8])
        first = SingleInstance(name)
        assert first.acquire() is True
        shown = []
        first.on_activate = lambda: shown.append(1)
        child = subprocess.Popen([sys.executable, "-c",
            "import sys\\nfrom PySide6.QtCore import QCoreApplication\\nfrom sat_tool.single_instance import SingleInstance\\n"
            "app=QCoreApplication([])\\nprint(SingleInstance(sys.argv[1]).acquire())", name],
            stdout=subprocess.PIPE, text=True)
        def poll():
            if child.poll() is not None and shown:
                app.quit()
        timer = QTimer(); timer.timeout.connect(poll); timer.start(50)
        QTimer.singleShot(15000, app.quit)
        app.exec()
        out = child.communicate(timeout=15)[0].strip()
        assert out == "False", out                 # já existe uma cópia: a segunda sai
        assert shown == [1], shown                 # a primeira foi chamada para a frente
        first.release()
        third = SingleInstance(name)
        assert third.acquire() is True             # depois de fechar, abre normalmente (OTA)
        third.release()
        print("OK")
    ''')
    result = subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, timeout=60,
                            env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
    assert result.returncode == 0 and "OK" in result.stdout, result.stdout + result.stderr
