import asyncio
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dot_artifact_bridge.projects import Projects

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"producto": "text", "precio": "number", "fecha": "date", "oferta": "boolean"}
ROW = {"producto":"Cemento", "precio":10, "fecha":"2026-12-17", "oferta":False}


class ProjectsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.store = Projects(self.home)
        self.a = self.store.create("Obra", "Comparar precios", FIELDS, "Presupuesto")["id"]
        self.b = self.store.create("Otra", "Comparar precios", FIELDS, "Presupuesto")["id"]

    def test_project_identity(self):
        self.assertEqual(self.store.create("Obra", "Comparar precios", FIELDS, "Presupuesto")["id"], self.a)
        with self.assertRaises(ValueError):
            self.store.create("OBRA", "Cambio", FIELDS, "Otro")

    def test_schema(self):
        for row in [{},dict(ROW, precio=True),dict(ROW, oferta=1),dict(ROW, fecha="2026-02-30"),
                    dict(ROW, status="approved"),dict(ROW, producto=" "),dict(ROW, precio=float("nan"))]:
            with self.assertRaises(ValueError):
                self.store.propose(self.a,row)
        self.assertFalse(self.store.pending(self.a))

    def test_review_and_scope(self):
        a = self.store.propose(self.a, ROW)
        self.assertEqual(a, self.store.propose(self.a, ROW))
        b = self.store.propose(self.b, ROW)
        self.assertNotEqual(a["id"], b["id"])
        self.assertFalse(self.store.approved(self.a))
        with self.assertRaises(ValueError):
            self.store.review(self.b,a["id"],"approve")
        self.store.review(self.a,a["id"],"approve")
        self.store.review(self.b,b["id"],"reject")
        self.assertEqual(self.store.approved(self.a)[0]["values"],ROW)
        self.assertFalse(self.store.approved(self.a,1))
        self.assertFalse(self.store.approved(self.b))
        self.assertEqual(self.store.propose(self.b,ROW)["status"], "rejected")
        with self.assertRaises(ValueError):
            self.store.review(self.b,b["id"],"approve")

    def test_desktop_protocol(self):
        with ZipFile(ROOT/"downloads/bridge-projects.mcpb") as bundle:
            bundle.extractall(self.home)
        entry = self.home/"src/server.py"
        params = StdioServerParameters(command=sys.executable,args=["-I",str(entry)],
                 env={key:str(self.home) for key in ["HOME","USERPROFILE","LOCALAPPDATA"]})
        async def run():
            async with stdio_client(params) as io:
                async with ClientSession(*io) as session:
                    await session.initialize()
                    self.assertEqual({t.name for t in (await session.list_tools()).tools},
                        {"create_project","get_project","list_projects","propose_record","list_approved","get_record_status"})
                    project = await session.call_tool("create_project",dict(name="Obra",goal="Precios",
                                                      fields=FIELDS,destination="Presupuesto"))
                    args = {"project_id":project.structuredContent["id"]}
                    pending = await session.call_tool("propose_record",dict(**args,values=ROW))
                    self.assertEqual(pending.structuredContent["status"],"pending")
                    receipt = await session.call_tool("get_record_status", dict(**args,record_id=pending.structuredContent["id"]))
                    self.assertEqual(receipt.structuredContent["status"], "pending")
                    self.assertNotIn("values", receipt.structuredContent)
                    self.assertTrue((await session.call_tool("get_record_status", dict(**args,record_id="0"*64))).isError)
                    result = await session.call_tool("list_approved",args)
                    self.assertEqual(result.structuredContent["result"],[])
                    self.assertTrue((await session.call_tool("approve",args)).isError)
        asyncio.run(asyncio.wait_for(run(),30))
