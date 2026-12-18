"""Carga el servidor original de Bridge Projects (projects/server.py) sin modificarlo.

En la app instalada está en la carpeta «bridge» del paquete (la misma que usa Revisar propuestas).
En una copia del repositorio se usa build/bridge, que packaging/build.py arma copiando los originales.
"""
import importlib.util
import os
from pathlib import Path
import sys

INSTALLER = Path(__file__).resolve().parents[1]
MODULE = "bridge_projects_server"  # mismo nombre que usa review-ui: un solo módulo por proceso


def bridge_dir():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "bridge"
    override = os.environ.get("BRIDGE_PROJECTS_BRIDGE_DIR")
    if override:
        return Path(override)
    folder = INSTALLER / "build" / "bridge"
    if not (folder / "server.py").is_file():  # solo desarrollo: copia los archivos originales
        spec = importlib.util.spec_from_file_location("bridge_installer_build", INSTALLER / "packaging" / "build.py")
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        build.stage(folder)
    return folder


def load_server(folder=None):
    if MODULE in sys.modules:
        return sys.modules[MODULE]
    folder = Path(folder or bridge_dir())
    server = folder / "server.py"
    if not server.is_file():
        raise FileNotFoundError(server)
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    spec = importlib.util.spec_from_file_location(MODULE, server)
    module = importlib.util.module_from_spec(spec)
    sys.modules[MODULE] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(MODULE, None)
        raise
    return module
