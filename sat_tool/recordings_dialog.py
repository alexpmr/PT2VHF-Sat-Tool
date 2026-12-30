"""v1.11.0: janela "Gravações do SDR": tocar, renomear, apagar, salvar como e compartilhar (WhatsApp, e-mail…).

Compartilhar no Windows, do jeito mais simples que funciona com o WhatsApp Desktop e o WhatsApp Web:
o arquivo vai para a área de transferência **como arquivo** (Ctrl+V na conversa anexa) e a pasta abre com ele
selecionado (dá para arrastar para a conversa). Áudio vai em M4A (o WAV é convertido na hora, ~10× menor, toca
direto no WhatsApp); vídeo em MP4.
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QFileDialog, QHBoxLayout, QHeaderView, QInputDialog,
                               QLabel, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout)

from . import recordings
from .i18n_runtime import tr


class RecordingsDialog(QDialog):
    def __init__(self, window, folder):
        super().__init__(window)
        self.w = window
        self.folder = Path(folder)
        self.rows: list[dict] = []
        self._converting = None
        self.setWindowTitle("Gravações do SDR")
        self.resize(820, 420)
        lay = QVBoxLayout(self)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Gravação", "Satélite", "Modo", "Duração", "Tamanho", "Arquivos"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.doubleClicked.connect(lambda *_: self.play())
        lay.addWidget(self.table, 1)
        row1 = QHBoxLayout()
        for text, tip, fn in (
                ("▶ Tocar", "Abre no tocador padrão do computador (vídeo, se houver)", self.play),
                ("Renomear…", "Muda o nome de todos os arquivos desta gravação", self.rename),
                ("Apagar", "Apaga a gravação (áudio, vídeo e dados)", self.delete),
                ("Salvar como…", "Copia o arquivo para a pasta que você escolher", self.save_as),
                ("Abrir pasta", "Mostra a gravação no Explorador de Arquivos", self.reveal)):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            row1.addWidget(b)
        row1.addStretch(1)
        lay.addLayout(row1)
        row2 = QHBoxLayout()
        self.share_audio = QPushButton("Compartilhar áudio (M4A)")
        self.share_audio.setToolTip("Converte para M4A (toca no WhatsApp), copia o arquivo e abre a pasta: "
                                    "cole com Ctrl+V na conversa do WhatsApp, no e-mail ou no Discord")
        self.share_audio.clicked.connect(lambda: self.share("audio"))
        self.share_video = QPushButton("Compartilhar vídeo (MP4)")
        self.share_video.setToolTip("Copia o MP4 e abre a pasta: cole com Ctrl+V na conversa do WhatsApp")
        self.share_video.clicked.connect(lambda: self.share("video"))
        refresh = QPushButton("Atualizar")
        refresh.clicked.connect(self.reload)
        row2.addWidget(self.share_audio)
        row2.addWidget(self.share_video)
        row2.addStretch(1)
        row2.addWidget(refresh)
        lay.addLayout(row2)
        self.status = QLabel(tr("Pasta: {}").format(self.folder))
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.status)
        self.table.itemSelectionChanged.connect(self._selection_changed)

    # ------------------------------------------------------------- lista
    def reload(self):
        self.rows = recordings.list_recordings(self.folder)
        self.table.setRowCount(len(self.rows))
        for i, r in enumerate(self.rows):
            kinds = [k for k, key in (("WAV", "wav"), ("MP4", "mp4"), ("M4A", "m4a")) if r.get(key)]
            values = (r["stem"], r["satellite"] or "—", r["mode"] or "—", recordings.duration_text(r["seconds"]),
                      recordings.size_text(r["size"]), " · ".join(kinds))
            for j, v in enumerate(values):
                item = QTableWidgetItem(str(v))
                if j:
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, item)
        if self.rows:
            self.table.selectRow(0)
        self.status.setText(tr("{} gravações · pasta: {}").format(len(self.rows), self.folder) if self.rows
                            else tr("Nenhuma gravação ainda · pasta: {}").format(self.folder))
        self._selection_changed()

    def current(self) -> dict | None:
        i = self.table.currentRow()
        return self.rows[i] if 0 <= i < len(self.rows) else None

    def _selection_changed(self):
        r = self.current()
        self.share_audio.setEnabled(bool(r and (r.get("wav") or r.get("m4a"))))
        self.share_video.setEnabled(bool(r and r.get("mp4")))

    def _media(self, r) -> Path | None:
        return r.get("mp4") or r.get("m4a") or r.get("wav")

    # ------------------------------------------------------------- ações
    def play(self):
        r = self.current()
        if r and self._media(r):
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._media(r))))

    def rename(self):
        r = self.current()
        if not r:
            return
        text, ok = QInputDialog.getText(self, "Renomear gravação", "Novo nome:", text=r["stem"])
        if not ok or not text.strip():
            return
        try:
            new = recordings.rename(self.folder, r["stem"], text)
        except (OSError, FileExistsError) as exc:
            QMessageBox.warning(self, "Renomear", str(exc))
            return
        self.reload()
        self.status.setText(tr("Renomeada para {}").format(new))

    def delete(self):
        r = self.current()
        if not r:
            return
        if QMessageBox.question(self, "Apagar gravação", tr("Apagar {} (todos os arquivos)?").format(r['stem'])) \
                != QMessageBox.Yes:
            return
        try:
            n = recordings.delete(self.folder, r["stem"])
        except OSError as exc:
            QMessageBox.warning(self, "Apagar", str(exc))
            return
        self.reload()
        self.status.setText(tr("{} arquivos apagados").format(n))

    def save_as(self):
        r = self.current()
        if not r:
            return
        src = self._media(r)
        filters = ";;".join((tr("Vídeo MP4") + " (*.mp4)", tr("Áudio M4A") + " (*.m4a)", tr("Áudio WAV") + " (*.wav)"))
        target, _ = QFileDialog.getSaveFileName(self, "Salvar gravação como", str(Path.home() / src.name), filters)
        if not target:
            return
        dest = Path(target)
        try:
            if dest.suffix.lower() == ".m4a" and src.suffix.lower() != ".m4a":
                self._convert(r, lambda m4a: self._finish_save(m4a, dest))
                return
            if dest.suffix.lower() == ".wav" and r.get("wav"):
                src = r["wav"]
            self._finish_save(src, dest)
        except OSError as exc:
            QMessageBox.warning(self, "Salvar como", str(exc))

    def _finish_save(self, src, dest):
        try:
            recordings.save_as(src, dest)
            self.status.setText(tr("Salvo em {}").format(dest))
        except OSError as exc:
            QMessageBox.warning(self, "Salvar como", str(exc))

    def reveal(self):
        r = self.current()
        recordings.reveal(self._media(r) if r else self.folder)

    def share(self, kind: str):
        r = self.current()
        if not r:
            return
        if kind == "video" and r.get("mp4"):
            self._share_file(r["mp4"])
        elif r.get("m4a"):
            self._share_file(r["m4a"])
        elif r.get("wav"):
            self._convert(r, self._share_file)

    def _share_file(self, path):
        recordings.copy_file_to_clipboard(path)
        recordings.reveal(path)
        note = recordings.whatsapp_note(path)
        from .media_export import video_codec
        if Path(path).suffix.lower() == ".mp4" and video_codec(path) not in ("H.264", ""):
            note = (note + " " if note else "") + tr("Este vídeo não é H.264: o WhatsApp pode não tocar.")
        self.reload_keep(Path(path))
        self.status.setText(tr("Copiado: {}. No WhatsApp (ou e-mail), abra a conversa e cole com Ctrl+V, ou arraste "
                               "o arquivo da pasta aberta.").format(Path(path).name) + (" " + note if note else ""))

    def reload_keep(self, path):
        stem = recordings.stem_of(path)
        self.reload()
        for i, r in enumerate(self.rows):
            if r["stem"] == stem:
                self.table.selectRow(i)
                break

    def _convert(self, r, then):
        from . import media_export
        if self._converting is not None:
            return
        if not media_export.available():
            QMessageBox.warning(self, "Converter", "Conversão para M4A indisponível nesta versão do Qt.")
            return
        self.status.setText(tr("Convertendo para M4A…"))
        target = self.folder / f"{r['stem']}.m4a"

        def done(path, error):
            self._converting = None
            if error:
                self.status.setText(tr("Falha ao converter: {}").format(error))
                return
            then(path)
        try:
            self._converting = media_export.convert_wav(r["wav"], target, on_done=done)
        except (OSError, ValueError) as exc:
            self._converting = None
            self.status.setText(tr("Falha ao converter: {}").format(exc))
