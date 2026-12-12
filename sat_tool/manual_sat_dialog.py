"""v1.10.1: janela "Satélite manual" — cadastrar, editar e apagar satélites com nome, TLE e frequências à mão."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QFormLayout, QListWidget, QListWidgetItem

from . import manual_sats
from .qt_compat import (QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton,
                        Qt, QVBoxLayout, Signal)

TITLE = "Satélite manual"


class ManualSatelliteDialog(QDialog):
    saved = Signal(str)
    removed = Signal(str)

    def __init__(self, data_dir: Path, parent=None):
        super().__init__(parent)
        self.data_dir = Path(data_dir)
        self.setWindowTitle(TITLE)
        self.setMinimumWidth(640)
        layout = QVBoxLayout(self)
        intro = QLabel("Para satélites recém-lançados que ainda não estão na CelesTrak nem no SatNOGS. "
                       "Cole o TLE (2 ou 3 linhas) e, se souber, as frequências. Quando o catálogo oficial "
                       "trouxer um TLE mais novo do mesmo NORAD, o programa passa a usar o oficial.")
        intro.setWordWrap(True)
        layout.addWidget(intro)
        self.list = QListWidget()
        self.list.setMaximumHeight(110)
        self.list.currentItemChanged.connect(self._load_selected)
        layout.addWidget(self.list)
        form = QFormLayout()
        self.name = QLineEdit()
        self.name.setPlaceholderText("Ex.: NOVO-SAT 1")
        self.name.setMaxLength(40)
        form.addRow("Nome", self.name)
        self.tle = QPlainTextEdit()
        self.tle.setPlaceholderText("1 99999U 26999A   26346.50000000  .00000000  00000-0  00000-0 0  9990\n"
                                    "2 99999  97.5000 100.0000 0010000  90.0000 270.0000 15.20000000    15")
        self.tle.setFixedHeight(80)
        font = self.tle.font()
        font.setFamily("Consolas")
        font.setStyleHint(font.StyleHint.Monospace)
        self.tle.setFont(font)
        form.addRow("TLE", self.tle)
        self.downlink = QLineEdit()
        self.downlink.setPlaceholderText("MHz, ex.: 436.888")
        form.addRow("Descida (RX)", self.downlink)
        self.uplink = QLineEdit()
        self.uplink.setPlaceholderText("MHz, opcional (sem subida = só recepção)")
        form.addRow("Subida (TX)", self.uplink)
        self.mode = QComboBox()
        self.mode.addItems(list(manual_sats.MODES))
        form.addRow("Modo", self.mode)
        self.ctcss = QLineEdit()
        self.ctcss.setPlaceholderText("Hz, opcional, ex.: 67.0")
        form.addRow("CTCSS", self.ctcss)
        layout.addLayout(form)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.status)
        buttons = QHBoxLayout()
        self.new_btn = QPushButton("Novo")
        self.check_btn = QPushButton("Verificar TLE")
        self.save_btn = QPushButton("Salvar")
        self.delete_btn = QPushButton("Apagar")
        self.close_btn = QPushButton("Fechar")
        for button, slot in ((self.new_btn, self.clear_form), (self.check_btn, self.check),
                             (self.save_btn, self.save), (self.delete_btn, self.delete),
                             (self.close_btn, self.accept)):
            button.clicked.connect(slot)
            buttons.addWidget(button)
        buttons.insertStretch(4, 1)
        layout.addLayout(buttons)
        self.refresh_list()

    # ---- lista
    def refresh_list(self, select=None):
        self.list.blockSignals(True)
        self.list.clear()
        for record in manual_sats.load(self.data_dir):
            try:
                age = manual_sats.epoch_age_days(record)
            except (KeyError, ValueError):
                continue
            text = "{} · NORAD {} · TLE com {:.0f} dias".format(record["name"], record["norad"], age)
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, record["norad"])
            if age > manual_sats.OLD_TLE_DAYS:
                item.setToolTip("TLE antigo: cole um TLE mais novo para as passagens e o Doppler ficarem certos.")
            self.list.addItem(item)
            if select and str(select) == str(record["norad"]):
                self.list.setCurrentItem(item)
        self.list.blockSignals(False)
        self.delete_btn.setEnabled(self.list.currentItem() is not None)

    def _load_selected(self, item, _previous=None):
        self.delete_btn.setEnabled(item is not None)
        if item is None:
            return
        for record in manual_sats.load(self.data_dir):
            if str(record["norad"]) == str(item.data(Qt.UserRole)):
                self.name.setText(record["name"])
                self.tle.setPlainText(record["line1"] + "\n" + record["line2"])
                self.downlink.setText(record.get("downlink_mhz") or "")
                self.uplink.setText(record.get("uplink_mhz") or "")
                index = self.mode.findText(record.get("mode") or "FM")
                self.mode.setCurrentIndex(max(0, index))
                self.ctcss.setText(record.get("ctcss") or "")
                self.status.setText("")
                return

    def clear_form(self):
        self.list.setCurrentItem(None)
        for field in (self.name, self.downlink, self.uplink, self.ctcss):
            field.clear()
        self.tle.clear()
        self.mode.setCurrentIndex(0)
        self.status.setText("")
        self.delete_btn.setEnabled(False)

    # ---- ações
    def _record(self):
        return manual_sats.make_record(self.name.text(), self.tle.toPlainText(), self.downlink.text(),
                                       self.uplink.text(), self.mode.currentText(), self.ctcss.text())

    def _describe(self, record):
        row = manual_sats.orbit_row(record)
        age = manual_sats.epoch_age_days(record)
        period = 1440.0 / row["MEAN_MOTION"]
        text = ("TLE válido · NORAD {} · época {} UTC ({:.1f} dias) · inclinação {:.1f}° · período {:.1f} min"
                .format(record["norad"], row["EPOCH"][:16].replace("T", " "), age, row["INCLINATION"], period))
        if age > manual_sats.OLD_TLE_DAYS:
            text += "\nTLE antigo: as passagens e o Doppler podem sair errados."
        return text

    def check(self):
        try:
            record = self._record()
        except ValueError as exc:
            self.status.setText(str(exc))
            return None
        if not self.name.text().strip():
            self.name.setText(record["name"])
        self.status.setText(self._describe(record))
        return record

    def save(self):
        record = self.check()
        if record is None:
            return
        manual_sats.upsert(self.data_dir, record)
        self.refresh_list(select=record["norad"])
        self.status.setText(self._describe(record) + "\nSalvo e marcado na lista de satélites.")
        self.saved.emit(str(record["norad"]))

    def delete(self):
        item = self.list.currentItem()
        if item is None:
            return
        norad = str(item.data(Qt.UserRole))
        answer = QMessageBox.question(self, TITLE, "Apagar o satélite manual NORAD {}?".format(norad))
        if answer != QMessageBox.Yes:
            return
        manual_sats.remove(self.data_dir, norad)
        self.clear_form()
        self.refresh_list()
        self.status.setText("Satélite manual apagado.")
        self.removed.emit(norad)
