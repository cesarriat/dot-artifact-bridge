"""Stateless MCP JSON responses over POST. Review is deliberately absent."""
import json
from fastapi import HTTPException, Request, Response
from starlette.concurrency import run_in_threadpool
from .events import event_definition
from .event_pilot import PROTOCOLS, encode
from .protocol import validate


def install(app,prefix,access,insert,published,dispatcher):
    def invoke(request,tenant,project,method,p):
        with access(request,tenant,project,"read") as (db,actor):
            claims = request.state.claims
            if method == "initialize":
                version = p.get("protocolVersion")
                caps = {"tools":{}}
                if dispatcher:
                    caps["events"] = {}
                return {"protocolVersion":version if version in PROTOCOLS else "2025-11-25",
                        "serverInfo":{"name":"bridge-workspaces","version":"0.9.0a1"},"capabilities":caps}
            if method == "ping":
                return {}
            if dispatcher and method == "events/list":
                return {"events":[event_definition()]}
            if dispatcher and method in ("events/subscribe","events/unsubscribe"):
                return dispatcher.subscribe(db,actor,claims["client_id"],tenant,project,p,
                                            method=="events/unsubscribe",claims["exp"])
            if method == "tools/list":
                def tool(name,desc,props,required,read):
                    return {"name":name,"description":desc,"inputSchema":{"type":"object",
                        "properties":props,"required":required,"additionalProperties":False},
                        "annotations":{"readOnlyHint":read,"destructiveHint":False,"idempotentHint":True}}
                allowed = {r["permission"] for r in db.execute(
                    "SELECT permission FROM bridge8.members WHERE actor=%s",(actor,))
                    if "bridge:"+r["permission"] in claims["scope"].split()}
                tools = [tool("list_publications","Read up to twenty approved records after a sequence.",
                              {"after":{"type":"integer","minimum":0}},[],True),
                         tool("get_publication","Read an approved record by ID.",
                              {"id":{"type":"string"}},["id"],True)]
                if allowed & {"propose","feedback"}:
                    tools.append(tool("submit_candidate","Submit a v0.3 candidate for independent review.",
                                      {"candidate":{"type":"object"}},["candidate"],False))
                return {"tools":tools}
            if method != "tools/call":
                raise LookupError
            args = p.get("arguments",{})
            if not isinstance(args,dict):
                raise ValueError
            name = p.get("name")
            if name=="get_publication" and set(args)=={"id"} and isinstance(args["id"],str):
                data = db.execute("""SELECT id,candidate,publication_seq FROM bridge8.records
                    WHERE state='approved' AND id=%s""",(args["id"],)).fetchone()
                if not data:
                    raise ValueError
            elif name=="list_publications" and set(args)<={"after"}:
                after = args.get("after",0)
                if type(after) is not int or not 0<=after<2**63:
                    raise ValueError
                data = {"records":published(request,tenant,project,after)}
            elif name=="submit_candidate" and set(args)=={"candidate"}:
                candidate = args["candidate"]
                key,_ = validate(candidate)
                if candidate["project"] != project:
                    raise ValueError
                data = insert(request,tenant,project,candidate,key)
            else:
                raise ValueError
            return {"content":[{"type":"text","text":encode(data)}],"structuredContent":data}

    @app.post(prefix+"/mcp")
    async def mcp(request:Request,tenant:str,project:str):
        if request.headers.get("origin") or request.headers.get("content-type","").split(";")[0]!="application/json":
            raise HTTPException(403)
        raw = bytearray()
        async for chunk in request.stream():
            raw.extend(chunk)
            if len(raw)>65536:
                raise HTTPException(413)
        def unique(pairs):
            if len(dict(pairs))!=len(pairs):
                raise ValueError
            return dict(pairs)
        try:
            payload = json.loads(raw,object_pairs_hook=unique)
            if not isinstance(payload,dict) or payload.get("jsonrpc")!="2.0" or not isinstance(payload.get("method"),str):
                raise ValueError
        except (ValueError,RecursionError):
            raise HTTPException(400) from None
        if "id" not in payload:
            return Response(status_code=202)
        if type(payload["id"]) not in (int,str):
            raise HTTPException(400)
        reply = {"jsonrpc":"2.0","id":payload["id"]}
        try:
            params = payload.get("params",{})
            if not isinstance(params,dict):
                raise ValueError
            reply["result"] = await run_in_threadpool(invoke,request,tenant,project,payload["method"],params)
        except (ValueError,TypeError,KeyError):
            reply["error"] = {"code":-32602,"message":"Invalid parameters or unavailable record"}
        except LookupError:
            reply["error"] = {"code":-32601,"message":"Method not found"}
        return reply
