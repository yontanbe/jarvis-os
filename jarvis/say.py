"""Say one sentence out loud.  python -m jarvis.say "בוקר טוב" """
import sys

from . import voice
from .env import load_env, need


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    text = " ".join(argv).strip() or sys.stdin.read().strip()
    if not text:
        raise SystemExit('Usage: python -m jarvis.say "text"')
    env = load_env()
    need(env, "ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID")
    voice.speak(text, env)


if __name__ == "__main__":
    main()
