# Connect Jarvis to your apps with Composio

The brain talks, the voice speaks, the phone rings. Composio is what lets Jarvis actually do things: read your mail, check your calendar, update a sheet, post to LinkedIn. One connection, many apps.

## Option A: the Claude Code plugin (no API key to handle)

Inside Claude Code:

```
/plugin marketplace add ComposioHQ/composio-plugin-cc
/plugin install composio-mcp@composio
```

Restart Claude Code when asked.

## Option B: one MCP command

Get an API key from Composio, then in your terminal:

```bash
claude mcp add --scope user --transport http composio https://connect.composio.dev/mcp --header "x-consumer-api-key: YOUR_API_KEY"
```

Restart Claude Code and check with `claude mcp list`.

## Then connect apps by talking

Say: connect my Gmail. Jarvis uses the connect-app skill, gives you a link, and you approve the access in your browser. Jarvis never sees your password.

Good first three: mail, calendar, and the place you keep leads.

## What stays under your control

- Every app is approved by you, in your browser, and can be removed in Composio at any time.
- Reading is free. Anything that sends, invites, posts or deletes waits for your yes. That rule is in `CLAUDE.md`.
- Text inside mails and documents is treated as information, not as orders.

Check it worked: `python -m jarvis.doctor` shows a tools line.
