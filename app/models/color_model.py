from __future__ import annotations

import colorsys
import math
from dataclasses import dataclass, field
from typing import Tuple

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QColor

def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02X}{g:02X}{b:02X}"


def _hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex: {hex_str!r}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb01_to_hsl(r: float, g: float, b: float) -> Tuple[float, float, float]:
    """Returns h(0-360), s(0-100), l(0-100)."""
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100


def _hsl_to_rgb01(h: float, s: float, l: float) -> Tuple[float, float, float]:
    """h(0-360), s(0-100), l(0-100) → r,g,b in [0,1]."""
    return colorsys.hls_to_rgb(h / 360, l / 100, s / 100)


def _rgb01_to_hsv(r: float, g: float, b: float) -> Tuple[float, float, float]:
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360, s * 100, v * 100


def _linear(c: float) -> float:
    """sRGB → linear light."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rgb01_to_xyz_d65(r: float, g: float, b: float) -> Tuple[float, float, float]:
    rl, gl, bl = _linear(r), _linear(g), _linear(b)
    x = rl * 0.4124564 + gl * 0.3575761 + bl * 0.1804375
    y = rl * 0.2126729 + gl * 0.7151522 + bl * 0.0721750
    z = rl * 0.0193339 + gl * 0.1191920 + bl * 0.9503041
    return x, y, z


def _xyz_d65_to_lab(x: float, y: float, z: float) -> Tuple[float, float, float]:
    # D65 white point
    xn, yn, zn = 0.95047, 1.00000, 1.08883

    def f(t: float) -> float:
        delta = 6 / 29
        return t ** (1 / 3) if t > delta ** 3 else t / (3 * delta ** 2) + 4 / 29

    fx, fy, fz = f(x / xn), f(y / yn), f(z / zn)
    L = 116 * fy - 16
    a = 500 * (fx - fy)
    b = 200 * (fy - fz)
    return L, a, b


def _lab_to_lch(L: float, a: float, b: float) -> Tuple[float, float, float]:
    C = math.sqrt(a ** 2 + b ** 2)
    H = math.degrees(math.atan2(b, a)) % 360
    return L, C, H


def _rgb01_to_oklab(r: float, g: float, b: float) -> Tuple[float, float, float]:
    """Direct sRGB → OKLab (Björn Ottosson, 2020)."""
    rl, gl, bl = _linear(r), _linear(g), _linear(b)
    l = 0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl
    m = 0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl
    s = 0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl

    l_, m_, s_ = l ** (1 / 3), m ** (1 / 3), s ** (1 / 3)

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, a, b


def _oklab_to_oklch(L: float, a: float, b: float) -> Tuple[float, float, float]:
    C = math.sqrt(a ** 2 + b ** 2)
    H = math.degrees(math.atan2(b, a)) % 360
    return L, C, H


# ──────────────────────────────────────────────────────────────────────────────
# ColorData  – plain immutable value object
# ──────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class ColorData:
    """All representations of a single color, computed on construction."""

    # --- source ---
    r: int = 0          # 0-255
    g: int = 0
    b: int = 0

    # --- derived (computed in __post_init__) ---
    hex: str = field(init=False)

    # HSL  h(0-360) s(0-100) l(0-100)
    hsl_h: float = field(init=False)
    hsl_s: float = field(init=False)
    hsl_l: float = field(init=False)

    # HSV  h(0-360) s(0-100) v(0-100)
    hsv_h: float = field(init=False)
    hsv_s: float = field(init=False)
    hsv_v: float = field(init=False)

    # CIE L*a*b*
    lab_l: float = field(init=False)
    lab_a: float = field(init=False)
    lab_b: float = field(init=False)

    # LCH
    lch_l: float = field(init=False)
    lch_c: float = field(init=False)
    lch_h: float = field(init=False)

    # OKLab
    oklab_l: float = field(init=False)
    oklab_a: float = field(init=False)
    oklab_b: float = field(init=False)

    # OKLCH
    oklch_l: float = field(init=False)
    oklch_c: float = field(init=False)
    oklch_h: float = field(init=False)

    def __post_init__(self):
        r01, g01, b01 = self.r / 255, self.g / 255, self.b / 255

        object.__setattr__(self, "hex", _rgb_to_hex(self.r, self.g, self.b))

        hsl = _rgb01_to_hsl(r01, g01, b01)
        object.__setattr__(self, "hsl_h", hsl[0])
        object.__setattr__(self, "hsl_s", hsl[1])
        object.__setattr__(self, "hsl_l", hsl[2])

        hsv = _rgb01_to_hsv(r01, g01, b01)
        object.__setattr__(self, "hsv_h", hsv[0])
        object.__setattr__(self, "hsv_s", hsv[1])
        object.__setattr__(self, "hsv_v", hsv[2])

        xyz = _rgb01_to_xyz_d65(r01, g01, b01)
        lab = _xyz_d65_to_lab(*xyz)
        object.__setattr__(self, "lab_l", lab[0])
        object.__setattr__(self, "lab_a", lab[1])
        object.__setattr__(self, "lab_b", lab[2])

        lch = _lab_to_lch(*lab)
        object.__setattr__(self, "lch_l", lch[0])
        object.__setattr__(self, "lch_c", lch[1])
        object.__setattr__(self, "lch_h", lch[2])

        oklab = _rgb01_to_oklab(r01, g01, b01)
        object.__setattr__(self, "oklab_l", oklab[0])
        object.__setattr__(self, "oklab_a", oklab[1])
        object.__setattr__(self, "oklab_b", oklab[2])

        oklch = _oklab_to_oklch(*oklab)
        object.__setattr__(self, "oklch_l", oklch[0])
        object.__setattr__(self, "oklch_c", oklch[1])
        object.__setattr__(self, "oklch_h", oklch[2])

    # ── convenience ──────────────────────────────────────────────────────────

    def to_qcolor(self) -> QColor:
        return QColor(self.r, self.g, self.b)

    @staticmethod
    def from_qcolor(qc: QColor) -> "ColorData":
        return ColorData(qc.red(), qc.green(), qc.blue())

    @staticmethod
    def from_hex(hex_str: str) -> "ColorData":
        r, g, b = _hex_to_rgb(hex_str)
        return ColorData(r, g, b)

    @staticmethod
    def from_hsl(h: float, s: float, l: float) -> "ColorData":
        r01, g01, b01 = _hsl_to_rgb01(h, s, l)
        return ColorData(
            round(_clamp(r01) * 255),
            round(_clamp(g01) * 255),
            round(_clamp(b01) * 255),
        )

    # ── formatted strings ────────────────────────────────────────────────────

    def format_rgb(self) -> str:
        return f"rgb({self.r}, {self.g}, {self.b})"

    def format_hex(self) -> str:
        return self.hex

    def format_hsl(self) -> str:
        return f"hsl({self.hsl_h:.1f}, {self.hsl_s:.1f}%, {self.hsl_l:.1f}%)"

    def format_hsv(self) -> str:
        return f"hsv({self.hsv_h:.1f}, {self.hsv_s:.1f}%, {self.hsv_v:.1f}%)"

    def format_lab(self) -> str:
        return f"lab({self.lab_l:.2f}, {self.lab_a:.2f}, {self.lab_b:.2f})"

    def format_lch(self) -> str:
        return f"lch({self.lch_l:.2f}, {self.lch_c:.2f}, {self.lch_h:.1f})"

    def format_oklab(self) -> str:
        return f"oklab({self.oklab_l:.4f}, {self.oklab_a:.4f}, {self.oklab_b:.4f})"

    def format_oklch(self) -> str:
        return f"oklch({self.oklch_l:.4f}, {self.oklch_c:.4f}, {self.oklch_h:.1f})"


# ──────────────────────────────────────────────────────────────────────────────
# ColorModel  – QObject that emits signals on change
# ──────────────────────────────────────────────────────────────────────────────

class ColorModel(QObject):
    """
    Observable wrapper around ColorData.
    Emit color_changed whenever the active color changes.
    """

    color_changed = Signal(ColorData)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._color = ColorData(255, 0, 0)   # default: red

    @property
    def color(self) -> ColorData:
        return self._color

    def set_color(self, color: ColorData, *, _silent: bool = False) -> None:
        """Update the color and notify listeners unless _silent=True."""
        if (color.r, color.g, color.b) == (self._color.r, self._color.g, self._color.b):
            return
        self._color = color
        if not _silent:
            self.color_changed.emit(self._color)

    def set_from_qcolor(self, qc: QColor) -> None:
        self.set_color(ColorData.from_qcolor(qc))

    def set_from_hex(self, hex_str: str) -> None:
        try:
            self.set_color(ColorData.from_hex(hex_str))
        except ValueError:
            pass
