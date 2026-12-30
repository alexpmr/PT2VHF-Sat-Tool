"""v1.11.0: gravações do SDR (áudio WAV, M4A e vídeo MP4): lista, renomear, apagar, salvar como e compartilhar.

Cada gravação é um "nome base" na pasta ``<configuração>/gravacoes``: ``<base>.wav`` (áudio 48 kHz), opcionais
``<base>.mp4`` (vídeo), ``<base>.m4a`` (cópia menor para o WhatsApp), ``<base>_iq48k.cf32`` (IQ do canal) e
``<base>.json`` (satélite, modo, frequência, início/fim). Renomear e apagar tratam o conjunto inteiro.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import wave
from datetime import datetime, timezone
from pathlib import Path

MEDIA_SUFFIXES = (".wav", ".mp4", ".m4a")
SIDE_SUFFIXES = (".json", "_iq48k.cf32")
WHATSAPP_VIDEO_MB = 64      # limite padrão de vídeo em conexão lenta (100 MB em conexão rápida)
WHATSAPP_DOC_MB = 2048      # como documento


def folder_for(config_dir) -> Path:
    return Path(config_dir) / "gravacoes"


def safe_stem(text: str, limit: int = 80) -> str:
    """Nome de arquivo válido no Windows: sem \\ / : * ? " < > | nem espaços nas pontas."""
    s = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "_", str(text or "")).strip(" .")
    return s[:limit] or "gravacao"


def base_name(norad, name: str, when: datetime | None = None, manual: bool = False) -> str:
    when = when or datetime.now(timezone.utc)
    sat = "".join(c for c in str(name or "") if c.isalnum())[:20]
    tag = "_manual" if manual else ""
    return f"{when:%Y%m%d_%H%M%S}_{norad or 0}_{sat}{tag}"


def stem_of(path) -> str:
    p = Path(path)
    name = p.name
    if name.endswith("_iq48k.cf32"):
        return name[: -len("_iq48k.cf32")]
    return p.stem


def members(folder, stem: str) -> list[Path]:
    folder = Path(folder)
    out = [folder / f"{stem}{s}" for s in MEDIA_SUFFIXES + SIDE_SUFFIXES]
    return [p for p in out if p.exists()]


def write_meta(folder, stem: str, meta: dict):
    path = Path(folder) / f"{stem}.json"
    try:
        old = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    old.update(meta)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def wav_seconds(path) -> float | None:
    try:
        with wave.open(str(path), "rb") as w:
            return w.getnframes() / float(w.getframerate() or 1)
    except (OSError, EOFError, wave.Error):
        return None


def list_recordings(folder) -> list[dict]:
    """Uma entrada por gravação, mais nova primeiro."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    stems: dict = {}
    for p in folder.iterdir():
        if p.is_file() and (p.suffix.lower() in MEDIA_SUFFIXES):
            stems.setdefault(stem_of(p), []).append(p)
    out = []
    for stem, files in stems.items():
        try:
            meta = json.loads((folder / f"{stem}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            meta = {}
        by_ext = {p.suffix.lower(): p for p in files}
        wav = by_ext.get(".wav")
        seconds = meta.get("seconds")
        if seconds is None and wav is not None:
            seconds = wav_seconds(wav)
        mtime = max(p.stat().st_mtime for p in files)
        out.append({
            "stem": stem, "wav": wav, "mp4": by_ext.get(".mp4"), "m4a": by_ext.get(".m4a"),
            "seconds": seconds, "size": sum(p.stat().st_size for p in members(folder, stem)),
            "satellite": meta.get("satellite", ""), "mode": meta.get("mode", ""),
            "frequency_hz": meta.get("frequency_hz"), "started": meta.get("started", ""),
            "manual": bool(meta.get("manual", "_manual" in stem)), "mtime": mtime,
        })
    out.sort(key=lambda r: r["mtime"], reverse=True)
    return out


def rename(folder, stem: str, new_stem: str) -> str:
    new_stem = safe_stem(new_stem)
    folder = Path(folder)
    if new_stem == stem:
        return stem
    if members(folder, new_stem):
        raise FileExistsError(f"Já existe uma gravação chamada {new_stem}")
    for p in members(folder, stem):
        suffix = p.name[len(stem):]
        p.rename(folder / f"{new_stem}{suffix}")
    return new_stem


def delete(folder, stem: str) -> int:
    n = 0
    for p in members(folder, stem):
        p.unlink()
        n += 1
    return n


def save_as(source, destination) -> Path:
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return destination


def size_text(n: int) -> str:
    if n >= 1024 * 1024:
        return f"{n / 1048576:.1f} MB".replace(".", ",")
    return f"{max(1, n // 1024)} KB"


def duration_text(seconds) -> str:
    if seconds is None:
        return "—"
    s = int(round(seconds))
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def whatsapp_note(path) -> str:
    """Aviso de tamanho para o WhatsApp (vídeo acima do limite padrão vai como documento)."""
    try:
        mb = Path(path).stat().st_size / 1048576
    except OSError:
        return ""
    if Path(path).suffix.lower() == ".mp4" and mb > WHATSAPP_VIDEO_MB:
        from .i18n_runtime import tr
        return tr("O vídeo tem {} MB. Acima de {} MB o WhatsApp pode recusar como vídeo, então envie como Documento "
                  "(até 2 GB).").format(f"{mb:.0f}", WHATSAPP_VIDEO_MB)
    return ""


def reveal(path) -> bool:
    """Abre a pasta com o arquivo selecionado (Explorer no Windows, Finder no macOS, a pasta no Linux)."""
    path = Path(path)
    try:
        if sys.platform.startswith("win"):
            subprocess.Popen(["explorer", "/select,", str(path)])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", str(path)])
        else:
            from PySide6.QtCore import QUrl
            from PySide6.QtGui import QDesktopServices
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))
        return True
    except Exception:
        return False


def copy_file_to_clipboard(path) -> bool:
    """Põe o arquivo na área de transferência como arquivo (Ctrl+V cola no WhatsApp, e-mail, Discord, Explorer)."""
    from PySide6.QtCore import QMimeData, QUrl
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None:
        return False
    data = QMimeData()
    data.setUrls([QUrl.fromLocalFile(str(Path(path).resolve()))])
    app.clipboard().setMimeData(data)
    return True
