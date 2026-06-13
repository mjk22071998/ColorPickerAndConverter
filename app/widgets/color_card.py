from __future__ import annotations
from typing import Optional

from PySide6.QtCore import QSize, Qt, Signal, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.models.color_model import ColorData
from app.utils.icons import make_icon


# ── Space metadata ────────────────────────────────────────────────────────────

SPACE_META: dict[str, tuple[str, str]] = {
    "rgb":   ("RGB",   "Red, Green, Blue — 0–255 each"),
    "hex":   ("HEX",   "Hexadecimal web color"),
    "hsl":   ("HSL",   "Hue · Saturation · Lightness"),
    "hsv":   ("HSV",   "Hue · Saturation · Value"),
    "lab":   ("LAB",   "CIE L*a*b* perceptual"),
    "lch":   ("LCH",   "Lightness · Chroma · Hue (CIE)"),
    "oklab": ("OKLab", "Björn Ottosson's perceptual Lab"),
    "oklch": ("OKLCH", "Perceptual Lightness · Chroma · Hue"),
}


def _get_value(color: ColorData, space_id: str) -> str:
    return {
        "rgb":   color.format_rgb,
        "hex":   color.format_hex,
        "hsl":   color.format_hsl,
        "hsv":   color.format_hsv,
        "lab":   color.format_lab,
        "lch":   color.format_lch,
        "oklab": color.format_oklab,
        "oklch": color.format_oklch,
    }[space_id]()


# ── Icon states ───────────────────────────────────────────────────────────────
_ICON_SIZE    = 18
_COPY_IDLE    = "#6A6A88"   # muted
_COPY_HOVER   = "#7C5CFC"   # accent
_COPY_CONFIRM = "#4CAF50"   # green check flash


# ── Widget ────────────────────────────────────────────────────────────────────

class ColorCard(QFrame):

    value_edited = Signal(str, str)   # (space_id, raw_text)  — editable only

    def __init__(
        self,
        space_id: str,
        editable: bool = False,
        parent: Optional[QWidget] = None,
    ):
        super().__init__(parent)
        self._space_id = space_id
        self._editable = editable
        self._updating = False
        self._confirmed = False   # True while showing the check icon

        self._confirm_timer = QTimer(self)
        self._confirm_timer.setSingleShot(True)
        self._confirm_timer.timeout.connect(self._restore_copy_icon)

        self.setObjectName("color_card")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        name, tooltip = SPACE_META.get(self._space_id, (self._space_id.upper(), ""))

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 10, 12, 10)
        outer.setSpacing(6)

        # Space label
        lbl = QLabel(name)
        lbl.setObjectName("space_label")
        lbl.setToolTip(tooltip)
        outer.addWidget(lbl)

        # Swatch · value · copy row
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(10)

        self._swatch = QFrame()
        self._swatch.setObjectName("color_swatch")
        self._swatch.setFixedSize(32, 32)
        row.addWidget(self._swatch)

        if self._editable:
            self._value_edit = QLineEdit()
            self._value_edit.setObjectName("color_value_edit")
            self._value_edit.setMinimumWidth(190)
            self._value_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self._value_edit.textChanged.connect(self._on_text_changed)
            row.addWidget(self._value_edit)
        else:
            self._value_label = QLabel("—")
            self._value_label.setObjectName("color_value_label")
            self._value_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            row.addWidget(self._value_label)

        # Copy button with hover-aware SVG icon
        self._copy_btn = _IconButton("copy", parent=self)
        self._copy_btn.setToolTip("Copy to clipboard")
        self._copy_btn.clicked.connect(self._copy_to_clipboard)
        row.addWidget(self._copy_btn)

        outer.addLayout(row)

    # ── Public API ────────────────────────────────────────────────────────────

    def update_color(self, color: ColorData, *, swatch_only: bool = False) -> None:
        """
        Refresh the card from *color*.

        Parameters
        ----------
        swatch_only : bool
            When True, only the colour square is updated — the text field is
            left untouched. Used by the converter tab for the card that is
            currently being typed in, so the cursor never jumps mid-edit while
            the swatch still tracks the live colour.
        """
        self._updating = True
        try:
            qc = color.to_qcolor()
            self._swatch.setStyleSheet(
                f"background-color: {qc.name()};"
                "border-radius: 4px;"
                "border: 1px solid rgba(255,255,255,0.10);"
            )
            if swatch_only:
                return
            value = _get_value(color, self._space_id)
            if self._editable:
                if self._value_edit.text() != value:
                    self._value_edit.setText(value)
            else:
                self._value_label.setText(value)
        finally:
            self._updating = False

    def current_text(self) -> str:
        if self._editable:
            return self._value_edit.text()
        return self._value_label.text()

    # ── Internals ─────────────────────────────────────────────────────────────

    def _copy_to_clipboard(self) -> None:
        QApplication.clipboard().setText(self.current_text())
        self._confirmed = True
        self._copy_btn.set_confirm()
        self._confirm_timer.start(1200)

    def _restore_copy_icon(self) -> None:
        self._confirmed = False
        self._copy_btn.set_idle()

    def _on_text_changed(self, text: str) -> None:
        if self._updating:
            return
        self.value_edited.emit(self._space_id, text)


# ── Hover-aware icon button ───────────────────────────────────────────────────

class _IconButton(QToolButton):
    """
    QToolButton that swaps its SVG icon on enter/leave so the colour
    actually changes (CSS :hover cannot recolor SVG fill).
    """

    def __init__(self, icon_name: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._icon_name = icon_name
        self._confirmed = False
        self.setFixedSize(34, 34)
        self.setCursor(Qt.PointingHandCursor)
        self.setIconSize(QSize(_ICON_SIZE, _ICON_SIZE))
        self.set_idle()

    def set_idle(self) -> None:
        self._confirmed = False
        self.setIcon(make_icon(self._icon_name, color=_COPY_IDLE, size=_ICON_SIZE))

    def set_confirm(self) -> None:
        self._confirmed = True
        self.setIcon(make_icon("check", color=_COPY_CONFIRM, size=_ICON_SIZE))

    def enterEvent(self, event) -> None:
        if not self._confirmed:
            self.setIcon(make_icon(self._icon_name, color=_COPY_HOVER, size=_ICON_SIZE))
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        if not self._confirmed:
            self.setIcon(make_icon(self._icon_name, color=_COPY_IDLE, size=_ICON_SIZE))
        super().leaveEvent(event)