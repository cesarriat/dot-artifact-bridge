import hashlib
import json
from pathlib import Path
import tomllib
import tempfile
import unittest

from helpers import Machine  # noqa: F401  (también ajusta sys.path)
from bridge_setup import SERVER_NAME, configs, state
from bridge_setup.center import Center

OTHER = {"command": "C:\\tools\\other.exe", "args": ["--x"]}


class SkillCopy(unittest.TestCase):
    def test_exact_line_endings(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "guide.md"
            dest = Path(tmp) / "installed"
            for newline in (b"\r\n", b"\n"):
                src.write_bytes(b"---" + newline + b"name: example" + newline)
                configs.skill_add(dest, src)
                self.assertEqual((dest / "SKILL.md").read_bytes(), src.read_bytes())
                self.assertEqual(configs.skill_state(dest, src), "connected")


class Base(unittest.TestCase):
    def setUp(self):
        self.m = Machine()
        self.addCleanup(self.m.cleanup)

    def center(self, **kw):
        return Center(self.m.env(**kw))

    def statuses(self, center):
        return {k: (v.state, v.message) for k, v in center.client_statuses().items()}


class Empty(Base):
    def test_nothing_installed(self):
        center = self.center()
        self.assertEqual({k: s for k, (s, _m) in self.statuses(center).items()},
                         dict.fromkeys(("claude_desktop", "claude_code", "codex", "chatgpt"), "missing"))
        self.assertEqual(center.connect_ready(), {})
        self.assertEqual(center.snapshot()["projects"]["exists"], False)


class ClaudeDesktop(Base):
    def test_msix_connect_keeps_other_servers_and_backs_up(self):
        path = self.m.claude_desktop_msix({"mcpServers": {"other": OTHER}, "preferences": {"x": 1}})
        center = self.center()
        self.assertEqual(self.statuses(center)["claude_desktop"], ("ready", "cd_ready"))
        self.assertEqual(center.clients["claude_desktop"].config_paths(), [path])
        result, message, _ = center.act("claude_desktop", "connect")
        self.assertEqual((result.state, message), ("connected", "restart"))
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["mcpServers"]["other"], OTHER)
        self.assertEqual(data["preferences"], {"x": 1})
        entry = data["mcpServers"][SERVER_NAME]
        self.assertEqual(entry["command"], self.m.env().mcp_command()[0])
        self.assertEqual(entry["env"], {"BRIDGE_PROJECTS_INSTALLER": "1"})
        self.assertTrue(list(path.parent.glob("claude_desktop_config.json.bridge-backup-*")))
        self.assertFalse((self.m.appdata / "Claude" / "claude_desktop_config.json").exists())
        _, message, _ = center.act("claude_desktop", "disconnect")
        self.assertEqual(message, "done_disconnect")
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")),
                         {"mcpServers": {"other": OTHER}, "preferences": {"x": 1}})

    def test_updates_both_copies_when_both_exist(self):
        msix = self.m.claude_desktop_msix({})
        real = self.m.appdata / "Claude" / "claude_desktop_config.json"
        real.write_text("{}", encoding="utf-8")
        center = self.center()
        center.act("claude_desktop", "connect")
        for path in (msix, real):
            self.assertIn(SERVER_NAME, json.loads(path.read_text(encoding="utf-8"))["mcpServers"])

    def test_running_app_blocks_without_changes(self):
        path = self.m.claude_desktop_msix({"mcpServers": {}})
        before = path.read_bytes()
        self.m.processes = [r"C:\Program Files\WindowsApps\Claude_1.9.0.0_x64__pzs8sxrjxfjjc\app\claude.exe",
                            r"C:\Users\x\.local\bin\claude.exe"]
        _, message, _ = self.center().act("claude_desktop", "connect")
        self.assertEqual(message, "close_claude_desktop")
        self.assertEqual(path.read_bytes(), before)

    def test_claude_code_process_does_not_block(self):
        self.m.claude_desktop_msix({})
        self.m.processes = [r"C:\Users\x\.local\bin\claude.exe"]
        self.assertEqual(self.center().act("claude_desktop", "connect")[1], "restart")

    def test_foreign_entry_is_kept(self):
        path = self.m.claude_desktop_msix({"mcpServers": {SERVER_NAME: OTHER}})
        before = path.read_bytes()
        center = self.center()
        self.assertEqual(self.statuses(center)["claude_desktop"], ("conflict", "conflict_kept"))
        self.assertEqual(center.connect_ready(), {})
        self.assertEqual(center.act("claude_desktop", "connect")[1], "conflict_kept")
        center.uninstall_cleanup()
        self.assertEqual(path.read_bytes(), before)

    def test_invalid_file_is_not_touched(self):
        path = self.m.claude_desktop_msix("{ esto no es json")
        center = self.center()
        self.assertEqual(self.statuses(center)["claude_desktop"][0], "error")
        self.assertEqual(center.act("claude_desktop", "connect")[1], "config_unreadable")
        self.assertEqual(path.read_text(encoding="utf-8"), "{ esto no es json")

    def test_extension_counts_as_previous(self):
        self.m.claude_desktop_msix({})
        ext = (self.m.local / "Packages" / "Claude_pzs8sxrjxfjjc" / "LocalCache" / "Roaming" / "Claude"
               / "Claude Extensions" / "local.mcpb.cesar-riat.projects")
        ext.mkdir(parents=True)
        (ext / "manifest.json").write_text(json.dumps({"name": "bridge-projects"}), encoding="utf-8")
        center = self.center()
        self.assertEqual(self.statuses(center)["claude_desktop"], ("previous", "cd_extension"))
        self.assertEqual(center.connect_ready(), {})
        self.assertIn("prev_extension", [i.key for i in center.snapshot()["previous"]])

    def test_outdated_entry_is_updated(self):
        path = self.m.claude_desktop_msix({"mcpServers": {SERVER_NAME: {
            "command": "C:\\old\\bridge-projects-mcp.exe", "args": [], "env": {"BRIDGE_PROJECTS_INSTALLER": "1"}}}})
        center = self.center()
        self.assertEqual(self.statuses(center)["claude_desktop"][0], "update")
        center.connect_ready()
        self.assertEqual(json.loads(path.read_text())["mcpServers"][SERVER_NAME]["command"],
                         self.m.env().mcp_command()[0])


class CodexAndChatGPT(Base):
    ORIGINAL = 'model = "gpt-5"\n\n[mcp_servers.other]\ncommand = "other.exe"\n\n[[profiles.list]]\nname = "a"\n'

    def test_block_round_trip_and_shared_chatgpt(self):
        path = self.m.codex(self.ORIGINAL)
        self.m.chatgpt()
        center = self.center()
        self.assertEqual(self.statuses(center)["codex"], ("ready", "cx_ready"))
        self.assertEqual(self.statuses(center)["chatgpt"], ("ready", "gpt_ready"))
        outcomes = center.connect_ready()
        self.assertEqual(set(outcomes), {"codex", "chatgpt"})
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(configs.TOML_BEGIN), 1)
        parsed = tomllib.loads(text)
        self.assertEqual(parsed["mcp_servers"]["other"], {"command": "other.exe"})
        self.assertEqual(parsed["mcp_servers"][SERVER_NAME]["command"], self.m.env().mcp_command()[0])
        self.assertEqual(parsed["profiles"]["list"], [{"name": "a"}])
        skill = self.m.home / ".agents" / "skills" / SERVER_NAME
        self.assertEqual((skill / "SKILL.md").read_bytes(), Path(center.env.skill_source).read_bytes())
        self.assertEqual(self.statuses(center)["chatgpt"], ("connected", "gpt_connected"))
        self.assertFalse(configs.toml_add(path, center.env.mcp_command()))  # idempotente
        center.act("codex", "disconnect")
        self.assertEqual(path.read_text(encoding="utf-8"), self.ORIGINAL)
        self.assertFalse(skill.exists())

    def test_no_config_yet(self):
        self.m.codex()
        center = self.center()
        center.act("codex", "connect")
        self.assertIn(SERVER_NAME, tomllib.loads((self.m.home / ".codex" / "config.toml").read_text())["mcp_servers"])

    def test_windows_paths_with_quotes_survive(self):
        weird = Path("C:/Users/O'Brien \"x\"/Programs/Bridge Projects")
        command = [str(weird / "bridge-projects-mcp.exe")]
        path = self.m.codex("")
        configs.toml_add(path, command)
        self.assertEqual(tomllib.loads(path.read_text())["mcp_servers"][SERVER_NAME]["command"], command[0])

    def test_foreign_and_inline_tables_are_kept(self):
        foreign = '[mcp_servers.bridge-projects]\ncommand = "mine.exe"\n'
        path = self.m.codex(foreign)
        center = self.center()
        self.assertEqual(self.statuses(center)["codex"], ("conflict", "conflict_kept"))
        self.assertEqual(center.act("codex", "connect")[1], "conflict_kept")
        self.assertEqual(path.read_text(), foreign)
        inline = 'mcp_servers = { other = { command = "x" } }\n'
        path.write_text(inline)
        self.assertEqual(center.act("codex", "connect")[1], "config_unreadable")
        self.assertEqual(path.read_text(), inline)

    def test_existing_skill_is_kept(self):
        self.m.codex("")
        skill = self.m.home / ".agents" / "skills" / SERVER_NAME
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("mi skill", encoding="utf-8")
        center = self.center()
        center.act("codex", "connect")
        self.assertEqual((skill / "SKILL.md").read_text(), "mi skill")
        center.act("codex", "disconnect")
        self.assertEqual((skill / "SKILL.md").read_text(), "mi skill")


class ClaudeCode(Base):
    def test_cli_round_trip_with_skill(self):
        db = self.m.claude_code()
        center = self.center()
        self.assertEqual(self.statuses(center)["claude_code"], ("ready", "cc_ready"))
        result, message, _ = center.act("claude_code", "connect")
        self.assertEqual((result.state, message), ("connected", "restart"))
        self.assertEqual(json.loads(db.read_text())[SERVER_NAME]["command"], self.m.env().mcp_command()[0])
        skill = self.m.home / ".claude" / "skills" / SERVER_NAME
        self.assertTrue((skill / configs.SKILL_MARKER).is_file())
        center.act("claude_code", "disconnect")
        self.assertEqual(json.loads(db.read_text()), {})
        self.assertFalse(skill.exists())

    def test_foreign_server_is_kept(self):
        db = self.m.claude_code({SERVER_NAME: {"command": "C:\\mine.exe", "args": []}})
        center = self.center()
        self.assertEqual(self.statuses(center)["claude_code"], ("conflict", "conflict_kept"))
        center.uninstall_cleanup()
        self.assertIn(SERVER_NAME, json.loads(db.read_text()))

    def test_folder_without_command(self):
        (self.m.home / ".claude").mkdir()
        self.assertEqual(self.statuses(self.center())["claude_code"], ("blocked", "cc_no_cli"))


class Previous(Base):
    def test_previous_installations_are_reported_and_respected(self):
        runtime = self.m.local / "DotArtifactBridge" / "projects-runtime"
        runtime.mkdir(parents=True)
        (runtime / ".bridge-local").write_text("0.1.0")
        (runtime / "claude-installed-0.1.0").touch()
        (runtime / "codex-installed-0.1.0").touch()
        (self.m.local / "DotArtifactBridge" / "local-02").mkdir()
        review = self.m.local / "Programs" / "Revisar propuestas"
        review.mkdir(parents=True)
        (review / "RevisarPropuestas.exe").touch()
        virtual = (self.m.local / "Packages" / "OpenAI.Codex_2p2nqsd0c76g0" / "LocalCache" / "Local"
                   / "DotArtifactBridge" / "projects-v1")
        virtual.mkdir(parents=True)
        (virtual / "projects.sqlite3").touch()
        self.m.claude_code()
        self.m.codex("")
        env = self.m.env()
        env.state_dir.mkdir(parents=True)
        (env.state_dir / "state.json").write_text(json.dumps({"version": "0.0.9"}))
        center = Center(env)
        statuses = self.statuses(center)
        self.assertEqual(statuses["claude_code"], ("previous", "python_plugin_kept"))
        self.assertEqual(statuses["codex"], ("previous", "python_plugin_kept"))
        self.assertEqual(center.connect_ready(), {})
        keys = {i.key: i.kind for i in center.snapshot()["previous"]}
        self.assertEqual(keys, {"prev_upgrade": "info", "prev_python_plugin": "kept", "prev_demo": "kept",
                                "prev_review": "kept", "prev_virtual_store": "warning"})
        state.record(env, "connect", "codex")
        self.assertEqual(state.previous_version(env), "0.0.9")


class DataAndCleanup(Base):
    def test_cleanup_keeps_projects_and_foreign_settings(self):
        from bridge_setup.bridge import load_server
        server = load_server()
        env = self.m.env()
        env.store_path.parent.mkdir(parents=True)
        store = server.Projects(env.store_path.parent)
        pid = store.create("Obra", "Precios", {"producto": "text"}, "Planilla")["id"]
        store.propose(pid, {"producto": "Cemento"})
        digest = hashlib.sha256(env.store_path.read_bytes()).hexdigest()
        desktop = self.m.claude_desktop_msix({"mcpServers": {"other": OTHER}})
        self.m.claude_code()
        toml = self.m.codex(CodexAndChatGPT.ORIGINAL)
        center = Center(env)
        center.connect_ready()
        summary = center.snapshot()["projects"]
        self.assertEqual((summary["projects"], summary["pending"]), (1, 1))
        log = center.uninstall_cleanup()
        self.assertEqual([line.split(':')[0] for line in log], ['claude_desktop', 'claude_code', 'codex'])
        self.assertEqual(json.loads(desktop.read_text())["mcpServers"], {"other": OTHER})
        self.assertEqual(toml.read_text(), CodexAndChatGPT.ORIGINAL)
        self.assertEqual(json.loads((self.m.root / "fake-claude.json").read_text()), {})
        self.assertEqual(hashlib.sha256(env.store_path.read_bytes()).hexdigest(), digest)
        self.assertIn("uninstall-cleanup", [h["action"] for h in state.load(env)["history"]])


if __name__ == "__main__":
    unittest.main()
