"""Public reviewer client with code + S256 PKCE. Fixed operator-provided endpoints."""
import os
import re
from urllib.parse import urlsplit
import httpx
from fastapi import HTTPException, Request


def config():
    if not os.getenv("BRIDGE_PANEL_ORIGIN"):
        return None
    return {k:os.environ["BRIDGE_"+k] for k in ("PANEL_ORIGIN","AUTHORIZE_URL","TOKEN_URL")}


def install(app, settings, client, audience, issuer, transport=None):
    if settings:
        for url in settings.values():
            u = urlsplit(url)
            if u.scheme!="https" or not u.hostname or u.username or u.password or u.fragment or u.query:
                raise ValueError("Fixed HTTPS endpoints required")
        origin = settings["PANEL_ORIGIN"]
        if urlsplit(origin).path:
            raise ValueError("Panel origin must omit trailing slash and path")

    @app.get("/login/config")
    def public_config():
        if not settings:
            return {"enabled":False}
        return {"enabled":True,"origin":origin,"client":client,"issuer":issuer,
                "authorize":settings["AUTHORIZE_URL"],"resource":audience}

    @app.post("/login/exchange")
    async def exchange(request: Request):
        if not settings or request.headers.get("origin")!=origin or request.headers.get("content-type")!="application/json":
            raise HTTPException(403)
        raw = bytearray()
        async for chunk in request.stream():
            raw.extend(chunk)
            if len(raw)>8192:
                raise HTTPException(413)
        import json
        try:
            p = json.loads(raw)
            if (not isinstance(p,dict) or not isinstance(p.get("code"),str) or not p["code"]
                    or not isinstance(p.get("verifier"),str) or not re.fullmatch("[A-Za-z0-9_-]{43,128}",p["verifier"])):
                raise ValueError
            async with httpx.AsyncClient(transport=transport,timeout=8,trust_env=False) as http:
                result = await http.post(settings["TOKEN_URL"], data={
                    "grant_type":"authorization_code","client_id":client,"code":p["code"],
                    "resource":audience,"redirect_uri":origin+"/","code_verifier":p["verifier"]})
                result.raise_for_status()
                token = result.json()["access_token"]
                if not isinstance(token,str) or not token:
                    raise ValueError
                return {"access_token":token}
        except (ValueError, KeyError, TypeError, RecursionError, httpx.HTTPError):
            raise HTTPException(400,"Login failed") from None
