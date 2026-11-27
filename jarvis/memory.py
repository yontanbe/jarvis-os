"""Small helpers over the markdown memory.  python -m jarvis.memory log "called the plumber"
                                             python -m jarvis.memory phone dana
                                             python -m jarvis.memory recent 3"""
import datetime as dt
import re
import sys
from pathlib import Path

from .env import ROOT

PHONE = re.compile(r"\+[1-9][\d\s\-()]{7,20}")


def root(base=None):
    return Path(base) if base else ROOT / "memory"


def log(text, base=None, now=None):
    """Append one timestamped line to today's log and return the file path."""
    now = now or dt.datetime.now()
    f = root(base) / "log" / f"{now:%Y-%m-%d}.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        f.write_text(f"# {now:%Y-%m-%d}\n\n", encoding="utf-8")
    with f.open("a", encoding="utf-8") as h:
        h.write(f"- {now:%H:%M} {text.strip()}\n")
    return f


def slug(name):
    return re.sub(r"[^\w\-]+", "-", name.strip().lower(), flags=re.UNICODE).strip("-")


def person_file(name, base=None):
    return root(base) / "people" / f"{slug(name)}.md"


def phone_of(name, base=None):
    """Return the first international phone number written in a person's file, or None."""
    f = person_file(name, base)
    if not f.exists():
        return None
    m = PHONE.search(f.read_text(encoding="utf-8"))
    return re.sub(r"[\s\-()]", "", m.group(0)) if m else None


def recent_logs(n=2, base=None):
    """Return the text of the last n daily logs, oldest first."""
    files = sorted((root(base) / "log").glob("*.md"))[-n:]
    return "\n\n".join(f.read_text(encoding="utf-8").strip() for f in files)


def profile_filled(base=None):
    f = root(base) / "profile.md"
    if not f.exists():
        return False
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith("- Name:") and line.split(":", 1)[1].strip():
            return True
    return False


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) >= 2 and argv[0] == "log":
        print(log(" ".join(argv[1:])))
    elif len(argv) == 2 and argv[0] == "phone":
        print(phone_of(argv[1]) or "no number saved")
    elif argv and argv[0] == "recent":
        print(recent_logs(int(argv[1]) if len(argv) > 1 else 2))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
