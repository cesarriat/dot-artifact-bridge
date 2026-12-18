"""Cambios mínimos y reversibles en archivos de configuración de otras apps.

Reglas: leer antes de escribir, no tocar nada que no sea nuestro, copia de respaldo antes del
primer cambio, escritura atómica y validación del resultado. Si algo no se entiende, no se escribe.
"""
from datetime import datetime
import json
from pathlib import Path
import tomllib

from . import MARKER_ENV, SERVER_NAME

TOML_BEGIN = "# >>> Bridge Projects (instalador local) · no editar este bloque >>>"
TOML_END = "# <<< Bridge Projects <<<"


class ConfigError(Exception):
    """El archivo existe pero no se puede interpretar: no se modifica."""


def _atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".bridge-tmp")
    tmp.write_text(text, encoding="utf-8", newline="")
    tmp.replace(path)


def backup(path):
    """Copia de respaldo junto al original (una por día y archivo)."""
    if not path.is_file():
        return None
    target = path.with_name(f"{path.name}.bridge-backup-{datetime.now():%Y%m%d}")
    if not target.exists():
        target.write_bytes(path.read_bytes())
    return target


# ---------- JSON (Claude Desktop) ----------
def read_json(path):
    if not path.is_file():
        return {}
    try:
        text = path.read_text(encoding="utf-8-sig")
        data = json.loads(text) if text.strip() else {}
    except (OSError, ValueError) as error:
        raise ConfigError(str(error)) from error
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise ConfigError("unexpected structure")
    return data


def is_ours(entry):
    return isinstance(entry, dict) and isinstance(entry.get("env"), dict) and entry["env"].get(MARKER_ENV) == "1"


def json_entry(command):
    return {"command": command[0], "args": list(command[1:]), "env": {MARKER_ENV: "1"}}


def json_state(path, command):
    """connected | outdated | conflict | absent (o ConfigError)."""
    entry = read_json(path).get("mcpServers", {}).get(SERVER_NAME)
    if entry is None:
        return "absent"
    if not is_ours(entry):
        return "conflict"
    return "connected" if entry.get("command") == command[0] and entry.get("args", []) == command[1:] else "outdated"


def json_add(path, command):
    data = read_json(path)
    servers = data.setdefault("mcpServers", {})
    current = servers.get(SERVER_NAME)
    if current is not None and not is_ours(current):
        raise ConfigError("conflict")
    if current == json_entry(command):
        return False
    backup(path)
    servers[SERVER_NAME] = json_entry(command)
    _atomic_write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return True


def json_remove(path):
    if not path.is_file():
        return False
    data = read_json(path)
    servers = data.get("mcpServers", {})
    if not is_ours(servers.get(SERVER_NAME)):
        return False
    backup(path)
    del servers[SERVER_NAME]
    _atomic_write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return True


# ---------- TOML (Codex y ChatGPT Desktop) ----------
def _toml_text(path):
    if not path.is_file():
        return ""
    try:
        text = path.read_text(encoding="utf-8")
        tomllib.loads(text)
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise ConfigError(str(error)) from error
    return text


def _toml_string(value):
    # JSON y TOML comparten las secuencias de escape de las cadenas básicas.
    return json.dumps(str(value), ensure_ascii=True)


def toml_block(command):
    args = ", ".join(_toml_string(a) for a in command[1:])
    return "\n".join([TOML_BEGIN, f"[mcp_servers.{SERVER_NAME}]", f"command = {_toml_string(command[0])}",
                      f"args = [{args}]", TOML_END]) + "\n"


def _strip_block(text):
    lines = text.splitlines(keepends=True)
    if not any(line.rstrip("\r\n") == TOML_BEGIN for line in lines):
        return text, False
    out, inside = [], False
    for line in lines:
        bare = line.rstrip("\r\n")
        if bare == TOML_BEGIN:
            inside = True
        elif inside and bare == TOML_END:
            inside = False
        elif not inside:
            out.append(line)
    if inside:
        raise ConfigError("unterminated block")
    result = "".join(out)
    while result.endswith("\n\n"):
        result = result[:-1]
    return result, True


def toml_state(path, command):
    text = _toml_text(path)
    servers = tomllib.loads(text).get("mcp_servers", {}) if text else {}
    entry = servers.get(SERVER_NAME) if isinstance(servers, dict) else None
    if entry is None:
        return "absent"
    if TOML_BEGIN not in text:
        return "conflict"
    same = entry.get("command") == command[0] and list(entry.get("args", [])) == command[1:]
    return "connected" if same else "outdated"


def toml_add(path, command):
    text = _toml_text(path)
    stripped, _had = _strip_block(text)
    servers = tomllib.loads(stripped).get("mcp_servers", {}) if stripped else {}
    if isinstance(servers, dict) and SERVER_NAME in servers:
        raise ConfigError("conflict")
    prefix = stripped
    if prefix and not prefix.endswith("\n"):
        prefix += "\n"
    result = prefix + ("\n" if prefix else "") + toml_block(command)
    if result == text:
        return False
    try:
        parsed = tomllib.loads(result)
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"would break the file: {error}") from error
    if parsed.get("mcp_servers", {}).get(SERVER_NAME, {}).get("command") != command[0]:
        raise ConfigError("block not readable")
    backup(path)
    _atomic_write(path, result)
    return True


def toml_remove(path):
    if not path.is_file():
        return False
    text = _toml_text(path)
    stripped, had = _strip_block(text)
    if not had:
        return False
    try:
        tomllib.loads(stripped)
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(str(error)) from error
    backup(path)
    _atomic_write(path, stripped)
    return True


# ---------- carpetas de Skills ----------
SKILL_MARKER = ".bridge-projects-installer"


def skill_state(folder, source):
    skill = folder / "SKILL.md"
    if not folder.exists():
        return "absent"
    if not (folder / SKILL_MARKER).is_file():
        return "conflict"
    try:
        same = skill.read_bytes() == Path(source).read_bytes()
    except OSError:
        same = False
    return "connected" if same else "outdated"


def skill_add(folder, source):
    if folder.exists() and not (folder / SKILL_MARKER).is_file():
        raise ConfigError("conflict")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / SKILL_MARKER).write_text("Instalado por Bridge Projects. Se borra al desinstalar.\n", encoding="utf-8")
    _atomic_write(folder / "SKILL.md", Path(source).read_bytes().decode("utf-8"))
    return True


def skill_remove(folder):
    if not (folder / SKILL_MARKER).is_file():
        return False
    for name in ("SKILL.md", SKILL_MARKER):
        try:
            (folder / name).unlink()
        except FileNotFoundError:
            pass
    try:
        folder.rmdir()  # solo si quedó vacía
    except OSError:
        pass
    return True
