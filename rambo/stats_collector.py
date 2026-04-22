"""
stats_collector.py — Gathers real-time system performance metrics.

Uses *psutil* for CPU / RAM / disk and falls back gracefully when
hardware-specific sensors (e.g. CPU temperature) are unavailable.
"""

from __future__ import annotations

import platform
import time
from dataclasses import dataclass, field
from typing import Optional

import psutil


# ---------------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------------

@dataclass
class CpuStats:
    usage_percent: float = 0.0
    frequency_mhz: float = 0.0
    core_count_logical: int = 0
    core_count_physical: int = 0
    temperature_c: Optional[float] = None


@dataclass
class MemoryStats:
    total_gb: float = 0.0
    used_gb: float = 0.0
    available_gb: float = 0.0
    usage_percent: float = 0.0


@dataclass
class DiskStats:
    mount: str = ""
    label: str = ""
    total_gb: float = 0.0
    used_gb: float = 0.0
    free_gb: float = 0.0
    usage_percent: float = 0.0


@dataclass
class NetworkStats:
    bytes_sent: int = 0
    bytes_recv: int = 0
    upload_speed_kbps: float = 0.0
    download_speed_kbps: float = 0.0


@dataclass
class SystemSnapshot:
    """Complete point-in-time snapshot of all tracked metrics."""
    cpu: CpuStats = field(default_factory=CpuStats)
    memory: MemoryStats = field(default_factory=MemoryStats)
    disks: list[DiskStats] = field(default_factory=list)
    network: NetworkStats = field(default_factory=NetworkStats)
    uptime_seconds: float = 0.0
    hostname: str = ""
    os_version: str = ""
    timestamp: float = 0.0

    # --- Serialisation (used by the HTTP API) ---
    def to_dict(self) -> dict:
        return {
            "cpu": {
                "usage_percent": round(self.cpu.usage_percent, 1),
                "frequency_mhz": round(self.cpu.frequency_mhz, 1),
                "cores_logical": self.cpu.core_count_logical,
                "cores_physical": self.cpu.core_count_physical,
                "temperature_c": (
                    round(self.cpu.temperature_c, 1)
                    if self.cpu.temperature_c is not None
                    else None
                ),
            },
            "memory": {
                "total_gb": round(self.memory.total_gb, 2),
                "used_gb": round(self.memory.used_gb, 2),
                "available_gb": round(self.memory.available_gb, 2),
                "usage_percent": round(self.memory.usage_percent, 1),
            },
            "disks": [
                {
                    "mount": d.mount,
                    "label": d.label,
                    "total_gb": round(d.total_gb, 2),
                    "used_gb": round(d.used_gb, 2),
                    "free_gb": round(d.free_gb, 2),
                    "usage_percent": round(d.usage_percent, 1),
                }
                for d in self.disks
            ],
            "network": {
                "bytes_sent": self.network.bytes_sent,
                "bytes_recv": self.network.bytes_recv,
                "upload_speed_kbps": round(self.network.upload_speed_kbps, 1),
                "download_speed_kbps": round(self.network.download_speed_kbps, 1),
            },
            "uptime_seconds": round(self.uptime_seconds, 0),
            "hostname": self.hostname,
            "os_version": self.os_version,
            "timestamp": self.timestamp,
        }


# ---------------------------------------------------------------------------
# Collector
# ---------------------------------------------------------------------------

_BYTES_PER_GB = 1 << 30


class StatsCollector:
    """Stateful collector that tracks deltas (network speed) between polls."""

    def __init__(self) -> None:
        self._prev_net: Optional[psutil._common.snetio] = None
        self._prev_time: Optional[float] = None

    # ----- public API -----

    def snapshot(self) -> SystemSnapshot:
        """Return a fresh *SystemSnapshot*."""
        now = time.time()
        snap = SystemSnapshot(timestamp=now)

        snap.cpu = self._collect_cpu()
        snap.memory = self._collect_memory()
        snap.disks = self._collect_disks()
        snap.network = self._collect_network(now)
        snap.uptime_seconds = now - psutil.boot_time()
        snap.hostname = platform.node()
        snap.os_version = f"{platform.system()} {platform.release()}"

        return snap

    # ----- private helpers -----

    @staticmethod
    def _collect_cpu() -> CpuStats:
        freq = psutil.cpu_freq()
        stats = CpuStats(
            usage_percent=psutil.cpu_percent(interval=0),
            frequency_mhz=freq.current if freq else 0.0,
            core_count_logical=psutil.cpu_count(logical=True) or 0,
            core_count_physical=psutil.cpu_count(logical=False) or 0,
            temperature_c=StatsCollector._read_cpu_temperature(),
        )
        return stats

    @staticmethod
    def _collect_memory() -> MemoryStats:
        vm = psutil.virtual_memory()
        return MemoryStats(
            total_gb=vm.total / _BYTES_PER_GB,
            used_gb=vm.used / _BYTES_PER_GB,
            available_gb=vm.available / _BYTES_PER_GB,
            usage_percent=vm.percent,
        )

    @staticmethod
    def _collect_disks() -> list[DiskStats]:
        disks: list[DiskStats] = []
        for part in psutil.disk_partitions(all=False):
            # Skip optical / network drives
            if "cdrom" in part.opts or part.fstype == "":
                continue
            try:
                usage = psutil.disk_usage(part.mountpoint)
            except PermissionError:
                continue
            disks.append(
                DiskStats(
                    mount=part.mountpoint,
                    label=part.device,
                    total_gb=usage.total / _BYTES_PER_GB,
                    used_gb=usage.used / _BYTES_PER_GB,
                    free_gb=usage.free / _BYTES_PER_GB,
                    usage_percent=usage.percent,
                )
            )
        return disks

    def _collect_network(self, now: float) -> NetworkStats:
        counters = psutil.net_io_counters()
        ns = NetworkStats(
            bytes_sent=counters.bytes_sent,
            bytes_recv=counters.bytes_recv,
        )
        if self._prev_net is not None and self._prev_time is not None:
            dt = max(now - self._prev_time, 0.001)
            ns.upload_speed_kbps = (
                (counters.bytes_sent - self._prev_net.bytes_sent) / dt / 1024
            )
            ns.download_speed_kbps = (
                (counters.bytes_recv - self._prev_net.bytes_recv) / dt / 1024
            )
        self._prev_net = counters
        self._prev_time = now
        return ns

    # ----- CPU temperature (best-effort) -----

    @staticmethod
    def _read_cpu_temperature() -> Optional[float]:
        """Try psutil sensors first, then WMI on Windows."""
        # 1. psutil.sensors_temperatures (Linux / some Windows builds)
        if hasattr(psutil, "sensors_temperatures"):
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    for name in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
                        if name in temps and temps[name]:
                            return temps[name][0].current
                    # Fallback: first available sensor
                    first = next(iter(temps.values()), [])
                    if first:
                        return first[0].current
            except Exception:
                pass

        # 2. WMI on Windows (requires admin on some machines)
        if platform.system() == "Windows":
            try:
                import wmi  # type: ignore[import-untyped]

                w = wmi.WMI(namespace=r"root\wmi")
                data = w.MSAcpi_ThermalZoneTemperature()
                if data:
                    # Value is in tenths of kelvin
                    kelvin = data[0].CurrentTemperature / 10.0
                    return kelvin - 273.15
            except Exception:
                pass

            # 3. OpenHardwareMonitor / LibreHardwareMonitor via WMI
            try:
                import wmi  # type: ignore[import-untyped]

                w = wmi.WMI(namespace=r"root\OpenHardwareMonitor")
                sensors = w.Sensor()
                for sensor in sensors:
                    if sensor.SensorType == "Temperature" and "CPU" in sensor.Name:
                        return float(sensor.Value)
            except Exception:
                pass

        return None
