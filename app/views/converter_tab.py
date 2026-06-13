from __future__ import annotations

import math
import re
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.models.color_model import ColorData, ColorModel, _clamp, _hsl_to_rgb01
from app.widgets.color_card import ColorCard, SPACE_META


# ──────────────────────────────────────────────────────────────────────────────
# Parser helpers
# ──────────────────────────────────────────────────────────────────────────────

def _nums(text: str) -> list[float]:
    """Extract all numeric tokens (int or float) from a string."""
    return [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", text)]


def _parse(space_id: str, raw: str) -> Optional[ColorData]:
    """
    Parse *raw* as a color in *space_id*.
    Returns ColorData on success, None if the string is incomplete/invalid.
    Designed to be called on every keystroke — returns None silently while
    the user is still mid-way through typing.
    """
    raw = raw.strip()
    if not raw:
        return None
    try:
        n = _nums(raw)

        if space_id == "hex":
            # Accept partial hex while typing — only commit on valid length
            h = raw.lstrip("#")
            if len(h) not in (3, 6):
                return None
            return ColorData.from_hex(raw)

        if space_id == "rgb":
            if len(n) < 3:
                return None
            r, g, b = int(n[0]), int(n[1]), int(n[2])
            if not (0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255):
                return None
            return ColorData(r, g, b)

        if space_id == "hsl":
            if len(n) < 3:
                return None
            h, s, l_ = n[0], n[1], n[2]
            if not (0 <= h <= 360 and 0 <= s <= 100 and 0 <= l_ <= 100):
                return None
            r01, g01, b01 = _hsl_to_rgb01(h, s, l_)
            return ColorData(
                round(_clamp(r01) * 255),
                round(_clamp(g01) * 255),
                round(_clamp(b01) * 255),
            )

        if space_id == "hsv":
            if len(n) < 3:
                return None
            import colorsys
            h, s, v = n[0], n[1], n[2]
            if not (0 <= h <= 360 and 0 <= s <= 100 and 0 <= v <= 100):
                return None
            r01, g01, b01 = colorsys.hsv_to_rgb(h / 360, s / 100, v / 100)
            return ColorData(round(r01 * 255), round(g01 * 255), round(b01 * 255))

        if space_id == "lab":
            if len(n) < 3:
                return None
            return _lab_to_color(*n[:3])

        if space_id == "lch":
            if len(n) < 3:
                return None
            return _lch_to_color(*n[:3])

        if space_id == "oklab":
            if len(n) < 3:
                return None
            return _oklab_to_color(*n[:3])

        if space_id == "oklch":
            if len(n) < 3:
                return None
            return _oklch_to_color(*n[:3])

    except Exception:
        pass
    return None


# ── Inverse color-space conversions ──────────────────────────────────────────

def _lab_to_color(L: float, a: float, b: float) -> ColorData:
    """CIE L*a*b* → sRGB."""
    xn, yn, zn = 0.95047, 1.00000, 1.08883

    def f_inv(t: float) -> float:
        delta = 6 / 29
        return t ** 3 if t > delta else 3 * delta ** 2 * (t - 4 / 29)

    fy = (L + 16) / 116
    fx = a / 500 + fy
    fz = fy - b / 200
    return _xyz_to_color(xn * f_inv(fx), yn * f_inv(fy), zn * f_inv(fz))


def _lch_to_color(L: float, C: float, H: float) -> ColorData:
    return _lab_to_color(L, C * math.cos(math.radians(H)),
                            C * math.sin(math.radians(H)))


def _xyz_to_color(x: float, y: float, z: float) -> ColorData:
    """XYZ D65 → sRGB."""
    r_lin =  3.2404542 * x - 1.5371385 * y - 0.4985314 * z
    g_lin = -0.9692660 * x + 1.8760108 * y + 0.0415560 * z
    b_lin =  0.0556434 * x - 0.2040259 * y + 1.0572252 * z

    def to_srgb(c: float) -> float:
        c = _clamp(c, 0.0, 1.0)
        return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

    return ColorData(
        round(to_srgb(r_lin) * 255),
        round(to_srgb(g_lin) * 255),
        round(to_srgb(b_lin) * 255),
    )


def _oklab_to_color(L: float, a: float, b: float) -> ColorData:
    """OKLab → sRGB."""
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b

    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3

    r_lin =  4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g_lin = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b_lin = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s

    def to_srgb(c: float) -> float:
        c = _clamp(c, 0.0, 1.0)
        return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

    return ColorData(
        round(to_srgb(r_lin) * 255),
        round(to_srgb(g_lin) * 255),
        round(to_srgb(b_lin) * 255),
    )


def _oklch_to_color(L: float, C: float, H: float) -> ColorData:
    return _oklab_to_color(L, C * math.cos(math.radians(H)),
                              C * math.sin(math.radians(H)))


# ──────────────────────────────────────────────────────────────────────────────
# Converter Tab
# ──────────────────────────────────────────────────────────────────────────────

class ConverterTab(QWidget):
    """
    Color Converter tab — all 8 cards editable, live sync on every keystroke.

    Guard strategy
    --------------
    _active_space : str | None
        Set to the space_id of the card the user is currently typing in.
        When the model fires color_changed, every card EXCEPT _active_space
        gets refreshed. This prevents the cursor jumping while typing.
    """

    SPACES = list(SPACE_META.keys())

    def __init__(self, model: ColorModel, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._model = model
        self._cards: dict[str, ColorCard] = {}
        self._active_space: Optional[str] = None   # card currently being edited

        self._build_ui()
        self._model.color_changed.connect(self._on_model_changed)
        self._refresh_all(self._model.color)

    # ── UI ───────────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        # Header
        header = QHBoxLayout()
        title = QLabel("Color Converter")
        title.setStyleSheet("font-size: 15px; font-weight: 600; color: #E8E8F0;")
        header.addWidget(title)
        header.addStretch()
        hint = QLabel("Edit any field — all spaces sync live")
        hint.setStyleSheet("color: #8888A0; font-size: 11px;")
        header.addWidget(hint)
        root.addLayout(header)

        # Wide colour preview bar
        self._preview_bar = QFrame()
        self._preview_bar.setFixedHeight(52)
        self._preview_bar.setStyleSheet(
            "background: #FF0000; border-radius: 8px;"
            "border: 1px solid rgba(255,255,255,0.08);"
        )
        root.addWidget(self._preview_bar)

        # Scrollable 2-column card grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        grid_widget = QWidget()
        self._grid = QGridLayout(grid_widget)
        self._grid.setContentsMargins(0, 4, 0, 4)
        self._grid.setSpacing(8)

        for idx, space_id in enumerate(self.SPACES):
            card = ColorCard(space_id, editable=True)
            card.value_edited.connect(self._on_card_edited)
            # Track which card is active using QLineEdit focus signals
            card._value_edit.focusInEvent  = self._make_focus_in(space_id,
                                                card._value_edit.focusInEvent)
            card._value_edit.focusOutEvent = self._make_focus_out(
                                                card._value_edit.focusOutEvent)
            row, col = divmod(idx, 2)
            self._grid.addWidget(card, row, col)
            self._cards[space_id] = card

        self._grid.setColumnStretch(0, 1)
        self._grid.setColumnStretch(1, 1)

        scroll.setWidget(grid_widget)
        root.addWidget(scroll)

    # ── Focus tracking helpers ────────────────────────────────────────────────

    def _make_focus_in(self, space_id: str, original):
        """Wrap the QLineEdit's focusInEvent to record _active_space."""
        def handler(event):
            self._active_space = space_id
            original(event)
        return handler

    def _make_focus_out(self, original):
        """Wrap the QLineEdit's focusOutEvent to clear _active_space."""
        def handler(event):
            self._active_space = None
            original(event)
        return handler

    # ── Slots ─────────────────────────────────────────────────────────────────

    def _on_card_edited(self, space_id: str, raw_text: str) -> None:
        """Live keystroke handler — parse and push to model if valid."""
        color = _parse(space_id, raw_text)
        if color is not None:
            self._model.set_color(color)

    def _on_model_changed(self, color: ColorData) -> None:
        """Refresh all cards. The active card gets swatch only — text is left alone."""
        qc = color.to_qcolor()
        self._preview_bar.setStyleSheet(
            f"background: {qc.name()}; border-radius: 8px;"
            "border: 1px solid rgba(255,255,255,0.08);"
        )
        for space_id, card in self._cards.items():
            swatch_only = (space_id == self._active_space)
            card.update_color(color, swatch_only=swatch_only)

    def _refresh_all(self, color: ColorData) -> None:
        """Force-refresh every card (used on init and tab switch)."""
        saved = self._active_space
        self._active_space = None
        self._on_model_changed(color)
        self._active_space = saved