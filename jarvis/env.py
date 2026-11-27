"""Load settings from .env without extra dependencies."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path=None):
    """Return os.environ merged with KEY=VALUE lines from .env (real env wins)."""
    env = {}
    p = Path(path) if path else ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    env.update(os.environ)
    return env


def need(env, *keys):
    missing = [k for k in keys if not env.get(k)]
    if missing:
        raise SystemExit("Missing in .env: " + ", ".join(missing))
