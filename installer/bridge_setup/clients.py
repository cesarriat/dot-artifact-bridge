"""Apps de IA en esta computadora: detectar, conectar y desconectar Bridge Projects.

Cada conexión es local: deja disponible el servidor MCP para esa app en esta computadora y nada más.
No habilita un Dot de ChatGPT ni un Artifact de Claude en la nube (paso 5 del plan).
"""
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path

from . import SERVER_NAME, configs, state

PYTHON_PLUGIN = "projects-runtime"  # instalación anterior por scripts/setup_bridge.py (requiere Python)
PYTHON_PLUGIN_VERSION = "0.1.0"


@dataclass
class Status:
    client: str
    found: bool
    state: str  # connected | previous | ready | update | conflict | missing | blocked | error
    message: str  # clave de i18n
    params: dict = field(default_factory=dict)
    action: str | None = None  # connect | disconnect | None
    restart: bool = False
    paths: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


class Blocked(Exception):
    """No se puede hacer ahora; el mensaje explica qué hacer."""

    def __init__(self, message, **params):
        super().__init__(message)
        self.message = message
        self.params = params


def _python_plugin_marker(env, client):
    return env.data_root / PYTHON_PLUGIN / f"{client}-installed-{PYTHON_PLUGIN_VERSION}"


def _norm(text):
    return str(text).replace("/", "\\").lower()


class ClaudeDesktop:
    id = "claude_desktop"

    def __init__(self, env):
        self.env = env

    def _packages(self):
        return self.env.packages("Claude_")

    def found(self):
        e = self.env
        return bool(self._packages()) or (e.localappdata / "AnthropicClaude").is_dir() or (e.appdata / "Claude").is_dir()

    def config_paths(self):
        """La versión de Microsoft Store (MSIX) lee una copia virtual; se actualizan ambas si existen."""
        paths = [p / "LocalCache" / "Roaming" / "Claude" / "claude_desktop_config.json" for p in self._packages()]
        real = self.env.appdata / "Claude" / "claude_desktop_config.json"
        if not paths or real.exists():
            paths.append(real)
        return paths

    def extension(self):
        roots = [p / "LocalCache" / "Roaming" / "Claude" / "Claude Extensions" for p in self._packages()]
        roots.append(self.env.appdata / "Claude" / "Claude Extensions")
        for root in roots:
            try:
                children = [c for c in root.iterdir() if c.is_dir()]
            except OSError:
                continue
            for child in children:
                if "bridge-projects" in child.name.lower():
                    return child
                try:
                    if json.loads((child / "manifest.json").read_text(encoding="utf-8")).get("name") == SERVER_NAME:
                        return child
                except (OSError, ValueError, AttributeError):
                    continue
        return None

    def running(self):
        for path in self.env.processes():
            low = _norm(path)
            if low.endswith("\\claude.exe") and ("\\windowsapps\\claude_" in low or "\\anthropicclaude\\" in low):
                return True
        return False

    def status(self):
        base = dict(client=self.id, found=self.found())
        if not base["found"]:
            return Status(**base, state="missing", message="cd_missing")
        extension = self.extension()
        if extension:
            return Status(**base, state="previous", message="cd_extension", paths=[str(extension)])
        paths = self.config_paths()
        try:
            current = configs.json_state(paths[0], self.env.mcp_command())
        except configs.ConfigError:
            return Status(**base, state="error", message="config_unreadable", params={"path": str(paths[0])},
                          paths=[str(p) for p in paths])
        common = dict(paths=[str(p) for p in paths])
        if current == "connected":
            return Status(**base, state="connected", message="cd_connected", action="disconnect", **common)
        if current == "outdated":
            return Status(**base, state="update", message="cd_update", action="connect", **common)
        if current == "conflict":
            return Status(**base, state="conflict", message="conflict_kept", **common)
        return Status(**base, state="ready", message="cd_ready", action="connect", **common)

    def connect(self):
        if self.running():
            raise Blocked("close_claude_desktop")
        changed = False
        for path in self.config_paths():
            try:
                changed |= configs.json_add(path, self.env.mcp_command())
            except configs.ConfigError as error:
                raise Blocked("conflict_kept" if str(error) == "conflict" else "config_unreadable",
                              path=str(path)) from error
        state.record(self.env, "connect", self.id)
        result = self.status()
        result.restart = changed
        return result

    def disconnect(self):
        if self.running():
            raise Blocked("close_claude_desktop")
        for path in self.config_paths():
            try:
                configs.json_remove(path)
            except configs.ConfigError:
                continue
        state.record(self.env, "disconnect", self.id)
        result = self.status()
        result.restart = True
        return result


class ClaudeCode:
    id = "claude_code"

    def __init__(self, env):
        self.env = env
        self._cli = None

    @property
    def skill_dir(self):
        return self.env.home / ".claude" / "skills" / SERVER_NAME

    def cli(self):
        if self._cli is None:
            e = self.env
            candidates = [e.which("claude"), e.home / ".local" / "bin" / "claude.exe", e.appdata / "npm" / "claude.cmd"]
            self._cli = ""
            for candidate in candidates:
                if candidate and Path(candidate).is_file():
                    code, out = e.run([candidate, "--version"], timeout=20)
                    if code == 0 and "claude code" in out.lower():
                        self._cli = str(candidate)
                        break
        return self._cli or None

    def found(self):
        return bool(self.cli()) or (self.env.home / ".claude").is_dir()

    def _registered(self):
        code, out = self.env.run([self.cli(), "mcp", "get", SERVER_NAME], timeout=30)
        if code != 0:
            return "absent"
        return "connected" if _norm(self.env.mcp_command()[0]) in _norm(out) else "conflict"

    def status(self):
        base = dict(client=self.id, found=self.found())
        if not base["found"]:
            return Status(**base, state="missing", message="cc_missing")
        if _python_plugin_marker(self.env, "claude").exists():
            return Status(**base, state="previous", message="python_plugin_kept")
        if not self.cli():
            return Status(**base, state="blocked", message="cc_no_cli")
        current = self._registered()
        skill = configs.skill_state(self.skill_dir, self.env.skill_source)
        paths = [str(self.skill_dir)]
        if current == "conflict":
            return Status(**base, state="conflict", message="conflict_kept", paths=paths)
        if current == "connected":
            if skill in ("absent", "outdated"):
                return Status(**base, state="update", message="cc_update", action="connect", paths=paths)
            return Status(**base, state="connected", message="cc_connected", action="disconnect", paths=paths)
        return Status(**base, state="ready", message="cc_ready", action="connect", paths=paths)

    def connect(self):
        cli = self.cli()
        if not cli:
            raise Blocked("cc_no_cli")
        current = self._registered()
        if current == "conflict":
            raise Blocked("conflict_kept", path="claude mcp get " + SERVER_NAME)
        if current == "absent":
            code, out = self.env.run([cli, "mcp", "add", "--scope", "user", SERVER_NAME, "--",
                                      *self.env.mcp_command()], timeout=60)
            if code != 0:
                raise Blocked("cli_failed", detail=out.strip()[-300:])
        try:
            configs.skill_add(self.skill_dir, self.env.skill_source)
        except configs.ConfigError:
            pass  # hay otra Skill con ese nombre: se conserva
        state.record(self.env, "connect", self.id)
        result = self.status()
        result.restart = True
        return result

    def disconnect(self):
        cli = self.cli()
        if cli and self._registered() == "connected":
            code, out = self.env.run([cli, "mcp", "remove", "--scope", "user", SERVER_NAME], timeout=60)
            if code != 0:
                raise Blocked("cli_failed", detail=out.strip()[-300:])
        configs.skill_remove(self.skill_dir)
        state.record(self.env, "disconnect", self.id)
        return self.status()


class Codex:
    """Codex (app, terminal y editor) y ChatGPT Desktop comparten config.toml y las Skills de usuario."""
    id = "codex"

    def __init__(self, env):
        self.env = env

    @property
    def config(self):
        return self.env.codex_home / "config.toml"

    @property
    def skill_dir(self):
        return self.env.home / ".agents" / "skills" / SERVER_NAME

    def found(self):
        e = self.env
        return bool(e.which("codex")) or e.codex_home.is_dir() or bool(e.packages("OpenAI.Codex_"))

    def _state(self):
        current = configs.toml_state(self.config, self.env.mcp_command())
        skill = configs.skill_state(self.skill_dir, self.env.skill_source)
        if current == "connected" and skill in ("absent", "outdated"):
            return "outdated"
        return current

    def status(self, prefix="cx"):
        base = dict(client=self.id if prefix == "cx" else "chatgpt", found=self.found() if prefix == "cx" else True)
        if not base["found"]:
            return Status(**base, state="missing", message="cx_missing")
        if _python_plugin_marker(self.env, "codex").exists():
            return Status(**base, state="previous", message="python_plugin_kept")
        paths = [str(self.config), str(self.skill_dir)]
        try:
            current = self._state()
        except configs.ConfigError:
            return Status(**base, state="error", message="config_unreadable", params={"path": str(self.config)},
                          paths=paths)
        if current == "connected":
            return Status(**base, state="connected", message=f"{prefix}_connected", action="disconnect", paths=paths)
        if current == "outdated":
            return Status(**base, state="update", message=f"{prefix}_update", action="connect", paths=paths)
        if current == "conflict":
            return Status(**base, state="conflict", message="conflict_kept", paths=paths)
        return Status(**base, state="ready", message=f"{prefix}_ready", action="connect", paths=paths)

    def connect(self):
        try:
            configs.toml_add(self.config, self.env.mcp_command())
        except configs.ConfigError as error:
            if str(error) == "conflict":
                raise Blocked("conflict_kept", path=str(self.config)) from error
            raise Blocked("config_unreadable", path=str(self.config)) from error
        try:
            configs.skill_add(self.skill_dir, self.env.skill_source)
        except configs.ConfigError:
            pass
        state.record(self.env, "connect", self.id)
        result = self.status()
        result.restart = True
        return result

    def disconnect(self):
        try:
            configs.toml_remove(self.config)
        except configs.ConfigError as error:
            raise Blocked("config_unreadable", path=str(self.config)) from error
        configs.skill_remove(self.skill_dir)
        state.record(self.env, "disconnect", self.id)
        return self.status()


class ChatGPTDesktop:
    id = "chatgpt"

    def __init__(self, env, codex):
        self.env = env
        self.codex = codex

    def found(self):
        e = self.env
        return bool(e.packages("OpenAI.ChatGPT")) or (e.localappdata / "Programs" / "ChatGPT").is_dir()

    def status(self):
        if not self.found():
            return Status(client=self.id, found=False, state="missing", message="gpt_missing")
        return self.codex.status(prefix="gpt")

    def connect(self):
        result = self.codex.connect()
        return dataclass_replace(result, client=self.id, message=self.status().message)

    def disconnect(self):
        result = self.codex.disconnect()
        return dataclass_replace(result, client=self.id, message=self.status().message)


def dataclass_replace(status, **changes):
    data = status.to_dict()
    data.update(changes)
    return Status(**data)


def make_clients(env):
    codex = Codex(env)
    return {"claude_desktop": ClaudeDesktop(env), "claude_code": ClaudeCode(env), "codex": codex,
            "chatgpt": ChatGPTDesktop(env, codex)}
