"""Disposable CI database only. No live identity provider or tunnel."""
import os
import time
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ADMIN = os.getenv("BRIDGE_TEST_ADMIN")
DSN = os.getenv("BRIDGE_TEST_APP")
if ADMIN and DSN:
    import jwt
    import psycopg
    from cryptography.hazmat.primitives.asymmetric import rsa
    from starlette.testclient import TestClient
    from dot_artifact_bridge.workspaces import create_app
    from dot_artifact_bridge.pilot_mcp import pack_candidate

ISS = "https://issuer.example"
ROOT = "/v8/red/english-journey"
BLUE = "/v8/blue/english-journey"


@unittest.skipUnless(ADMIN and DSN, "requires disposable PostgreSQL")
class WorkspaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with psycopg.connect(ADMIN, autocommit=True) as db:
            db.execute("CREATE ROLE bridge_app LOGIN PASSWORD 'ci-test'")
            db.execute((Path(__file__).parents[1]/"deploy/workspaces.sql").read_text(encoding="utf-8"))
            db.execute((Path(__file__).parents[1]/"deploy/events.sql").read_text(encoding="utf-8"))
        cls.key = rsa.generate_private_key(public_exponent=65537,key_size=2048)
        cls.app = create_app(DSN,ISS,"bridge",cls.key.public_key(),"panel")

    def setUp(self):
        with psycopg.connect(ADMIN) as db:
            db.execute("TRUNCATE bridge8.deliveries,bridge8.subscriptions,bridge8.members,bridge8.records,bridge8.audit,bridge8.counters,bridge8.outbox")
            for tenant, actor in [("red","producer"),("red","reviewer"),("blue","neighbor")]:
                for grant in ("propose","review","read","feedback","audit"):
                    db.execute("INSERT INTO bridge8.members VALUES(%s,'english-journey',%s,%s)",(tenant,actor,grant))
        self.client = TestClient(self.app)
        self.pack = pack_candidate("BRIDGE-0123456789abcdef")
        self.author = self.token("producer")
        self.human = self.token("reviewer")
        self.other = self.token("neighbor")

    def token(self, actor, **extra):
        claims = dict(sub=actor,iss=ISS,aud="bridge",client_id="panel",exp=int(time.time())+120,
                      iat=int(time.time()),scope="bridge:propose bridge:review bridge:read bridge:feedback bridge:audit")
        claims.update(extra)
        return {"Authorization":"Bearer "+jwt.encode(claims,self.key,algorithm="RS256",headers={"typ":"at+jwt"})}

    def add(self, root=ROOT, headers=None, candidate=None):
        res = self.client.post(root+"/candidates",headers=headers or self.author,json=candidate or self.pack)
        self.assertEqual(res.status_code,200,res.text)
        return res.json()["id"]

    def test_auth_and_roles(self):
        for headers in [{},self.token("producer",aud="another"),self.token("producer",exp=0),
                        self.token("producer",iss="https://elsewhere.example")]:
            self.assertEqual(self.client.get(ROOT+"/pending",headers=headers).status_code,401)
        for headers in [self.other,self.token("reviewer",scope="bridge:read"),self.token("reviewer",client_id="agent")]:
            self.assertEqual(self.client.get(ROOT+"/pending",headers=headers).status_code,403)
        self.assertEqual(self.client.get("/v8/red/arandu/pending",headers=self.human).status_code,403)
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertEqual(self.client.get("/review.js").status_code,200)

    def test_shared_id_separate_tenants(self):
        key = self.add()
        self.assertEqual(key,self.add(BLUE,self.other))
        self.assertEqual(self.client.post(ROOT+"/review/"+key+"/approve",headers=self.author).status_code,403)
        self.assertEqual(self.client.post(ROOT+"/review/"+key+"/approve",headers=self.human).json()["publication_seq"],1)
        self.assertEqual(self.client.get(BLUE+"/published",headers=self.other).json(),[])
        self.assertEqual(len(self.client.get(ROOT+"/published",headers=self.author).json()),1)
        self.assertEqual(len(self.client.get(BLUE+"/audit",headers=self.other).json()),1)
        with psycopg.connect(DSN) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM bridge8.records").fetchone()[0],0)

    def test_race_and_event(self):
        key = self.add()
        self.assertEqual(self.add(),key)
        def approve(k):
            return self.client.post(ROOT+"/review/"+k+"/approve",headers=self.human).status_code
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(approve,[key,key])),[200,409])
        feedback = dict(self.pack,kind="session_summary",payload={"pack_id":key,"correct":0,"total":1,"missed_verbs":["follow up"]})
        self.assertEqual(self.client.post(BLUE+"/candidates",headers=self.other,json=feedback).status_code,422)
        summary = self.add(candidate=feedback)
        self.assertEqual(approve(summary),200)
        with psycopg.connect(ADMIN) as db:
            self.assertEqual(db.execute("SELECT body->'data' FROM bridge8.outbox").fetchall(),
                             [({"project":"english-journey","record_id":summary,"publication_seq":2},)])

    def test_reject_and_revoke(self):
        key = self.add()
        self.assertEqual(len(self.client.get(ROOT+"/pending",headers=self.human).json()),1)
        self.assertEqual(self.client.post(ROOT+"/review/"+key+"/reject",headers=self.human).json()["status"],"rejected")
        self.assertEqual(self.client.get(ROOT+"/published",headers=self.author).json(),[])
        with psycopg.connect(ADMIN) as db:
            db.execute("DELETE FROM bridge8.members WHERE actor='reviewer'")
        self.assertEqual(self.client.get(ROOT+"/pending",headers=self.human).status_code,403)

    @unittest.skipUnless(os.getenv("BRIDGE_TEST_CHROME"),"requires Chrome")
    def test_human_review_browser(self):
        from playwright.sync_api import sync_playwright
        from urllib.parse import urlsplit
        def route(r):
            req = r.request
            response = self.client.request(req.method,urlsplit(req.url).path,headers=req.headers)
            r.fulfill(status=response.status_code,headers=dict(response.headers),body=response.content)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ["BRIDGE_TEST_CHROME"])
            for width in (390,1150):
                candidate = pack_candidate("BRIDGE-"+format(width,"016x"))
                key = self.add(candidate=candidate)
                page = browser.new_page(viewport={"width":width,"height":850})
                page.set_default_timeout(5000)
                page.route("**/*",route)
                page.goto("http://localhost:8400/")
                page.fill("#tenant","red")
                page.fill("#token",self.human["Authorization"][7:])
                page.click("#connect")
                page.wait_for_selector("article")
                self.assertTrue(page.evaluate("document.body.scrollWidth<=window.innerWidth"))
                page.on("dialog",lambda d:d.accept())
                page.get_by_text("Aprobar",exact=True).click()
                page.get_by_text("Decisión registrada.",exact=False).wait_for()
                page.click("#exit")
                self.assertEqual(page.input_value("#token"),"")
                records = self.client.get(ROOT+"/published",headers=self.author).json()
                self.assertEqual(records[-1]["id"],key)
                page.close()
            browser.close()

    def test_rollback_on_outbox_error(self):
        pack = self.add()
        self.client.post(ROOT+"/review/"+pack+"/approve",headers=self.human)
        feedback = dict(self.pack,kind="session_summary",payload={"pack_id":pack,"correct":1,"total":1})
        key = self.add(candidate=feedback)
        with psycopg.connect(ADMIN) as db:
            db.execute("REVOKE INSERT ON bridge8.outbox FROM bridge_app")
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.client.post(ROOT+"/review/"+key+"/approve",headers=self.human)
        finally:
            with psycopg.connect(ADMIN) as db:
                db.execute("GRANT INSERT ON bridge8.outbox TO bridge_app")
        self.assertEqual(self.client.get(ROOT+"/pending",headers=self.human).json()[0]["id"],key)
        self.assertEqual(self.client.post(ROOT+"/review/"+key+"/approve",headers=self.human).json()["publication_seq"],2)

    def test_mcp_to_postgres_webhook(self):
        from dot_artifact_bridge.dispatch import Dispatcher
        from dot_artifact_bridge.events import EVENT_NAME, signed_webhook
        from cryptography.fernet import Fernet
        import json, base64
        calls = []
        secret = "whsec_"+base64.b64encode(os.urandom(32)).decode()
        def send(url,body,headers,hosts):
            msg = json.loads(body)
            if msg.get("type")=="verification":
                return 200,json.dumps({"challenge":msg["challenge"]}).encode()
            self.assertEqual(signed_webhook(msg,headers["X-MCP-Subscription-Id"],secret,
                                            int(headers["webhook-timestamp"])),(body,headers))
            calls.append(msg)
            return (503 if len(calls)==1 else 204),b""
        worker = Dispatcher(DSN,Fernet.generate_key(),["callback.example"],send)
        client = TestClient(create_app(DSN,ISS,"bridge",self.key.public_key(),"panel",dispatcher=worker))
        def rpc(method,params,auth=None):
            r = client.post(ROOT+"/mcp",headers=auth or self.author,
                json={"jsonrpc":"2.0","id":1,"method":method,"params":params})
            return r.json()
        def tool(name,**args):
            return rpc("tools/call",{"name":name,"arguments":args})["result"]["structuredContent"]
        params = {"name":EVENT_NAME,"arguments":{"project":"english-journey"},
                  "delivery":{"mode":"webhook","url":"https://callback.example/test","secret":secret}}
        self.assertIn("error",rpc("events/subscribe",dict(params,arguments={"project":"other"})))
        self.assertIn("error",rpc("tools/call",{"name":"approve"}))
        self.assertEqual(rpc("events/subscribe",params)["result"]["id"],rpc("events/subscribe",params)["result"]["id"])
        key = tool("submit_candidate",candidate=self.pack)["id"]
        def approve(k):
            self.assertEqual(client.post(ROOT+"/review/"+k+"/approve",headers=self.human).status_code,200)
        approve(key)
        self.assertFalse(worker.tick("red","english-journey"))
        candidate = dict(self.pack,kind="session_summary",payload={"pack_id":key,"correct":0,"total":1})
        summary = tool("submit_candidate",candidate=candidate)["id"]
        self.assertFalse(worker.tick("red","english-journey"))
        approve(summary)
        self.assertFalse(worker.tick("blue","english-journey"))
        self.assertTrue(worker.tick("red","english-journey"))
        self.assertFalse(worker.tick("red","english-journey"))
        with psycopg.connect(ADMIN) as db:
            db.execute("UPDATE bridge8.deliveries SET due=now()")
        self.assertTrue(worker.tick("red","english-journey"))
        self.assertFalse(worker.tick("red","english-journey"))
        self.assertEqual(len(calls),2)
        self.assertEqual(calls[0],calls[1])
        self.assertEqual(calls[0]["data"],{"project":"english-journey","record_id":summary,"publication_seq":2})
        self.assertEqual(tool("get_publication",id=summary)["publication_seq"],2)
        short = dict(params, delivery={"url":params["delivery"]["url"]})
        self.assertIn("error",rpc("events/subscribe",short))
        self.assertEqual(rpc("events/unsubscribe",short)["result"],{})
        self.assertEqual(rpc("events/unsubscribe",params)["result"],{})
        rpc("events/subscribe",params)
        with psycopg.connect(ADMIN) as db:
            db.execute("DELETE FROM bridge8.members WHERE actor='producer' AND permission='read'")
            self.assertEqual(db.execute("SELECT count(*) FROM bridge8.subscriptions").fetchone()[0],0)

    @unittest.skipUnless(os.getenv("BRIDGE_TEST_CHROME"),"requires Chrome")
    def test_pkce_browser(self):
        from playwright.sync_api import sync_playwright
        from urllib.parse import urlsplit,parse_qs
        import httpx,hashlib,base64
        conf = {"PANEL_ORIGIN":"https://panel.example","AUTHORIZE_URL":ISS+"/authorize","TOKEN_URL":ISS+"/token"}
        sent = []
        def exchange(req):
            p = parse_qs(req.content.decode())
            self.assertEqual(p["code"],["single-use"])
            self.assertEqual(base64.urlsafe_b64encode(hashlib.sha256(p["code_verifier"][0].encode()).digest()).decode().rstrip("="),sent[0])
            sent.append("exchanged")
            return httpx.Response(200,json={"access_token":self.human["Authorization"][7:]})
        api = TestClient(
            create_app(DSN,ISS,"bridge",self.key.public_key(),"panel",login_settings=conf,login_transport=httpx.MockTransport(exchange)))
        self.assertEqual(api.post("/login/exchange",json={}).status_code,403)
        self.add()
        def route(r):
            req = r.request
            url = urlsplit(req.url)
            if url.hostname=="issuer.example":
                q = parse_qs(url.query)
                self.assertEqual(q["code_challenge_method"],["S256"])
                sent.append(q["code_challenge"][0])
                r.fulfill(status=302,headers={"location":conf["PANEL_ORIGIN"]+"/?code=single-use&state="+q["state"][0]})
                return
            response = api.request(req.method,url.path,headers=req.headers,content=req.post_data_buffer)
            r.fulfill(status=response.status_code,headers=dict(response.headers),body=response.content)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ["BRIDGE_TEST_CHROME"])
            page = browser.new_page()
            page.set_default_timeout(7000)
            page.route("**/*",route)
            page.goto(conf["PANEL_ORIGIN"]+"/?code=bad&state=wrong")
            page.wait_for_function("document.querySelector('#status').textContent.includes('No se pudo')")
            self.assertEqual(sent,[])
            page.reload()
            page.fill("#tenant","red")
            page.get_by_text("Iniciar sesión",exact=True).click()
            page.wait_for_selector("article")
            self.assertEqual(sent[1:],["exchanged"])
            self.assertEqual(page.url,conf["PANEL_ORIGIN"]+"/")
            self.assertEqual(page.evaluate("sessionStorage.length+localStorage.length"),0)
            browser.close()

    def test_bridge_mcp_permissions(self):
        from mcp import ClientSession
        import asyncio
        import httpx
        from mcp.client.streamable_http import streamable_http_client
        async def run():
            auth = self.token("producer",scope="bridge:read")
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),headers=auth) as http:
                async with streamable_http_client("https://panel.example"+ROOT+"/mcp",http_client=http) as (r,w,_):
                    async with ClientSession(r,w) as session:
                        await session.initialize()
                        names = {tool.name for tool in (await session.list_tools()).tools}
                        self.assertEqual(names,{"list_publications","get_publication"})
                        out = await session.call_tool("list_publications",{"after":0})
                        self.assertEqual(out.structuredContent,{"records":[]})
        asyncio.run(run())
