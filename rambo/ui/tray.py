"""
tray.py — System-tray icon with context menu.

Uses QSystemTrayIcon so the app lives in the Windows 11 notification area.
Clicking the icon toggles the dashboard; right-click shows a context menu.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QSize
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon, QWidget

from rambo import __app_name__


class TrayIcon(QSystemTrayIcon):
    """Manages the system-tray icon, tooltip, and context menu."""

    def __init__(
        self,
        icon: QIcon,
        window: QWidget,
        quit_callback,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(icon, parent)
        self._window = window
        self._quit_cb = quit_callback

        self.setToolTip(f"{__app_name__} — System Monitor")
        self.activated.connect(self._on_activated)

        self._build_menu()
        self.show()

    # ------------------------------------------------------------------

    def _build_menu(self) -> None:
        menu = QMenu()

        # Apply a dark style to the context menu
        menu.setStyleSheet(
            """
            QMenu {
                background-color: #111827;
                color: #e0e6ed;
                border: 1px solid #1e293b;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px 6px 12px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #1a2234;
            }
            QMenu::separator {
                height: 1px;
                background: #1e293b;
                margin: 4px 8px;
            }
            """
        )

        show_action = QAction("Show Dashboard", self)
        show_action.triggered.connect(self._show_window)
        menu.addAction(show_action)

        menu.addSeparator()

        quit_action = QAction("Quit RAMbo", self)
        quit_action.triggered.connect(self._quit_cb)
        menu.addAction(quit_action)

        self.setContextMenu(menu)

    # ------------------------------------------------------------------

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self._toggle_window()

    def _toggle_window(self) -> None:
        if self._window.isVisible():
            self._window.hide()
        else:
            self._show_window()

    def _show_window(self) -> None:
        self._window.showNormal()
        self._window.activateWindow()
        self._window.raise_()
