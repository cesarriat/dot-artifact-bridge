# -*- mode: python ; coding: utf-8 -*-
# PyInstaller: una carpeta «BridgeProjects» con tres programas que comparten Python, Tk y el SDK de MCP:
#   BridgeProjects.exe       estado y conexiones (ventana)
#   RevisarPropuestas.exe    revisión humana (la misma app de review-ui)
#   bridge-projects-mcp.exe  servidor MCP por stdio (projects/server.py sin cambios)
# Ejecutar mediante packaging/build.py, que antes copia el servidor y la Skill en build/.
import sys
from pathlib import Path

INSTALLER = Path(SPECPATH).parent  # noqa: F821
REVIEW = INSTALLER.parent / "review-ui"
BUILD = INSTALLER / "build"
if not (BUILD / "bridge" / "server.py").is_file():
    raise SystemExit("Falta build/bridge. Usá packaging/build.py.")
ICON = REVIEW / "assets" / ("icon.ico" if sys.platform == "win32" else "icon.icns")
VERSION_FILE = BUILD / "version_info.txt"
DATAS = [(str(BUILD / "bridge"), "bridge"), (str(BUILD / "skill"), "skill"),
         (str(REVIEW / "assets" / "icon.png"), "assets"), (str(REVIEW / "assets" / "icon.ico"), "assets")]
# server.py, projects.py y windows_home.py se cargan desde «bridge» al ejecutar: sus módulos se declaran acá.
STDLIB = ["sqlite3", "hashlib", "json", "math", "re", "datetime", "contextlib", "ctypes", "ctypes.wintypes",
          "tomllib", "importlib.util"]
MCP = ["mcp", "mcp.server.fastmcp", "mcp.types", "mcp.client.stdio", "mcp.client.session"]
EXCLUDES = ["numpy", "PIL", "pytest", "matplotlib"]


def analysis(script, hidden, excludes=()):
    return Analysis([str(script)], pathex=[str(INSTALLER), str(REVIEW)], datas=DATAS,  # noqa: F821
                    hiddenimports=hidden, excludes=list(EXCLUDES) + list(excludes), noarchive=False)


center = analysis(INSTALLER / "packaging" / "launch_center.py", STDLIB + MCP)
review = analysis(REVIEW / "packaging" / "launcher.py", STDLIB, excludes=["mcp", "pydantic"])
server = analysis(INSTALLER / "packaging" / "launch_mcp.py", STDLIB + MCP, excludes=["tkinter"])


def exe(a, name, console):
    return EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name=name, console=console,  # noqa: F821
               icon=str(ICON), upx=False,
               version=str(VERSION_FILE) if sys.platform == "win32" and VERSION_FILE.is_file() else None)


coll = COLLECT(  # noqa: F821
    exe(center, "BridgeProjects", False), exe(review, "RevisarPropuestas", False),
    exe(server, "bridge-projects-mcp", True),
    center.binaries, review.binaries, server.binaries, center.datas, review.datas, server.datas,
    name="BridgeProjects", upx=False)
