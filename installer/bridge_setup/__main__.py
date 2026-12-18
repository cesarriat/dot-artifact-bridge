"""BridgeProjects.exe. El usuario final solo abre la ventana; las opciones las usan el instalador y las pruebas."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
import traceback

from . import APP_ID, __version__


def _windows_setup():
    if sys.platform != "win32":
        return
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except (AttributeError, OSError):
        pass


def _report(text, out):
    if out:
        Path(out).write_text(text + "\n", encoding="utf-8")
    if sys.stdout:
        print(text, flush=True)


def _json(value):
    def plain(item):
        if hasattr(item, "to_dict"):
            return item.to_dict()
        if isinstance(item, dict):
            return {k: plain(v) for k, v in item.items()}
        if isinstance(item, list):
            return [plain(v) for v in item]
        return item
    return json.dumps(plain(value), indent=2, ensure_ascii=False)


def selftest(out=None):
    """Prueba del paquete armado en una computadora simulada (carpetas temporales)."""
    from dataclasses import replace
    import tkinter as tk
    from .bridge import bridge_dir, load_server
    from .center import Center
    from .env import Env
    from .ui import CenterWindow
    try:
        server = load_server()
        assert callable(server.open_projects) and (bridge_dir() / "SKILL.md").is_file()
        with tempfile.TemporaryDirectory() as folder:
            root_dir = Path(folder)
            home, roaming, local = root_dir / "home", root_dir / "Roaming", root_dir / "Local"
            claude = local / "Packages" / "Claude_pzs8sxrjxfjjc" / "LocalCache" / "Roaming" / "Claude"
            claude.mkdir(parents=True)
            (claude / "claude_desktop_config.json").write_text('{"mcpServers": {}}', encoding="utf-8")
            (home / ".codex").mkdir(parents=True)
            roaming.mkdir()
            env = replace(Env.current(), home=home, appdata=roaming, localappdata=local, codex_home=home / ".codex",
                          windows=True, which=lambda _name: None, processes=lambda: [],
                          probe_env={"HOME": str(home), "USERPROFILE": str(home), "LOCALAPPDATA": str(local),
                                     "APPDATA": str(roaming), "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
                                     "PATH": os.environ.get("PATH", "")})
            center = Center(env)
            outcomes = center.connect_ready()
            assert set(outcomes) == {"claude_desktop", "codex"}, outcomes
            config = json.loads((claude / "claude_desktop_config.json").read_text(encoding="utf-8"))
            assert config["mcpServers"]["bridge-projects"]["command"] == env.mcp_command()[0]
            health = center.snapshot(health=True)["server"]
            assert health["ok"], health
            root = tk.Tk(className="BridgeProjects")
            root.withdraw()
            window = CenterWindow(root, center, lang="es", sync=True)
            window.set_language("en")
            root.update_idletasks()
            root.destroy()
            log = center.uninstall_cleanup()
            config = json.loads((claude / "claude_desktop_config.json").read_text(encoding="utf-8"))
            assert config["mcpServers"] == {}, (config, log)
        _report(f"SELFTEST OK {__version__} tools {len(health['tools'])}", out)
        return 0
    except Exception:  # noqa: BLE001
        _report("SELFTEST FAILED\n" + traceback.format_exc(), out)
        return 1


def main(argv=None):
    parser = argparse.ArgumentParser(prog="BridgeProjects", description="Bridge Projects · estado y conexiones")
    parser.add_argument("--lang", choices=("es", "en"))
    parser.add_argument("--after-install", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--uninstall-cleanup", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--status", action="store_true", help="estado en JSON (soporte)")
    parser.add_argument("--selftest", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--selftest-out", help=argparse.SUPPRESS)
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    _windows_setup()
    if args.selftest:
        return selftest(args.selftest_out)

    from .center import Center
    from .env import Env
    env = Env.current()
    center = Center(env)
    if args.uninstall_cleanup:
        try:
            center.uninstall_cleanup()
        except Exception:  # noqa: BLE001  (nunca frena la desinstalación)
            pass
        return 0
    if args.status:
        _report(_json(center.snapshot(health=True)), None)
        return 0

    import tkinter as tk
    from revisar_propuestas import i18n as review_i18n
    from revisar_propuestas.settings import Settings
    from . import state
    from .ui import CenterWindow
    if args.after_install:
        state.record(env, "install")
    settings = Settings()
    lang = args.lang or settings.language() or review_i18n.detect_language()
    root = tk.Tk(className="BridgeProjects")
    try:
        icon = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2] / "review-ui")) / "assets" / "icon.png"
        root.iconphoto(True, tk.PhotoImage(file=str(icon)))
    except tk.TclError:
        pass
    CenterWindow(root, center, lang=lang, settings=settings, welcome=args.after_install)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
