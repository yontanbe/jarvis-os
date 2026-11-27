import io
import json
import unittest

from jarvis import brain, call, voice

ENV = {
    "ELEVENLABS_API_KEY": "k",
    "ELEVENLABS_VOICE_ID": "v1",
    "ELEVENLABS_AGENT_ID": "agent_1",
    "ELEVENLABS_PHONE_NUMBER_ID": "phone_1",
    "CALL_ALLOWLIST": "+972501234567, +1 415 555 2671",
    "OWNER_NAME": "Dana",
}


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Calls(unittest.TestCase):
    def test_dry_run_payload(self):
        out = call.place_call("+972-50-123-4567", "say hi", ENV, dry_run=True)
        b = out["body"]
        self.assertEqual(b["to_number"], "+972501234567")
        self.assertEqual(b["agent_id"], "agent_1")
        self.assertEqual(b["agent_phone_number_id"], "phone_1")
        self.assertEqual(b["conversation_initiation_client_data"]["dynamic_variables"], {"task": "say hi", "owner_name": "Dana"})

    def test_number_outside_allowlist_is_refused(self):
        with self.assertRaises(PermissionError):
            call.place_call("+972509999999", "say hi", ENV, dry_run=True)

    def test_empty_allowlist_refuses_everyone(self):
        with self.assertRaises(PermissionError):
            call.place_call("+972501234567", "x", {**ENV, "CALL_ALLOWLIST": ""}, dry_run=True)

    def test_bad_number(self):
        with self.assertRaises(ValueError):
            call.place_call("0501234567", "say hi", ENV, dry_run=True)

    def test_task_required(self):
        with self.assertRaises(ValueError):
            call.place_call("+972501234567", "  ", ENV, dry_run=True)

    def test_real_call_posts_to_api(self):
        seen = {}

        def opener(req, timeout=0):
            seen["url"], seen["key"], seen["body"] = req.full_url, req.get_header("Xi-api-key"), json.loads(req.data)
            return FakeResp(b'{"success": true, "callSid": "CA1"}')

        out = call.place_call("+14155552671", "hello", ENV, opener=opener)
        self.assertTrue(out["success"])
        self.assertEqual(seen["url"], call.API)
        self.assertEqual(seen["key"], "k")
        self.assertEqual(seen["body"]["to_number"], "+14155552671")


class Voice(unittest.TestCase):
    def test_tts_request(self):
        req = voice.tts_request("שלום", ENV)
        self.assertIn("/text-to-speech/v1", req.full_url)
        body = json.loads(req.data)
        self.assertEqual(body["text"], "שלום")
        self.assertEqual(body["model_id"], "eleven_v3")

    def test_speak_returns_audio(self):
        self.assertEqual(voice.speak("hi", ENV, opener=lambda r, timeout=0: FakeResp(b"mp3"), play=False), b"mp3")

    def test_stt_multipart(self):
        req = voice.stt_request(b"RIFFdata", {**ENV, "STT_LANGUAGE": "heb"})
        self.assertIn(b'name="model_id"\r\n\r\nscribe_v1', req.data)
        self.assertIn(b'name="language_code"\r\n\r\nheb', req.data)
        self.assertIn(b"RIFFdata", req.data)
        self.assertIn("multipart/form-data; boundary=", req.get_header("Content-type"))

    def test_transcribe(self):
        self.assertEqual(voice.transcribe(b"x", ENV, opener=lambda r, timeout=0: FakeResp('{"text": " מה קורה "}'.encode())), "מה קורה")


class Brain(unittest.TestCase):
    def test_continue_after_first_turn(self):
        cmds = []

        class R:
            returncode, stdout, stderr = 0, "ok\n", ""

        def runner(cmd, **kw):
            cmds.append(cmd)
            return R()

        self.assertEqual(brain.ask("hi", first=True, runner=runner), "ok")
        brain.ask("again", first=False, runner=runner)
        self.assertEqual(cmds[0], ["claude", "-p", "hi"])
        self.assertEqual(cmds[1], ["claude", "-p", "again", "--continue"])

    def test_error_text_from_stdout_when_stderr_empty(self):
        class R:
            returncode, stdout, stderr = 1, "Authentication error\n", ""

        with self.assertRaises(RuntimeError) as c:
            brain.ask("hi", runner=lambda cmd, **kw: R())
        self.assertIn("Authentication error", str(c.exception))

    def test_missing_claude_binary(self):
        def runner(cmd, **kw):
            raise FileNotFoundError

        with self.assertRaises(RuntimeError) as c:
            brain.ask("hi", runner=runner)
        self.assertIn("not installed", str(c.exception))


if __name__ == "__main__":
    unittest.main()
