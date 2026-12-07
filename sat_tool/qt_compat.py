"""Qt binding: PySide6 (Qt 6) em todas as edições.

v1.9.9 (operador, 02/12/2026): a edição Windows 7 (PySide2/Qt 5) foi aposentada; só Windows 10/11, Linux e macOS.
"""
import sys

from PySide6.QtCore import Qt, QTimer, QObject, Signal, Slot, QUrl, QBuffer, QByteArray, QIODevice
from PySide6.QtGui import QDoubleValidator, QFont, QIcon, QPixmap, QColor, QBrush
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QGroupBox, QTabWidget,
    QPlainTextEdit, QSplitter, QMessageBox, QCheckBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QDoubleSpinBox, QAbstractItemView, QProgressDialog, QScrollArea, QProgressBar, QFileDialog,
    QDialog, QDialogButtonBox, QMenu,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtPositioning import QGeoPositionInfoSource
QT_BINDING = "PySide6"

from PySide6.QtWidgets import QSizePolicy
from PySide6.QtGui import QShortcut, QKeySequence
QSizePolicy_Maximum = QSizePolicy.Maximum if hasattr(QSizePolicy, "Maximum") else QSizePolicy.Policy.Maximum


def qt_exec(app):
    return app.exec()
