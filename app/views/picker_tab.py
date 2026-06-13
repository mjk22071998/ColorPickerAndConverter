from __future__ import annotations

import os
from typing import Optional

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.models.color_model import ColorData, ColorModel
from app.widgets.color_card import ColorCard, SPACE_META
from app.widgets.image_canvas import ImageCanvas, ZOOM_LEVELS
from app.utils.icons import make_icon


class PickerTab(QWidget):
    """Color Picker tab: open image → hover/click to sample → see all spaces."""

    SPACES = list(SPACE_META.keys())

    def __init__(self, model: ColorModel, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._model = model
        self._cards: dict[str, ColorCard] = {}
        self._build_ui()
        self._model.color_changed.connect(self._on_model_changed)

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        # ── Toolbar ──────────────────────────────────────────────────────────
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        # Open image button
        open_btn = QPushButton("  Open Image")
        open_btn.setObjectName("accent_btn")
        open_btn.setIcon(make_icon("folder_open", color="#FFFFFF", size=16))
        open_btn.setIconSize(QSize(16, 16))
        open_btn.setFixedHeight(32)
        open_btn.setMinimumWidth(130)
        open_btn.clicked.connect(self._open_image)
        toolbar.addWidget(open_btn)

        self._filename_label = QLabel("No image loaded")
        self._filename_label.setStyleSheet("color: #8888A0; font-size: 12px;")
        toolbar.addWidget(self._filename_label)

        toolbar.addStretch()

        # ── Zoom controls ─────────────────────────────────────────────────────
        zoom_label = QLabel("Loupe:")
        zoom_label.setStyleSheet("color: #8888A0; font-size: 12px;")
        toolbar.addWidget(zoom_label)

        self._zoom_out_btn = QToolButton()
        self._zoom_out_btn.setIcon(make_icon("zoom_out", color="#A0A0B8", size=18))
        self._zoom_out_btn.setIconSize(QSize(18, 18))
        self._zoom_out_btn.setFixedSize(30, 30)
        self._zoom_out_btn.setToolTip("Zoom out loupe  (more pixels per cell)\nAlso: scroll wheel down")
        self._zoom_out_btn.setCursor(Qt.PointingHandCursor)
        self._zoom_out_btn.clicked.connect(self._zoom_out)
        toolbar.addWidget(self._zoom_out_btn)

        self._zoom_badge = QLabel("2px")
        self._zoom_badge.setFixedWidth(34)
        self._zoom_badge.setAlignment(Qt.AlignCenter)
        self._zoom_badge.setStyleSheet(
            "color: #7C5CFC; font-family: Consolas, monospace; "
            "font-size: 12px; font-weight: 600;"
        )
        toolbar.addWidget(self._zoom_badge)

        self._zoom_in_btn = QToolButton()
        self._zoom_in_btn.setIcon(make_icon("zoom_in", color="#A0A0B8", size=18))
        self._zoom_in_btn.setIconSize(QSize(18, 18))
        self._zoom_in_btn.setFixedSize(30, 30)
        self._zoom_in_btn.setToolTip("Zoom in loupe  (fewer pixels per cell — more precise)\nAlso: scroll wheel up")
        self._zoom_in_btn.setCursor(Qt.PointingHandCursor)
        self._zoom_in_btn.clicked.connect(self._zoom_in)
        toolbar.addWidget(self._zoom_in_btn)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet("color: #2C2C3A;")
        sep.setFixedHeight(24)
        toolbar.addWidget(sep)

        # Big swatch showing last picked colour
        self._big_swatch = QFrame()
        self._big_swatch.setFixedSize(42, 30)
        self._big_swatch.setStyleSheet(
            "background: #FF0000; border-radius: 5px; "
            "border: 1px solid rgba(255,255,255,0.12);"
        )
        self._big_swatch.setToolTip("Last picked colour")
        toolbar.addWidget(self._big_swatch)

        root.addLayout(toolbar)

        # ── Splitter ─────────────────────────────────────────────────────────
        splitter = QSplitter(Qt.Vertical)
        splitter.setHandleWidth(6)

        # Top: image canvas
        top_panel = QFrame()
        top_panel.setObjectName("panel")
        top_layout = QVBoxLayout(top_panel)
        top_layout.setContentsMargins(4, 4, 4, 4)
        self._canvas = ImageCanvas()
        self._canvas.color_picked.connect(self._on_color_picked)
        self._canvas.zoom_changed.connect(self._on_zoom_changed)
        top_layout.addWidget(self._canvas)
        splitter.addWidget(top_panel)

        # Bottom: scrollable grid of color cards
        bottom_panel = QFrame()
        bottom_panel.setObjectName("panel")
        bottom_layout = QVBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(8, 8, 8, 8)

        hdr = QLabel("Sampled Color Values")
        hdr.setStyleSheet(
            "color: #8888A0; font-size: 10px; font-weight: 600; letter-spacing: 1.2px;"
        )
        bottom_layout.addWidget(hdr)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        grid_widget = QWidget()
        self._grid = QGridLayout(grid_widget)
        self._grid.setContentsMargins(4, 4, 4, 4)
        self._grid.setSpacing(8)

        for idx, space_id in enumerate(self.SPACES):
            card = ColorCard(space_id, editable=False)
            card.update_color(self._model.color)
            row, col = divmod(idx, 2)
            self._grid.addWidget(card, row, col)
            self._cards[space_id] = card

        self._grid.setColumnStretch(0, 1)
        self._grid.setColumnStretch(1, 1)

        scroll.setWidget(grid_widget)
        bottom_layout.addWidget(scroll)
        splitter.addWidget(bottom_panel)
        splitter.setSizes([400, 300])

        root.addWidget(splitter)

        # Sync zoom badge to canvas default
        self._on_zoom_changed(self._canvas.zoom)

    # ── Slots ─────────────────────────────────────────────────────────────────

    def _open_image(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.webp)",
        )
        if not path:
            return
        if self._canvas.load_image(path):
            self._filename_label.setText(os.path.basename(path))
        else:
            self._filename_label.setText("Failed to load image")

    def _on_color_picked(self, qcolor: QColor) -> None:
        self._model.set_from_qcolor(qcolor)

    def _on_model_changed(self, color: ColorData) -> None:
        for card in self._cards.values():
            card.update_color(color)
        qc = color.to_qcolor()
        self._big_swatch.setStyleSheet(
            f"background: {qc.name()}; border-radius: 5px; "
            "border: 1px solid rgba(255,255,255,0.12);"
        )

    def _zoom_in(self) -> None:
        self._canvas.zoom_in()

    def _zoom_out(self) -> None:
        self._canvas.zoom_out()

    def _on_zoom_changed(self, pixels_per_cell: int) -> None:
        self._zoom_badge.setText(f"{pixels_per_cell}px")
        # Dim out buttons at limits
        at_min = pixels_per_cell == ZOOM_LEVELS[0]
        at_max = pixels_per_cell == ZOOM_LEVELS[-1]
        self._zoom_in_btn.setEnabled(not at_min)
        self._zoom_out_btn.setEnabled(not at_max)
