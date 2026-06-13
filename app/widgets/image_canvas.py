from __future__ import annotations
from typing import Optional

from PySide6.QtCore import QPoint, QRect, Qt, Signal
from PySide6.QtGui import (
    QColor, QCursor, QFont, QImage, QPainter, QPen, QPixmap, QPolygon,
)
from PySide6.QtWidgets import QWidget


# ── Loupe constants ───────────────────────────────────────────────────────────
LOUPE_GRID     = 11     # always 11×11 cells
LOUPE_CELL     = 16     # each cell = 16×16 display-px
LOUPE_SIZE     = LOUPE_GRID * LOUPE_CELL   # 176 px total on screen
LOUPE_OFFSET_X = 28

# Zoom: image pixels sampled per loupe cell
ZOOM_LEVELS       = [1, 2, 4, 8]
ZOOM_DEFAULT_INDEX = 1   # start at 2px/cell


def _eyedropper_cursor() -> QCursor:
    size = 32
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(QPen(QColor("#FFFFFF"), 1.5))
    p.setBrush(QColor("#7C5CFC"))
    points = [
        QPoint(6, 26), QPoint(4, 28), QPoint(6, 30), QPoint(8, 28),
        QPoint(14, 22), QPoint(20, 8), QPoint(24, 4),
        QPoint(28, 8), QPoint(24, 12), QPoint(10, 18),
    ]
    p.drawPolygon(QPolygon(points))
    p.end()
    return QCursor(pix, 4, 28)


class ImageCanvas(QWidget):
    """
    Signals
    -------
    color_picked : QColor  — emitted on left-click inside the image
    zoom_changed : int     — emitted when zoom changes (pixels-per-cell value)
    """

    color_picked = Signal(QColor)
    zoom_changed  = Signal(int)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._image: Optional[QImage] = None
        self._pixmap: Optional[QPixmap] = None
        self._cursor_pos: Optional[QPoint] = None
        self._loupe_color: Optional[QColor] = None
        self._zoom_idx: int = ZOOM_DEFAULT_INDEX

        self.setMouseTracking(True)
        self.setMinimumSize(300, 200)
        self._dropper_cursor = _eyedropper_cursor()

    # ── Public API ────────────────────────────────────────────────────────────

    def load_image(self, path: str) -> bool:
        img = QImage(path)
        if img.isNull():
            return False
        self._image = img
        self._scale_pixmap()
        self.update()
        return True

    def has_image(self) -> bool:
        return self._image is not None

    @property
    def zoom(self) -> int:
        return ZOOM_LEVELS[self._zoom_idx]

    def set_zoom_index(self, idx: int) -> None:
        idx = max(0, min(idx, len(ZOOM_LEVELS) - 1))
        if idx != self._zoom_idx:
            self._zoom_idx = idx
            self.zoom_changed.emit(self.zoom)
            self.update()

    def zoom_in(self) -> None:
        """Fewer pixels per cell → finer precision."""
        self.set_zoom_index(self._zoom_idx - 1)

    def zoom_out(self) -> None:
        """More pixels per cell → wider context."""
        self.set_zoom_index(self._zoom_idx + 1)

    # ── Resize ────────────────────────────────────────────────────────────────

    def resizeEvent(self, event):
        self._scale_pixmap()
        super().resizeEvent(event)

    def _scale_pixmap(self) -> None:
        if self._image is None:
            return
        self._pixmap = QPixmap.fromImage(self._image).scaled(
            self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation,
        )

    # ── Coordinate helpers ────────────────────────────────────────────────────

    def _image_rect(self) -> QRect:
        if self._pixmap is None:
            return QRect()
        x = (self.width()  - self._pixmap.width())  // 2
        y = (self.height() - self._pixmap.height()) // 2
        return QRect(x, y, self._pixmap.width(), self._pixmap.height())

    def _widget_to_image(self, wp: QPoint) -> Optional[QPoint]:
        if self._image is None or self._pixmap is None:
            return None
        r = self._image_rect()
        if not r.contains(wp):
            return None
        fx = (wp.x() - r.x()) / r.width()
        fy = (wp.y() - r.y()) / r.height()
        ix = max(0, min(int(fx * self._image.width()),  self._image.width()  - 1))
        iy = max(0, min(int(fy * self._image.height()), self._image.height() - 1))
        return QPoint(ix, iy)

    def _pixel_color(self, img_pt: QPoint) -> QColor:
        return QColor(self._image.pixel(img_pt.x(), img_pt.y()))

    # ── Mouse events ──────────────────────────────────────────────────────────

    def enterEvent(self, event):
        if self._image is not None:
            self.setCursor(self._dropper_cursor)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.unsetCursor()
        self._cursor_pos = None
        self._loupe_color = None
        self.update()
        super().leaveEvent(event)

    def mouseMoveEvent(self, event):
        self._cursor_pos = event.position().toPoint()
        if self._image is not None:
            img_pt = self._widget_to_image(self._cursor_pos)
            self._loupe_color = self._pixel_color(img_pt) if img_pt else None
        self.update()
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._image is not None:
            img_pt = self._widget_to_image(event.position().toPoint())
            if img_pt:
                self.color_picked.emit(self._pixel_color(img_pt))
        super().mousePressEvent(event)

    def wheelEvent(self, event):
        """Scroll wheel adjusts loupe zoom."""
        if self._image is not None:
            if event.angleDelta().y() > 0:
                self.zoom_in()
            else:
                self.zoom_out()
        super().wheelEvent(event)

    # ── Painting ──────────────────────────────────────────────────────────────

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.fillRect(self.rect(), QColor("#0E0E12"))

        if self._pixmap is None:
            self._draw_placeholder(p)
            p.end()
            return

        p.drawPixmap(self._image_rect(), self._pixmap)

        if self._cursor_pos and self._image:
            img_pt = self._widget_to_image(self._cursor_pos)
            if img_pt:
                self._draw_loupe(p, self._cursor_pos, img_pt)

        p.end()

    def _draw_placeholder(self, p: QPainter) -> None:
        p.setPen(QColor("#2C2C3A"))
        p.setFont(QFont("Segoe UI", 12))
        p.drawText(self.rect(), Qt.AlignCenter,
                   "Drop an image here\nor click  Open Image")

    def _draw_loupe(self, p: QPainter, wp: QPoint, img_pt: QPoint) -> None:
        zoom = self.zoom
        half = LOUPE_GRID // 2

        # Position loupe; flip to left if near right edge
        lx = wp.x() + LOUPE_OFFSET_X
        ly = wp.y() - LOUPE_SIZE // 2
        if lx + LOUPE_SIZE > self.width() - 4:
            lx = wp.x() - LOUPE_OFFSET_X - LOUPE_SIZE
        ly = max(4, min(ly, self.height() - LOUPE_SIZE - 24))

        # Draw cells
        for dy in range(-half, half + 1):
            for dx in range(-half, half + 1):
                px = max(0, min(img_pt.x() + dx * zoom, self._image.width()  - 1))
                py = max(0, min(img_pt.y() + dy * zoom, self._image.height() - 1))
                color = QColor(self._image.pixel(px, py))
                cx = lx + (dx + half) * LOUPE_CELL
                cy = ly + (dy + half) * LOUPE_CELL
                p.fillRect(QRect(cx, cy, LOUPE_CELL, LOUPE_CELL), color)
                p.setPen(QPen(QColor(0, 0, 0, 50), 0.5))
                p.drawRect(QRect(cx, cy, LOUPE_CELL, LOUPE_CELL))

        # Centre crosshair
        cx = lx + half * LOUPE_CELL
        cy = ly + half * LOUPE_CELL
        p.setPen(QPen(QColor("#FFFFFF"), 1.5))
        p.setBrush(Qt.NoBrush)
        p.drawRect(QRect(cx, cy, LOUPE_CELL, LOUPE_CELL))

        # Outer loupe border
        p.setPen(QPen(QColor("#7C5CFC"), 1.5))
        p.drawRect(QRect(lx, ly, LOUPE_SIZE, LOUPE_SIZE))

        # Colour strip + hex beneath loupe
        if self._loupe_color:
            strip = QRect(lx, ly + LOUPE_SIZE + 4, LOUPE_SIZE, 18)
            p.fillRect(strip, self._loupe_color)
            p.setPen(QPen(QColor("#7C5CFC"), 1))
            p.drawRect(strip)
            p.setPen(QColor("#FFFFFF"))
            p.setFont(QFont("Consolas", 8))
            p.drawText(strip, Qt.AlignCenter, self._loupe_color.name().upper())

        # Zoom badge top-right corner of loupe
        badge = QRect(lx + LOUPE_SIZE - 32, ly, 32, 16)
        p.fillRect(badge, QColor(0, 0, 0, 180))
        p.setPen(QColor("#7C5CFC"))
        p.setFont(QFont("Consolas", 8))
        p.drawText(badge, Qt.AlignCenter, f"{zoom}px")
