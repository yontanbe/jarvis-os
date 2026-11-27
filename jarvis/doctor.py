"""Check the setup layer by layer.  python -m jarvis.doctor"""
import shutil
import subprocess
import sys

from . import call, memory
from .env import ROOT, load_env

OK, WARN, FAIL = "ok", "todo", "FAIL"


def checks(env, which=shutil.which, mcp_list=None, base=None, version=sys.version_info):
    """Return a list of (layer, status, message). Pure function so it can be tested."""
    out = []
    out.append(("python", OK if version >= (3, 10) else FAIL, f"Python {version[0]}.{version[1]} (need 3.10 or newer)"))
    has_claude = bool(which("claude"))
    out.append(("brain", OK if has_claude else FAIL, "Claude Code found" if has_claude else "Claude Code is not installed: https://claude.com/claude-code"))
    out.append(("brain", OK if (ROOT / "CLAUDE.md").exists() else FAIL, "CLAUDE.md is in place"))
    n = len(list((ROOT / ".claude" / "skills").glob("*/SKILL.md")))
    out.append(("skills", OK if n else FAIL, f"{n} skills installed"))
    out.append(("memory", OK if memory.profile_filled(base) else WARN, "profile filled in" if memory.profile_filled(base) else "memory/profile.md is still the template, talk to Jarvis once"))
    voice_ok = bool(env.get("ELEVENLABS_API_KEY") and env.get("ELEVENLABS_VOICE_ID"))
    out.append(("voice", OK if voice_ok else WARN, "voice keys set" if voice_ok else "add ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID to .env"))
    player = any(which(p) for p in ("afplay", "ffplay", "mpg123"))
    out.append(("voice", OK if player else WARN, "audio player found" if player else "no audio player, install ffmpeg"))
    phone_ok = bool(env.get("ELEVENLABS_AGENT_ID") and env.get("ELEVENLABS_PHONE_NUMBER_ID"))
    out.append(("phone", OK if phone_ok else WARN, "agent and number set" if phone_ok else "add ELEVENLABS_AGENT_ID and ELEVENLABS_PHONE_NUMBER_ID to .env"))
    allow = call.allowlist(env)
    bad = sorted(n for n in allow if not call.E164.match(n))
    if bad:
        out.append(("phone", FAIL, "CALL_ALLOWLIST has numbers that are not international format: " + ", ".join(bad)))
    else:
        out.append(("phone", OK if allow else WARN, f"{len(allow)} approved numbers" if allow else "CALL_ALLOWLIST is empty, nobody can be called"))
    owner = call.normalize(env.get("OWNER_PHONE", ""))
    out.append(("phone", OK if call.E164.match(owner) else WARN, "OWNER_PHONE set, Jarvis can call you" if call.E164.match(owner) else "set OWNER_PHONE so Jarvis can call you"))
    tools = (mcp_list() if mcp_list else "") if has_claude else ""
    has_composio = "composio" in tools.lower()
    out.append(("tools", OK if has_composio else WARN, "Composio connected: mail, calendar and the rest are reachable" if has_composio else "Composio not connected, see docs/composio.md"))
    return out


def claude_mcp_list():
    try:
        return subprocess.run(["claude", "mcp", "list"], capture_output=True, text=True, timeout=30, cwd=ROOT).stdout
    except Exception:
        return ""


def main(argv=None):
    rows = checks(load_env(), mcp_list=claude_mcp_list)
    for layer, status, msg in rows:
        print(f"[{status:>4}] {layer:<7} {msg}")
    fails = sum(1 for r in rows if r[1] == FAIL)
    todo = sum(1 for r in rows if r[1] == WARN)
    print(f"\n{len(rows) - fails - todo} ready, {todo} to set up, {fails} broken")
    raise SystemExit(1 if fails else 0)


if __name__ == "__main__":
    main()
