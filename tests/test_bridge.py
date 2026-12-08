import asyncio, json, os, socket, subprocess, sys, tempfile, time, unittest
from pathlib import Path
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
os.environ["NO_PROXY"] = "127.0.0.1,localhost"
os.environ["no_proxy"] = "127.0.0.1,localhost"
for key in list(os.environ):
    if key.lower() in {"http_proxy","https_proxy","all_proxy"}: os.environ.pop(key)

class Integration(unittest.TestCase):
    def test_mcp_rest_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            with socket.socket() as s:
                s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
            base=f'http://127.0.0.1:{port}'
            p=subprocess.Popen([sys.executable,'-m','uvicorn','bridge:app','--host','127.0.0.1','--port',str(port)],cwd=Path(__file__).resolve().parents[1],env={**os.environ,'BRIDGE_DB':str(Path(d)/'test.sqlite3')},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            try:
                for _ in range(100):
                    try:
                        if httpx.get(base+'/health').is_success: break
                    except httpx.HTTPError: pass
                    time.sleep(.1)
                else: self.fail('Server did not start')
                asyncio.run(self.flow(base))
            finally:
                p.terminate(); p.wait(timeout=10)
    async def flow(self,base):
        sample={'title':'Synthetic test only','source_url':'https://example.org/demo','evidence':'Synthetic evidence, not actual legislation.','document_ref':'DEMO-001'}
        async def call(session,name,args):
            res=await session.call_tool(name,args)
            self.assertFalse(res.isError, str(res.content))
            return res.structuredContent if res.structuredContent is not None else json.loads(res.content[0].text)
        async with streamable_http_client(base+'/mcp') as (r,w,_):
            async with ClientSession(r,w) as dot:
                await dot.initialize()
                self.assertEqual({t.name for t in (await dot.list_tools()).tools},{'submit_candidate','list_pending','list_published','get_published','get_pending'})
                first=await call(dot,'submit_candidate',sample)
                second=await call(dot,'submit_candidate',sample)
                self.assertTrue(first['created']); self.assertFalse(second['created'])
                id=first['id']
                self.assertNotIn('evidence',first)
                self.assertEqual((await call(dot,'list_pending',{}))['items'][0]['id'],id)
                self.assertTrue((await dot.call_tool('get_published',{'id':id})).isError)
                self.assertEqual(httpx.get(base+'/v1/published').json(),[])
                for field in ('title','evidence','document_ref'):
                    self.assertEqual(httpx.post(base+'/v1/candidates',json={**sample,field:'   '}).status_code,422)
                self.assertEqual(httpx.post(base+'/v1/review/'+id,json={'approved':True,'note':'   '}).status_code,422)
                self.assertEqual(httpx.get(base+'/v1/published/'+id).status_code,404)
                self.assertEqual(len(httpx.get(base+'/v1/pending').json()),1)
        # A separate REST consumer represents the human reviewer.
        self.assertEqual(httpx.post(base+'/v1/review/'+id,json={'approved':True,'note':'Synthetic review for demo only'}).status_code,200)
        self.assertEqual(httpx.post(base+'/v1/review/'+id,json={'approved':False,'note':'Already reviewed'}).status_code,409)
        # A separate MCP client represents the Artifact, no model or vendor login needed.
        async with streamable_http_client(base+'/mcp') as (r,w,_):
            async with ClientSession(r,w) as artifact:
                await artifact.initialize()
                result=await call(artifact,'list_published',{})
                self.assertEqual(result['items'][0]['id'],id)
                self.assertNotIn('evidence',result['items'][0])
                self.assertIn('evidence_excerpt',await call(artifact,'get_published',{'id':id}))
        self.assertEqual(httpx.get(base+'/v1/published').json()[0]['id'],id)
        self.assertEqual(httpx.get(base+'/v1/pending').json(),[])
        # A project-independent schema also accepts the explicitly fictional Arandu fixture.
        fixture=json.loads((Path(__file__).resolve().parents[1]/'examples'/'candidate-arandu-demo.json').read_text())
        result=httpx.post(base+'/v1/candidates',json=fixture).json()
        fixture_id=result['candidate']['id']
        self.assertEqual(httpx.get(base+'/v1/published/'+fixture_id).status_code,404)
        self.assertEqual(httpx.post(base+'/v1/review/'+fixture_id,json={'approved':True,'note':'Fictional connectivity test'}).status_code,200)
        self.assertEqual(httpx.get(base+'/v1/published/'+fixture_id).json()['document_ref'],'DEMO-ARANDU-001')
        # Deterministic REST ingestion: 3 unique records, one duplicate; no model calls.
        batch=[{**sample,'title':f'Batch {i}','document_ref':f'B-{i}','evidence':'abc '*2000} for i in range(3)]
        response=httpx.post(base+'/v1/candidates/batch',json={'items':batch+[batch[0]]})
        self.assertEqual(response.status_code,200)
        result=response.json(); self.assertEqual((result['created'],result['duplicates']),(3,1))
        self.assertEqual(httpx.post(base+'/v1/candidates/batch',json={'items':batch}).json()['created'],0)
        self.assertEqual(httpx.post(base+'/v1/candidates/batch',json={'items':[{**sample,'title':'atomic valid'},{**sample,'source_url':'http://example.org'}]}).status_code,422)
        self.assertEqual(len(httpx.get(base+'/v1/pending').json()),3)
        async with streamable_http_client(base+'/mcp') as (r,w,_):
            async with ClientSession(r,w) as dot:
                await dot.initialize()
                summary=await call(dot,'list_pending',{'limit':2})
                self.assertTrue(summary['truncated']); self.assertEqual(len(summary['items']),2)
                detail=await call(dot,'get_pending',{'id':result['items'][0]['id']})
                self.assertEqual(len(detail['evidence_excerpt']),2000); self.assertEqual(detail['next_offset'],2000)
                self.assertEqual((await call(dot,'get_pending',{'id':result['items'][0]['id'],'offset':6000}))['next_offset'],None)
                full=httpx.get(base+'/v1/pending').json()
                compact=await call(dot,'list_pending',{'limit':20})
                self.assertLess(len(json.dumps(compact)),len(json.dumps(full)))


if __name__=='__main__': unittest.main()
