"""Arma «Revisar propuestas» para el sistema actual. Lo usa GitHub Actions; el usuario final no.

1. Copia sin cambios el backend real de Bridge Projects a build/bridge.
2. Ejecuta PyInstaller (ventana nativa con Python y Tk incluidos: no hace falta instalar Python).
3. Prueba la app armada con --selftest (datos ficticios temporales).
4. Arma el instalable: Windows .exe (Inno Setup), macOS .dmg, Linux .tar.gz (solo pruebas).
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile

UI = Path(__file__).resolve().parents[1]
REPO = UI.parent
BUILD = UI / "build"
DIST = UI / "dist"
RELEASE = DIST / "release"
SPEC = UI / "packaging" / "revisar_propuestas.spec"
BACKEND = {
    "server.py": "projects/server.py",
    "windows_home.py": "scripts/windows_home.py",
    "dot_artifact_bridge/__init__.py": "src/dot_artifact_bridge/__init__.py",
    "dot_artifact_bridge/projects.py": "src/dot_artifact_bridge/projects.py",
}


def version():
    text = (UI / "revisar_propuestas" / "__init__.py").read_text(encoding="utf-8")
    return re.search(r'__version__ = "([^"]+)"', text).group(1)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stage(target=None):
    """Copia los archivos originales (no se reescriben ni se duplican en review-ui)."""
    target = Path(target or BUILD / "bridge")
    if target.exists():
        shutil.rmtree(target)
    lines = []
    for dest, src in BACKEND.items():
        source = REPO / src
        if not source.is_file():
            raise SystemExit(f"Falta {src}: review-ui/ tiene que estar dentro del repositorio.")
        out = target / dest
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, out)
        lines.append(f"{sha256(out)}  {src}")
    (target / "SOURCES.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def windows_version_file():
    numbers = [int(n) for n in re.findall(r"\d+", version())[:3]] + [0]
    numbers = (numbers + [0, 0, 0, 0])[:4]
    tup = tuple(numbers)
    text = f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={tup}, prodvers={tup}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[StringFileInfo([StringTable('040a04b0', [
      StringStruct('CompanyName', 'César Riat'),
      StringStruct('FileDescription', 'Revisar propuestas'),
      StringStruct('FileVersion', '{version()}'),
      StringStruct('InternalName', 'RevisarPropuestas'),
      StringStruct('OriginalFilename', 'RevisarPropuestas.exe'),
      StringStruct('ProductName', 'Revisar propuestas · Dot Artifact Bridge'),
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
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                    "--distpath", str(DIST), "--workpath", str(BUILD / "pyinstaller"), str(SPEC)], check=True)


def executable():
    if sys.platform == "win32":
        return DIST / "RevisarPropuestas" / "RevisarPropuestas.exe"
    if sys.platform == "darwin":
        return DIST / "Revisar propuestas.app" / "Contents" / "MacOS" / "RevisarPropuestas"
    return DIST / "RevisarPropuestas" / "RevisarPropuestas"


def selftest():
    out = BUILD / "selftest.txt"
    out.unlink(missing_ok=True)
    code = subprocess.run([str(executable()), "--selftest", "--selftest-out", str(out)], timeout=180).returncode
    report = out.read_text(encoding="utf-8") if out.exists() else "(sin informe)"
    print(report.strip())
    if code != 0 or not report.startswith("SELFTEST OK"):
        raise SystemExit("La prueba de la app armada falló.")


def windows_installer():
    iscc = shutil.which("iscc") or shutil.which("ISCC")
    for candidate in (r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe"):
        if not iscc and Path(candidate).is_file():
            iscc = candidate
    if not iscc:
        raise SystemExit("Falta Inno Setup 6 (ISCC.exe).")
    subprocess.run([iscc, f"/DAppVersion={version()}", f"/DSourceDir={DIST / 'RevisarPropuestas'}",
                    f"/DOutputDir={RELEASE}", f"/DIconFile={UI / 'assets' / 'icon.ico'}",
                    str(UI / "packaging" / "windows" / "installer.iss")], check=True)


def mac_dmg():
    staging = BUILD / "dmg"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    subprocess.run(["ditto", str(DIST / "Revisar propuestas.app"), str(staging / "Revisar propuestas.app")],
                   check=True)
    os.symlink("/Applications", staging / "Applications")
    target = RELEASE / f"RevisarPropuestas-{version()}-macOS.dmg"
    subprocess.run(["hdiutil", "create", "-volname", "Revisar propuestas", "-srcfolder", str(staging),
                    "-ov", "-format", "UDZO", str(target)], check=True)


def linux_tar():
    target = RELEASE / f"RevisarPropuestas-{version()}-Linux.tar.gz"
    with tarfile.open(target, "w:gz") as archive:
        archive.add(DIST / "RevisarPropuestas", arcname="RevisarPropuestas")


def checksums():
    files = sorted(p for p in RELEASE.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    (RELEASE / "SHA256SUMS.txt").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in files), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage-only", action="store_true", help="solo copiar el backend")
    parser.add_argument("--no-installer", action="store_true", help="no armar el instalable")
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
    elif sys.platform == "darwin":
        mac_dmg()
    else:
        linux_tar()
    checksums()
    print("Listo:", *sorted(p.name for p in RELEASE.iterdir()), sep="\n  ")


if __name__ == "__main__":
    main()
