"""
main_window.py — The main dashboard window for RAMbo.

Assembles gauge widgets, stat cards, and disk bars into a cohesive
dark-themed dashboard that refreshes every second.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from rambo import __app_name__, __version__
from rambo.stats_collector import StatsCollector, SystemSnapshot
from rambo.ui.theme import PALETTE
from rambo.ui.widgets import ArcGauge, DiskBar, StatCard


class MainWindow(QMainWindow):
    """Primary RAMbo dashboard window."""

    _REFRESH_MS = 1_000  # 1-second polling

    def __init__(
        self,
        collector: StatsCollector,
        server_toggle_callback=None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self._collector = collector
        self._server_toggle_cb = server_toggle_callback

        self.setWindowTitle(f"{__app_name__} v{__version__}")
        self.setMinimumSize(680, 560)
        self.resize(720, 620)

        # Remove the default title bar frame for a cleaner look
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowCloseButtonHint
            | Qt.WindowType.WindowMinimizeButtonHint
        )

        self._build_ui()

        # Periodic refresh
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(self._REFRESH_MS)

        # Initial data
        self._refresh()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        # --- Header ---
        header = QHBoxLayout()
        title = QLabel(__app_name__)
        title.setObjectName("title")
        title.setStyleSheet(f"color: {PALETTE.accent_cyan};")
        header.addWidget(title)

        ver = QLabel(f"v{__version__}")
        ver.setStyleSheet(f"color: {PALETTE.text_muted}; font-size: 11px; padding-top: 6px;")
        header.addWidget(ver)
        header.addStretch()

        # Server toggle button
        self._server_btn = QPushButton("API Server: OFF")
        self._server_btn.setObjectName("server-toggle")
        self._server_btn.setCheckable(True)
        self._server_btn.clicked.connect(self._on_server_toggle)
        header.addWidget(self._server_btn)

        root.addLayout(header)

        # --- Separator ---
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {PALETTE.border};")
        root.addWidget(sep)

        # --- Scrollable content ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; }")

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        self._content_layout = QVBoxLayout(content)
        self._content_layout.setContentsMargins(0, 0, 0, 0)
        self._content_layout.setSpacing(16)

        self._build_gauges()
        self._build_stat_cards()
        self._build_disk_section()
        self._build_network_section()
        self._build_system_info()

        self._content_layout.addStretch()
        scroll.setWidget(content)
        root.addWidget(scroll)

    def _build_gauges(self) -> None:
        """Three primary gauges: CPU, RAM, Temperature."""
        row = QHBoxLayout()
        row.setSpacing(16)

        self._gauge_cpu = ArcGauge(label="CPU", unit="%", accent=PALETTE.accent_cyan)
        self._gauge_ram = ArcGauge(label="RAM", unit="%", accent=PALETTE.accent_green)
        self._gauge_temp = ArcGauge(
            label="TEMP", unit="°C", accent=PALETTE.accent_orange, max_val=110,
        )

        for g in (self._gauge_cpu, self._gauge_ram, self._gauge_temp):
            g.setMinimumSize(160, 160)
            row.addWidget(g)

        self._content_layout.addLayout(row)

    def _build_stat_cards(self) -> None:
        """Quick-glance stat cards below the gauges."""
        section = QLabel("Performance")
        section.setObjectName("section-title")
        self._content_layout.addWidget(section)

        grid = QGridLayout()
        grid.setSpacing(10)

        self._card_cpu_freq = StatCard("CPU Freq", accent=PALETTE.accent_cyan)
        self._card_cores = StatCard("Cores", accent=PALETTE.accent_blue)
        self._card_ram_used = StatCard("RAM Used", accent=PALETTE.accent_green)
        self._card_ram_avail = StatCard("RAM Free", accent=PALETTE.accent_purple)

        grid.addWidget(self._card_cpu_freq, 0, 0)
        grid.addWidget(self._card_cores, 0, 1)
        grid.addWidget(self._card_ram_used, 1, 0)
        grid.addWidget(self._card_ram_avail, 1, 1)

        self._content_layout.addLayout(grid)

    def _build_disk_section(self) -> None:
        section = QLabel("Storage")
        section.setObjectName("section-title")
        self._content_layout.addWidget(section)

        self._disk_container = QVBoxLayout()
        self._disk_container.setSpacing(8)
        self._disk_bars: dict[str, DiskBar] = {}
        self._content_layout.addLayout(self._disk_container)

    def _build_network_section(self) -> None:
        section = QLabel("Network")
        section.setObjectName("section-title")
        self._content_layout.addWidget(section)

        row = QHBoxLayout()
        row.setSpacing(10)
        self._card_upload = StatCard("Upload", accent=PALETTE.accent_cyan)
        self._card_download = StatCard("Download", accent=PALETTE.accent_green)
        row.addWidget(self._card_upload)
        row.addWidget(self._card_download)
        self._content_layout.addLayout(row)

    def _build_system_info(self) -> None:
        section = QLabel("System")
        section.setObjectName("section-title")
        self._content_layout.addWidget(section)

        row = QHBoxLayout()
        row.setSpacing(10)
        self._card_host = StatCard("Hostname", accent=PALETTE.text_secondary)
        self._card_uptime = StatCard("Uptime", accent=PALETTE.text_secondary)
        row.addWidget(self._card_host)
        row.addWidget(self._card_uptime)
        self._content_layout.addLayout(row)

    # ------------------------------------------------------------------
    # Data refresh
    # ------------------------------------------------------------------

    def _refresh(self) -> None:
        snap: SystemSnapshot = self._collector.snapshot()

        # Gauges
        self._gauge_cpu.set_value(snap.cpu.usage_percent)
        self._gauge_ram.set_value(snap.memory.usage_percent)
        if snap.cpu.temperature_c is not None:
            self._gauge_temp.set_value(snap.cpu.temperature_c)
        else:
            self._gauge_temp.set_value(0)
            # Show N/A in the label area — handled via tooltip
            self._gauge_temp.setToolTip("Temperature sensor not available")

        # Stat cards
        self._card_cpu_freq.set_value(f"{snap.cpu.frequency_mhz:.0f} MHz")
        self._card_cores.set_value(
            f"{snap.cpu.core_count_physical}P / {snap.cpu.core_count_logical}L"
        )
        self._card_ram_used.set_value(f"{snap.memory.used_gb:.1f} GB")
        self._card_ram_avail.set_value(f"{snap.memory.available_gb:.1f} GB")

        # Disks
        current_mounts = set()
        for d in snap.disks:
            current_mounts.add(d.mount)
            if d.mount not in self._disk_bars:
                bar = DiskBar(mount=d.mount)
                self._disk_bars[d.mount] = bar
                self._disk_container.addWidget(bar)
            self._disk_bars[d.mount].set_data(d.usage_percent, d.used_gb, d.total_gb)

        # Remove stale disks
        for mount in list(self._disk_bars):
            if mount not in current_mounts:
                bar = self._disk_bars.pop(mount)
                self._disk_container.removeWidget(bar)
                bar.deleteLater()

        # Network
        self._card_upload.set_value(f"{snap.network.upload_speed_kbps:.1f} KB/s")
        self._card_download.set_value(f"{snap.network.download_speed_kbps:.1f} KB/s")

        # System
        self._card_host.set_value(snap.hostname)
        self._card_uptime.set_value(self._format_uptime(snap.uptime_seconds))

    # ------------------------------------------------------------------
    # Server toggle
    # ------------------------------------------------------------------

    def _on_server_toggle(self, checked: bool) -> None:
        if self._server_toggle_cb:
            self._server_toggle_cb(checked)
        self._server_btn.setText(f"API Server: {'ON :7007' if checked else 'OFF'}")
        if checked:
            self._server_btn.setStyleSheet(
                f"color: {PALETTE.accent_green}; border-color: {PALETTE.accent_green};"
            )
        else:
            self._server_btn.setStyleSheet("")

    def set_server_state(self, running: bool) -> None:
        """Programmatically update button state (e.g. on startup)."""
        self._server_btn.setChecked(running)
        self._on_server_toggle(running)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _format_uptime(seconds: float) -> str:
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        d, h = divmod(h, 24)
        parts = []
        if d:
            parts.append(f"{d}d")
        parts.append(f"{h}h {m:02d}m")
        return " ".join(parts)

    # ------------------------------------------------------------------
    # Override close to hide to tray instead of quitting
    # ------------------------------------------------------------------

    def closeEvent(self, event) -> None:  # noqa: N802
        """Minimise to tray instead of exiting."""
        event.ignore()
        self.hide()
