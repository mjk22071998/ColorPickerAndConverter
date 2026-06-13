"""
Global Qt Stylesheet
---------------------
Dark-studio theme built for a color tool:
  - Near-black background so sampled colors pop visually.
  - Accent: a vivid indigo-violet that reads as 'precise / technical'.
  - Monospace body for color-code text fields.
  - Hairline borders instead of heavy chrome.
"""

# Palette tokens
BG_BASE     = "#0E0E12"   # deepest background
BG_SURFACE  = "#16161C"   # card / panel surfaces
BG_RAISED   = "#1E1E28"   # slightly lifted elements
BORDER      = "#2C2C3A"   # hairline border
ACCENT      = "#7C5CFC"   # indigo-violet
ACCENT_DIM  = "#3D2D9E"   # dimmer accent for hover states
TEXT_PRI    = "#E8E8F0"   # primary text
TEXT_SEC    = "#8888A0"   # secondary / label text
TEXT_MONO   = "#C5F5CA"   # green tint for code values (terminal feel)
DANGER      = "#FF5566"

GLOBAL_STYLESHEET = f"""
/* ── Base ──────────────────────────────────────────────────────────── */
QWidget {{
    background-color: {BG_BASE};
    color: {TEXT_PRI};
    font-family: "Segoe UI", "SF Pro Display", "Helvetica Neue", sans-serif;
    font-size: 13px;
}}

/* ── Main Window ────────────────────────────────────────────────────── */
QMainWindow {{
    background-color: {BG_BASE};
}}

/* ── Tab Bar ────────────────────────────────────────────────────────── */
QTabWidget::pane {{
    border: 1px solid {BORDER};
    border-radius: 6px;
    background: {BG_SURFACE};
    top: -1px;
}}

QTabBar::tab {{
    background: {BG_BASE};
    color: {TEXT_SEC};
    padding: 10px 28px;
    border: 1px solid transparent;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: 500;
    letter-spacing: 0.4px;
}}

QTabBar::tab:selected {{
    background: {BG_SURFACE};
    color: {TEXT_PRI};
    border-color: {BORDER};
}}

QTabBar::tab:hover:!selected {{
    background: {BG_RAISED};
    color: {TEXT_PRI};
}}

/* ── Scroll Area ────────────────────────────────────────────────────── */
QScrollArea {{
    border: none;
    background: transparent;
}}

QScrollBar:vertical {{
    background: {BG_BASE};
    width: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 4px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background: {TEXT_SEC};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

/* ── Push Buttons ───────────────────────────────────────────────────── */
QPushButton {{
    background-color: {BG_RAISED};
    color: {TEXT_PRI};
    border: 1px solid {BORDER};
    border-radius: 5px;
    padding: 7px 16px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: {ACCENT_DIM};
    border-color: {ACCENT};
}}

QPushButton:pressed {{
    background-color: {ACCENT};
}}

QPushButton#accent_btn {{
    background-color: {ACCENT};
    border-color: {ACCENT};
    color: #FFFFFF;
}}

QPushButton#accent_btn:hover {{
    background-color: #8D70FF;
}}

/* ── Icon / Tool Buttons ────────────────────────────────────────────── */
QToolButton {{
    background: transparent;
    border: 1px solid transparent;
    border-radius: 4px;
    padding: 4px;
    color: {TEXT_SEC};
}}

QToolButton:hover {{
    background: {BG_RAISED};
    border-color: {BORDER};
    color: {TEXT_PRI};
}}

QToolButton:pressed {{
    background: {ACCENT_DIM};
}}

/* ── Line Edits ─────────────────────────────────────────────────────── */
QLineEdit {{
    background-color: {BG_BASE};
    color: {TEXT_MONO};
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 5px 8px;
    font-family: "Cascadia Code", "Fira Code", "Consolas", monospace;
    font-size: 12px;
    selection-background-color: {ACCENT};
}}

QLineEdit:focus {{
    border-color: {ACCENT};
}}

QLineEdit:read-only {{
    color: {TEXT_SEC};
}}

/* ── Labels ─────────────────────────────────────────────────────────── */
QLabel#space_label {{
    color: {TEXT_SEC};
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
}}

QLabel#color_value_label {{
    color: {TEXT_MONO};
    font-family: "Cascadia Code", "Fira Code", "Consolas", monospace;
    font-size: 12px;
}}

/* ── Color Swatch ───────────────────────────────────────────────────── */
QFrame#color_swatch {{
    border-radius: 4px;
    border: 1px solid rgba(255,255,255,0.08);
    min-width: 28px;
    min-height: 28px;
    max-width: 28px;
    max-height: 28px;
}}

/* ── Color Card (each space card) ───────────────────────────────────── */
QFrame#color_card {{
    background-color: {BG_RAISED};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 2px;
}}

QFrame#color_card:hover {{
    border-color: {ACCENT};
}}

/* ── Section panels ─────────────────────────────────────────────────── */
QFrame#panel {{
    background-color: {BG_SURFACE};
    border: 1px solid {BORDER};
    border-radius: 8px;
}}

/* ── Splitter ───────────────────────────────────────────────────────── */
QSplitter::handle {{
    background: {BORDER};
    height: 2px;
}}

/* ── ToolTip ────────────────────────────────────────────────────────── */
QToolTip {{
    background-color: {BG_RAISED};
    color: {TEXT_PRI};
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}}

/* ── Status Bar ─────────────────────────────────────────────────────── */
QStatusBar {{
    background: {BG_BASE};
    color: {TEXT_SEC};
    border-top: 1px solid {BORDER};
    font-size: 12px;
}}
"""

# Export tokens for use in Python code
ACCENT_COLOR = ACCENT
BG_SURFACE_COLOR = BG_SURFACE
BG_RAISED_COLOR = BG_RAISED
BORDER_COLOR = BORDER
TEXT_SEC_COLOR = TEXT_SEC
