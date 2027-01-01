"""Qué hay en esta computadora: datos, instalaciones anteriores y prueba del servidor local."""
import asyncio
import os
from dataclasses import asdict, dataclass, field
import sqlite3

from . import __version__, state
from .clients import PYTHON_PLUGIN, ClaudeDesktop


@dataclass
class Item:
    key: str  # clave de i18n
    params: dict = field(default_factory=dict)
    kind: str = "kept"  # kept | warning | info

    def to_dict(self):
        return asdict(self)


def projects_summary(env):
    """Cuenta proyectos y pendientes sin modificar la base (lectura en modo solo lectura)."""
    path = env.store_path
    if not path.is_file():
        return {"exists": False, "projects": 0, "pending": 0, "path": str(path.parent)}
    try:
        db = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True, timeout=5)
        try:
            projects = db.execute("SELECT count(*) FROM projects").fetchone()[0]
            pending = db.execute("SELECT count(*) FROM proposals WHERE status='pending'").fetchone()[0]
        finally:
            db.close()
    except sqlite3.Error as error:
        return {"exists": True, "projects": None, "pending": None, "error": str(error), "path": str(path.parent)}
    return {"exists": True, "projects": projects, "pending": pending, "path": str(path.parent)}


def previous_installs(env):
    items = []
    before = state.previous_version(env)
    if before and before != __version__:
        items.append(Item("prev_upgrade", {"version": before}, "info"))
    runtime = env.data_root / PYTHON_PLUGIN
    if (runtime / ".bridge-local").is_file():
        items.append(Item("prev_python_plugin", {"path": str(runtime)}))
    if (env.data_root / "local-02").is_dir():
        items.append(Item("prev_demo", {"path": str(env.data_root / "local-02")}))
    extension = ClaudeDesktop(env).extension()
    if extension:
        items.append(Item("prev_extension", {"path": str(extension)}))
    standalone = env.localappdata / "Programs" / "Revisar propuestas" / "RevisarPropuestas.exe"
    if standalone.is_file():
        items.append(Item("prev_review", {"path": str(standalone.parent)}))
    for prefix, app in (("Claude_", "Claude Desktop"), ("OpenAI.", "ChatGPT / Codex")):
        for package in env.packages(prefix):
            copy = package / "LocalCache" / "Local" / "DotArtifactBridge" / "projects-v1" / "projects.sqlite3"
            if copy.is_file():
                items.append(Item("prev_virtual_store", {"app": app, "path": str(copy.parent)}, "warning"))
    return items


async def _probe(command, timeout, environ=None):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=command[0], args=command[1:], env=environ)
    with open(os.devnull, "w", encoding="utf-8") as quiet:  # los avisos del servidor no se muestran
        async with stdio_client(params, errlog=quiet) as streams:
            async with ClientSession(*streams) as session:
                await asyncio.wait_for(session.initialize(), timeout)
                tools = await asyncio.wait_for(session.list_tools(), timeout)
                status = await asyncio.wait_for(session.call_tool("bridge_status", {}), timeout)
                if status.isError or (status.structuredContent or {}).get("version") != __version__:
                    raise RuntimeError("Bridge MCP version mismatch")
                return sorted(tool.name for tool in tools.tools)


def server_health(env, timeout=45):
    """Inicia el servidor como lo haría una app de IA y le pide sus herramientas."""
    command = env.mcp_command()
    try:
        tools = asyncio.run(asyncio.wait_for(_probe(command, timeout, env.probe_env), timeout + 5))
    except Exception as error:  # noqa: BLE001
        return {"ok": False, "error": f"{type(error).__name__}: {error}"[:300], "command": command[0]}
    expected = {"bridge_status", "create_project", "get_project", "get_record_status",
                "list_approved", "list_projects", "propose_record"}
    return {"ok": set(tools) == expected, "tools": tools, "command": command[0]}
