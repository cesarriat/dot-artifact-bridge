"""Exercise the archive through stdio, isolated from all user data and networks."""
import asyncio
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from zipfile import ZipFile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


class DesktopBundle(unittest.TestCase):
    def test_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            with ZipFile(ROOT / "downloads/dot-artifact-bridge.mcpb") as archive:
                self.assertEqual(len(archive.namelist()), 9)
                archive.extractall(home)
            meta = json.loads((home / "manifest.json").read_bytes())
            self.assertEqual(meta["server"]["type"], "uv")
            entry = home / meta["server"]["entry_point"]
            params = StdioServerParameters(command=sys.executable, args=["-I", str(entry)],
                                          env={"HOME": folder, "USERPROFILE": folder, "LOCALAPPDATA": folder})

            async def exercise():
                async with stdio_client(params) as streams:
                    async with ClientSession(*streams) as session:
                        await session.initialize()
                        names = {t.name for t in (await session.list_tools()).tools}
                        self.assertEqual(names, {t["name"] for t in meta["tools"]})
                        self.assertEqual(len(names), 5)
                        info = (await session.call_tool("server_info", {})).structuredContent
                        self.assertTrue(info["synthetic_only"] and info["human_review_required"])
                        message = (await session.get_prompt("bridge-onboarding")).messages[0]
                        self.assertEqual(message.content.text, (home / "src/SKILL.md").read_text(encoding="utf-8"))

            asyncio.run(asyncio.wait_for(exercise(), 35))
            path = home / "DotArtifactBridge/local-02/synthetic/bridge-synthetic-pilot.sqlite3"
            self.assertTrue(path.exists())
            db = sqlite3.connect(path)
            try:
                self.assertEqual(db.execute("SELECT count(*) FROM records").fetchone()[0], 0)
            finally:
                db.close()
