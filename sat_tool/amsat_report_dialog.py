"""v1.11.0: "Relatar à AMSAT" (como no SAT Tool Android 0.6.0).

O operador escolhe o modo e o que ouviu e vê indicativo, locator (4 caracteres) e hora UTC antes de enviar; nada sai
sem o clique em "Enviar relato" (a AMSAT recusa relatos automáticos). Envio direto a status.amsat.org.
"""
from __future__ import annotations

import threading
from datetime import datetime, timezone

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QVBoxLayout)

from . import amsat_activity as aa
from .i18n_runtime import tr


class AmsatReportDialog(QDialog):
    def __init__(self, window, entries: list, sat_name: str):
        super().__init__(window)
        self.w = window
        self.setWindowTitle("Relatar à AMSAT")
        self._result = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr("Satélite: {}").format(sat_name)))
        form = QFormLayout()
        self.mode = QComboBox()
        for e in entries:
            self.mode.addItem(e["display"], e["name"])
        self.status = QComboBox()
        for value in (aa.HEARD, aa.NOT_HEARD, aa.TELEMETRY, aa.CREW):
            self.status.addItem(aa.STATUS_LABELS[value], value)
        c = window.config.values
        self.call = QLineEdit(str(c.get("callsign", "")).upper())
        grid = ""
        try:
            from .aprs_info import latlon_to_maidenhead
            grid = latlon_to_maidenhead(float(c.get("lat")), float(c.get("lon")), 4)
        except Exception:
            pass
        self.grid = QLineEdit(grid)
        self.when = datetime.now(timezone.utc).replace(microsecond=0)
        self.time = QLabel(self.when.strftime("%d/%m/%Y %H:%M:%S UTC"))
        form.addRow("Modo", self.mode)
        form.addRow("O que ouviu", self.status)
        form.addRow("Indicativo", self.call)
        form.addRow("Locator", self.grid)
        form.addRow("Hora da escuta", self.time)
        lay.addLayout(form)
        note = QLabel("O relato vai para status.amsat.org com seu indicativo e locator e fica público. "
                      "Envie só o que você mesmo ouviu.")
        note.setWordWrap(True)
        note.setStyleSheet("color:#a8cee0;font-size:11px")
        lay.addWidget(note)
        self.msg = QLabel("")
        self.msg.setWordWrap(True)
        lay.addWidget(self.msg)
        bar = QHBoxLayout()
        bar.addStretch(1)
        cancel = QPushButton("Cancelar")
        cancel.clicked.connect(self.reject)
        self.send = QPushButton("Enviar relato")
        self.send.clicked.connect(self.submit)
        bar.addWidget(cancel)
        bar.addWidget(self.send)
        lay.addLayout(bar)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._poll)

    def submit(self):
        try:
            body = aa.report_json(str(self.mode.currentData() or ""), str(self.status.currentData()),
                                  self.call.text(), self.grid.text(), self.when)
        except ValueError as exc:
            self.msg.setText(str(exc))
            return
        self.send.setEnabled(False)
        self.msg.setText(tr("Enviando…"))

        def work():
            self._result = aa.submit_report(body)
        threading.Thread(target=work, daemon=True).start()
        self.timer.start(200)

    def _poll(self):
        if self._result is None:
            return
        self.timer.stop()
        ok, text = self._result
        self.msg.setText(tr(text))
        self.w.log(f"AMSAT: {text}")
        if ok:
            self.send.setText(tr("Enviado"))
            QTimer.singleShot(1500, self.accept)
        else:
            self.send.setEnabled(True)
