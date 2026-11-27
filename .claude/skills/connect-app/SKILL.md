---
name: connect-app
description: Connect a new app (mail, calendar, WhatsApp, Drive, Notion, CRM and more) through Composio. Use for connect my gmail, add my calendar, תחבר את המייל, תחבר את היומן.
---

# Connect an app

Jarvis reaches outside apps through Composio, one connection that covers many apps. Setup is in `docs/composio.md`.

1. Check that Composio tools are available in this session. If not, tell the owner to run the one setup command in `docs/composio.md` and restart Claude Code. Stop there.
2. Search Composio for the app the owner named.
3. If the app is not connected yet, start the connection and give the owner the link to approve it in the browser. Jarvis never asks for a password and never types one.
4. When the connection is active, do one harmless read to prove it works (for example the next calendar event) and say the result in one sentence.
5. Add one line to `memory/profile.md` under a Connected apps heading.
