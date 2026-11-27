"""The brain is Claude Code itself, run headless from this folder so CLAUDE.md, skills and memory load."""
import subprocess

from .env import ROOT


def ask(text, first=True, runner=subprocess.run):
    """Send one turn to Claude Code and return its reply. Later turns continue the same conversation."""
    cmd = ["claude", "-p", text]
    if not first:
        cmd.append("--continue")
    out = runner(cmd, cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or "claude failed")
    return out.stdout.strip()
