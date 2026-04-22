<p align="center">
  <img src="assets/banner.svg" alt="RAMbo banner" width="600">
</p>

<h1 align="center">RAMbo</h1>

<p align="center">
  <strong>Lightweight Windows 11 system-performance monitor</strong><br>
  A sleek, dark-themed tray application that gives you live CPU, RAM, disk, and temperature stats at a glance — with an optional JSON API on port 7007.
</p>

<p align="center">
  <a href="#features">Features</a>&ensp;·&ensp;
  <a href="#screenshots">Screenshots</a>&ensp;·&ensp;
  <a href="#installation">Installation</a>&ensp;·&ensp;
  <a href="#usage">Usage</a>&ensp;·&ensp;
  <a href="#api-reference">API</a>&ensp;·&ensp;
  <a href="#configuration">Configuration</a>&ensp;·&ensp;
  <a href="#building-a-standalone-exe">Build</a>&ensp;·&ensp;
  <a href="#contributing">Contributing</a>&ensp;·&ensp;
  <a href="#license">License</a>
</p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white">
  <img alt="PyQt6" src="https://img.shields.io/badge/UI-PyQt6-41cd52?style=flat-square&logo=qt&logoColor=white">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-blue?style=flat-square">
  <img alt="Platform Windows" src="https://img.shields.io/badge/platform-Windows%2011-0078d4?style=flat-square&logo=windows&logoColor=white">
</p>

---

## Features

- **Real-time dashboard** — animated circular gauges for CPU usage, RAM consumption, and CPU temperature with smooth transitions and neon glow effects.
- **Storage overview** — colour-coded horizontal bars for every mounted drive showing used vs. total capacity.
- **Network throughput** — live upload / download speed in KB/s.
- **System tray integration** — runs quietly in the Windows 11 notification area. Click the tray icon to toggle the dashboard; right-click for quick actions.
- **Optional HTTP API** — toggle a lightweight JSON API server on port `7007` from the dashboard or via CLI flag. Useful for feeding stats into external dashboards, scripts, or home-automation systems.
- **Zero config** — works out of the box. No admin rights required for basic metrics.
- **Dark glass-morphism UI** — purpose-built dark theme with cyan / green / orange accent palette designed for a modern, techy aesthetic.

---

## Screenshots

> **Note:** Replace the placeholder below with actual screenshots of RAMbo running on your machine.

<p align="center">
  <img src="assets/screenshot-dashboard.png" alt="RAMbo Dashboard" width="680"><br>
  <em>Main dashboard with CPU, RAM, and temperature gauges</em>
</p>

---

## Installation

### Prerequisites

| Requirement | Version |
|---|---|
| **Python** | 3.10 or newer |
| **OS** | Windows 10 / 11 |
| **pip** | Latest recommended |

### Quick Install (recommended)

```bash
git clone https://github.com/goku/RAMbo.git
cd RAMbo
scripts\install.bat
```

The install script creates a virtual environment, installs all dependencies, and registers the `rambo` CLI command.

### Manual Install

```bash
git clone https://github.com/goku/RAMbo.git
cd RAMbo
python -m venv venv
venv\Scripts\activate
pip install -e .
```

### Generate the Tray Icon (optional)

A fallback icon is generated at runtime, but for a polished `.ico` file:

```bash
pip install Pillow
python scripts/generate_icon.py
```

---

## Usage

### Launch from the command line

```bash
# Standard launch — opens dashboard, sits in system tray
rambo

# Launch with the API server already running
rambo --serve

# Custom API port
rambo --serve --port 8080

# Verbose logging (useful for debugging)
rambo --verbose
```

### Launch as a Python module

```bash
python -m rambo
python -m rambo --serve --port 7007
```

### System Tray Behaviour

| Action | Result |
|---|---|
| **Left-click** tray icon | Toggle dashboard visibility |
| **Right-click** tray icon | Context menu (Show / Quit) |
| **Close** the window (×) | Minimises to tray (app keeps running) |

### Toggle the API Server

Click the **"API Server: OFF"** button in the top-right corner of the dashboard to start or stop the HTTP server without restarting the app.

---

## API Reference

When the API server is running (default port **7007**), the following endpoints are available:

### `GET /stats`

Returns a full system snapshot as JSON.

```json
{
  "cpu": {
    "usage_percent": 23.4,
    "frequency_mhz": 3800.0,
    "cores_logical": 16,
    "cores_physical": 8,
    "temperature_c": 52.0
  },
  "memory": {
    "total_gb": 31.87,
    "used_gb": 14.22,
    "available_gb": 17.65,
    "usage_percent": 44.6
  },
  "disks": [
    {
      "mount": "C:\\",
      "label": "C:\\",
      "total_gb": 476.35,
      "used_gb": 234.10,
      "free_gb": 242.25,
      "usage_percent": 49.1
    }
  ],
  "network": {
    "bytes_sent": 1048576,
    "bytes_recv": 5242880,
    "upload_speed_kbps": 12.4,
    "download_speed_kbps": 85.3
  },
  "uptime_seconds": 345600,
  "hostname": "DESKTOP-ABCDE",
  "os_version": "Windows 11",
  "timestamp": 1713800000.0
}
```

### `GET /health`

Health-check endpoint.

```json
{ "status": "ok" }
```

### CORS

The API sets `Access-Control-Allow-Origin: *` so it can be consumed directly from browser-based dashboards.

---

## Configuration

RAMbo is designed to be zero-config, but all tunables are available as CLI flags:

| Flag | Default | Description |
|---|---|---|
| `--serve` | off | Start the HTTP API server on launch |
| `--port PORT` | `7007` | Port for the API server |
| `--no-tray` | off | Show window immediately (no tray) |
| `-v, --verbose` | off | Enable debug logging to stdout |

---

## Building a Standalone .exe

You can package RAMbo as a single portable executable using [PyInstaller](https://pyinstaller.org):

```bash
pip install pyinstaller
scripts\build.bat
```

The output will be at `dist/RAMbo.exe`. You can distribute this file without requiring users to install Python.

### Auto-Start with Windows

To have RAMbo launch on login, place a shortcut to `RAMbo.exe` (or a `.bat` wrapper) in:

```
%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
```

---

## CPU Temperature Note

CPU temperature readings depend on hardware and driver support:

- **Best support:** Install [LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor) and run it in the background. RAMbo will read temperatures via its WMI interface automatically.
- **Basic support:** Some systems expose `MSAcpi_ThermalZoneTemperature` via WMI (may require running as Administrator).
- **Fallback:** If no sensor is available, the temperature gauge will show 0 °C with a tooltip noting the sensor is unavailable.

---

## Project Structure

```
RAMbo/
├── rambo/
│   ├── __init__.py          # Package metadata & version
│   ├── __main__.py          # python -m rambo entry point
│   ├── app.py               # Application bootstrap & tray setup
│   ├── stats_collector.py   # psutil-based metrics gathering
│   ├── server.py            # Optional HTTP JSON API (port 7007)
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── theme.py         # Dark colour palette & QSS stylesheet
│   │   ├── widgets.py       # ArcGauge, StatCard, DiskBar widgets
│   │   ├── main_window.py   # Dashboard window layout
│   │   └── tray.py          # QSystemTrayIcon management
│   └── resources/
│       └── icon.ico          # Tray icon (generate via script)
├── scripts/
│   ├── install.bat           # One-click installer
│   ├── build.bat             # PyInstaller build script
│   └── generate_icon.py      # Icon generator (requires Pillow)
├── assets/                   # Screenshots & banner for README
├── pyproject.toml            # PEP 621 project metadata
├── requirements.txt          # Pinned dependencies
├── CONTRIBUTING.md           # Contribution guidelines
├── LICENSE                   # MIT License
└── README.md                 # This file
```

---

## Tech Stack

| Component | Technology |
|---|---|
| **Language** | Python 3.10+ |
| **GUI Framework** | PyQt6 |
| **System Metrics** | psutil |
| **Temperature** | WMI / LibreHardwareMonitor (optional) |
| **HTTP API** | stdlib `http.server` (no external deps) |
| **Packaging** | PyInstaller |

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on development setup, code standards, and the PR process.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ☕ and <code>psutil</code>
</p>
