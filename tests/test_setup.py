import io
import json
import os
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from jarvis import call, callme, doctor, env as envmod, say, talk, voice

ROOT = Path(__file__).resolve().parent.parent
ENV = {
    "ELEVENLABS_API_KEY": "k", "ELEVENLABS_VOICE_ID": "v", "ELEVENLABS_AGENT_ID": "a",
    "ELEVENLABS_PHONE_NUMBER_ID": "p", "CALL_ALLOWLIST": "+972501234567", "OWNER_PHONE": "+972 50 765 4321",
}


class Env(unittest.TestCase):
    def test_load_env_file_and_real_env_wins(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / ".env"
            p.write_text('# comment\nA=1\nB="two words"\nBROKEN\n\nC = spaced \n', encoding="utf-8")
            with mock.patch.dict(os.environ, {"A": "from-shell"}):
                e = envmod.load_env(p)
        self.assertEqual((e["A"], e["B"], e["C"]), ("from-shell", "two words", "spaced"))
        self.assertNotIn("BROKEN", e)

    def test_missing_file_is_fine(self):
        self.assertIsInstance(envmod.load_env("/nonexistent/.env"), dict)

    def test_need(self):
        with self.assertRaises(SystemExit) as c:
            envmod.need({"A": "1", "B": ""}, "A", "B", "C")
        self.assertIn("B, C", str(c.exception))

    def test_env_example_has_every_key_the_code_reads(self):
        example = (ROOT / ".env.example").read_text(encoding="utf-8")
        for key in ("OWNER_NAME", "OWNER_PHONE", "ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID", "TTS_MODEL",
                    "STT_MODEL", "ELEVENLABS_AGENT_ID", "ELEVENLABS_PHONE_NUMBER_ID", "CALL_ALLOWLIST"):
            self.assertIn(key + "=", example)

    def test_env_is_gitignored(self):
        self.assertIn(".env", (ROOT / ".gitignore").read_text().splitlines())


class CallMe(unittest.TestCase):
    def test_only_owner_number_even_if_allowlist_differs(self):
        out = callme.call_owner("wake up", ENV, dry_run=True)
        self.assertEqual(out["to_number"], "+972507654321")

    def test_needs_owner_phone(self):
        with self.assertRaises(SystemExit):
            callme.call_owner("x", {**ENV, "OWNER_PHONE": ""}, dry_run=True)

    def test_bad_owner_phone(self):
        with self.assertRaises(ValueError):
            callme.call_owner("x", {**ENV, "OWNER_PHONE": "050-7654321"}, dry_run=True)

    def test_brief_flow_asks_brain_then_calls(self):
        asked = []
        buf = io.StringIO()
        with mock.patch.object(callme, "load_env", return_value=ENV), redirect_stdout(buf):
            callme.main(["--brief", "--dry-run"], ask=lambda t: asked.append(t) or "Two meetings today.")
        self.assertIn("morning brief", asked[0])
        body = json.loads(buf.getvalue())["body"]
        self.assertEqual(body["conversation_initiation_client_data"]["dynamic_variables"]["task"], "Two meetings today.")

    def test_nothing_to_say(self):
        with mock.patch.object(callme, "load_env", return_value=ENV), self.assertRaises(SystemExit):
            callme.main(["--dry-run"])

    def test_real_call_is_logged(self):
        logged = []
        with mock.patch.object(callme, "load_env", return_value=ENV), \
             mock.patch.object(callme, "call_owner", return_value={"success": True}), \
             mock.patch.object(callme.memory, "log", side_effect=logged.append), redirect_stdout(io.StringIO()):
            callme.main(["leave", "now"])
        self.assertEqual(logged, ["Jarvis called me: leave now"])


class CallCli(unittest.TestCase):
    def test_cli_refuses_unknown_number(self):
        with mock.patch.object(call, "load_env", return_value=ENV), self.assertRaises(SystemExit) as c:
            call.main(["--to", "+15550001111", "--task", "hi", "--dry-run"])
        self.assertIn("CALL_ALLOWLIST", str(c.exception))

    def test_cli_missing_keys(self):
        with mock.patch.object(call, "load_env", return_value={}), self.assertRaises(SystemExit) as c:
            call.main(["--to", "+972501234567", "--task", "hi"])
        self.assertIn("Missing in .env", str(c.exception))

    def test_http_error_is_readable(self):
        import urllib.error

        def opener(req, timeout=0):
            raise urllib.error.HTTPError(req.full_url, 422, "bad", {}, io.BytesIO(b'{"detail":"agent not found"}'))

        with self.assertRaises(RuntimeError) as c:
            call.place_call("+972501234567", "hi", ENV, opener=opener)
        self.assertIn("422", str(c.exception))
        self.assertIn("agent not found", str(c.exception))

    def test_allowlist_parsing(self):
        self.assertEqual(call.allowlist({"CALL_ALLOWLIST": " +1 (415) 555-2671 ,, +972501234567 "}), {"+14155552671", "+972501234567"})


class SayAndTalk(unittest.TestCase):
    def test_say_speaks_the_text(self):
        said = []
        with mock.patch.object(say, "load_env", return_value=ENV), mock.patch.object(voice, "speak", side_effect=lambda t, e: said.append(t)):
            say.main(["שלום", "עולם"])
        self.assertEqual(said, ["שלום עולם"])

    def test_say_needs_text(self):
        with mock.patch("sys.stdin", io.StringIO("")), self.assertRaises(SystemExit):
            say.main([])

    def test_talk_text_mute_needs_no_keys_and_continues_conversation(self):
        turns = []
        with mock.patch.object(talk, "load_env", return_value={}), \
             mock.patch("builtins.input", side_effect=["hi", "", "again", EOFError]), \
             mock.patch.object(talk.brain, "ask", side_effect=lambda t, first: turns.append((t, first)) or "ok"), \
             redirect_stdout(io.StringIO()):
            talk.main(["--text", "--mute"])
        self.assertEqual(turns, [("hi", True), ("again", False)])

    def test_talk_survives_a_brain_error_and_stays_on_first_turn(self):
        calls = []

        def ask(t, first):
            calls.append((t, first))
            if len(calls) == 1:
                raise RuntimeError("Authentication error")
            return "ok"

        buf = io.StringIO()
        with mock.patch.object(talk, "load_env", return_value={}), \
             mock.patch("builtins.input", side_effect=["hi", "hi again", EOFError]), \
             mock.patch.object(talk.brain, "ask", side_effect=ask), redirect_stdout(buf):
            talk.main(["--text", "--mute"])
        self.assertEqual(calls, [("hi", True), ("hi again", True)])
        self.assertIn("Authentication error", buf.getvalue())

    def test_talk_with_voice_needs_keys(self):
        with mock.patch.object(talk, "load_env", return_value={}), self.assertRaises(SystemExit):
            talk.main(["--text"])

    def test_talk_speaks_reply(self):
        spoken = []
        with mock.patch.object(talk, "load_env", return_value=ENV), \
             mock.patch("builtins.input", side_effect=["hi", KeyboardInterrupt]), \
             mock.patch.object(talk.brain, "ask", return_value="shalom"), \
             mock.patch.object(talk.voice, "speak", side_effect=lambda t, e: spoken.append(t)), redirect_stdout(io.StringIO()):
            talk.main(["--text"])
        self.assertEqual(spoken, ["shalom"])


class Doctor(unittest.TestCase):
    def run_checks(self, env, **kw):
        kw.setdefault("which", lambda n: "/bin/" + n)
        return doctor.checks(env, **kw)

    def test_everything_ready(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "profile.md").write_text("- Name: Dana\n", encoding="utf-8")
            rows = self.run_checks(ENV, mcp_list=lambda: "composio: https://connect.composio.dev/mcp - Connected", base=d)
        self.assertTrue(all(s == doctor.OK for _, s, _ in rows), rows)

    def test_fresh_clone_has_todos_but_no_failures(self):
        with tempfile.TemporaryDirectory() as d:
            rows = self.run_checks({}, mcp_list=lambda: "", base=d)
        self.assertFalse([r for r in rows if r[1] == doctor.FAIL])
        self.assertGreaterEqual(len([r for r in rows if r[1] == doctor.WARN]), 5)

    def test_missing_claude_fails(self):
        rows = self.run_checks(ENV, which=lambda n: None)
        self.assertIn(("brain", doctor.FAIL), [(l, s) for l, s, _ in rows])

    def test_bad_allowlist_number_fails(self):
        rows = self.run_checks({**ENV, "CALL_ALLOWLIST": "0501234567"})
        self.assertTrue(any(l == "phone" and s == doctor.FAIL for l, s, _ in rows))

    def test_old_python_fails(self):
        rows = self.run_checks(ENV, version=(3, 8, 0))
        self.assertEqual(rows[0][1], doctor.FAIL)


class RepoShape(unittest.TestCase):
    def test_every_skill_has_valid_frontmatter(self):
        skills = sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skills), 9)
        for f in skills:
            text = f.read_text(encoding="utf-8")
            m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertTrue(m, f)
            self.assertEqual(m.group(1), f.parent.name)
            self.assertGreater(len(m.group(2)), 30)

    def test_claude_md_lists_every_skill(self):
        brain_file = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        for f in (ROOT / ".claude" / "skills").glob("*/SKILL.md"):
            self.assertIn(f.parent.name + ":", brain_file)

    def test_agent_prompt_uses_the_variables_the_code_sends(self):
        prompt = (ROOT / "calls" / "agent-prompt.md").read_text(encoding="utf-8")
        body = json.loads(call.build_request("+972501234567", "t", ENV).data)
        for var in body["conversation_initiation_client_data"]["dynamic_variables"]:
            self.assertIn("{{" + var + "}}", prompt)
        self.assertIn("AI", prompt)

    def test_site_is_bilingual_and_links_to_repo(self):
        html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn('lang="he" dir="rtl"', html)
        self.assertGreater(html.count("data-en"), 30)
        self.assertIn("https://github.com/yontanbe/jarvis-os", html)

    def test_commands_in_readme_exist(self):
        for name in ("README.md", "README.he.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for mod in set(re.findall(r"python -m (jarvis\.\w+)", text)):
                self.assertTrue((ROOT / (mod.replace(".", "/") + ".py")).exists(), mod)


if __name__ == "__main__":
    unittest.main()
