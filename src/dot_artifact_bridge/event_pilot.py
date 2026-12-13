"""Isolated single-workspace, synthetic MCP Events experiment over HTTP.

No access to the existing pilot DB. No remote emit or approval tool.
Use only on loopback behind a private, workspace-scoped Secure MCP Tunnel.
Production public hosting requires its own authenticated multi-tenant service.
"""
import argparse
from contextlib import closing, contextmanager
import base64
import hashlib
import hmac
import http.client
import ipaddress
import json
import os
import re
import secrets
import socket
import sqlite3
import ssl
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from .events import signed_webhook

NAME = "bridge.pilot.ready"
CHALLENGE = re.compile(r"BRIDGE-EVENT-[a-zA-Z0-9-]{8,64}", re.ASCII)
SCHEMA = {"type": "object", "properties": {"challenge": {"type": "string", "pattern": "^BRIDGE-EVENT-[a-zA-Z0-9-]{8,64}$"}}, "required": ["challenge"], "additionalProperties": False}
DEFINITION = {"name": NAME, "description": "A local operator emitted a synthetic bridge connectivity challenge.", "delivery": ["webhook"], "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}, "payloadSchema": SCHEMA}
PROTOCOLS = {"2025-03-26", "2025-06-18", "2025-11-25"}
TTL = 3600
MAX_BODY = 32768


def utc(t=None):
    return datetime.fromtimestamp(time.time() if t is None else t, timezone.utc).isoformat()


def encode(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def secret_ok(value):
    try:
        return isinstance(value, str) and value.startswith("whsec_") and 24 <= len(base64.b64decode(value[6:], validate=True)) <= 64
    except ValueError:
        return False


def callback_parts(url):
    if not isinstance(url, str) or len(url) > 4096 or not url.isascii() or any(ord(c) <= 32 or ord(c) == 127 for c in url) or "\\" in url:
        raise ValueError("invalid callback")
    p = urlsplit(url)
    if p.scheme != "https" or not p.hostname or p.username is not None or p.password is not None or p.fragment or p.port not in (None, 443):
        raise ValueError("invalid callback")
    if not re.fullmatch(r"[a-zA-Z0-9.-]+", p.hostname) or "." not in p.hostname or p.hostname.endswith("."):
        raise ValueError("invalid callback host")
    return p


def public_addresses(host, resolver=socket.getaddrinfo):
    addresses = {x[4][0] for x in resolver(host, 443, type=socket.SOCK_STREAM)}
    for value in addresses:
        ip = ipaddress.ip_address(value)
        if not ip.is_global or ip.is_multicast or ip.is_reserved or (ip.version == 6 and (ip.ipv4_mapped or ip.sixtofour or ip.teredo)):
            raise ValueError("non-public callback destination")
    if not addresses:
        raise ValueError("no callback address")
    return sorted(addresses)


def deliver(url, body, headers, allowed_hosts):
    p = callback_parts(url)
    if p.hostname not in allowed_hosts:
        raise ValueError("callback host is not explicitly allowed")
    ip = public_addresses(p.hostname)[0]
    class PinnedHTTPS(http.client.HTTPSConnection):
        def connect(self):
            sock = socket.create_connection((ip, 443), timeout=8)
            try:
                self.sock = ssl.create_default_context().wrap_socket(sock, server_hostname=p.hostname)
            except Exception:
                sock.close()
                raise
    conn = PinnedHTTPS(p.hostname, 443, timeout=8)
    try:
        conn.request("POST", (p.path or "/") + ("?" + p.query if p.query else ""), body=body, headers=headers)
        response = conn.getresponse()
        return response.status, response.read(4097)
    finally:
        conn.close()


def verification_headers(challenge, sub_id, secret):
    # Verification has its own message ID but no eventId in the control body.
    body = encode({"type": "verification", "challenge": challenge}).encode()
    msg_id = "msg_" + secrets.token_hex(16)
    ts = str(int(time.time()))
    key = base64.b64decode(secret[6:], validate=True)
    sig = base64.b64encode(hmac.digest(key, f"{msg_id}.{ts}.".encode() + body, "sha256")).decode()
    return body, {"Content-Type": "application/json", "webhook-id": msg_id, "webhook-timestamp": ts, "webhook-signature": "v1," + sig, "X-MCP-Subscription-Id": sub_id}


class CallbackError(Exception):
    pass


class Pilot:
    definition = DEFINITION
    filters = {}
    version = "0.6-event-pilot"
    filename = "events-pilot.sqlite3"

    def __init__(self, directory, sender=deliver, allowed_hosts=()):
        directory = Path(directory)
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = directory / self.filename
        self.sender = sender
        self.allowed_hosts = frozenset(allowed_hosts)
        with self.db() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS subscriptions(id TEXT PRIMARY KEY, url TEXT NOT NULL, secret TEXT NOT NULL, expires REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS outbox(sub TEXT NOT NULL, event TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, next REAL NOT NULL, delivered INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(sub,event));
            """)
        if os.name != "nt":
            self.path.chmod(0o600)

    @contextmanager
    def db(self):
        with closing(sqlite3.connect(self.path, timeout=10, isolation_level="IMMEDIATE")) as db, db:
            yield db

    def subscribe(self, p):
        url, secret = self.identity(p, True)
        sub = self.sub_id(url)
        # Reverify for every refresh (bounded pilot, not production caching).
        challenge = secrets.token_urlsafe(24)
        try:
            body, headers = verification_headers(challenge, sub, secret)
            status, result = self.sender(url, body, headers, self.allowed_hosts)
            received = json.loads(result) if len(result) <= 4096 else {}
            value = received.get("challenge") if isinstance(received, dict) else None
            if not 200 <= status < 300 or not isinstance(value, str) or not hmac.compare_digest(value, challenge):
                raise CallbackError("challenge_failed")
        except CallbackError:
            raise
        except Exception:
            raise CallbackError("callback_unreachable") from None
        exp = time.time() + TTL
        with self.db() as db:
            db.execute("DELETE FROM subscriptions WHERE expires <= ?", (time.time(),))
            db.execute("DELETE FROM outbox WHERE sub NOT IN (SELECT id FROM subscriptions)")
            if db.execute("SELECT count(*) FROM subscriptions WHERE id != ?", (sub,)).fetchone()[0] >= 5:
                raise ValueError("subscription limit")
            db.execute("INSERT INTO subscriptions VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET secret=excluded.secret, expires=excluded.expires", (sub, url, secret, exp))
        return {"id": sub, "refreshBefore": utc(exp - 300), "cursor": None, "truncated": False}

    def identity(self, p, subscribe):
        if p.get("name") != self.definition["name"] or p.get("arguments", {}) != self.filters or p.get("cursor") is not None:
            raise ValueError("invalid event/filter/cursor")
        d = p.get("delivery")
        if not isinstance(d, dict) or d.get("mode", None if subscribe else "webhook") != "webhook":
            raise ValueError("invalid delivery")
        url, secret = d.get("url"), d.get("secret")
        host = callback_parts(url).hostname
        if host not in self.allowed_hosts:
            # Host only, never secret, full URL, query, or request body.
            print("Callback hostname not allowlisted:", host, flush=True)
            raise CallbackError("destination_not_allowed")
        if subscribe and not secret_ok(secret):
            raise ValueError("invalid secret")
        return url, secret

    def sub_id(self, url):
        # The principal is the single authorized pilot workspace, enforced by the tunnel.
        return "sub_" + hashlib.sha256(encode(["single-private-workspace", self.definition["name"], self.filters, url]).encode()).hexdigest()

    def unsubscribe(self, p):
        url, _ = self.identity(p, False)
        sub = self.sub_id(url)
        with self.db() as db:
            db.execute("DELETE FROM subscriptions WHERE id=?", (sub,))
            db.execute("DELETE FROM outbox WHERE sub=?", (sub,))
        return {}

    def emit(self, challenge):
        if not isinstance(challenge, str) or not CHALLENGE.fullmatch(challenge):
            raise ValueError("synthetic challenge format required")
        event_id = "evt_" + hashlib.sha256(challenge.encode()).hexdigest()
        event = {"eventId": event_id, "name": NAME, "timestamp": utc(), "data": {"challenge": challenge}, "cursor": None}
        with self.db() as db:
            if db.execute("SELECT 1 FROM events WHERE id=?", (event_id,)).fetchone():
                return event_id
            if db.execute("SELECT count(*) FROM events").fetchone()[0] >= 100:
                raise ValueError("pilot event limit")
            db.execute("INSERT INTO events VALUES(?,?)", (event_id, encode(event)))
            db.execute("INSERT INTO outbox(sub,event,next) SELECT id,?,? FROM subscriptions WHERE expires>?", (event_id, time.time(), time.time()))
        return event_id

    def tick(self):
        # Single worker. Claim before sending so a crash retries after a delay.
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT o.sub,o.event,o.attempts,s.url,s.secret,e.body FROM outbox o JOIN subscriptions s ON s.id=o.sub JOIN events e ON e.id=o.event WHERE o.delivered=0 AND o.attempts<5 AND o.next<=? AND s.expires>? ORDER BY o.next LIMIT 1", (time.time(), time.time())).fetchone()
            if not row:
                return False
            sub, event_id, attempts, url, secret, value = row
            db.execute("UPDATE outbox SET attempts=attempts+1,next=? WHERE sub=? AND event=?", (time.time()+min(300, 10*2**attempts), sub, event_id))
        try:
            body, headers = signed_webhook(json.loads(value), sub, secret, int(time.time()))
            status, _ = self.sender(url, body, headers, self.allowed_hosts)
            if 200 <= status < 300:
                with self.db() as db:
                    db.execute("UPDATE outbox SET delivered=1 WHERE sub=? AND event=?", (sub, event_id))
                print("Webhook accepted:", event_id, flush=True)
        except Exception:
            # No raw callback URLs, secrets, or network error strings in logs.
            pass
        return True

    def status(self):
        with self.db() as db:
            return {"active_subscriptions": db.execute("SELECT count(*) FROM subscriptions WHERE expires>?", (time.time(),)).fetchone()[0],
                    "events": db.execute("SELECT count(*) FROM events").fetchone()[0],
                    "deliveries": [{"event_id": e, "attempts": a, "accepted": bool(d)} for e,a,d in db.execute("SELECT event,attempts,delivered FROM outbox ORDER BY event")]}

    def rpc(self, request):
        if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}
        method, p, rid = request["method"], request.get("params", {}), request.get("id")
        if "id" not in request:
            return None  # Notifications, including initialized.
        response = {"jsonrpc": "2.0", "id": rid}
        try:
            if not isinstance(p, dict):
                raise ValueError("params must be object")
            if method == "initialize":
                version = p.get("protocolVersion")
                result = {"protocolVersion": version if version in PROTOCOLS else "2025-11-25", "capabilities": {"tools": {}, "events": {}}, "serverInfo": {"name": "bridge-event-pilot", "version": self.version}}
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": [{"name": "server_info", "description": "Read synthetic event pilot status", "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}, "annotations": {"readOnlyHint": True}}]}
            elif method == "tools/call" and p.get("name") == "server_info" and p.get("arguments", {}) == {}:
                info = {"version": self.version, "synthetic_only": True, "events_enabled": True, **self.status()}
                result = {"content": [{"type": "text", "text": encode(info)}], "structuredContent": info}
            elif method == "events/list":
                result = {"events": [self.definition]}
            elif method == "events/subscribe":
                result = self.subscribe(p)
            elif method == "events/unsubscribe":
                result = self.unsubscribe(p)
            else:
                return {**response, "error": {"code": -32601, "message": "Method not found"}}
            return {**response, "result": result}
        except CallbackError as e:
            return {**response, "error": {"code": -32015, "message": "CallbackEndpointError", "data": {"reason": str(e)}}}
        except (ValueError, TypeError):
            return {**response, "error": {"code": -32602, "message": "Invalid parameters"}}


def create_app(pilot, port):
    import asyncio
    from contextlib import asynccontextmanager
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse, Response
    from starlette.routing import Route

    @asynccontextmanager
    async def lifespan(app):
        async def worker():
            while True:
                try:
                    await asyncio.to_thread(pilot.tick)
                except sqlite3.OperationalError:
                    print("SQLite worker unavailable, retrying", flush=True)
                await asyncio.sleep(1)
        task = asyncio.create_task(worker())
        try:
            yield
        finally:
            task.cancel()

    async def endpoint(request):
        if request.headers.get("host") not in {f"127.0.0.1:{port}", f"localhost:{port}"} or request.headers.get("origin") or request.url.query:
            return Response(status_code=403)
        if request.method != "POST":
            return Response(status_code=405, headers={"Allow": "POST"})
        body = bytearray()
        async for chunk in request.stream():
            body.extend(chunk)
            if len(body) > MAX_BODY:
                return Response(status_code=413)
        try:
            data = json.loads(body)
        except (ValueError, UnicodeError):
            return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}, status_code=400)
        result = await asyncio.to_thread(pilot.rpc, data)
        return Response(status_code=202) if result is None else JSONResponse(result, headers={"Cache-Control": "no-store"})

    return Starlette(routes=[Route("/mcp", endpoint, methods=["POST","GET","DELETE"])], lifespan=lifespan)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True)
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("command", choices=["serve", "emit", "status"])
    parser.add_argument("--challenge")
    args = parser.parse_args()
    hosts = os.environ.get("BRIDGE_EVENTS_CALLBACK_HOSTS", "").lower().split(",")
    pilot = Pilot(args.directory, allowed_hosts=[h.strip() for h in hosts if h.strip()])
    if args.command == "emit":
        print(encode({"event_id": pilot.emit(args.challenge), **pilot.status()}))
    elif args.command == "status":
        print(encode(pilot.status()))
    else:
        import uvicorn
        if not 1024 <= args.port <= 65535:
            parser.error("invalid port")
        uvicorn.run(create_app(pilot, args.port), host="127.0.0.1", port=args.port, access_log=False, proxy_headers=False, log_level="warning")


if __name__ == "__main__":
    main()
