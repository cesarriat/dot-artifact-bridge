"""Punto de entrada de bridge-projects-mcp.exe."""
from pathlib import Path
import sys

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge_setup.mcp_entry import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
