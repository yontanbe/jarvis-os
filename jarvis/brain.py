"""The brain is Claude Code itself, run headless from this folder so CLAUDE.md, skills and memory load."""
import subprocess

from .env import ROOT


def ask(text, first=True, runner=subprocess.run):
    """Send one turn to Claude Code and return its reply. Later turns continue the same conversation."""
    cmd = ["claude", "-p", text]
    if not first:
        cmd.append("--continue")
    try:
        out = runner(cmd, cwd=ROOT, capture_output=True, text=True)
    except FileNotFoundError:
        raise RuntimeError("Claude Code is not installed. Get it at https://claude.com/claude-code") from None
    if out.returncode != 0:
        raise RuntimeError((out.stderr or "").strip() or (out.stdout or "").strip() or "Claude Code failed. Run `claude` once in this folder to sign in.")
    return out.stdout.strip()
