"""Talk to Jarvis.  python -m jarvis.talk          (microphone)
                   python -m jarvis.talk --text   (type instead of speaking, still answers out loud)
                   python -m jarvis.talk --text --mute   (no keys needed, tests the brain only)"""
import argparse

from . import brain, voice
from .env import load_env, need


def main(argv=None):
    ap = argparse.ArgumentParser(description="Voice conversation with Jarvis")
    ap.add_argument("--text", action="store_true", help="type your turn instead of using the microphone")
    ap.add_argument("--mute", action="store_true", help="print replies, do not speak them")
    args = ap.parse_args(argv)
    env = load_env()
    if not (args.text and args.mute):
        need(env, "ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID")
    first = True
    print("Jarvis is listening. Ctrl+C to quit.")
    try:
        while True:
            if args.text:
                said = input("you> ").strip()
            else:
                input("Press Enter and speak ")
                said = voice.transcribe(voice.record_until_enter(), env)
                print("you>", said)
            if not said:
                continue
            try:
                reply = brain.ask(said, first=first)
            except RuntimeError as e:
                print("jarvis> (could not reach the brain)", e)
                continue
            first = False
            print("jarvis>", reply)
            if not args.mute:
                voice.speak(reply, env)
    except (KeyboardInterrupt, EOFError):
        print("\nbye")


if __name__ == "__main__":
    main()
