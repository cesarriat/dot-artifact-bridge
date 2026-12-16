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
