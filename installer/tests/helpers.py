"""Una computadora Windows simulada en una carpeta temporal, con un Claude Code falso."""
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

INSTALLER = Path(__file__).resolve().parents[1]
REPO = INSTALLER.parent
for path in (INSTALLER, REPO / "review-ui"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from bridge_setup.env import Env, run_hidden  # noqa: E402

FAKE_CLAUDE = r'''#!{python}
import json, os, sys
db = {db!r}
args = sys.argv[1:]
data = json.load(open(db)) if os.path.exists(db) else {{}}
def save():
    json.dump(data, open(db, "w"))
if args == ["--version"]:
    print("2.1.400 (Claude Code)"); sys.exit(0)
if args[:2] == ["mcp", "get"]:
    name = args[2]
    if name in data:
        print(name + ":\n  Scope: User config\n  Type: stdio\n  Command: " + data[name]["command"] + "\n  Args: " + " ".join(data[name]["args"]))
        sys.exit(0)
    print("No MCP server found with name: " + name); sys.exit(1)
if args[:2] == ["mcp", "add"]:
    rest = args[2:]
    cut = rest.index("--")
    options, command = rest[:cut], rest[cut + 1:]
    name = [a for a in options if not a.startswith("-") and a not in ("user", "local", "project")][-1]
    assert "--scope" in options and options[options.index("--scope") + 1] == "user"
    if name in data:
        print("already exists"); sys.exit(1)
    data[name] = {{"command": command[0], "args": command[1:]}}; save(); print("Added"); sys.exit(0)
if args[:2] == ["mcp", "remove"]:
    name = [a for a in args[2:] if not a.startswith("-") and a not in ("user", "local", "project")][-1]
    data.pop(name, None); save(); print("Removed"); sys.exit(0)
print("unknown", args); sys.exit(2)
'''


class Machine:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.appdata = self.home / "AppData" / "Roaming"
        self.local = self.home / "AppData" / "Local"
        self.bin = self.root / "bin"
        for folder in (self.appdata, self.local, self.bin):
            folder.mkdir(parents=True)
        self.processes = []
        self.tools = {}
        self.install = self.root / "Programs" / "Bridge Projects"

    def cleanup(self):
        self._tmp.cleanup()

    def env(self, install=True):
        return Env(home=self.home, appdata=self.appdata, localappdata=self.local, codex_home=self.home / ".codex",
                   install_dir=self.install if install else None, bundle_dir=None, windows=True,
                   which=lambda name: self.tools.get(name), run=run_hidden, processes=lambda: list(self.processes),
                   probe_env={"HOME": str(self.home), "LOCALAPPDATA": str(self.local), "APPDATA": str(self.appdata),
                              "USERPROFILE": str(self.home), "PATH": os.environ.get("PATH", "")})

    # ----- apps simuladas -----
    def claude_desktop_msix(self, config=None):
        folder = self.local / "Packages" / "Claude_pzs8sxrjxfjjc" / "LocalCache" / "Roaming" / "Claude"
        folder.mkdir(parents=True)
        (self.appdata / "Claude").mkdir(parents=True, exist_ok=True)
        path = folder / "claude_desktop_config.json"
        if config is not None:
            path.write_text(config if isinstance(config, str) else json.dumps(config, indent=2), encoding="utf-8")
        return path

    def claude_code(self, servers=None):
        db = self.root / "fake-claude.json"
        if servers:
            db.write_text(json.dumps(servers))
        source = FAKE_CLAUDE.format(python=sys.executable, db=str(db))
        if os.name == "nt":  # en Windows, un .cmd que llama al script
            (self.bin / "claude_fake.py").write_text(source, encoding="utf-8")
            script = self.bin / "claude.cmd"
            script.write_text(f'@"{sys.executable}" "{self.bin / "claude_fake.py"}" %*\r\n', encoding="utf-8")
        else:
            script = self.bin / "claude"
            script.write_text(source, encoding="utf-8")
            script.chmod(script.stat().st_mode | stat.S_IXUSR)
        (self.home / ".claude").mkdir(exist_ok=True)
        self.tools["claude"] = str(script)
        return db

    def codex(self, config=None):
        home = self.home / ".codex"
        home.mkdir(parents=True, exist_ok=True)
        if config is not None:
            (home / "config.toml").write_text(config, encoding="utf-8")
        return home / "config.toml"

    def chatgpt(self):
        (self.local / "Packages" / "OpenAI.ChatGPT-Desktop_2p2nqsd0c76g0").mkdir(parents=True)
