---
name: call
description: Phone someone with the voice agent. Use for call me, call X and tell them, תתקשר אליי, תתקשר ל.
---

# Call

1. Work out who to call and why. A name is resolved through `memory/people/<name>.md`. If there is no number, ask.
2. Write the purpose as one clear task sentence, in the language of the person being called.
3. Say the number and the task back to the owner and wait for a clear yes. No yes, no call.
4. Preview: `python -m jarvis.call --to <number> --task "<task>" --dry-run`.
5. Place it: the same command without `--dry-run`.
6. If the tool says the number is not in CALL_ALLOWLIST, stop. Tell the owner to add it to `.env` themselves, and only for people who agreed to get AI calls.
7. Add one line to today's log: who was called and why.
