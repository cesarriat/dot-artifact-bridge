"""Install the selected local Bridge package without configuring cloud access."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import venv

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = (ROOT / "BRIDGE_PROJECTS").is_file()
NAME = "bridge-projects" if PROJECTS else "bridge-local"
MARKET = "cesarriat-projects" if PROJECTS else "cesarriat-local"
VERSION = "0.1.0" if PROJECTS else "0.2.0"
MODULES = ("__init__", "protocol", "events", "event_pilot", "publication_pilot", "pilot_mcp", "pilot_http")


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".new")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def generate(home, python, runner):
    catalog = home / "catalog"
    plugin = catalog / NAME
    entry = {"author": {"name": "César Riat"}, "name": NAME, "version": VERSION,
             "description": "Local Dot Artifact Bridge with supervised review"}
    server = {"command": str(python), "args": ["-I", str(runner), "serve"]}
    write(plugin / ".mcp.json", {"mcpServers": {NAME: server}})
    write(plugin / ".claude-plugin/plugin.json", entry)
    write(plugin / ".codex-plugin/plugin.json", {**entry, "mcpServers": "./.mcp.json"})
    skill = "skills/bridge-projects/SKILL.md" if PROJECTS else "skills/bridge-onboarding/SKILL.md"
    (plugin / skill).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / ("projects" if PROJECTS else "distribution") / skill, plugin / skill)
    shutil.copyfile(ROOT / "LICENSE", plugin / "LICENSE")
    write(catalog / ".agents/plugins/marketplace.json", {"name": MARKET, "plugins": [{
        "name": NAME, "source": {"source": "local", "path": "./" + NAME},
        "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
        "category": "Productivity"}]})
    write(catalog / ".claude-plugin/marketplace.json", {"name": MARKET,
        "metadata": {"description": "Local MCP server and onboarding"},
        "owner": {"name": "César Riat"}, "plugins": [{"name": NAME, "source": "./" + NAME}]})
    return catalog


def register(client, catalog):
    cli = shutil.which(client)
    if not cli:
        raise SystemExit(f"{client} CLI unavailable. Local MCP ready. Install the client, then retry.")
    # Record completed stages so an interrupted install can resume without deleting a catalog.
    for stage, args in [
        ("catalog", ["marketplace", "add", str(catalog)]),
        ("installed", ["add" if client == "codex" else "install", NAME + "@" + MARKET]),
    ]:
        marker = catalog.parent / f"{client}-{stage}-{VERSION}"
        if not marker.exists():
            subprocess.run([cli, "plugin", *args], check=True)
            marker.touch()
    print(f"{client} registration steps recorded. Check tool visibility in the intended client.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, help="New private directory, never a previous pilot")
    parser.add_argument("--wheels", type=Path, help="Optional offline wheel directory")
    parser.add_argument("--client", choices=["prepare", "codex", "claude"], default="prepare")
    args = parser.parse_args()
    if sys.version_info < (3, 12):
        parser.error("Python 3.12+ required")
    import tomllib
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home())
    home = (args.home or base / "DotArtifactBridge" / ("projects-runtime" if PROJECTS else "local-02")).expanduser().absolute()
    if home.is_symlink() or getattr(home, "is_junction", lambda: False)():
        parser.error("Use a private directory, not a link")
    if os.name != "nt":
        os.umask(0o077)
    home = home.resolve()
    if os.name == "nt":
        import runpy
        windows = runpy.run_path(str(ROOT / "scripts/windows_home.py"))
        try:
            windows["ensure_private"](home)
        except OSError as exc:
            parser.error(f"Private directory unavailable. Use a new path as a standard user. {exc}")
    else:
        home.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name != "nt" and (home.stat().st_mode & 0o077 or home.stat().st_uid != os.getuid()):
        parser.error("Directory must be private and owned by the current user")
    marker = home / ".bridge-local"
    if any(home.iterdir()) and (not marker.is_file() or marker.read_text() != VERSION):
        parser.error("Unrecognized directory. Choose a new --home. No files replaced.")
    marker.write_text(VERSION)
    env = home / "runtime"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists() or not (env / "pyvenv.cfg").is_file():
        venv.EnvBuilder(with_pip=True).create(env)
    deps = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["dependencies"]
    receipt = home / "dependencies.json"
    metadata = "import importlib.metadata as m, sys; sys.exit(int(any(m.version(n)!=v for n,v in (x.split('==') for x in sys.argv[1:]))))"
    if (not receipt.exists() or json.loads(receipt.read_text()) != deps or
            subprocess.run([str(python), "-I", "-c", metadata, *deps], stderr=subprocess.DEVNULL).returncode):
        offline = ["--no-index", "--find-links", str(args.wheels.resolve())] if args.wheels else []
        subprocess.run([str(python), "-I", "-m", "pip", "--disable-pip-version-check",
                        "install", "--only-binary=:all:", *offline, *deps], check=True)
        subprocess.run([str(python), "-I", "-m", "pip", "check"], check=True)
        write(receipt, deps)
    target = home / "dot_artifact_bridge"
    target.mkdir(exist_ok=True)
    for name in (("__init__", "projects") if PROJECTS else MODULES):
        shutil.copyfile(ROOT / "src/dot_artifact_bridge" / (name + ".py"), target / (name + ".py"))
    runner = home / "bridge.py"
    if PROJECTS:
        shutil.copyfile(ROOT / "projects/server.py", runner)
        shutil.copyfile(ROOT / "scripts/windows_home.py", home / "windows_home.py")
        shutil.copyfile(ROOT / "projects/skills/bridge-projects/SKILL.md", home / "SKILL.md")
    else:
        shutil.copyfile(ROOT / "scripts/local_runtime.py", runner)
    catalog = generate(home, python, runner)
    if not PROJECTS:
        subprocess.run([str(python), "-I", str(runner), "check"], timeout=45, check=True)
    print("Local catalog:", catalog, flush=True)
    if args.client != "prepare":
        register(args.client, catalog)


if __name__ == "__main__":
    main()
