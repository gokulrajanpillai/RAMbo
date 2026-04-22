"""
theme.py — Colour palette, fonts and the global QSS stylesheet.

Design language: dark glass-morphism with neon accents.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    """Central colour tokens used throughout the UI."""

    # Backgrounds
    bg_primary: str = "#0a0e17"
    bg_card: str = "#111827"
    bg_card_hover: str = "#1a2234"
    bg_surface: str = "#0f1520"

    # Accent colours (neon)
    accent_cyan: str = "#00e5ff"
    accent_green: str = "#00e676"
    accent_orange: str = "#ff9100"
    accent_red: str = "#ff1744"
    accent_purple: str = "#d500f9"
    accent_blue: str = "#2979ff"

    # Text
    text_primary: str = "#e0e6ed"
    text_secondary: str = "#7a8ba0"
    text_muted: str = "#4a5568"

    # Borders / dividers
    border: str = "#1e293b"
    border_light: str = "#2d3a4f"

    # Gauge track (unfilled arc)
    gauge_track: str = "#1a2332"


PALETTE = Palette()


# ---------------------------------------------------------------------------
# Global QSS
# ---------------------------------------------------------------------------

GLOBAL_QSS = f"""
QWidget {{
    background-color: {PALETTE.bg_primary};
    color: {PALETTE.text_primary};
    font-family: 'Segoe UI', 'Inter', 'Roboto', sans-serif;
    font-size: 13px;
}}

QMainWindow {{
    background-color: {PALETTE.bg_primary};
}}

QLabel {{
    background: transparent;
    color: {PALETTE.text_primary};
}}

QLabel#title {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 2px;
}}

QLabel#section-title {{
    font-size: 14px;
    font-weight: 600;
    color: {PALETTE.text_secondary};
    padding-top: 8px;
}}

QLabel#value-label {{
    font-size: 22px;
    font-weight: 700;
    font-family: 'Consolas', 'JetBrains Mono', 'Fira Code', monospace;
}}

QLabel#unit-label {{
    font-size: 11px;
    color: {PALETTE.text_secondary};
}}

QLabel#stat-label {{
    font-size: 11px;
    color: {PALETTE.text_muted};
    font-family: 'Consolas', 'JetBrains Mono', monospace;
}}

QFrame#card {{
    background-color: {PALETTE.bg_card};
    border: 1px solid {PALETTE.border};
    border-radius: 12px;
    padding: 16px;
}}

QFrame#card:hover {{
    background-color: {PALETTE.bg_card_hover};
    border: 1px solid {PALETTE.border_light};
}}

QPushButton#server-toggle {{
    background-color: {PALETTE.bg_card};
    color: {PALETTE.accent_cyan};
    border: 1px solid {PALETTE.accent_cyan};
    border-radius: 6px;
    padding: 6px 18px;
    font-size: 12px;
    font-weight: 600;
}}

QPushButton#server-toggle:hover {{
    background-color: rgba(0, 229, 255, 0.10);
}}

QPushButton#server-toggle:checked {{
    background-color: rgba(0, 229, 255, 0.15);
    color: {PALETTE.accent_green};
    border-color: {PALETTE.accent_green};
}}

QToolTip {{
    background-color: {PALETTE.bg_card};
    color: {PALETTE.text_primary};
    border: 1px solid {PALETTE.border};
    padding: 6px 10px;
    border-radius: 6px;
    font-size: 12px;
}}
"""
