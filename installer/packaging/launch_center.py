"""Punto de entrada de BridgeProjects.exe (estado, conexiones y limpieza al desinstalar)."""
from pathlib import Path
import sys

if not getattr(sys, "frozen", False):
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root), str(root.parent / "review-ui")]

from bridge_setup.__main__ import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
