"""Preferencias de la ventana (solo el idioma). Fuera de la base de proyectos."""
import json
import os
from pathlib import Path


def settings_path():
    override = os.environ.get("REVISAR_PROPUESTAS_SETTINGS")
    if override:
        return Path(override)
    base = Path(os.environ["LOCALAPPDATA"]) if os.name == "nt" and os.environ.get("LOCALAPPDATA") else Path.home()
    return base / "DotArtifactBridge" / "review-ui.json"


class Settings:
    def __init__(self, path=None):
        self.path = Path(path) if path else settings_path()

    def load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def language(self):
        value = self.load().get("lang")
        return value if value in ("es", "en") else None

    def save_language(self, lang):
        try:
            if self.path.parent.is_symlink():
                return
            self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            data = self.load()
            data["lang"] = lang
            self.path.write_text(json.dumps(data), encoding="utf-8")
        except OSError:
            pass  # la preferencia es opcional


class MemorySettings:
    """Para la demostración y las pruebas: no escribe en el disco."""

    def __init__(self, lang=None):
        self.lang = lang

    def language(self):
        return self.lang

    def save_language(self, lang):
        self.lang = lang
