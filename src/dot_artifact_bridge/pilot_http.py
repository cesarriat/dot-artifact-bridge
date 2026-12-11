"""Authenticated stateless HTTP adapter for the private synthetic Claude pilot.

Never use a production database. Only exposes the consumer's synthetic tools.
The operator provides a fresh bearer credential via BRIDGE_CLAUDE_TOKEN.
"""
import argparse
import hmac
import os
import re
from pathlib import Path

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse

from .pilot_mcp import make_server, open_store

TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_-]{43,128}", re.ASCII)


class ConsumerGate:
    """Fail closed before MCP discovery or execution. No public health or admin routes."""
    def __init__(self, app, token, port):
        if not isinstance(token, str) or not TOKEN_PATTERN.fullmatch(token):
            raise ValueError("A fresh secure BRIDGE_CLAUDE_TOKEN is required (43+ URL-safe characters)")
        self.app = app
        self.token = ("Bearer " + token).encode("ascii")
        self.allowed_hosts = {f"127.0.0.1:{port}".encode(), f"localhost:{port}".encode()}

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            await self.app(scope, receive, send)
            return
        if scope["type"] != "http":
            return
        if scope["path"] != "/mcp" or scope.get("query_string"):
            await JSONResponse({"error": "not found"}, status_code=404)(scope, receive, send)
            return
        if scope["method"] != "POST":
            await JSONResponse({"error": "method not supported"}, status_code=405,
                               headers={"Allow": "POST"})(scope, receive, send)
            return
        auth = [v for k, v in scope["headers"] if k.lower() == b"authorization"]
        if len(auth) != 1 or not hmac.compare_digest(auth[0], self.token):
            await JSONResponse({"error": "unauthorized"}, status_code=401,
                               headers={"WWW-Authenticate": "Bearer", "Cache-Control": "no-store"})(scope, receive, send)
            return
        hosts = [v for k, v in scope["headers"] if k.lower() == b"host"]
        if len(hosts) != 1 or hosts[0].lower() not in self.allowed_hosts:
            await JSONResponse({"error": "invalid host"}, status_code=421)(scope, receive, send)
            return
        await self.app(scope, receive, send)


def create_consumer_app(store, token, port=8765):
    server = make_server(store)
    # Claude cannot propose packs or approve either kind of submission.
    server.remove_tool("propose_demo_pack")
    server.settings.stateless_http = True
    server.settings.json_response = True
    server.settings.max_request_body_size = 16 * 1024
    server.settings.transport_security = TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[f"127.0.0.1:{port}", f"localhost:{port}"],
        allowed_origins=[f"http://127.0.0.1:{port}", f"http://localhost:{port}"],
    )
    return ConsumerGate(server.streamable_http_app(), token, port)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, help="Existing synthetic pilot directory, shared with stdio")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Invalid port")
    directory = Path(args.directory).expanduser().resolve()
    if not (directory / "bridge-synthetic-pilot.sqlite3").is_file():
        parser.error("Existing synthetic pilot DB not found; refusing to create a second database")
    token = os.environ.get("BRIDGE_CLAUDE_TOKEN", "")
    if not TOKEN_PATTERN.fullmatch(token):
        parser.error("Set a fresh secure BRIDGE_CLAUDE_TOKEN in the local environment; do not pass it on the command line")
    app = create_consumer_app(open_store(directory), token, args.port)
    uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False,
                proxy_headers=False, log_level="warning")


if __name__ == "__main__":
    main()
