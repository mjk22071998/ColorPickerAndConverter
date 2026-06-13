from __future__ import annotations
from typing import Optional

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QStatusBar,
    QTabWidget,
    QWidget,
)

from app.models.color_model import ColorData, ColorModel
from app.views.picker_tab import PickerTab
from app.views.converter_tab import ConverterTab
from app.utils.icons import make_icon


class MainWindow(QMainWindow):

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWindowTitle("ColorPick")
        self.setMinimumSize(860, 700)
        self.resize(1040, 780)
        self.setWindowIcon(make_icon("eyedropper", color="#7C5CFC", size=32))

        # Shared model — single source of truth for both tabs
        self._model = ColorModel(self)
        self._model.color_changed.connect(self._on_color_changed)

        self._build_ui()

    # ── UI ───────────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        tabs = QTabWidget()
        tabs.setTabPosition(QTabWidget.North)
        tabs.setDocumentMode(True)
        tabs.setIconSize(QSize(16, 16))

        self._picker_tab    = PickerTab(self._model)
        self._converter_tab = ConverterTab(self._model)

        tabs.addTab(
            self._picker_tab,
            make_icon("eyedropper", color="#8888A0", size=16),
            "  Color Picker  ",
        )
        tabs.addTab(
            self._converter_tab,
            make_icon("copy", color="#8888A0", size=16),
            "  Color Converter  ",
        )

        # Brighten active tab icons via currentChanged
        def _update_tab_icons(index: int) -> None:
            for i, name in enumerate(["eyedropper", "copy"]):
                color = "#7C5CFC" if i == index else "#8888A0"
                tabs.setTabIcon(i, make_icon(name, color=color, size=16))

        tabs.currentChanged.connect(_update_tab_icons)
        _update_tab_icons(0)   # set initial state

        self.setCentralWidget(tabs)

        # ── Status bar ────────────────────────────────────────────────────────
        status = QStatusBar()
        self.setStatusBar(status)

        self._status_swatch = QLabel()
        self._status_swatch.setFixedSize(18, 18)
        self._status_swatch.setStyleSheet(
            "background: #FF0000; border-radius: 4px;"
            "border: 1px solid rgba(255,255,255,0.15);"
        )
        status.addWidget(self._status_swatch)

        self._status_label = QLabel("  #FF0000  —  rgb(255, 0, 0)  —  hsl(0.0, 100.0%, 50.0%)")
        self._status_label.setStyleSheet(
            "color: #8888A0; font-size: 12px;"
            "font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace;"
        )
        status.addWidget(self._status_label)

        ver = QLabel("ColorPick v1.0  ")
        ver.setStyleSheet("color: #3D3D55; font-size: 11px;")
        status.addPermanentWidget(ver)

    # ── Slots ─────────────────────────────────────────────────────────────────

    def _on_color_changed(self, color: ColorData) -> None:
        qc = color.to_qcolor()
        self._status_swatch.setStyleSheet(
            f"background: {qc.name()}; border-radius: 4px;"
            "border: 1px solid rgba(255,255,255,0.15);"
        )
        self._status_label.setText(
            f"  {color.format_hex()}  —  {color.format_rgb()}  —  {color.format_hsl()}"
        )
