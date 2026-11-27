<div dir="rtl">

# Jarvis OS

עוזר אישי משלך, בנוי על Claude Code. יש לו סקילים, הוא זוכר, הוא עונה בקול בעברית, והוא יודע להתקשר אליך.

[אתר המדריך](https://yontanbe.github.io/jarvis-os/) · [English](README.md)

## חמש השכבות

| שכבה | מה זה | איפה |
|---|---|---|
| 1. מוח | Claude Code שרץ מתוך התיקייה | `CLAUDE.md` |
| 2. סקילים | קבצי הוראות קצרים שג׳רביס עובד לפיהם | `.claude/skills/` |
| 3. זיכרון | קבצי markdown פשוטים, נפתחים כ-vault ב-Obsidian | `memory/` |
| 4. קול | דיבור והקשבה דרך ElevenLabs | `jarvis/voice.py` |
| 5. טלפון | שיחות יוצאות: סוכן ElevenLabs על מספר Twilio | `jarvis/call.py` |

למה קול בענן ולא מודל מקומי: Kokoro, המודל המקומי הפופולרי, לא מגיע עם עברית, והגרסה העברית שלו ברישיון לא מסחרי בלבד. מי שצריך רק אנגלית יכול להחליף את `jarvis/voice.py` ב-Whisper ו-Kokoro מקומיים.

## התחלה מהירה

צריך [Claude Code](https://claude.com/claude-code) ו-Python 3.10 ומעלה.

```bash
git clone https://github.com/yontanbe/jarvis-os
cd jarvis-os
python -m jarvis.talk --text --mute     # רק המוח, בלי מפתחות
```

ג׳רביס ישאל מי אתה וימלא את `memory/profile.md`.

### להוסיף קול

1. פותחים חשבון ElevenLabs, מעתיקים מפתח API ומזהה של קול שאוהבים.
2. `cp .env.example .env` וממלאים `ELEVENLABS_API_KEY` ו-`ELEVENLABS_VOICE_ID`.
3. `python -m jarvis.say "שלום, אני ג׳רביס"` כדי לשמוע.
4. `pip install -r requirements.txt` ואז `python -m jarvis.talk` לשיחה עם מיקרופון.

### לגרום לו להתקשר

1. קונים ב-Twilio מספר שתומך בשיחות קוליות.
2. ב-ElevenLabs Agents יוצרים סוכן, מדביקים את `calls/agent-prompt.md` ומייבאים את מספר ה-Twilio.
3. שמים את מזהה הסוכן ומזהה המספר ב-`.env`.
4. שמים את המספר שלך ב-`CALL_ALLOWLIST`.
5. מנסים:

```bash
python -m jarvis.call --to +972501234567 --task "תזכיר לי לצאת לפגישה של 16:00" --dry-run
python -m jarvis.call --to +972501234567 --task "תזכיר לי לצאת לפגישה של 16:00"
```

או פשוט אומרים לג׳רביס: תתקשר אליי ותן לי את סיכום הבוקר.

## כללים שבנויים בקוד

- אפשר לחייג רק למספרים שב-`CALL_ALLOWLIST`. מוסיפים אדם רק אם הוא הסכים לקבל שיחות מ-AI.
- כל שיחה נפתחת בזה שהסוכן אומר שהוא בינה מלאכותית שמתקשרת בשמך.
- ג׳רביס חוזר על המספר ועל המטרה ומחכה לכן לפני שהוא מחייג.
- `.env` והיומן היומי שלך לא עולים ל-git.

שיחות אוטומטיות מוסדרות אחרת בכל מדינה. לפני שמתקשרים למישהו שהוא לא אתה, בודקים את הכללים במקום שבו אתה והצד השני נמצאים.

## סטטוס

בניית הבקשות, רשימת המספרים המאושרים ולולאת השיחה מכוסות בבדיקות (`python -m unittest discover -s tests`). קול חי ושיחות חיות דורשים חשבונות ElevenLabs ו-Twilio משלך ולא הורצו כחלק מהבדיקות של הריפו.

## קרדיטים

בהשראת גל הבניות של Jarvis על Claude Code, ביניהם PersonalJarvis, enochko/jarvis ו-VoiceMode. רישיון MIT. אין קשר ל-Anthropic, ל-ElevenLabs, ל-Twilio או ל-Marvel.

</div>
