"""Start the app under test as a real local server, so every test input arrives as an HTTP request."""

import atexit
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

APPS = Path(__file__).resolve().parents[1]
_running = {}


def start(app: str = "") -> str:
    """Serve `<app>:app` with uvicorn on a free local port and return its base URL.

    `app` defaults to the APP environment variable (vulnerable_app or fixed_app).
    The server is started with the same Python that runs the tests.
    """
    app = app or os.environ.get("APP", "vulnerable_app")
    if app not in _running:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", f"{app}:app", "--app-dir", str(APPS),
             "--port", str(port), "--log-level", "warning"],
            cwd=tempfile.mkdtemp(prefix="recipes-"),  # whatever a fuzzed command writes lands here
        )
        atexit.register(server.terminate)
        deadline = time.monotonic() + 60
        while True:
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
                break
            except OSError:
                if server.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(f"{app} did not start on port {port}") from None
                time.sleep(0.1)
        _running[app] = f"http://127.0.0.1:{port}"
    return _running[app]
