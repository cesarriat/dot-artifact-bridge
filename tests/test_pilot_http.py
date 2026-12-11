"""Exercise the consumer HTTP boundary through actual MCP JSON-RPC requests."""
import secrets

from starlette.testclient import TestClient

from dot_artifact_bridge.pilot_http import create_consumer_app
from dot_artifact_bridge.pilot_mcp import open_store, pack_candidate


def test_http_consumer_boundary(tmp_path):
    token = secrets.token_urlsafe(32)
    store = open_store(tmp_path)
    pack = store.submit(pack_candidate("BRIDGE-0123456789abcdef"), "test-fixture")
    app = create_consumer_app(store, token)
    base = "http://127.0.0.1:8765"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json, text/event-stream"}
    with TestClient(app, base_url=base) as client:
        def rpc(method, params=None, auth=headers, path="/mcp"):
            return client.post(path, headers=auth, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})

        assert rpc("tools/list", auth={"Accept": headers["Accept"]}).status_code == 401
        assert rpc("tools/list", auth={**headers, "Authorization": "Bearer wrong"}).status_code == 401
        assert rpc("tools/list", auth={**headers, "Host": "untrusted.example"}).status_code == 421
        assert rpc("tools/list", path="/v3/review").status_code == 404
        assert client.get("/mcp", headers=headers).status_code == 405
        init = rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}})
        assert init.status_code == 200 and "result" in init.json()
        names = {t["name"] for t in rpc("tools/list").json()["result"]["tools"]}
        assert names == {"server_info", "list_demo_publications", "get_demo_record", "submit_demo_feedback"}

        def call(name, arguments):
            r = rpc("tools/call", {"name": name, "arguments": arguments})
            assert r.status_code == 200
            return r.json()["result"]

        assert call("get_demo_record", {"record_id": pack["id"]})["isError"]
        assert call("submit_demo_feedback", {"pack_id": pack["id"]})["isError"]
        store.review(pack["id"], True, "test-human")
        read = call("get_demo_record", {"record_id": pack["id"]})["structuredContent"]
        assert read["id"] == pack["id"] and read["publication_seq"] == 1
        assert call("propose_demo_pack", {"challenge": "BRIDGE-aaaaaaaaaaaaaaaa"})["isError"]
        assert call("approve", {"record_id": pack["id"]})["isError"]
        feedback = call("submit_demo_feedback", {"pack_id": pack["id"]})["structuredContent"]
        assert feedback["status"] == "pending"
        assert call("submit_demo_feedback", {"pack_id": pack["id"]})["structuredContent"] == feedback
        assert len(store.pending("english-journey")) == 1
        assert store.pending("english-journey")[0]["payload"]["pack_id"] == pack["id"]
        assert call("get_demo_record", {"record_id": feedback["id"]})["isError"]
