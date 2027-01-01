"""De punta a punta: el MCP publicado propone, la ventana aprueba y el MCP lee la publicación."""
import asyncio
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
from zipfile import ZipFile

UI = Path(__file__).resolve().parents[1]
REPO = UI.parent
sys.path.insert(0, str(UI))
try:
    import tkinter as tk
    _root = tk.Tk()
    _root.destroy()
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    READY = (REPO / "downloads" / "bridge-projects.mcpb").is_file()
except Exception:  # noqa: BLE001
    READY = False

FIELDS = {"producto": "text", "precio": "number", "fecha": "date", "oferta": "boolean"}
ROW = {"producto": "Cemento", "precio": 10.5, "fecha": "2026-12-17", "oferta": True}


@unittest.skipUnless(READY, "necesita pantalla, el paquete mcp y downloads/bridge-projects.mcpb")
class EndToEnd(unittest.TestCase):
    def test_mcp_proposal_approved_in_window(self):
        from revisar_propuestas import backend
        from revisar_propuestas.app import App
        from revisar_propuestas.settings import MemorySettings
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder) / "home"
            home.mkdir()
            bundle = Path(folder) / "bundle"
            with ZipFile(REPO / "downloads" / "bridge-projects.mcpb") as archive:
                archive.extractall(bundle)
            env = {key: str(home) for key in ("HOME", "USERPROFILE", "LOCALAPPDATA")}
            if os.name == "nt":
                env["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", r"C:\Windows")
            params = StdioServerParameters(command=sys.executable, args=["-I", str(bundle / "src" / "server.py")],
                                           env=env)

            async def call(*steps):
                async with stdio_client(params) as io:
                    async with ClientSession(*io) as session:
                        await session.initialize()
                        results = []
                        for name, arguments in steps:
                            results.append((await session.call_tool(name, arguments)).structuredContent)
                        return results

            def run(*steps):
                return asyncio.run(asyncio.wait_for(call(*steps), 60))

            project = run(("create_project", dict(name="Obra", goal="Precios", fields=FIELDS,
                                                  destination="Presupuesto")))[0]
            pid = project["id"]
            proposal = run(("propose_record", dict(project_id=pid, values=ROW)))[0]
            self.assertEqual(proposal["status"], "pending")

            with mock.patch.dict(os.environ, env):
                service = backend.ReviewService.default()
                self.assertEqual(Path(service.location), home / "DotArtifactBridge" / "projects-v1")
                root = tk.Tk()
                root.withdraw()
                try:
                    app = App(root, service, lang="es", settings=MemorySettings("es"))
                    self.assertEqual(app.pending_ids(), [proposal["id"]])
                    app.select_pending(proposal["id"])
                    self.assertIn("10,5", app.pending_view["detail"].value_texts())
                    app.confirm = lambda *_args: True
                    self.assertEqual(app.decide("approve")["publication_seq"], 1)
                finally:
                    root.destroy()

            receipt, feed = run(("get_record_status", dict(project_id=pid, record_id=proposal["id"])),
                                ("list_approved", dict(project_id=pid)))
            self.assertEqual((receipt["status"], receipt["publication_seq"]), ("approved", 1))
            self.assertNotIn("values", receipt)
            approved = feed["result"]
            self.assertEqual([(r["id"], r["publication_seq"], r["values"]) for r in approved],
                             [(proposal["id"], 1, ROW)])


if __name__ == "__main__":
    unittest.main()
