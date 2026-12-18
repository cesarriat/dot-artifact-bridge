# -*- mode: python ; coding: utf-8 -*-
# PyInstaller: arma «Revisar propuestas». Ejecutar mediante packaging/build.py, que antes copia
# el backend real de Bridge Projects (server.py, projects.py, windows_home.py) en build/bridge.
import re
import sys
from pathlib import Path

UI = Path(SPECPATH).parent  # noqa: F821  (SPECPATH lo define PyInstaller)
VERSION = re.search(r'__version__ = "([^"]+)"', (UI / "revisar_propuestas" / "__init__.py").read_text()).group(1)
BRIDGE = UI / "build" / "bridge"
if not (BRIDGE / "server.py").is_file():
    raise SystemExit("Falta build/bridge. Usá packaging/build.py, que copia Bridge Projects primero.")
ICON = UI / "assets" / ("icon.ico" if sys.platform == "win32" else "icon.icns")
VERSION_FILE = UI / "build" / "version_info.txt"

a = Analysis(  # noqa: F821
    [str(UI / "packaging" / "launcher.py")],
    pathex=[str(UI)],
    datas=[(str(BRIDGE), "bridge"),
           (str(UI / "assets" / "icon.png"), "assets"),
           (str(UI / "assets" / "icon.ico"), "assets")],
    # projects.py y windows_home.py se cargan desde «bridge» en tiempo de ejecución: sus módulos
    # de la biblioteca estándar se declaran acá para que queden incluidos.
    hiddenimports=["sqlite3", "hashlib", "json", "math", "re", "datetime", "contextlib",
                   "ctypes", "ctypes.wintypes"],
    excludes=["mcp", "pydantic", "starlette", "uvicorn", "numpy", "PIL", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)  # noqa: F821
exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="RevisarPropuestas",
    console=False,
    icon=str(ICON),
    upx=False,
    version=str(VERSION_FILE) if sys.platform == "win32" and VERSION_FILE.is_file() else None,
)
coll = COLLECT(exe, a.binaries, a.datas, name="RevisarPropuestas", upx=False)  # noqa: F821
if sys.platform == "darwin":
    app = BUNDLE(  # noqa: F821
        coll,
        name="Revisar propuestas.app",
        icon=str(ICON),
        bundle_identifier="com.cesarriat.dotartifactbridge.revisarpropuestas",
        version=VERSION,
        info_plist={
            "CFBundleDisplayName": "Revisar propuestas",
            "CFBundleName": "Revisar propuestas",
            "CFBundleShortVersionString": VERSION,
            "CFBundleDevelopmentRegion": "es",
            "CFBundleLocalizations": ["es", "en"],
            "LSApplicationCategoryType": "public.app-category.productivity",
            "LSMinimumSystemVersion": "11.0",
            "NSHighResolutionCapable": True,
        },
    )
