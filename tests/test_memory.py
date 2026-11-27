import datetime as dt
import tempfile
import unittest
from pathlib import Path

from jarvis import memory


class Memory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_log_creates_and_appends(self):
        now = dt.datetime(2026, 11, 27, 9, 5)
        f = memory.log("first", self.base, now)
        memory.log("  second  ", self.base, now.replace(minute=30))
        text = f.read_text(encoding="utf-8")
        self.assertEqual(f.name, "2026-11-27.md")
        self.assertTrue(text.startswith("# 2026-11-27"))
        self.assertIn("- 09:05 first\n", text)
        self.assertIn("- 09:30 second\n", text)
        self.assertEqual(text.count("# 2026-11-27"), 1)

    def test_hebrew_log(self):
        f = memory.log("התקשרתי לדנה", self.base)
        self.assertIn("התקשרתי לדנה", f.read_text(encoding="utf-8"))

    def test_phone_lookup(self):
        (self.base / "people").mkdir()
        (self.base / "people" / "dana-levi.md").write_text("# Dana\n- phone: +972 50-123 4567\n", encoding="utf-8")
        self.assertEqual(memory.phone_of("Dana Levi", self.base), "+972501234567")
        self.assertIsNone(memory.phone_of("nobody", self.base))

    def test_person_without_number(self):
        (self.base / "people").mkdir()
        (self.base / "people" / "avi.md").write_text("# Avi\nlikes coffee, 0501234567\n", encoding="utf-8")
        self.assertIsNone(memory.phone_of("avi", self.base))

    def test_hebrew_person_name(self):
        (self.base / "people").mkdir()
        memory.person_file("דנה", self.base).write_text("+972501112222", encoding="utf-8")
        self.assertEqual(memory.phone_of("דנה", self.base), "+972501112222")

    def test_recent_logs_order_and_limit(self):
        for d in (25, 26, 27):
            memory.log(f"day {d}", self.base, dt.datetime(2026, 11, d, 8, 0))
        out = memory.recent_logs(2, self.base)
        self.assertNotIn("day 25", out)
        self.assertLess(out.index("day 26"), out.index("day 27"))

    def test_recent_logs_empty(self):
        self.assertEqual(memory.recent_logs(2, self.base), "")

    def test_profile_filled(self):
        self.assertFalse(memory.profile_filled(self.base))
        (self.base / "profile.md").write_text("# Profile\n- Name:\n", encoding="utf-8")
        self.assertFalse(memory.profile_filled(self.base))
        (self.base / "profile.md").write_text("# Profile\n- Name: Dana\n", encoding="utf-8")
        self.assertTrue(memory.profile_filled(self.base))


if __name__ == "__main__":
    unittest.main()
