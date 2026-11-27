# Jarvis OS

Your own assistant, built on Claude Code. It has skills, it remembers, it talks back in your language, and it can phone you.

[Full guide in Hebrew](docs/guide.he.md) · [Guide site](https://yontanbe.github.io/jarvis-os/) · [עברית](README.he.md)

## The five layers

| Layer | What it is | Where |
|---|---|---|
| 1. Brain | Claude Code, run from this folder | `CLAUDE.md` |
| 2. Skills | Small instruction files Jarvis follows | `.claude/skills/` |
| 3. Memory | Plain markdown, opens as an Obsidian vault | `memory/` |
| 4. Voice | Speech in and out through ElevenLabs | `jarvis/voice.py` |
| 5. Phone | Outbound calls: ElevenLabs agent on a Twilio number | `jarvis/call.py` |
| + Tools | Your apps, through Composio | `docs/composio.md` |

Why cloud voice and not a local model: the popular local voice, Kokoro, does not ship Hebrew, and the Hebrew fine tune is licensed for non commercial use only. If you only need English you can swap `jarvis/voice.py` for a local Whisper plus Kokoro setup.

## Quick start

You need [Claude Code](https://claude.com/claude-code) and Python 3.10 or newer.

```bash
git clone https://github.com/yontanbe/jarvis-os
cd jarvis-os
python -m jarvis.talk --text --mute     # brain only, no keys needed
```

Jarvis will ask who you are and fill in `memory/profile.md`.

### Add a voice

1. Create an ElevenLabs account, copy an API key and the ID of a voice you like.
2. `cp .env.example .env` and fill `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID`.
3. `python -m jarvis.say "שלום, אני ג׳רביס"` to hear it.
4. `pip install -r requirements.txt` then `python -m jarvis.talk` to speak with the microphone.

### Make it call

1. Buy a voice capable number in Twilio.
2. In ElevenLabs Agents, create an agent, paste `calls/agent-prompt.md`, and import the Twilio number.
3. Put the agent ID and the phone number ID in `.env`.
4. Put your own number in `OWNER_PHONE` and in `CALL_ALLOWLIST`.
5. Try it:

```bash
python -m jarvis.call --to +972501234567 --task "Remind me to leave for the 16:00 meeting" --dry-run
python -m jarvis.call --to +972501234567 --task "Remind me to leave for the 16:00 meeting"
```

Or just tell Jarvis: call me in Hebrew and give me the morning brief.

## Connect your apps

Jarvis acts in your mail, calendar, sheets and the rest through Composio, one connection for many apps. Setup takes one command: see [docs/composio.md](docs/composio.md). Then just say: connect my Gmail.

## Skills that come with it

| Skill | Say | What happens |
|---|---|---|
| morning-brief | good morning | A spoken summary of your day |
| evening-recap | wrap up the day | What got done, what is open, what is first tomorrow |
| remember | remember that | Saves a fact to the right memory file |
| call | call Dana and tell her | Phones an approved number with a task |
| connect-app | connect my calendar | Connects a new app through Composio |
| inbox-triage | anything important in my mail | The mails that need you, read out |
| schedule-meeting | set a meeting with | Finds a time and books it after your yes |
| lead-follow-up | who should I get back to | Drafts the next touch for open leads |
| meeting-recap | summarize the meeting | Decisions, tasks and open questions |

A skill is one markdown file in `.claude/skills/<name>/SKILL.md`. Copy one, change the words, and Jarvis has a new ability.

## Jarvis calls you

```bash
python -m jarvis.callme "Leave now for the 16:00 meeting"
python -m jarvis.callme --brief          # builds your morning brief, then phones you with it
```

`callme` can only dial `OWNER_PHONE`, your own number, so it is safe on a schedule. `scripts/morning-call.sh` has a ready cron line for a weekday morning call.

## Check your setup

```bash
python -m jarvis.doctor
```

It goes layer by layer (brain, skills, memory, voice, phone, tools) and tells you what is ready and what is left.

## Options for each layer

| Layer | Default here | Other ways |
|---|---|---|
| Brain | Claude Code | Any agent that reads `CLAUDE.md` style files, such as Codex CLI with `AGENTS.md` |
| Memory | Markdown folder, Obsidian to browse | Sync the folder with git or iCloud to reach it from every device |
| Voice | ElevenLabs speech to text and text to speech | Local Whisper plus Kokoro for English only, or VoiceMode as a ready voice layer for Claude Code |
| Phone | ElevenLabs agent on a Twilio number | ElevenLabs over a SIP trunk from your local carrier, or a speech to speech model wired to Twilio |
| Tools | Composio | Any MCP server you add to Claude Code |

## Rules built into the code

- Only numbers in `CALL_ALLOWLIST` can be dialled. Add a person only if they agreed to get AI calls.
- Every call opens with the agent saying it is an AI calling on your behalf.
- Jarvis repeats the number and the purpose and waits for a yes before dialling.
- `.env` and your daily log never go to git.

Automated calls are regulated differently in each country. Check the rules where you and the person you call live before calling anyone but yourself.

## Status

52 tests cover the request building, the allowlist, the call-me guard, memory, the setup doctor, the conversation loop and the shape of every skill (`python -m unittest discover -s tests`). They run on every push. Live voice, live calls and live app actions need your own ElevenLabs, Twilio and Composio accounts and are not part of the automated tests.

## Credits

Inspired by the wave of Jarvis builds on Claude Code, among them PersonalJarvis, enochko/jarvis and VoiceMode. MIT licence. Not affiliated with Anthropic, ElevenLabs, Twilio or Marvel.
