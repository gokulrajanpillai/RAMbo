"""
widgets.py — Custom-painted gauge and stat card widgets.

The main star is *ArcGauge*: a circular progress ring with a neon glow,
animated value transitions, and a large central readout.
"""

from __future__ import annotations

import math
from typing import Optional

from PyQt6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    pyqtProperty,
)
from PyQt6.QtGui import (
    QColor,
    QConicalGradient,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
)
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from rambo.ui.theme import PALETTE


# ===================================================================
# ArcGauge — animated circular progress indicator
# ===================================================================

class ArcGauge(QWidget):
    """Circular neon-arc gauge with glow effect and animated transitions."""

    _ARC_WIDTH = 10       # thickness of the progress arc
    _TRACK_WIDTH = 10     # thickness of the background track
    _GLOW_EXTRA = 6       # extra pixels for the glow halo
    _START_ANGLE = 225     # degrees (Qt uses 1/16ths internally)
    _SPAN_ANGLE = 270      # total sweep of the arc

    def __init__(
        self,
        label: str = "",
        unit: str = "%",
        accent: str = PALETTE.accent_cyan,
        min_val: float = 0,
        max_val: float = 100,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self._label = label
        self._unit = unit
        self._accent = QColor(accent)
        self._min = min_val
        self._max = max_val
        self._display_value: float = 0.0   # animated current value
        self._target_value: float = 0.0

        self.setMinimumSize(QSize(140, 140))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Animation
        self._anim = QPropertyAnimation(self, b"displayValue")
        self._anim.setDuration(400)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    # --- Qt property for animation ---
    def _get_display_value(self) -> float:
        return self._display_value

    def _set_display_value(self, v: float) -> None:
        self._display_value = v
        self.update()

    displayValue = pyqtProperty(float, _get_display_value, _set_display_value)

    # --- Public API ---

    def set_value(self, value: float) -> None:
        """Animate to a new value."""
        clamped = max(self._min, min(value, self._max))
        if clamped == self._target_value:
            return
        self._target_value = clamped
        self._anim.stop()
        self._anim.setStartValue(self._display_value)
        self._anim.setEndValue(clamped)
        self._anim.start()

    def set_accent(self, color: str) -> None:
        self._accent = QColor(color)
        self.update()

    # --- Painting ---

    def paintEvent(self, _event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height())
        margin = self._ARC_WIDTH + self._GLOW_EXTRA + 4
        rect = QRectF(
            (self.width() - side) / 2 + margin,
            (self.height() - side) / 2 + margin,
            side - 2 * margin,
            side - 2 * margin,
        )

        # --- background track ---
        track_pen = QPen(QColor(PALETTE.gauge_track), self._TRACK_WIDTH)
        track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(track_pen)
        painter.drawArc(
            rect,
            int(self._START_ANGLE * 16),
            int(-self._SPAN_ANGLE * 16),
        )

        # --- progress arc ---
        ratio = (
            (self._display_value - self._min) / (self._max - self._min)
            if (self._max - self._min) != 0
            else 0
        )
        sweep = -self._SPAN_ANGLE * ratio

        # Glow layer
        glow_color = QColor(self._accent)
        glow_color.setAlpha(50)
        glow_pen = QPen(glow_color, self._ARC_WIDTH + self._GLOW_EXTRA)
        glow_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(glow_pen)
        painter.drawArc(rect, int(self._START_ANGLE * 16), int(sweep * 16))

        # Main arc
        arc_pen = QPen(self._accent, self._ARC_WIDTH)
        arc_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(arc_pen)
        painter.drawArc(rect, int(self._START_ANGLE * 16), int(sweep * 16))

        # --- central text ---
        painter.setPen(Qt.PenStyle.NoPen)

        # Value
        value_font = QFont("Consolas", max(side // 7, 12), QFont.Weight.Bold)
        painter.setFont(value_font)
        painter.setPen(QColor(PALETTE.text_primary))
        val_text = f"{self._display_value:.1f}"
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, val_text)

        # Unit (below value)
        unit_font = QFont("Segoe UI", max(side // 14, 8))
        painter.setFont(unit_font)
        painter.setPen(QColor(PALETTE.text_secondary))
        unit_rect = QRectF(rect.x(), rect.y() + side * 0.2, rect.width(), rect.height())
        painter.drawText(unit_rect, Qt.AlignmentFlag.AlignCenter, self._unit)

        # Label (above value)
        label_font = QFont("Segoe UI", max(side // 16, 7), QFont.Weight.DemiBold)
        painter.setFont(label_font)
        painter.setPen(QColor(PALETTE.text_muted))
        lbl_rect = QRectF(rect.x(), rect.y() - side * 0.22, rect.width(), rect.height())
        painter.drawText(lbl_rect, Qt.AlignmentFlag.AlignCenter, self._label.upper())

        painter.end()


# ===================================================================
# StatCard — labelled key-value pair in a rounded card
# ===================================================================

class StatCard(QFrame):
    """Small information card: icon-colour dot + label + value."""

    def __init__(
        self,
        label: str,
        value: str = "—",
        accent: str = PALETTE.accent_cyan,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self._accent = accent

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)

        # Colour dot
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {accent}; font-size: 10px;")
        dot.setFixedWidth(14)
        layout.addWidget(dot)

        # Text column
        text_col = QVBoxLayout()
        text_col.setSpacing(1)

        self._label = QLabel(label.upper())
        self._label.setObjectName("stat-label")
        text_col.addWidget(self._label)

        self._value_label = QLabel(value)
        self._value_label.setObjectName("value-label")
        self._value_label.setStyleSheet(f"color: {accent}; font-size: 16px;")
        text_col.addWidget(self._value_label)

        layout.addLayout(text_col)
        layout.addStretch()

    def set_value(self, text: str) -> None:
        self._value_label.setText(text)


# ===================================================================
# DiskBar — horizontal capacity bar for drives
# ===================================================================

class DiskBar(QFrame):
    """Horizontal bar showing drive usage with label and percentage."""

    def __init__(
        self,
        mount: str = "",
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self._percent = 0.0
        self._mount = mount

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(6)

        # Header row
        header = QHBoxLayout()
        self._lbl_mount = QLabel(mount)
        self._lbl_mount.setObjectName("stat-label")
        header.addWidget(self._lbl_mount)
        header.addStretch()
        self._lbl_detail = QLabel("")
        self._lbl_detail.setObjectName("stat-label")
        header.addWidget(self._lbl_detail)
        layout.addLayout(header)

        # The bar itself is painted in paintEvent via a child widget
        self._bar = _BarWidget(self)
        self._bar.setFixedHeight(8)
        layout.addWidget(self._bar)

    def set_data(self, percent: float, used_gb: float, total_gb: float) -> None:
        self._percent = percent
        self._bar.set_percent(percent)
        self._lbl_detail.setText(f"{used_gb:.1f} / {total_gb:.1f} GB  ({percent:.0f}%)")


class _BarWidget(QWidget):
    """Tiny custom-painted horizontal bar."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._percent = 0.0

    def set_percent(self, p: float) -> None:
        self._percent = p
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        r = h / 2

        # Track
        painter.setBrush(QColor(PALETTE.gauge_track))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(QRectF(0, 0, w, h), r, r)

        # Fill
        fill_w = max(w * self._percent / 100.0, h)
        color = (
            PALETTE.accent_green
            if self._percent < 70
            else PALETTE.accent_orange if self._percent < 90 else PALETTE.accent_red
        )
        painter.setBrush(QColor(color))
        painter.drawRoundedRect(QRectF(0, 0, fill_w, h), r, r)

        painter.end()
