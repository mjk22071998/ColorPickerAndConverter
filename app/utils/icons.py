from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import QByteArray


# ── SVG path data (Material Design, 24×24 viewBox) ───────────────────────────
# Each value is a complete <svg> string ready for QSvgRenderer.

_ICONS: dict[str, str] = {

    "copy": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path fill="COLOR" d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2
        .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0
        16H8V7h11v14z"/>
    </svg>""",

    "zoom_in": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path fill="COLOR" d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5
        6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49
        19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14
        9.5 11.99 14 9.5 14zm.5-7H9v2H7v1h2v2h1v-2h2V9h-2V7z"/>
    </svg>""",

    "zoom_out": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path fill="COLOR" d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5
        6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49
        19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14
        9.5 11.99 14 9.5 14zM7 9h5v1H7z"/>
    </svg>""",

    "folder_open": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path fill="COLOR" d="M20 6h-8l-2-2H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2
        2 2h16c1.1 0 2-.9 2-2V8c0-1.1-.9-2-2-2zm0 12H4V8h16v10z"/>
    </svg>""",

    "eyedropper": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path fill="COLOR" d="M20.71 5.63l-2.34-2.34a1 1 0 0 0-1.41 0l-3.12 3.12
        -1.41-1.42-1.42 1.42 1.41 1.41-6.6 6.6A2 2 0 0 0 5 16v3h3a2 2 0 0 0
        1.42-.59l6.6-6.6 1.41 1.42 1.42-1.42-1.42-1.41 3.12-3.12a1 1 0 0 0
        0-1.65zM8 17H7v-1l6.59-6.59 1 1L8 17z"/>
    </svg>""",

    "check": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path fill="COLOR" d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
    </svg>""",

    "close": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path fill="COLOR" d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5
        17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
    </svg>""",
}


# ── Renderer ──────────────────────────────────────────────────────────────────

def make_icon(
    name: str,
    color: str = "#A0A0B8",
    size: int = 20,
) -> QIcon:
    """
    Return a QIcon for the named Material Design icon.

    Parameters
    ----------
    name  : key in _ICONS
    color : hex color string for the icon fill
    size  : rendered pixel size (square)
    """
    svg_template = _ICONS.get(name)
    if svg_template is None:
        raise KeyError(f"Unknown icon: {name!r}. Available: {list(_ICONS)}")

    svg_data = svg_template.replace("COLOR", color).encode("utf-8")

    renderer = QSvgRenderer(QByteArray(svg_data))

    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)

    painter = QPainter(pix)
    renderer.render(painter)
    painter.end()

    return QIcon(pix)


def make_icon_colored(name: str, size: int = 20) -> tuple[QIcon, QIcon]:
    """
    Returns (normal_icon, hover_icon) — normal is muted, hover is accent.
    Useful for tool buttons that should brighten on hover.
    """
    normal = make_icon(name, color="#6A6A88", size=size)
    hover  = make_icon(name, color="#7C5CFC", size=size)
    return normal, hover
