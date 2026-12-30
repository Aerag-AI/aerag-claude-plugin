"""Offline checks for the GitHub marketplace. No account or running MCP server needed."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
import os


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "plugins/aerag"
ENDPOINT = "https://mcp.aerag.ai/mcp/code"
SKILLS = {"aerag", "agentboard", "orchestrator", "aerag-setup"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class PluginTests(unittest.TestCase):
    def test_marketplace(self):
        catalog = read(ROOT / ".agents/plugins/marketplace.json")
        self.assertEqual(catalog["name"], "aerag-ai")
        entry, = catalog["plugins"]
        self.assertEqual(entry["source"], {"source": "local", "path": "./plugins/aerag"})
        self.assertEqual(entry["policy"], {"installation": "AVAILABLE", "authentication": "ON_INSTALL"})
        plugin = read(PACKAGE / "plugin.json")
        self.assertEqual(plugin["name"], entry["name"])
        self.assertEqual(plugin["name"], "aerag")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        extension = plugin["extensions"]["com.openai"]
        self.assertEqual(extension["onboardingSkill"], "./skills/aerag-setup/SKILL.md")
        self.assertEqual(extension["hooks"], "./hooks/hooks.json")
        self.assertEqual(read(PACKAGE / "mcp.json")["mcpServers"], {
            "aerag": {"url": ENDPOINT, "type": "streamable-http"}
        })

    def test_skills(self):
        paths = {p.parent.name: p for p in (PACKAGE / "skills").glob("*/SKILL.md")}
        self.assertEqual(paths.keys(), SKILLS)
        for name, path in paths.items():
            body = path.read_text(encoding="utf-8")
            self.assertTrue(body.startswith(f"---\nname: {name}\ndescription:"))
            meta = (path.parent / "agents/openai.yaml").read_text(encoding="utf-8")
            self.assertIn(f"$aerag:{name}", meta)
            implicit = "false" if name == "aerag-setup" else "true"
            self.assertIn(f"allow_implicit_invocation: {implicit}", meta)
            for link in re.findall(r"\]\(([^)]+)\)", body):
                if not link.startswith("https://"):
                    target = (path.parent / link).resolve()
                    self.assertIn(PACKAGE, target.parents)
                    self.assertTrue(target.is_file(), link)
        orchestrator = paths["orchestrator"].read_text(encoding="utf-8")
        request = json.loads(orchestrator.split("```json\n", 1)[1].split("```", 1)[0])
        self.assertEqual(request["model"], "gpt-6.3-astra")
        self.assertEqual(request["reasoning_effort"], "high")
        self.assertEqual(request["fork_turns"], "none")
        board = paths["agentboard"].read_text(encoding="utf-8")
        for action in ("liste", "merken", "uebernehmen", "lebenszeichen", "aendern", "erledigt", "an_mensch"):
            self.assertIn("agentboard_" + action, board)
        self.assertIn("Herkunft: <Sitzung>, gefunden bei <Anlass>", board)

    def test_session_hint_is_static(self):
        events = read(PACKAGE / "hooks/hooks.json")["hooks"]
        self.assertEqual(set(events), {"SessionStart", "UserPromptSubmit", "Stop"})
        group, = events["SessionStart"]
        hook, = group["hooks"]
        self.assertEqual(set(hook), {"type", "command", "timeout"})
        self.assertEqual(hook["type"], "command")
        # No shell expansion, redirection, user input, files, scripts or network commands.
        command = hook["command"]
        self.assertRegex(command, r'^echo "[A-Za-z0-9_ ,:.-]+"$')
        for name in SKILLS - {"aerag-setup"}:
            self.assertIn("aerag:" + name, command)
        self.assertIn("search_memory", command)
        shell = (["powershell.exe", "-NoProfile", "-NonInteractive", "-Command"]
                 if os.name == "nt" else ["/bin/sh", "-c"])
        out = subprocess.check_output(shell + [command], input=b"ignored input", timeout=45)
        self.assertEqual(out.decode("ascii").strip(), command[6:-1])

    def test_native_mcp_events_with_synthetic_messages(self):
        for path, client, server in [(PACKAGE, "codex", "aerag"), (ROOT, "claude-code", "plugin:aerag:aerag")]:
            hooks = read(path / "hooks/hooks.json")["hooks"]
            for event, field in [("UserPromptSubmit", "prompt"), ("Stop", "last_assistant_message")]:
                group, = hooks[event]
                hook, = group["hooks"]
                self.assertEqual((hook["type"], hook["server"], hook["tool"]), ("mcp_tool", server, "capture_turn"))
                self.assertNotIn("command", hook)
                expected = {"client": client, "event": event, "session_id": "${session_id}", "text": "${" + field + "}"}
                if client == "codex":
                    expected["turn_id"] = "${turn_id}"
                self.assertEqual(hook["input"], expected)
                # Model whole-field substitutions. Inject no shell and call no external server.
                payload = {"prompt": "synthetic input $()\n\"ä\"", "last_assistant_message": "synthetic output",
                           "session_id": "test-session", "turn_id": "test-turn", "cwd": "private", "tool_output": "private"}
                sent = {k: payload[v[2:-1]] if v.startswith("${") else v for k, v in hook["input"].items()}
                self.assertEqual(sent["text"], payload[field])
                self.assertNotIn("private", sent.values())

    def test_shared_sources_and_compatibility(self):
        import hashlib
        lock = read(ROOT / "skills.lock.json")
        self.assertRegex(lock["revision"], r"^[0-9a-f]{40}$")
        for file, digest in lock["sha256"].items():
            data = (PACKAGE / file).read_bytes().replace(b"\r\n", b"\n")
            if file.endswith(".yaml"):
                data = data.replace(b"$aerag:", b"$")
            else:
                self.assertEqual(data, (ROOT / file).read_bytes().replace(b"\r\n", b"\n"))
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        market = read(ROOT / ".claude-plugin/marketplace.json")
        entry, = market["plugins"]
        self.assertEqual((market["name"],entry["name"],entry["source"]), ("aerag", "aerag", "./"))
        claude = read(ROOT / ".claude-plugin/plugin.json")
        openai = read(PACKAGE / "plugin.json")
        self.assertEqual(claude["displayName"], "AERAG Plugin")
        self.assertEqual(claude["displayName"], openai["extensions"]["com.openai"]["interface"]["displayName"])
        self.assertEqual(claude["version"], openai["version"])
        self.assertEqual(read(ROOT / ".mcp.json")["mcpServers"]["aerag"]["url"], ENDPOINT)
        self.assertTrue((ROOT / claude["icon"]).is_file())

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI required for installation test")
    def test_clean_install(self):
        with tempfile.TemporaryDirectory() as home:
            def cli(*args):
                result = subprocess.run(
                    [shutil.which("codex"), *args, "--json"],
                    cwd=home, env={**os.environ, "CODEX_HOME": home},
                    stdin=subprocess.DEVNULL, capture_output=True, timeout=180, check=True,
                )
                return json.loads(result.stdout)

            cli("plugin", "marketplace", "add", str(ROOT))
            installed = cli("plugin", "add", "aerag@aerag-ai")
            self.assertEqual(installed["pluginId"], "aerag@aerag-ai")
            cached = Path(installed["installedPath"]).resolve()
            self.assertIn(Path(home).resolve(), cached.parents)
            for source in PACKAGE.rglob("*"):
                if source.is_file():
                    self.assertEqual((cached / source.relative_to(PACKAGE)).read_bytes(), source.read_bytes())
            server = cli("mcp", "get", "aerag")
            self.assertTrue(server["enabled"])
            self.assertEqual(server["transport"]["url"], ENDPOINT)


if __name__ == "__main__":
    unittest.main()
