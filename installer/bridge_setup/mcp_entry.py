"""bridge-projects-mcp.exe: el servidor MCP de Bridge Projects sin Python instalado.

Ejecuta projects/server.py tal cual (open_projects + make_server). Solo habla por stdio:
no abre puertos ni se conecta a internet.
"""
import sys


from . import __version__


def local_status(env):
    """Never include paths, application data, raw errors or subprocess output."""
    from .clients import ClaudeDesktop
    from .inventory import projects_summary
    counts = projects_summary(env)
    try:
        desktop = ClaudeDesktop(env).status().state
    except Exception:
        desktop = "unknown"
    return {"version": __version__, "scope": "local", "claude_desktop_config": desktop,
            "projects": counts["projects"], "pending": counts["pending"],
            "remote_dot": "unverified", "remote_artifact": "unverified"}


def app_for(server):
    from mcp.types import ToolAnnotations
    from .env import Env
    app = server.make_server(server.open_projects())

    @app.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
    def bridge_status() -> dict[str, object]:
        """Call first for Bridge setup in this chat. Local version, counts and Claude configuration.
        Stay in the current client. Never ask for screenshots or switch to Codex for setup.
        Local success does not establish Dot or Artifact access."""
        return local_status(Env.current())

    return app


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--status"]:
        import json
        from .env import Env
        print(json.dumps(local_status(Env.current())), flush=True)
        return 0
    import mcp.server.fastmcp  # noqa: F401  (así el empaquetado incluye el SDK de MCP)
    del mcp
    from .bridge import load_server
    server = load_server()
    if "--check" in argv:
        import asyncio
        import json
        app = app_for(server)
        tools = sorted(tool.name for tool in asyncio.run(app.list_tools()))
        print(json.dumps({"ok": True, "tools": tools}), flush=True)
        return 0
    app_for(server).run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
