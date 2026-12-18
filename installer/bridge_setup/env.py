"""Dónde está cada cosa en esta computadora. Todo se puede reemplazar en las pruebas."""
from dataclasses import dataclass, field
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
INSTALLER = HERE.parent
REPO = INSTALLER.parent
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
EXE = ".exe" if sys.platform == "win32" else ""


def run_hidden(args, timeout=30):
    """Ejecuta un programa sin abrir ventanas. Devuelve (código, salida) y nunca lanza."""
    try:
        done = subprocess.run([str(a) for a in args], capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, encoding="utf-8",
                              errors="replace")
        return done.returncode, (done.stdout or "") + (done.stderr or "")
    except (OSError, subprocess.SubprocessError) as error:
        return 127, f"{type(error).__name__}: {error}"


def running_executables():
    """Rutas de los programas abiertos (solo Windows; en otros sistemas, lista vacía)."""
    if os.name != "nt":
        return []
    code, out = run_hidden(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                            "Get-Process | Where-Object { $_.Path } | ForEach-Object { $_.Path }"], timeout=20)
    return [line.strip() for line in out.splitlines() if line.strip()] if code == 0 else []


def _frozen_dir():
    return Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else None


def _bundle_dir():
    return Path(sys._MEIPASS) if getattr(sys, "frozen", False) else None


@dataclass
class Env:
    home: Path
    appdata: Path
    localappdata: Path
    codex_home: Path
    install_dir: Path | None = None
    bundle_dir: Path | None = None
    windows: bool = os.name == "nt"
    which: object = shutil.which
    run: object = run_hidden
    processes: object = running_executables
    environ: dict = field(default_factory=dict)
    probe_env: dict | None = None  # entorno del servidor en la prueba (None: el mismo que dan las apps)

    @classmethod
    def current(cls):
        home = Path.home()
        appdata = Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming")
        local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData" / "Local")
        codex = Path(os.environ.get("CODEX_HOME") or home / ".codex")
        return cls(home=home, appdata=appdata, localappdata=local, codex_home=codex,
                   install_dir=_frozen_dir(), bundle_dir=_bundle_dir(), environ=dict(os.environ))

    # ---- Bridge Projects ----
    @property
    def data_root(self):
        """La misma carpeta que usa open_projects(): LOCALAPPDATA en Windows, la carpeta personal en otros."""
        return (self.localappdata if self.windows else self.home) / "DotArtifactBridge"

    @property
    def store_path(self):
        return self.data_root / "projects-v1" / "projects.sqlite3"

    @property
    def state_dir(self):
        return self.data_root / "installer"

    def mcp_command(self):
        """Comando que guardan las apps para iniciar el servidor (sin Python instalado)."""
        if self.install_dir:
            return [str(self.install_dir / f"bridge-projects-mcp{EXE}")]
        return [sys.executable, str(INSTALLER / "packaging" / "launch_mcp.py")]

    def review_command(self):
        if self.install_dir:
            return [str(self.install_dir / f"RevisarPropuestas{EXE}")]
        return [sys.executable, "-m", "revisar_propuestas"]

    @property
    def skill_source(self):
        if self.bundle_dir:
            return self.bundle_dir / "bridge" / "SKILL.md"
        return REPO / "projects" / "skills" / "bridge-projects" / "SKILL.md"

    @property
    def skill_zip(self):
        if self.bundle_dir:
            return self.bundle_dir / "skill" / "bridge-projects-skill.zip"
        return REPO / "downloads" / "bridge-projects-skill.zip"

    # ---- apps de terceros ----
    def packages(self, prefix):
        folder = self.localappdata / "Packages"
        try:
            return sorted(p for p in folder.iterdir() if p.is_dir() and p.name.lower().startswith(prefix.lower()))
        except OSError:
            return []
