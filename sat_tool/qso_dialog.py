"""v1.11.0: janela "Log de QSOs" (registro rápido durante a passagem, ADIF e QRZ.com), igual ao SAT Tool Android."""
from __future__ import annotations

import threading
from datetime import datetime, timezone
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QFileDialog, QFormLayout, QHBoxLayout, QHeaderView,
                               QLabel, QLineEdit, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout)

from . import __version__, qso_log
from .i18n_runtime import tr


def _mhz(hz) -> str:
    return f"{hz / 1e6:.4f}" if hz else ""


def _hz(text: str):
    try:
        return int(round(float(text.replace(",", ".")) * 1e6)) if text.strip() else None
    except ValueError:
        return None


class QsoDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.w = window
        self.log = qso_log.QsoLog(window.config.dir)
        self._results: list = []
        self.setWindowTitle("Log de QSOs")
        self.resize(900, 520)
        lay = QVBoxLayout(self)
        form = QFormLayout()
        row = QHBoxLayout()
        self.call = QLineEdit(); self.call.setPlaceholderText("indicativo")
        self.call.textEdited.connect(lambda t: self.call.setText(t.upper()))
        self.sat = QLineEdit()
        self.mode = QLineEdit(); self.mode.setMaximumWidth(80)
        self.grid = QLineEdit(); self.grid.setPlaceholderText("locator"); self.grid.setMaximumWidth(90)
        for wdg in (self.call, self.sat, self.mode, self.grid):
            row.addWidget(wdg)
        form.addRow("Indicativo · satélite · modo · locator", row)
        row2 = QHBoxLayout()
        self.tx = QLineEdit(); self.tx.setMaximumWidth(110)
        self.rx = QLineEdit(); self.rx.setMaximumWidth(110)
        self.sent = QLineEdit("59"); self.sent.setMaximumWidth(60)
        self.rcvd = QLineEdit("59"); self.rcvd.setMaximumWidth(60)
        self.comment = QLineEdit(); self.comment.setPlaceholderText("comentário")
        for lbl, wdg in (("TX MHz", self.tx), ("RX MHz", self.rx), ("RST S", self.sent), ("RST R", self.rcvd)):
            row2.addWidget(QLabel(lbl)); row2.addWidget(wdg)
        row2.addWidget(self.comment, 1)
        form.addRow("Frequências e reportagens", row2)
        lay.addLayout(form)
        bar = QHBoxLayout()
        self.save_btn = QPushButton("Salvar QSO")
        self.save_btn.setDefault(True)
        self.save_btn.clicked.connect(self.save_qso)
        bar.addWidget(self.save_btn)
        self.now_btn = QPushButton("Preencher com o satélite atual")
        self.now_btn.clicked.connect(self.prefill)
        bar.addWidget(self.now_btn)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["UTC", "Indicativo", "Satélite", "Modo", "Locator", "RST S/R",
                                              "Comentário", "QRZ.com"])
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Stretch)
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        lay.addWidget(self.table, 1)
        bar2 = QHBoxLayout()
        delete = QPushButton("Apagar"); delete.clicked.connect(self.delete)
        export = QPushButton("Exportar ADIF…")
        export.setToolTip("ADIF 3 com PROP_MODE=SAT e SAT_NAME, para o LoTW (TQSL) e outros logs")
        export.clicked.connect(self.export_adif)
        self.qrz_key = QLineEdit(str(window.config.values.get("qrz_api_key", "")))
        self.qrz_key.setEchoMode(QLineEdit.Password)
        self.qrz_key.setPlaceholderText("chave da API do logbook QRZ.com")
        self.qrz_key.setToolTip("QRZ.com › Logbook › Settings › API Key. Fica só neste computador.")
        self.qrz_btn = QPushButton("Enviar ao QRZ.com")
        self.qrz_btn.setToolTip("Envia os QSOs selecionados (ou todos ainda não enviados) ao seu logbook do QRZ.com")
        self.qrz_btn.clicked.connect(self.send_qrz)
        for wdg in (delete, export):
            bar2.addWidget(wdg)
        bar2.addStretch(1)
        bar2.addWidget(self.qrz_key)
        bar2.addWidget(self.qrz_btn)
        lay.addLayout(bar2)
        self.status = QLabel(tr("Log: {}").format(self.log.path))
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._poll)
        self.reload()

    # -------------------------------------------------------- preenchimento
    def prefill(self):
        w = self.w
        name = w.sat.name if getattr(w, "sat", None) is not None else w.sat_combo.currentText()
        self.sat.setText(qso_log.sat_name_for_lotw(name))
        self.mode.setText(w.rx_mode.currentText() if hasattr(w, "rx_mode") else "FM")
        try:
            ul, dl = w.nominal_hz()
        except Exception:
            ul, dl = None, None
        self.tx.setText(_mhz(ul)); self.rx.setText(_mhz(dl))
        rst = "599" if "CW" in self.mode.text().upper() else "59"
        self.sent.setText(rst); self.rcvd.setText(rst)
        self.call.setFocus()

    def my_grid(self) -> str:
        try:
            from .aprs_info import latlon_to_maidenhead
            c = self.w.config.values
            return latlon_to_maidenhead(float(c.get("lat")), float(c.get("lon")), 6)
        except Exception:
            return ""

    # ------------------------------------------------------------- ações
    def save_qso(self):
        call = self.call.text().strip().upper()
        if len(call) < 3 or not self.sat.text().strip():
            QMessageBox.information(self, "Log de QSOs", "Informe o indicativo e o satélite.")
            return
        q = qso_log.Qso(callsign=call, satellite=self.sat.text().strip(), mode=self.mode.text().strip() or "FM",
                        utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        tx_hz=_hz(self.tx.text()), rx_hz=_hz(self.rx.text()), rst_sent=self.sent.text().strip(),
                        rst_rcvd=self.rcvd.text().strip(), grid=self.grid.text().strip().upper(),
                        my_grid=self.my_grid(), comment=self.comment.text().strip())
        self.log.add(q)
        self.w.log(f"QSO registrado: {q.callsign} via {q.satellite} ({q.mode})")
        self.call.clear(); self.grid.clear(); self.comment.clear()
        self.reload()
        self.call.setFocus()

    def reload(self):
        items = self.log.items
        self.table.setRowCount(len(items))
        for i, q in enumerate(items):
            t = q.when().astimezone(timezone.utc)
            qrz = tr("enviado") if q.qrz == "ok" else (q.qrz or "—")
            for j, v in enumerate((f"{t:%d/%m/%Y %H:%M}", q.callsign, q.satellite, q.mode, q.grid or "—",
                                   f"{q.rst_sent}/{q.rst_rcvd}", q.comment, qrz)):
                item = QTableWidgetItem(v)
                if j == 0:
                    item.setData(Qt.UserRole, q.id)
                self.table.setItem(i, j, item)
        self.status.setText(tr("{} QSOs · log: {}").format(len(items), self.log.path))

    def selected(self) -> list:
        ids = {self.table.item(i.row(), 0).data(Qt.UserRole) for i in self.table.selectionModel().selectedRows()}
        return [q for q in self.log.items if q.id in ids]

    def delete(self):
        rows = self.selected()
        if not rows or QMessageBox.question(self, tr("Apagar QSO"), tr("Apagar {} QSO(s)?").format(len(rows))) != QMessageBox.Yes:
            return
        for q in rows:
            self.log.remove(q.id)
        self.reload()

    def export_adif(self):
        rows = self.selected() or self.log.items
        if not rows:
            return
        call = str(self.w.config.values.get("callsign", "")).upper()
        default = Path.home() / f"{call or 'log'}-satelites-{datetime.now():%Y%m%d}.adi"
        target, _ = QFileDialog.getSaveFileName(self, "Exportar ADIF", str(default), "ADIF (*.adi *.adif)")
        if not target:
            return
        Path(target).write_text(qso_log.export(list(reversed(rows)), call, __version__), encoding="utf-8")
        self.status.setText(tr("{} QSOs exportados para {}").format(len(rows), target))

    def send_qrz(self):
        key = self.qrz_key.text().strip()
        if not key:
            QMessageBox.information(self, "QRZ.com", "Cole a chave da API do seu logbook do QRZ.com "
                                    "(QRZ.com › Logbook › Settings › API Key).")
            return
        self.w.config.values["qrz_api_key"] = key
        self.w.config.save()
        rows = self.selected() or [q for q in self.log.items if q.qrz != "ok"]
        if not rows:
            self.status.setText(tr("Nada para enviar ao QRZ.com"))
            return
        call = str(self.w.config.values.get("callsign", "")).upper()
        self.qrz_btn.setEnabled(False)
        self.status.setText(tr("Enviando {} QSO(s) ao QRZ.com…").format(len(rows)))

        def work():
            for q in rows:
                self._results.append((q.id, qso_log.qrz_insert(key, qso_log.record(q, call), version=__version__)))
            self._results.append(None)
        threading.Thread(target=work, daemon=True).start()
        self.timer.start(200)

    def _poll(self):
        done = False
        while self._results:
            item = self._results.pop(0)
            if item is None:
                done = True
                continue
            qso_id, error = item
            for q in self.log.items:
                if q.id == qso_id:
                    q.qrz = "ok" if not error else error
        if done:
            self.timer.stop()
            self.log.save()
            self.qrz_btn.setEnabled(True)
            sent = sum(1 for q in self.log.items if q.qrz == "ok")
            self.reload()
            fails = [q.qrz for q in self.log.items if q.qrz not in ("", "ok")]
            self.status.setText(tr("QRZ.com: {} QSOs no logbook").format(sent)
                                + (" · " + tr("erro: {}").format(fails[0]) if fails else ""))
