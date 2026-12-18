"""Arma el instalador único de Bridge Projects para Windows. Lo usa GitHub Actions; el usuario final no.

1. Copia sin cambios el servidor, la Skill y su ZIP (reutiliza la lista de review-ui).
2. PyInstaller: una carpeta con tres programas que comparten Python y Tk:
   BridgeProjects.exe (estado y conexiones), RevisarPropuestas.exe y bridge-projects-mcp.exe.
3. Prueba lo armado con --selftest.
4. Windows: instalador por usuario con Inno Setup. Otros sistemas: .tar.gz solo para pruebas.
"""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile

INSTALLER = Path(__file__).resolve().parents[1]
REPO = INSTALLER.parent
REVIEW = REPO / "review-ui"
BUILD = INSTALLER / "build"
DIST = INSTALLER / "dist"
RELEASE = DIST / "release"
SPEC = INSTALLER / "packaging" / "bridge_projects.spec"
NAME = "BridgeProjects"


def _review_build():
    """packaging/build.py de review-ui, cargado con otro nombre para no confundir módulos."""
    spec = importlib.util.spec_from_file_location("review_ui_build", REVIEW / "packaging" / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BACKEND = {**_review_build().BACKEND, "SKILL.md": "projects/skills/bridge-projects/SKILL.md"}
SKILL_ZIP = "downloads/bridge-projects-skill.zip"


def version():
    text = (INSTALLER / "bridge_setup" / "__init__.py").read_text(encoding="utf-8")
    return re.search(r'__version__ = "([^"]+)"', text).group(1)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stage(target=None):
    """Copia los originales del repositorio; no se reescriben ni se duplican en installer/."""
    target = Path(target or BUILD / "bridge")
    if target.exists():
        shutil.rmtree(target)
    lines = []
    for dest, src in BACKEND.items():
        source = REPO / src
        if not source.is_file():
            raise SystemExit(f"Falta {src}: installer/ tiene que estar dentro del repositorio.")
        out = target / dest
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, out)
        lines.append(f"{sha256(out)}  {src}")
    (target / "SOURCES.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skill = target.parent / "skill"
    skill.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / SKILL_ZIP, skill / "bridge-projects-skill.zip")
    return target


def windows_version_file():
    numbers = ([int(n) for n in re.findall(r"\d+", version())[:3]] + [0, 0, 0, 0])[:4]
    tup = tuple(numbers)
    text = f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={tup}, prodvers={tup}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[StringFileInfo([StringTable('040a04b0', [
      StringStruct('CompanyName', 'César Riat'),
      StringStruct('FileDescription', 'Bridge Projects'),
      StringStruct('FileVersion', '{version()}'),
      StringStruct('ProductName', 'Bridge Projects · Dot Artifact Bridge'),
      StringStruct('ProductVersion', '{version()}'),
      StringStruct('LegalCopyright', 'MIT License')])]),
        VarFileInfo([VarStruct('Translation', [1034, 1200])])])
"""
    path = BUILD / "version_info.txt"
    path.write_text(text, encoding="utf-8")
    return path


def freeze():
    BUILD.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        windows_version_file()
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--distpath", str(DIST),
                    "--workpath", str(BUILD / "pyinstaller"), str(SPEC)], check=True)


def executables():
    folder = DIST / NAME
    suffix = ".exe" if sys.platform == "win32" else ""
    return {name: folder / f"{name}{suffix}" for name in ("BridgeProjects", "RevisarPropuestas", "bridge-projects-mcp")}


def selftest():
    out = BUILD / "selftest.txt"
    out.unlink(missing_ok=True)
    code = subprocess.run([str(executables()["BridgeProjects"]), "--selftest", "--selftest-out", str(out)],
                          timeout=300).returncode
    report = out.read_text(encoding="utf-8") if out.exists() else "(sin informe)"
    print(report.strip())
    if code != 0 or not report.startswith("SELFTEST OK"):
        raise SystemExit("La prueba de Bridge Projects armado falló.")
    review = subprocess.run([str(executables()["RevisarPropuestas"]), "--selftest", "--selftest-out",
                             str(BUILD / "review-selftest.txt")], timeout=180).returncode
    if review != 0:
        raise SystemExit("La prueba de Revisar propuestas dentro del paquete falló.")


def windows_installer():
    iscc = shutil.which("iscc") or shutil.which("ISCC")
    for candidate in (r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe"):
        if not iscc and Path(candidate).is_file():
            iscc = candidate
    if not iscc:
        raise SystemExit("Falta Inno Setup 6 (ISCC.exe).")
    subprocess.run([iscc, f"/DAppVersion={version()}", f"/DSourceDir={DIST / NAME}", f"/DOutputDir={RELEASE}",
                    f"/DIconFile={REVIEW / 'assets' / 'icon.ico'}",
                    str(INSTALLER / "packaging" / "windows" / "BridgeProjects.iss")], check=True)


def other_tar():
    target = RELEASE / f"{NAME}-{version()}-{sys.platform}-test.tar.gz"
    with tarfile.open(target, "w:gz") as archive:
        archive.add(DIST / NAME, arcname=NAME)


def checksums():
    files = sorted(p for p in RELEASE.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    (RELEASE / "SHA256SUMS.txt").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in files), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage-only", action="store_true")
    parser.add_argument("--no-installer", action="store_true")
    parser.add_argument("--skip-selftest", action="store_true")
    args = parser.parse_args()
    stage()
    if args.stage_only:
        return
    freeze()
    if not args.skip_selftest:
        selftest()
    if args.no_installer:
        return
    RELEASE.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        windows_installer()
    else:
        other_tar()
    checksums()
    print("Listo:", *sorted(p.name for p in RELEASE.iterdir()), sep="\n  ")


if __name__ == "__main__":
    main()
