"""bridge-projects-mcp.exe: el servidor MCP de Bridge Projects sin Python instalado.

Ejecuta projects/server.py tal cual (open_projects + make_server). Solo habla por stdio:
no abre puertos ni se conecta a internet.
"""
import sys


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    import mcp.server.fastmcp  # noqa: F401  (así el empaquetado incluye el SDK de MCP)
    del mcp
    from .bridge import load_server
    server = load_server()
    if "--check" in argv:
        import asyncio
        import json
        app = server.make_server(server.open_projects())
        tools = sorted(tool.name for tool in asyncio.run(app.list_tools()))
        print(json.dumps({"ok": True, "tools": tools}), flush=True)
        return 0
    server.make_server(server.open_projects()).run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
