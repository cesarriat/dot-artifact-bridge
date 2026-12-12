import asyncio, json, os, socket, subprocess, sys, tempfile, time, unittest
import unittest.mock
from pathlib import Path
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

class WireTest(unittest.TestCase):
    def test_wire(self):
        with tempfile.TemporaryDirectory() as d:
            with socket.socket() as s:
                s.bind(("127.0.0.1",0))
                port=s.getsockname()[1]
            base=f"http://127.0.0.1:{port}"
            env={**os.environ,"BRIDGE_V03_DB":d+"/wire.db","NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"}
            with unittest.mock.patch.dict(os.environ,{"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"}):
                for key in list(os.environ):
                    if key.lower() in {"http_proxy","https_proxy","all_proxy"}: os.environ.pop(key)
                p=subprocess.Popen([sys.executable,"-m","uvicorn","dot_artifact_bridge.service:app","--host","127.0.0.1","--port",str(port)],cwd=Path(__file__).parents[1],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                try:
                    for _ in range(100):
                        try:
                            if httpx.get(base+"/v3/published",params={"project":"english-journey"}).is_success: break
                        except httpx.HTTPError: pass
                        time.sleep(.1)
                    else: self.fail("server did not start")
                    asyncio.run(self.flow(base))
                finally:
                    p.terminate()
                    p.wait(timeout=10)
    async def flow(self,base):
        candidate=json.loads((Path(__file__).parents[1]/"examples/english-phrasal-pack.json").read_text(encoding="utf-8"))
        async with streamable_http_client(base+"/mcp") as (r,w,_):
            async with ClientSession(r,w) as session:
                await session.initialize()
                self.assertEqual({t.name for t in (await session.list_tools()).tools},{"propose","published_metadata"})
                out=await session.call_tool("propose",{"candidate":candidate})
                self.assertFalse(out.isError,str(out.content))
                receipt=out.structuredContent or json.loads(out.content[0].text)
                self.assertEqual(receipt["status"],"pending")
        self.assertEqual(httpx.get(base+"/v3/published",params={"project":"english-journey"}).json(),[])
        self.assertEqual(httpx.post(base+"/v3/review/"+receipt["id"],params={"approved":"true"}).status_code,200)
        async with streamable_http_client(base+"/mcp") as (r,w,_):
            async with ClientSession(r,w) as session:
                await session.initialize()
                out=await session.call_tool("published_metadata",{"project":"english-journey"})
                self.assertFalse(out.isError,str(out.content))
                self.assertIn(receipt["id"],str(out.structuredContent or out.content))
