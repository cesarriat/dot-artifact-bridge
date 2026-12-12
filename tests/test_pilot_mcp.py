import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from dot_artifact_bridge.pilot_mcp import open_store, pack_candidate


def test_stdio_pilot(tmp_path):
    async def run():
        params = StdioServerParameters(command=sys.executable, args=[
            "-m", "dot_artifact_bridge.pilot_mcp", "--directory", str(tmp_path), "serve"], env={"PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")})
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                tools = {t.name for t in (await session.list_tools()).tools}
                assert tools == {"server_info", "propose_demo_pack", "list_demo_publications", "get_demo_record", "submit_demo_feedback"}
                result = await session.call_tool("propose_demo_pack", {"challenge": "BRIDGE-0123456789abcdef"})
                assert not result.isError
                pending = result.structuredContent
                assert pending["status"] == "pending"
                assert (await session.call_tool("get_demo_record", {"record_id": pending["id"]})).isError
                assert (await session.call_tool("submit_demo_feedback", {"pack_id": pending["id"]})).isError
                duplicate = await session.call_tool("propose_demo_pack", {"challenge": "BRIDGE-0123456789abcdef"})
                assert duplicate.structuredContent == pending
                store = open_store(tmp_path)
                assert len(store.pending("english-journey")) == 1
                store.review(pending["id"], True, "test-human-fixture")
                read = await session.call_tool("get_demo_record", {"record_id": pending["id"]})
                assert read.structuredContent["payload"]["title"].endswith("BRIDGE-0123456789abcdef")
                feedback = await session.call_tool("submit_demo_feedback", {"pack_id": pending["id"]})
                assert not feedback.isError and feedback.structuredContent["status"] == "pending"
                assert (await session.call_tool("propose_demo_pack", {"challenge": "personal details"})).isError
                store.review(feedback.structuredContent["id"], True, "test-human-fixture")
                assert len(store.published("english-journey")) == 2
                assert not (await session.call_tool("list_demo_publications", {"after": 1})).isError
    asyncio.run(run())


def test_nonpilot_isolation(tmp_path):
    from dot_artifact_bridge.pilot_mcp import safe_published, is_pilot
    store = open_store(tmp_path)
    candidate = pack_candidate("BRIDGE-0123456789abcdef")
    candidate["rights"]["basis"] = "original"
    r = store.submit(candidate, "other")
    r = store.review(r["id"], True, "reviewer")
    assert not is_pilot(r)
    try:
        safe_published(store, r["id"])
    except LookupError:
        pass
    else:
        raise AssertionError("Nonpilot record was exposed")
