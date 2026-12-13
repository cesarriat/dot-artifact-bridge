"""Private PostgreSQL webhook worker. One workspace per process."""
import argparse
import hashlib
import hmac
import json
import os
import secrets
import time
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from cryptography.fernet import Fernet
from .event_pilot import callback_parts, deliver, encode, secret_ok, utc, verification_headers
from .events import EVENT_NAME, signed_webhook


class Dispatcher:
    def __init__(self, dsn, key, hosts, sender=deliver):
        self.dsn = dsn
        self.cipher = Fernet(key)
        self.hosts = frozenset(hosts)
        self.sender = sender
        if not self.hosts or any(callback_parts("https://"+h).hostname != h for h in self.hosts):
            raise ValueError("Exact HTTPS callback hosts required")

    @classmethod
    def configured(cls, dsn):
        return cls(dsn,os.environ["BRIDGE_EVENT_KEY"],os.environ["BRIDGE_EVENTS_CALLBACK_HOSTS"].split(","))

    def subscribe(self, db, actor, client, tenant, project, params, cancel, expiry):
        d = params.get("delivery")
        if (params.get("name") != EVENT_NAME or params.get("arguments") != {"project":project}
                or params.get("cursor") is not None or not isinstance(d,dict)
                or d.get("mode", "webhook" if cancel else None) != "webhook"):
            raise ValueError
        url = d.get("url")
        host = callback_parts(url).hostname
        sid = "sub_"+hashlib.sha256(encode([tenant,project,actor,client,EVENT_NAME,url]).encode()).hexdigest()
        if cancel:
            db.execute("DELETE FROM bridge8.subscriptions WHERE sid=%s AND actor=%s",(sid,actor))
            return {}
        secret = d.get("secret")
        if host not in self.hosts or not secret_ok(secret):
            raise ValueError
        challenge = secrets.token_urlsafe(24)
        body, headers = verification_headers(challenge,sid,secret)
        try:
            status, response = self.sender(url,body,headers,self.hosts)
            if (not 200 <= status < 300 or len(response)>4096 or
                    not hmac.compare_digest(json.loads(response)["challenge"],challenge)):
                raise ValueError
        except Exception:
            raise ValueError("verification failed") from None
        expires = min(int(expiry),int(time.time())+3600)
        if expires <= time.time()+30:
            raise ValueError
        target = self.cipher.encrypt(encode([sid,url,secret]).encode())
        db.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",(sid,))
        db.execute("DELETE FROM bridge8.subscriptions WHERE sid=%s AND expires<=clock_timestamp()",(sid,))
        db.execute("""INSERT INTO bridge8.subscriptions(tenant,project,sid,actor,target,expires)
                      VALUES(%s,%s,%s,%s,%s,to_timestamp(%s))
                      ON CONFLICT(tenant,project,sid) DO UPDATE SET target=excluded.target,expires=excluded.expires""",
                   (tenant,project,sid,actor,target,expires))
        return {"id":sid,"refreshBefore":utc(expires-min(300,(expires-time.time())/2)),
                "cursor":None,"truncated":False}

    @contextmanager
    def connection(self,tenant,project):
        with psycopg.connect(self.dsn,row_factory=dict_row,connect_timeout=5) as db:
            if not db.execute("""SELECT 1 FROM pg_roles WHERE rolname=current_user AND
                    rolname='bridge_app' AND NOT rolsuper AND NOT rolbypassrls""").fetchone():
                raise RuntimeError("Dedicated role required")
            db.execute("SELECT set_config('bridge.tenant',%s,true),set_config('bridge.project',%s,true)",(tenant,project))
            yield db

    def tick(self,tenant,project):
        lease = secrets.token_hex(16)
        with self.connection(tenant,project) as db:
            row = db.execute("""SELECT d.sid,d.event_id,d.attempts,s.target,o.body
                FROM bridge8.deliveries d JOIN bridge8.subscriptions s USING(tenant,project,sid)
                JOIN bridge8.outbox o USING(tenant,project,event_id)
                WHERE NOT d.accepted AND d.attempts<5 AND d.due<=now() AND s.expires>now()
                ORDER BY d.due LIMIT 1 FOR UPDATE OF d SKIP LOCKED""").fetchone()
            if not row:
                return False
            sid, eid = row["sid"], row["event_id"]
            db.execute("""UPDATE bridge8.deliveries SET attempts=attempts+1,lease=%s,
                due=now()+interval '90 seconds' WHERE sid=%s AND event_id=%s""",(lease,sid,eid))
        ok = False
        try:
            bound,url,secret = json.loads(self.cipher.decrypt(row["target"]))
            if bound != sid or callback_parts(url).hostname not in self.hosts:
                raise ValueError
            body, headers = signed_webhook(row["body"],sid,secret,int(time.time()))
            status,_ = self.sender(url,body,headers,self.hosts)
            ok = 200 <= status < 300
        except Exception:
            pass  # Never log URLs, headers, secrets or callback payloads.
        with self.connection(tenant,project) as db:
            db.execute("""UPDATE bridge8.deliveries SET accepted=%s,lease=NULL,
                due=now()+make_interval(secs => %s) WHERE sid=%s AND event_id=%s AND lease=%s""",
                (ok,10*2**row["attempts"],sid,eid,lease))
        return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tenant")
    parser.add_argument("project")
    args = parser.parse_args()
    worker = Dispatcher.configured(os.environ["BRIDGE_DSN"])
    while True:
        try:
            if not worker.tick(args.tenant,args.project):
                time.sleep(2)
        except psycopg.OperationalError:
            time.sleep(5)


if __name__ == "__main__":
    main()
