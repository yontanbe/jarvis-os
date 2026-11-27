"""Make Jarvis phone someone.  python -m jarvis.call --to +9725XXXXXXXX --task "Remind me about the 16:00 meeting"

Safety by design:
  * only numbers listed in CALL_ALLOWLIST can be dialled
  * the agent prompt (calls/agent-prompt.md) makes it say it is an AI assistant at the start of every call
"""
import argparse
import json
import re
import urllib.error
import urllib.request

from .env import load_env, need

API = "https://api.elevenlabs.io/v1/convai/twilio/outbound-call"
E164 = re.compile(r"^\+[1-9]\d{7,14}$")


def normalize(number):
    return re.sub(r"[\s\-()]", "", number or "")


def allowlist(env):
    return {normalize(n) for n in env.get("CALL_ALLOWLIST", "").split(",") if n.strip()}


def check_number(to, env):
    to = normalize(to)
    if not E164.match(to):
        raise ValueError(f"{to!r} is not a full international number like +972501234567")
    if to not in allowlist(env):
        raise PermissionError(f"{to} is not in CALL_ALLOWLIST. Add it to .env only if that person agreed to get AI calls.")
    return to


def build_request(to, task, env):
    body = {
        "agent_id": env["ELEVENLABS_AGENT_ID"],
        "agent_phone_number_id": env["ELEVENLABS_PHONE_NUMBER_ID"],
        "to_number": to,
        "conversation_initiation_client_data": {
            "dynamic_variables": {"task": task, "owner_name": env.get("OWNER_NAME", "the owner")}
        },
    }
    return urllib.request.Request(
        API,
        data=json.dumps(body).encode("utf-8"),
        headers={"xi-api-key": env["ELEVENLABS_API_KEY"], "Content-Type": "application/json"},
        method="POST",
    )


def place_call(to, task, env, opener=urllib.request.urlopen, dry_run=False):
    to = check_number(to, env)
    if not task or not task.strip():
        raise ValueError("A call needs a task: what should Jarvis say or find out?")
    req = build_request(to, task.strip(), env)
    if dry_run:
        return {"dry_run": True, "to_number": to, "body": json.loads(req.data)}
    try:
        with opener(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Call failed ({e.code}): {e.read().decode('utf-8', 'replace')[:300]}") from e


def main(argv=None):
    ap = argparse.ArgumentParser(description="Place an outbound call with your Jarvis voice agent")
    ap.add_argument("--to", required=True, help="number in international format, must be in CALL_ALLOWLIST")
    ap.add_argument("--task", required=True, help="what the call is for")
    ap.add_argument("--dry-run", action="store_true", help="show what would be sent, do not call")
    args = ap.parse_args(argv)
    env = load_env()
    need(env, "ELEVENLABS_API_KEY", "ELEVENLABS_AGENT_ID", "ELEVENLABS_PHONE_NUMBER_ID")
    try:
        print(json.dumps(place_call(args.to, args.task, env, dry_run=args.dry_run), ensure_ascii=False, indent=2))
    except (ValueError, PermissionError, RuntimeError) as e:
        raise SystemExit(str(e))


if __name__ == "__main__":
    main()
