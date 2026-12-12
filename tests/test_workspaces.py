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
        cls.key = rsa.generate_private_key(public_exponent=65537,key_size=2048)
        cls.app = create_app(DSN,ISS,"bridge",cls.key.public_key(),"panel")

    def setUp(self):
        with psycopg.connect(ADMIN) as db:
            db.execute("TRUNCATE bridge8.members,bridge8.records,bridge8.audit,bridge8.counters,bridge8.outbox")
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
