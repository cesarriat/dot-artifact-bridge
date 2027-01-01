"""Acceso a Bridge Projects. Reutiliza open_projects() y Projects; no duplica ninguna regla.

En la app instalada, el empaquetado copia server.py, windows_home.py y dot_artifact_bridge/
en la carpeta «bridge». En una copia del repositorio se usan los archivos originales.
"""
import importlib.util
from pathlib import Path
import sqlite3  # noqa: F401  (también lo usa projects.py; así el empaquetado lo incluye)
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MODULE = "bridge_projects_server"


class BackendError(Exception):
    """Error que la ventana muestra con un mensaje claro."""

    def __init__(self, kind, detail=""):
        super().__init__(detail or kind)
        self.kind = kind  # missing | permission | storage | integrity
        self.detail = detail


class ReviewConflict(Exception):
    """La propuesta ya no estaba pendiente. No se reintenta la decisión."""


def _layouts():
    bundle = Path(getattr(sys, "_MEIPASS", HERE.parent)) / "bridge"
    yield bundle / "server.py", [bundle]
    repo = HERE.parents[1]
    yield repo / "projects" / "server.py", [repo / "src", repo / "scripts"]


def load_server():
    """Importa server.py de Bridge Projects (sin iniciar el MCP) y devuelve el módulo."""
    if MODULE in sys.modules:
        return sys.modules[MODULE]
    for server, paths in _layouts():
        if server.is_file() and all(p.is_dir() for p in paths):
            for path in reversed(paths):
                if str(path) not in sys.path:
                    sys.path.insert(0, str(path))
            spec = importlib.util.spec_from_file_location(MODULE, server)
            module = importlib.util.module_from_spec(spec)
            sys.modules[MODULE] = module
            try:
                spec.loader.exec_module(module)
            except Exception:
                sys.modules.pop(MODULE, None)
                raise
            if not hasattr(module, "open_projects") or not hasattr(module, "Projects"):
                sys.modules.pop(MODULE, None)
                continue
            return module
    raise BackendError("missing", "Bridge Projects server.py")


def _classify(error):
    if isinstance(error, BackendError):
        return error
    if isinstance(error, PermissionError):
        return BackendError("permission", str(error))
    if isinstance(error, sqlite3.Error):
        return BackendError("storage", str(error))
    if isinstance(error, ValueError):
        return BackendError("integrity", str(error))
    if isinstance(error, OSError):
        return BackendError("permission", str(error))
    return BackendError("storage", f"{type(error).__name__}: {error}")


class ReviewService:
    """Capa fina sobre Projects: agrupa lecturas y traduce errores para la ventana."""

    def __init__(self, opener):
        self._opener = opener
        self._store = None

    @classmethod
    def default(cls):
        return cls(lambda: load_server().open_projects())

    @classmethod
    def from_directory(cls, directory):
        return cls(lambda: load_server().Projects(Path(directory)))

    @property
    def store(self):
        if self._store is None:
            try:
                self._store = self._opener()
            except Exception as error:  # noqa: BLE001
                raise _classify(error) from error
        return self._store

    @property
    def location(self):
        return str(self.store.path.parent)

    def _call(self, fn, *args):
        try:
            return fn(*args)
        except Exception as error:  # noqa: BLE001
            raise _classify(error) from error

    def projects(self):
        """Proyectos con su cantidad de pendientes (None si el proyecto no pasa el control)."""
        result = []
        for item in self._call(self.store.projects):
            try:
                self.store.pending(item["id"])  # Keep the integrity check for the first page.
                count = self.store.counts(item["id"])["pending"]
            except ValueError:
                count = None
            except Exception as error:  # noqa: BLE001
                raise _classify(error) from error
            result.append(dict(item, pending=count))
        return result

    def project(self, project_id):
        return self._call(self.store.get, project_id)

    def pending(self, project_id):
        return self._call(self.store.pending, project_id)

    def approved(self, project_id, after=0):
        return self._call(self.store.approved, project_id, after)

    def counts(self, project_id):
        return self._call(self.store.counts, project_id)

    def decisions(self, project_id):
        return self._call(self.store.decisions, project_id)

    def decide(self, project_id, record_id, decision):
        """Solo se llama tras una confirmación humana explícita en la ventana."""
        if decision not in ("approve", "reject"):
            raise ValueError("decision")
        try:
            return self.store.review(project_id, record_id, decision)
        except ValueError as error:
            raise ReviewConflict(str(error)) from error
        except Exception as error:  # noqa: BLE001
            raise _classify(error) from error


DEMO_PROJECTS = [
    ("Precios de materiales (demo)", "Comparar precios semanales de materiales de obra",
     {"producto": "text", "proveedor": "text", "precio": "number", "moneda": "text",
      "fecha": "date", "oferta": "boolean"},
     "Planilla de presupuestos", "semanal",
     [{"producto": "Cemento Portland 50 kg", "proveedor": "Corralón Norte (ficticio)", "precio": 12850.5,
       "moneda": "ARS", "fecha": "2026-12-15", "oferta": False},
      {"producto": "Arena gruesa m³", "proveedor": "Áridos del Sur (ficticio)", "precio": 38900,
       "moneda": "ARS", "fecha": "2026-12-16", "oferta": True},
      {"producto": "Hierro 8 mm x 12 m", "proveedor": "Metales Demo", "precio": 9420,
       "moneda": "ARS", "fecha": "2026-12-16", "oferta": False},
      {"producto": "Ladrillo hueco 12x18x33 <b>texto literal</b> https://ejemplo.invalid",
       "proveedor": "Ejemplo de valor largo: este texto muestra cómo se ve una descripción extensa que "
                    "ocupa varias líneas sin cortarse ni interpretarse como enlace o formato.",
       "precio": 1234567.25, "moneda": "ARS", "fecha": "2026-12-17", "oferta": True}],
     2),
    ("English Journey (demo)", "Practice phrasal verbs that I missed",
     {"phrase": "text", "meaning": "text", "level": "text", "example": "text"},
     "Claude Artifact", "manual",
     [{"phrase": "look up", "meaning": "buscar (en un diccionario)", "level": "B1",
       "example": "I looked up the word in the dictionary."},
      {"phrase": "give up", "meaning": "rendirse, dejar de intentar", "level": "B1",
       "example": "Don't give up on your English goals."}],
     1),
]


def seed_demo(store):
    """Datos ficticios para la demostración y las pruebas. Nunca toca la base real."""
    for name, goal, fields, destination, cadence, rows, approve in DEMO_PROJECTS:
        project = store.create(name, goal, fields, destination, cadence)
        records = [store.propose(project["id"], row) for row in rows]
        for record in records[:approve]:
            store.review(project["id"], record["id"], "approve")
    return store


def demo_service(*, budget=False, lang="es"):
    folder = tempfile.TemporaryDirectory(prefix="revisar-propuestas-demo-")
    service = ReviewService.from_directory(folder.name)
    if budget:
        # These decisions are fixtures, created only in this disposable store.
        store = service.store
        en = lang == "en"
        project = store.create("Budget review" if en else "Control de presupuesto",
                               "Check amounts before publishing" if en else "Revisar importes antes de publicar",
                               {"usd": "number", "item": "text"},
                               "Purchasing" if en else "Compras")
        pid = project["id"]
        item = "Design" if en else "Diseño"
        for amount, decision in [(12500, "reject"), (1250, "approve")]:
            row = store.propose(pid, {"item": item, "usd": amount})
            store.review(pid, row["id"], decision)
        store.propose(pid, {"item": "Hosting", "usd": 850})
    else:
        seed_demo(service.store)
    service.demo_folder = folder  # se borra al cerrar
    return service
