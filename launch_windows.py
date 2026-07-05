from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


ROOT = Path(__file__).resolve().parent
HOST = os.environ.get("LAWYER_APP_HOST", "127.0.0.1")
PORT = int(os.environ.get("LAWYER_APP_PORT", "5000"))
URL = f"http://{HOST}:{PORT}"


def wait_for_port(host: str, port: int, timeout_seconds: int = 30) -> bool:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.25)
    return False


def main() -> int:
    process = subprocess.Popen(
        [sys.executable, "run.py"],
        cwd=ROOT,
        env={**os.environ, "LAWYER_APP_HOST": HOST, "LAWYER_APP_PORT": str(PORT)},
    )

    try:
        if wait_for_port(HOST, PORT):
            webbrowser.open(URL)
        else:
            print(f"Le serveur n'a pas repondu sur {URL}.")

        return process.wait()
    except KeyboardInterrupt:
        process.terminate()
        return process.wait()


if __name__ == "__main__":
    raise SystemExit(main())