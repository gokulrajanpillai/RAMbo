"""
server.py — Optional HTTP API that exposes system stats on port 7007.

Runs in a daemon thread so it doesn't block the Qt event loop.
Provides JSON endpoints for external consumption (dashboards, scripts, etc.).
"""

from __future__ import annotations

import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from rambo.stats_collector import StatsCollector

logger = logging.getLogger(__name__)

_DEFAULT_PORT = 7007


class _RequestHandler(BaseHTTPRequestHandler):
    """Minimal HTTP handler that serves JSON stats."""

    collector: Optional[StatsCollector] = None  # set at class level before serving

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/" or self.path == "/stats":
            self._respond_json(self._get_stats())
        elif self.path == "/health":
            self._respond_json({"status": "ok"})
        else:
            self._respond_json({"error": "not found"}, status=404)

    def _get_stats(self) -> dict:
        if self.collector is None:
            return {"error": "collector not initialised"}
        return self.collector.snapshot().to_dict()

    def _respond_json(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    # Silence per-request log spam
    def log_message(self, fmt, *args) -> None:  # noqa: D401
        logger.debug(fmt, *args)


class StatsServer:
    """Manages the HTTP server lifecycle in a background thread."""

    def __init__(self, collector: StatsCollector, port: int = _DEFAULT_PORT) -> None:
        self._collector = collector
        self._port = port
        self._httpd: Optional[HTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    @property
    def port(self) -> int:
        return self._port

    def start(self) -> None:
        """Start serving on the configured port (non-blocking)."""
        if self.is_running:
            logger.warning("Server already running on port %d", self._port)
            return

        _RequestHandler.collector = self._collector

        try:
            self._httpd = HTTPServer(("0.0.0.0", self._port), _RequestHandler)
        except OSError as exc:
            logger.error("Cannot bind to port %d: %s", self._port, exc)
            raise

        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            name="rambo-api-server",
            daemon=True,
        )
        self._thread.start()
        logger.info("API server started on http://0.0.0.0:%d", self._port)

    def stop(self) -> None:
        """Gracefully shut down the server."""
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        self._thread = None
        logger.info("API server stopped")
