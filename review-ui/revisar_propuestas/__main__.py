"""Inicio de «Revisar propuestas». El usuario final solo abre el acceso directo, sin opciones."""
import argparse
from pathlib import Path
import sys
import traceback

from . import APP_ID, __version__


def _windows_setup():
    if sys.platform != "win32":
        return
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # texto nítido en pantallas con escala
    except (AttributeError, OSError):
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)  # ícono propio en la barra
    except (AttributeError, OSError):
        pass


def _report(text, out):
    if out:
        Path(out).write_text(text + "\n", encoding="utf-8")
    if sys.stdout:
        print(text, flush=True)


def selftest(out=None):
    """Prueba del paquete instalado con datos ficticios temporales (la usa el armado automático)."""
    import tkinter as tk
    from .app import App
    from .backend import load_server, demo_service
    from .settings import MemorySettings
    try:
        server = load_server()
        assert callable(server.open_projects) and hasattr(server, "Projects")
        service = demo_service()
        root = tk.Tk(className="RevisarPropuestas")
        root.withdraw()
        app = App(root, service, lang="es", settings=MemorySettings("es"), demo=True)
        app.confirm = lambda *_args: True
        project = next(item for item in service.projects() if item["pending"])
        app.select_project(project["id"])
        before = len(app.history_ids())
        app.select_pending(app.pending_ids()[0])
        result = app.decide("approve")
        assert result and result["status"] == "approved", result
        assert len(app.history_ids()) == before + 1
        app.confirm = lambda *_args: False
        pending = app.pending_ids()
        if pending:
            app.select_pending(pending[0])
            assert app.decide("reject") is None and app.pending_ids() == pending
        app.set_language("en")
        assert app.root.title().startswith("Review proposals")
        root.update_idletasks()
        root.destroy()
        service.demo_folder.cleanup()
        _report(f"SELFTEST OK {__version__} tk {tk.TkVersion}", out)
        return 0
    except Exception:  # noqa: BLE001
        _report("SELFTEST FAILED\n" + traceback.format_exc(), out)
        return 1


def main(argv=None):
    parser = argparse.ArgumentParser(prog="revisar-propuestas", description="Revisar propuestas · Bridge Projects")
    demos = parser.add_mutually_exclusive_group()
    demos.add_argument("--demo-budget", action="store_true",
                       help="historial ficticio de presupuestos / temporary budget history")
    demos.add_argument("--demo", action="store_true", help="datos ficticios temporales / temporary demo data")
    demos.add_argument("--data", type=Path, help=argparse.SUPPRESS)  # solo desarrollo y pruebas
    parser.add_argument("--lang", choices=("es", "en"))
    parser.add_argument("--selftest", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--selftest-out", help=argparse.SUPPRESS)
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    _windows_setup()
    if args.selftest:
        return selftest(args.selftest_out)

    import tkinter as tk
    from . import i18n
    from .app import App
    from .backend import ReviewService, demo_service
    from .settings import MemorySettings, Settings

    is_demo = args.demo or args.demo_budget
    if is_demo:
        settings = MemorySettings(args.lang)
        service = demo_service(budget=args.demo_budget, lang=args.lang or settings.language() or i18n.detect_language())
    elif args.data:
        service, settings = ReviewService.from_directory(args.data), MemorySettings(args.lang)
    else:
        service, settings = ReviewService.default(), Settings()
    lang = args.lang or settings.language() or i18n.detect_language()
    root = tk.Tk(className="RevisarPropuestas")
    app = App(root, service, lang=lang, settings=settings, demo=is_demo)
    if args.demo_budget:
        app.show_view("decisions")
    root.mainloop()
    folder = getattr(service, "demo_folder", None)
    if folder:
        folder.cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
