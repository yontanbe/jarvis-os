<div dir="rtl">

# Jarvis OS

עוזר אישי משלך, בנוי על Claude Code. יש לו סקילים, הוא זוכר, הוא עונה בקול בעברית, והוא יודע להתקשר אליך.

[המדריך המלא](docs/guide.he.md) · [אתר המדריך](https://yontanbe.github.io/jarvis-os/) · [English](README.md)

## חמש השכבות

| שכבה | מה זה | איפה |
|---|---|---|
| 1. מוח | Claude Code שרץ מתוך התיקייה | `CLAUDE.md` |
| 2. סקילים | קבצי הוראות קצרים שג׳רביס עובד לפיהם | `.claude/skills/` |
| 3. זיכרון | קבצי markdown פשוטים, נפתחים כ-vault ב-Obsidian | `memory/` |
| 4. קול | דיבור והקשבה דרך ElevenLabs | `jarvis/voice.py` |
| 5. טלפון | שיחות יוצאות: סוכן ElevenLabs על מספר Twilio | `jarvis/call.py` |
| + כלים | האפליקציות שלך, דרך Composio | `docs/composio.md` |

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
4. שמים את המספר שלך ב-`OWNER_PHONE` וב-`CALL_ALLOWLIST`.
5. מנסים:

```bash
python -m jarvis.call --to +972501234567 --task "תזכיר לי לצאת לפגישה של 16:00" --dry-run
python -m jarvis.call --to +972501234567 --task "תזכיר לי לצאת לפגישה של 16:00"
```

או פשוט אומרים לג׳רביס: תתקשר אליי ותן לי את סיכום הבוקר.

## מחברים את האפליקציות שלך

ג׳רביס פועל במייל, ביומן, בגיליונות ובכל השאר דרך Composio, חיבור אחד להרבה אפליקציות. ההתקנה היא פקודה אחת: [docs/composio.md](docs/composio.md). אחרי זה פשוט אומרים: תחבר את המייל שלי.

## הסקילים שמגיעים איתו

| סקיל | אומרים | מה קורה |
|---|---|---|
| morning-brief | בוקר טוב | סיכום קולי של היום |
| evening-recap | סיכום יום | מה נעשה, מה פתוח, מה ראשון מחר |
| remember | תזכור ש | שומר עובדה בקובץ הזיכרון הנכון |
| call | תתקשר לדנה ותגיד לה | מחייג למספר מאושר עם משימה |
| connect-app | תחבר את היומן | מחבר אפליקציה חדשה דרך Composio |
| inbox-triage | יש משהו חשוב במייל | המיילים שצריכים אותך, בקול |
| schedule-meeting | תקבע פגישה עם | מוצא זמן וקובע אחרי שאישרת |
| lead-follow-up | למי לחזור | מנסח את הפנייה הבאה ללידים פתוחים |
| meeting-recap | תסכם את הפגישה | החלטות, משימות ושאלות פתוחות |

סקיל הוא קובץ markdown אחד ב-`.claude/skills/<name>/SKILL.md`. מעתיקים אחד, משנים את המילים, ולג׳רביס יש יכולת חדשה.

## ג׳רביס מתקשר אליך

```bash
python -m jarvis.callme "צא עכשיו לפגישה של 16:00"
python -m jarvis.callme --brief          # בונה סיכום בוקר ומתקשר אליך איתו
```

`callme` יכול לחייג רק ל-`OWNER_PHONE`, המספר שלך, ולכן בטוח לשים אותו על תזמון. ב-`scripts/morning-call.sh` יש שורת cron מוכנה לשיחת בוקר בימי חול.

## בודקים שהכול מוכן

```bash
python -m jarvis.doctor
```

עובר שכבה אחרי שכבה (מוח, סקילים, זיכרון, קול, טלפון, כלים) ואומר מה מוכן ומה נשאר.

## אפשרויות לכל שכבה

| שכבה | ברירת המחדל כאן | דרכים אחרות |
|---|---|---|
| מוח | Claude Code | כל סוכן שקורא קבצים בסגנון `CLAUDE.md`, למשל Codex CLI עם `AGENTS.md` |
| זיכרון | תיקיית markdown, Obsidian לעיון | סנכרון התיקייה ב-git או ב-iCloud כדי להגיע אליה מכל מכשיר |
| קול | ElevenLabs לתמלול ולדיבור | Whisper ו-Kokoro מקומיים לאנגלית בלבד, או VoiceMode כשכבת קול מוכנה ל-Claude Code |
| טלפון | סוכן ElevenLabs על מספר Twilio | ElevenLabs על SIP trunk מספק מקומי, או מודל דיבור לדיבור שמחובר ל-Twilio |
| כלים | Composio | כל שרת MCP שמוסיפים ל-Claude Code |

## כללים שבנויים בקוד

- אפשר לחייג רק למספרים שב-`CALL_ALLOWLIST`. מוסיפים אדם רק אם הוא הסכים לקבל שיחות מ-AI.
- כל שיחה נפתחת בזה שהסוכן אומר שהוא בינה מלאכותית שמתקשרת בשמך.
- ג׳רביס חוזר על המספר ועל המטרה ומחכה לכן לפני שהוא מחייג.
- `.env` והיומן היומי שלך לא עולים ל-git.

שיחות אוטומטיות מוסדרות אחרת בכל מדינה. לפני שמתקשרים למישהו שהוא לא אתה, בודקים את הכללים במקום שבו אתה והצד השני נמצאים.

## סטטוס

52 בדיקות מכסות את בניית הבקשות, רשימת המספרים המאושרים, ההגנה של callme, הזיכרון, בדיקת ההתקנה, לולאת השיחה והמבנה של כל סקיל (`python -m unittest discover -s tests`). הן רצות בכל push. קול חי, שיחות חיות ופעולות חיות באפליקציות דורשים חשבונות ElevenLabs, Twilio ו-Composio משלך ואינם חלק מהבדיקות האוטומטיות.

## קרדיטים

בהשראת גל הבניות של Jarvis על Claude Code, ביניהם PersonalJarvis, enochko/jarvis ו-VoiceMode. רישיון MIT. אין קשר ל-Anthropic, ל-ElevenLabs, ל-Twilio או ל-Marvel.

</div>
