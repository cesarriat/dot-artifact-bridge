"""v0.9 alpha REST resource server. Use only with a dedicated issuer and isolated DB."""
import os
import re
from pathlib import Path
from contextlib import contextmanager

import jwt
import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from .events import feedback_event
from .protocol import parse_jsonl, validate, MAX_BYTES


def create_app(dsn, issuer, audience, public_key, reviewer_client, *, dispatcher=None, login_settings=None, login_transport=None):
    if not issuer.startswith("https://") or not all((dsn, audience, public_key, reviewer_client)):
        raise ValueError("Missing resource server settings")
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    prefix = "/v8/{tenant}/{project}"

    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; "
            "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        return response

    @contextmanager
    def access(request, tenant, project, permission):
        if not all(re.fullmatch("[a-z][a-z0-9-]{0,79}", p) for p in (tenant, project)):
            raise HTTPException(404)
        auth = request.headers.getlist("authorization")
        if len(auth) != 1 or not auth[0].startswith("Bearer "):
            raise HTTPException(401)
        token = auth[0][7:]
        try:
            claims = jwt.decode(token, public_key, algorithms=["RS256"], issuer=issuer,
                                audience=audience, options={"require":["sub","exp","iat","client_id","scope"]})
            if jwt.get_unverified_header(token).get("typ") != "at+jwt":
                raise HTTPException(401)
        except (jwt.InvalidTokenError, TypeError, ValueError, OverflowError):
            raise HTTPException(401) from None
        if not isinstance(claims["client_id"],str) or not claims["client_id"]:
            raise HTTPException(401)
        request.state.claims = claims
        actor = claims["sub"]
        if not isinstance(actor, str) or not actor.strip() or not isinstance(claims["scope"], str):
            raise HTTPException(401)
        if "bridge:"+permission not in claims["scope"].split():
            raise HTTPException(403)
        if permission in ("review","audit") and claims["client_id"] != reviewer_client:
            raise HTTPException(403)
        with psycopg.connect(dsn, row_factory=dict_row, connect_timeout=5) as db:
            role = db.execute("SELECT rolname,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user").fetchone()
            if role["rolsuper"] or role["rolbypassrls"] or role["rolname"] != "bridge_app":
                raise HTTPException(503, "Dedicated runtime role required")
            db.execute("SELECT set_config('bridge.tenant',%s,true),set_config('bridge.project',%s,true)", (tenant,project))
            if not db.execute("SELECT 1 FROM bridge8.members WHERE actor=%s AND permission=%s", (actor,permission)).fetchone():
                raise HTTPException(403)
            yield db, actor

    def audit(db, tenant, project, key, actor, action):
        db.execute("INSERT INTO bridge8.audit(tenant,project,id,actor,action) VALUES(%s,%s,%s,%s,%s)",
                   (tenant,project,key,actor,action))

    @app.post(prefix+"/candidates")
    async def propose(request: Request, tenant: str, project: str):
        from starlette.concurrency import run_in_threadpool
        body = bytearray()
        async for part in request.stream():
            body.extend(part)
            if len(body) > MAX_BYTES:
                raise HTTPException(413)
        try:
            candidate, = parse_jsonl([body.decode()])
            key, _ = validate(candidate)
        except (ValueError, TypeError, RecursionError, KeyError):
            raise HTTPException(422) from None
        if candidate["project"] != project:
            raise HTTPException(422)
        return await run_in_threadpool(insert, request, tenant, project, candidate, key)

    def insert(request, tenant, project, candidate, key):
        feedback = candidate["kind"] == "session_summary"
        with access(request,tenant,project,"feedback" if feedback else "propose") as (db,actor):
            def approved(ref):
                row = db.execute("SELECT candidate FROM bridge8.records WHERE id=%s AND state='approved'",(ref,)).fetchone()
                if not row:
                    raise HTTPException(422)
                return row["candidate"]
            if candidate.get("supersedes_id") and approved(candidate["supersedes_id"])["kind"] != candidate["kind"]:
                raise HTTPException(422)
            if feedback:
                p = candidate["payload"]
                pack = approved(p["pack_id"])
                if pack["kind"] != "phrasal_pack" or len(pack["payload"]["items"]) != p["total"]:
                    raise HTTPException(422)
                known = {i["verb"].strip().casefold() for i in pack["payload"]["items"]}
                if any(v.strip().casefold() not in known for v in p.get("missed_verbs",[])):
                    raise HTTPException(422)
            result = db.execute("""INSERT INTO bridge8.records(tenant,project,id,candidate,author)
                VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",(tenant,project,key,Jsonb(candidate),actor))
            if result.rowcount:
                audit(db,tenant,project,key,actor,"submitted")
            return {"id":key,"created":bool(result.rowcount)}

    @app.get(prefix+"/pending")
    def pending(request: Request, tenant: str, project: str):
        with access(request,tenant,project,"review") as (db,actor):
            return db.execute("""SELECT id,candidate,created FROM bridge8.records
                WHERE state='pending' AND author<>%s ORDER BY seq LIMIT 20""",(actor,)).fetchall()

    @app.post(prefix+"/review/{key}/{decision}")
    def review(request: Request, tenant: str, project: str, key: str, decision: str):
        if decision not in ("approve","reject"):
            raise HTTPException(422)
        with access(request,tenant,project,"review") as (db,actor):
            row = db.execute("SELECT * FROM bridge8.records WHERE id=%s FOR UPDATE",(key,)).fetchone()
            if not row or row["state"] != "pending":
                raise HTTPException(409)
            if row["author"] == actor:
                raise HTTPException(403)
            if validate(row["candidate"])[0] != key:
                raise HTTPException(409)
            seq = None
            state = "rejected"
            if decision == "approve":
                state = "approved"
                seq = db.execute("""INSERT INTO bridge8.counters(tenant,project,n) VALUES(%s,%s,1)
                    ON CONFLICT(tenant,project) DO UPDATE SET n=bridge8.counters.n+1 RETURNING n""",
                    (tenant,project)).fetchone()["n"]
            when = db.execute("""UPDATE bridge8.records SET state=%s,reviewer=%s,reviewed=clock_timestamp(),
                publication_seq=%s WHERE id=%s RETURNING reviewed""",(state,actor,seq,key)).fetchone()["reviewed"]
            audit(db,tenant,project,key,actor,state)
            if seq and row["candidate"]["kind"] == "session_summary":
                event = feedback_event(dict(row["candidate"],id=key,status=state,
                                            reviewed_at=when.isoformat(),publication_seq=seq))
                db.execute("INSERT INTO bridge8.outbox(tenant,project,event_id,body) VALUES(%s,%s,%s,%s)",
                           (tenant,project,event["eventId"],Jsonb(event)))
            return {"id":key,"status":state,"publication_seq":seq}

    @app.get(prefix+"/published")
    def published(request: Request, tenant: str, project: str, after: int=0):
        with access(request,tenant,project,"read") as (db,_):
            return db.execute("""SELECT id,candidate,publication_seq FROM bridge8.records
                WHERE state='approved' AND publication_seq>%s ORDER BY publication_seq LIMIT 20""",(after,)).fetchall()

    @app.get(prefix+"/audit")
    def history(request: Request, tenant: str, project: str):
        with access(request,tenant,project,"audit") as (db,_):
            return db.execute("SELECT id,actor,action,at FROM bridge8.audit ORDER BY at DESC LIMIT 50").fetchall()

    @app.get("/",response_class=HTMLResponse)
    def panel():
        return Path(__file__).with_name("review.html").read_text(encoding="utf-8")

    @app.get("/review.js")
    def script():
        from fastapi.responses import Response
        return Response(Path(__file__).with_name("review.js").read_bytes(),media_type="application/javascript")

    from . import login
    login.install(app,login_settings,reviewer_client,audience,issuer,login_transport)
    from .workspace_mcp import install
    install(app,prefix,access,insert,published,dispatcher)
    return app


def factory():
    from .dispatch import Dispatcher
    from .login import config
    worker = Dispatcher.configured(os.environ["BRIDGE_DSN"]) if os.getenv("BRIDGE_EVENT_KEY") else None
    return create_app(os.environ["BRIDGE_DSN"],os.environ["BRIDGE_ISSUER"],os.environ["BRIDGE_AUDIENCE"],
                      Path(os.environ["BRIDGE_PUBLIC_KEY"]).read_bytes(),os.environ["BRIDGE_REVIEW_CLIENT"], dispatcher=worker, login_settings=config())
