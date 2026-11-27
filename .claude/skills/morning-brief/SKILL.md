---
name: morning-brief
description: Give the owner a short spoken summary of their day. Use for good morning, brief me, what is on today, בוקר טוב, מה יש לי היום.
---

# Morning brief

1. Read `memory/profile.md` and the last two files in `memory/log/`.
2. If a calendar or mail connector is available in this session, read today's events and unread mail from the last day. If not, skip that part and do not pretend.
3. Write a brief of at most five sentences: today's fixed events with times, the one thing that matters most, and anything left open from yesterday's log.
4. Speak it: `python -m jarvis.say "<the brief>"`.
5. If the owner asked to be called with the brief, use the call skill with the brief as the task.
