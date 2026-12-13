"""Private entry point installed next to dot_artifact_bridge. No automatic network listener."""
import asyncio
from pathlib import Path
import sys

HOME = Path(__file__).resolve().parent
DATA = HOME / "synthetic"
sys.path.insert(0, str(HOME))


async def check():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(command=sys.executable, args=["-I", str(HOME / "bridge.py"), "serve"])
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            names = {t.name for t in (await session.list_tools()).tools}
            if names != {"server_info", "propose_demo_pack", "get_demo_record",
                         "list_demo_publications", "submit_demo_feedback"}:
                raise RuntimeError("Unexpected MCP tool list")
            response = await session.call_tool("server_info", {})
            info = response.structuredContent or {}
            if response.isError or info.get("synthetic_only") is not True or info.get("human_review_required") is not True:
                raise RuntimeError("Unexpected pilot policy")
            print("Local MCP OK. Five tools, synthetic only, human review required. Cloud access untested.")


def main():
    if sys.platform != "win32":
        import os
        os.umask(0o077)
    extra = sys.argv[2:]
    action = sys.argv[1] if len(sys.argv) > 1 else "check"
    if action == "check":
        asyncio.run(check())
    elif action == "serve":
        from dot_artifact_bridge.pilot_mcp import make_server, open_store
        make_server(open_store(DATA)).run(transport="stdio")
    elif action in ("pending", "approve", "reject", "approve-notify", "status", "events", "consumer"):
        from dot_artifact_bridge import publication_pilot, pilot_http
        sys.argv = [sys.argv[0], "--directory", str(DATA)]
        if action == "consumer":
            pilot_http.main()
        else:
            sys.argv.extend(["serve" if action == "events" else action, *extra])
            publication_pilot.main()
    else:
        raise SystemExit("Choose check, serve, status, pending, approve, reject, approve-notify, events or consumer")


if __name__ == "__main__":
    main()
