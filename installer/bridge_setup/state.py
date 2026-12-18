"""Registro de lo que hizo el instalador (versiones y cambios). Nunca guarda claves ni datos de proyectos."""
from datetime import datetime, timezone
import json

from . import __version__


def _path(env):
    return env.state_dir / "state.json"


def load(env):
    try:
        data = json.loads(_path(env).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def previous_version(env):
    """Versión anterior si hubo una actualización; si no, None."""
    data = load(env)
    value = data.get("previous_version") or data.get("version")
    return value if isinstance(value, str) and value != __version__ else None


def record(env, action, client="", detail=""):
    data = load(env)
    history = data.get("history") if isinstance(data.get("history"), list) else []
    history.append({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "action": action,
                    "client": client, "detail": str(detail)[:300]})
    if isinstance(data.get("version"), str) and data["version"] != __version__:
        data["previous_version"] = data["version"]
    data.update(version=__version__, history=history[-100:])
    try:
        env.state_dir.mkdir(parents=True, exist_ok=True)
        tmp = _path(env).with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(_path(env))
    except OSError:
        pass  # el registro es informativo
