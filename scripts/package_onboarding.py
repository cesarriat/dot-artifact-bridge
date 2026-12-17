"""Build deterministic GitHub downloads using only the standard library."""
import argparse
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "distribution"
TARGET = ROOT / "downloads"
NAME = "bridge-onboarding"


def content(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def package(files):
    buf = io.BytesIO()
    with ZipFile(buf, "w") as archive:
        for path, data in sorted(files.items()):
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
    return buf.getvalue()


def build(check=False):
    skill_path = f"skills/{NAME}/SKILL.md"
    skill = content(SOURCE / skill_path)
    license_text = content(ROOT / "LICENSE")
    manifest = content(SOURCE / "plugin.json")
    claude = content(SOURCE / ".claude-plugin/plugin.json")
    meta = json.loads(manifest)
    if meta["name"] != NAME or json.loads(claude)["name"] != NAME:
        raise ValueError("Plugin name mismatch")
    if meta["extensions"]["com.openai"]["onboardingSkill"] != "./" + skill_path:
        raise ValueError("Invalid onboarding path")
    for folder in (".agents/plugins", ".claude-plugin"):
        catalog = json.loads((ROOT / folder / "marketplace.json").read_bytes())
        entry = next(item for item in catalog["plugins"] if item["name"] == NAME)
        source = entry["source"]
        if isinstance(source, dict):
            source = source["path"]
        if (ROOT / source).resolve() != SOURCE:
            raise ValueError("Wrong plugin source")
    bundles = {
        "bridge-onboarding.zip": {f"{NAME}/SKILL.md": skill, f"{NAME}/LICENSE": license_text},
        "bridge-onboarding-plugin.zip": {"plugin.json": manifest, ".claude-plugin/plugin.json": claude, skill_path: skill, "LICENSE": license_text},
    }
    from setup_bridge import MODULES
    files = ["deploy/setup-plan.json", "scripts/windows_home.py", "LICENSE", "pyproject.toml", "setup-windows.cmd", "docs/INSTALL.md",
             "scripts/setup_bridge.py", "scripts/local_runtime.py", "distribution/" + skill_path]
    files.extend(f"src/dot_artifact_bridge/{name}.py" for name in MODULES)
    bundles["bridge-local.zip"] = {"bridge-local/" + name: content(ROOT / name) for name in files}
    desktop = {
        "manifest.json": content(ROOT / "desktop/manifest.json"),
        "pyproject.toml": content(ROOT / "desktop/pyproject.toml"),
        "src/server.py": content(ROOT / "desktop/server.py"),
        "src/windows_home.py": content(ROOT / "scripts/windows_home.py"),
        "src/SKILL.md": skill,
        "LICENSE": license_text,
    }
    for module in ("__init__", "protocol", "pilot_mcp"):
        path = f"src/dot_artifact_bridge/{module}.py"
        desktop[path] = content(ROOT / path)
    bundles["dot-artifact-bridge.mcpb"] = desktop
    guide = content(ROOT / "projects/skills/bridge-projects/SKILL.md")
    bundles["bridge-projects-skill.zip"] = {"bridge-projects/SKILL.md": guide, "bridge-projects/LICENSE": license_text}
    project_files = ["LICENSE", "scripts/setup_bridge.py", "scripts/windows_home.py",
                     "projects/server.py", "projects/skills/bridge-projects/SKILL.md",
                     "src/dot_artifact_bridge/__init__.py", "src/dot_artifact_bridge/projects.py"]
    install = {name: content(ROOT / name) for name in project_files}
    install["BRIDGE_PROJECTS"] = b"0.1.0\n"
    install["pyproject.toml"] = content(ROOT / "projects/pyproject.toml")
    install["setup-windows.cmd"] = content(ROOT / "setup-windows.cmd").replace(
        b"synthetic local MCP / MCP local de prueba", b"Bridge Projects / Proyectos locales")
    bundles["bridge-projects.zip"] = {"bridge-projects/" + path: data for path, data in install.items()}
    bundles["bridge-projects.mcpb"] = {
        "manifest.json": content(ROOT / "projects/manifest.json"), "LICENSE": license_text,
        "pyproject.toml": install["pyproject.toml"], "src/server.py": install["projects/server.py"],
        "src/windows_home.py": install["scripts/windows_home.py"], "src/SKILL.md": guide,
        **{path: data for path, data in install.items() if path.startswith("src/")}}
    for name, files in bundles.items():
        data = package(files)
        target = TARGET / name
        if check:
            with ZipFile(target) as saved:
                if sorted(saved.namelist()) != sorted(files) or any(
                        saved.read(path) != value for path, value in files.items()):
                    raise SystemExit(f"Rebuild {name}")
        else:
            TARGET.mkdir(exist_ok=True)
            target.write_bytes(data)
        print(name, len(data), "bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
