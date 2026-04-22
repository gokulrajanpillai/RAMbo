"""
app.py — Application entry point.

Wires together the stats collector, Qt GUI, system tray, and the
optional HTTP API server.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys

from PyQt6.QtCore import QSize
from PyQt6.QtGui import QIcon, QPixmap, QColor, QPainter, QFont
from PyQt6.QtWidgets import QApplication

from rambo import __app_name__, __version__
from rambo.stats_collector import StatsCollector
from rambo.server import StatsServer
from rambo.ui.main_window import MainWindow
from rambo.ui.tray import TrayIcon
from rambo.ui.theme import GLOBAL_QSS, PALETTE

logger = logging.getLogger(__name__)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="rambo",
        description=f"{__app_name__} — Lightweight Windows 11 system monitor",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        default=False,
        help="Start the HTTP API server on launch (port 7007)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=7007,
        help="Port for the HTTP API server (default: 7007)",
    )
    parser.add_argument(
        "--no-tray",
        action="store_true",
        default=False,
        help="Show the window immediately without minimising to tray",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        default=False,
        help="Enable debug logging",
    )
    return parser.parse_args()


def _create_fallback_icon() -> QIcon:
    """Generate a simple in-memory tray icon (cyan 'R' on dark circle)."""
    size = 64
    pixmap = QPixmap(QSize(size, size))
    pixmap.fill(QColor("transparent"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # Dark circle
    painter.setBrush(QColor(PALETTE.bg_card))
    painter.setPen(QColor(PALETTE.accent_cyan))
    painter.drawEllipse(2, 2, size - 4, size - 4)

    # Letter
    painter.setPen(QColor(PALETTE.accent_cyan))
    font = QFont("Consolas", 30, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), 0x0084, "R")  # AlignCenter

    painter.end()
    return QIcon(pixmap)


def _load_icon() -> QIcon:
    """Try to load the bundled .ico, fall back to a generated icon."""
    icon_path = os.path.join(os.path.dirname(__file__), "resources", "icon.ico")
    if os.path.isfile(icon_path):
        return QIcon(icon_path)
    return _create_fallback_icon()


def main() -> None:
    """Application entry point."""
    args = _parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s  %(name)-24s  %(levelname)-8s  %(message)s",
        datefmt="%H:%M:%S",
    )

    # --- Qt application ---
    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version__)
    app.setQuitOnLastWindowClosed(False)  # keep running in tray
    app.setStyleSheet(GLOBAL_QSS)

    # --- Core services ---
    collector = StatsCollector()
    server = StatsServer(collector, port=args.port)

    def toggle_server(enabled: bool) -> None:
        try:
            if enabled:
                server.start()
            else:
                server.stop()
        except Exception as exc:
            logger.error("Server toggle failed: %s", exc)
            window.set_server_state(False)

    # --- Window ---
    window = MainWindow(collector, server_toggle_callback=toggle_server)
    icon = _load_icon()
    window.setWindowIcon(icon)

    # --- System tray ---
    def quit_app() -> None:
        server.stop()
        app.quit()

    tray = TrayIcon(icon, window, quit_callback=quit_app)

    # --- Auto-start server if requested ---
    if args.serve:
        try:
            server.start()
            window.set_server_state(True)
        except Exception:
            logger.exception("Failed to auto-start API server")

    # --- Show window or start minimised ---
    if args.no_tray:
        window.show()
    else:
        window.show()  # Show on first launch; user can close to tray

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
