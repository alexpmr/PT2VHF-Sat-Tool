r"""Self test: run the frozen EXE with --self-test path-to-report.json."""
from __future__ import annotations
import json
import platform
import struct
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

def run_self_test(report_path: str, expected_qt: str = "") -> int:
    import os, tempfile
    debugpath = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir()), "pt2vhf-selftest-phases.txt")
    debugpath.write_text("entered selftest: {!r}\n".format(report_path), encoding="utf-8")
    result = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "status": "failed", "frozen": bool(getattr(sys, "frozen", False)),
        "executable": sys.executable, "os": platform.platform(),
        "architecture_bits": struct.calcsize("P") * 8,
        "expected_qt": expected_qt, "versions": {}, "checks": [],
    }
    try:
        import numpy as np
        result["versions"]["numpy"] = np.__version__
        assert np.array([1.0, 2.0]).sum() == 3.0
        assert abs(float(np.linalg.norm([3.0, 4.0])) - 5.0) < 0.0001
        assert np.random.default_rng(123).integers(0, 10) >= 0
        result["checks"].append("numpy_native_blas")
        import skyfield
        from skyfield.api import load
        assert load.timescale(builtin=True) is not None
        result["versions"]["skyfield"] = getattr(skyfield, "__version__", "unknown")
        result["checks"].append("skyfield_bundled_data")
        from sat_tool.qt_compat import QT_BINDING, QWebEngineView, QGeoPositionInfoSource
        result["versions"]["qt_binding"] = QT_BINDING
        if expected_qt and QT_BINDING != expected_qt:
            raise RuntimeError("Qt incompatível: %s (esperado %s)" % (QT_BINDING, expected_qt))
        result["checks"].append("qt_native")
        import sat_tool.app
        result["checks"].append("app_import")
        root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
        mapfile = root / "sat_tool" / "map.html"
        logo = root / "assets" / "branding" / "icon-256.png"
        if not mapfile.is_file() or not logo.is_file():
            raise FileNotFoundError("Mapa offline e identidade visual devem integrar o EXE")
        html = mapfile.read_text(encoding="utf-8")
        if "MAPA VETORIAL OFFLINE" not in html or "tile.openstreetmap.org" in html:
            raise RuntimeError("Mapa offline indisponível ou ainda depende de OSM tiles")
        result["checks"].append("offline_map_and_brand_embedded")
        # v1.4.0: SDR (librtlsdr empacotada), DSP/AFSK, decodificadores SatNOGS e QtMultimedia.
        from sat_tool import ax25, sdr, sdr_panel, telemetry, rigs  # noqa: F401
        sdr._librtlsdr()
        devices, message = sdr.detect_devices()
        result["checks"].append("librtlsdr_loaded:%d" % len(devices))
        frame = ax25.build_ui_frame("CQ", "PT2VHF", [], b"selftest")
        decoded = ax25.AfskDemodulator().process(ax25.modulate_afsk(frame))
        if decoded != [frame]:
            raise RuntimeError("Decodificador AFSK 1200 falhou no autoteste")
        result["checks"].append("afsk1200_roundtrip")
        if not telemetry.TelemetryDecoder.decode_with("iss", frame):
            raise RuntimeError("satnogs-decoders não decodificou o quadro de teste")
        result["checks"].append("satnogs_decoders")
        # v1.5.0: plug and play do RTL-SDR, CAT autodetectado, qualidade e popup do satélite.
        from sat_tool import cat_scan, quality, rtl_driver, satinfo  # noqa: F401
        if sys.platform == "win32" and rtl_driver.wdi_simple_path() is None:
            raise FileNotFoundError("Instalador do driver WinUSB (wdi-simple.exe) ausente do pacote")
        result["checks"].append("rtl_plug_and_play")
        # v1.6.0: display LCD, buffer de áudio, APRS (aprslib) e avisos agendados.
        from sat_tool import alerts, aprs_info, audio_ring, lcd, passfmt  # noqa: F401
        import aprslib  # noqa: F401
        if not aprs_info.parse("PT2VHF>APRS:!1554.00S/04756.00W-x"):
            raise RuntimeError("aprslib não interpretou o pacote de teste")
        result["checks"].append("v160_modules")
        # v1.7.0: modelos de display, rotor GS-232 e sua interface.
        from sat_tool import rotor, rotor_ui  # noqa: F401
        from sat_tool.lcd import MODELS
        if rotor.parse_position("AZ=123  EL=045") != (123.0, 45.0) or len(MODELS) < 5:
            raise RuntimeError("Rotor/display v1.7.0 incompletos")
        result["checks"].append("v170_modules")
        if QT_BINDING == "PySide6":
            from PySide6.QtMultimedia import QAudioSink  # noqa: F401
            result["checks"].append("qt_multimedia")
        # PT2VHF Support: Ed25519 (cryptography) e QR Code (segno) empacotados e âncora de produção embutida.
        # Vetor 1 da RFC 8032 (chave pública de exemplo da norma, não é chave do projeto).
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(
            "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")).verify(bytes.fromhex(
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25b"
            "f5f0595bbe24655141438e7a100b"), b"")
        from sat_tool.support import pix as support_pix, trust as support_trust
        from sat_tool import support_dialog  # noqa: F401
        if list(support_trust.TRUSTED_KEYS) != ["c166fd0e203c8a4c"] or support_trust.REVOKED_KEY_IDS:
            raise RuntimeError("Âncora de confiança do PT2VHF Support diferente da chave de produção")
        rows = support_pix.qr_rows(support_pix.build_payload("123e4567-e12b-12d1-a456-426655440000", "Fulano de Tal",
                                                             "BRASILIA"))
        if len(rows) < 21 or rows[0][:7] != "1111111":
            raise RuntimeError("QR Code do PT2VHF Support não foi gerado")
        result["checks"].append("support_ed25519_qr")
        # v1.11.0: gravador do SDR — M4A (AAC) e MP4 (vídeo + AAC) pelo FFmpeg do Qt Multimedia empacotado.
        if QT_BINDING == "PySide6":
            result["versions"]["video_codec"] = _selftest_media(result)
        result["status"] = "passed"
    except BaseException:
        result["error"] = traceback.format_exc()
    with debugpath.open("a", encoding="utf-8") as stream:
        stream.write("reached report; status={!r} path={!r}\n".format(result.get("status"), report_path))
    try:
        # On Windows a launcher may pass a quoted argument literally.
        # Strip only matching outer command-line quotes; the report remains local.
        report_path = str(report_path).strip()
        if len(report_path) >= 2 and report_path[0] == report_path[-1] == '"':
            report_path = report_path[1:-1]
        destination = Path(report_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        try:
            import os, tempfile
            Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir()), "pt2vhf-selftest-error.txt").write_text(
                "argv={!r}\nreport={!r}\n{}".format(sys.argv, report_path, traceback.format_exc()), encoding="utf-8")
        except Exception:
            pass
        traceback.print_exc()
        return 2
    return 0 if result["status"] == "passed" else 1


def _selftest_media(result) -> str:
    import tempfile
    import time
    import numpy as np
    from PySide6.QtGui import QColor, QImage
    from PySide6.QtWidgets import QApplication
    from sat_tool import media_export, video_frame
    if not media_export.available():
        raise RuntimeError("Qt Multimedia sem QAudioBufferInput/QVideoFrameInput (Qt >= 6.8)")
    app = QApplication.instance() or QApplication([])
    folder = Path(tempfile.mkdtemp(prefix="pt2vhf-media-"))
    tone = (6000 * np.sin(2 * np.pi * 700 * np.arange(media_export.CHUNK_FRAMES) / 48000)).astype("<i2").tobytes()
    enc = media_export.Encoder(folder / "a.m4a", video=False)
    enc.start()
    for _ in range(20):
        enc.push_audio(tone)
    enc.stop()
    err = media_export.wait(enc, 30000)
    if err or (folder / "a.m4a").stat().st_size < 1000:
        raise RuntimeError("M4A não gerado: %s" % err)
    result["checks"].append("m4a_aac")
    enc = media_export.Encoder(folder / "v.mp4", video=True)
    enc.start()
    for i in range(15):
        wf = QImage(320, 90, QImage.Format.Format_RGB32)
        wf.fill(QColor(10, 30 + i * 8, 90))
        enc.push_audio(tone)
        enc.push_frame(video_frame.compose(wf, {"satellite": "SELFTEST", "rx_hz": 145800000}))
        t0 = time.monotonic()
        while time.monotonic() - t0 < 0.1:
            app.processEvents()
    enc.stop()
    err = media_export.wait(enc, 60000)
    path = folder / "v.mp4"
    if err or not path.exists() or path.stat().st_size < 2000:
        raise RuntimeError("MP4 não gerado: %s" % err)
    codec = media_export.video_codec(path) or "?"
    result["checks"].append("mp4_video:%s" % codec)
    return codec
