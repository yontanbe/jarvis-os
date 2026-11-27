"""Jarvis phones YOU.  python -m jarvis.callme "Leave now for the 16:00 meeting"
                       python -m jarvis.callme --brief        (asks the brain for a morning brief, then calls you with it)

Only ever dials OWNER_PHONE. That number is yours, so this is safe to put on a schedule (see scripts/morning-call.sh)."""
import argparse
import json

from . import brain, call, memory
from .env import load_env, need

BRIEF_PROMPT = (
    "Prepare my morning brief as plain text only, at most five short sentences, in my language. "
    "Use my profile, the recent log below and any connected calendar or mail. Do not call anyone and do not speak it.\n\n"
)


def call_owner(task, env, opener=None, dry_run=False):
    need(env, "OWNER_PHONE")
    owner = call.normalize(env["OWNER_PHONE"])
    scoped = {**env, "CALL_ALLOWLIST": owner}  # nothing but the owner's own number can be reached from here
    kw = {"dry_run": dry_run}
    if opener:
        kw["opener"] = opener
    return call.place_call(owner, task, scoped, **kw)


def main(argv=None, ask=brain.ask):
    ap = argparse.ArgumentParser(description="Jarvis calls your own phone")
    ap.add_argument("task", nargs="*", help="what to tell you")
    ap.add_argument("--brief", action="store_true", help="build a morning brief and call you with it")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    env = load_env()
    need(env, "ELEVENLABS_API_KEY", "ELEVENLABS_AGENT_ID", "ELEVENLABS_PHONE_NUMBER_ID", "OWNER_PHONE")
    task = " ".join(args.task).strip()
    if args.brief:
        task = ask(BRIEF_PROMPT + memory.recent_logs(2))
    if not task:
        raise SystemExit("Nothing to say. Give a sentence or use --brief.")
    try:
        out = call_owner(task, env, dry_run=args.dry_run)
    except (ValueError, PermissionError, RuntimeError) as e:
        raise SystemExit(str(e))
    if not args.dry_run:
        memory.log("Jarvis called me: " + task[:120])
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
