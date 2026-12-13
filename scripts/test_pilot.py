"""Bound the legacy Windows pilot smoke suite, including process shutdown."""
import os
from pathlib import Path
import signal
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def bounded(command, seconds=120):
    child = subprocess.Popen(command, cwd=ROOT, start_new_session=os.name != "nt")
    try:
        return child.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        print("Pilot tests timed out. Inspect the last test and child processes.", file=sys.stderr)
        try:
            if os.name == "nt":
                subprocess.run(["taskkill.exe", "/PID", str(child.pid), "/T", "/F"], timeout=10)
            else:
                os.killpg(child.pid, signal.SIGKILL)
        except (OSError, subprocess.TimeoutExpired):
            child.kill()
        if child.poll() is None:
            child.kill()
        child.wait(timeout=10)
        return 124


if __name__ == "__main__":
    raise SystemExit(bounded([sys.executable, "-m", "pytest", "-v", "tests/test_event_pilot.py",
                              "tests/test_publication_pilot.py", "tests/test_pilot_mcp.py",
                              "tests/test_pilot_http.py"]))
