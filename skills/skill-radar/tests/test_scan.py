from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import scan  # noqa: E402

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=timezone(timedelta(hours=8)))


def item(**over):
    base = {
        "full_name": "alice/tool",
        "description": "中文 skill，帮忙整理本地账单",
        "stargazers_count": 100,
        "license": {"spdx_id": "MIT"},
        "pushed_at": "2026-11-28T00:00:00Z",
        "topics": ["agent-skills"],
        "fork": False,
        "archived": False,
    }
    base.update(over)
    return base


class GateTest(unittest.TestCase):
    def test_accepts_qualified(self):
        self.assertEqual(scan.gate(item(), NOW), (True, "ok"))

    def test_rejects_each_failure(self):
        cases = {
            "fork-or-archived": item(fork=True),
            "bad-slug": item(full_name="alice"),
            "self": item(full_name=scan.SLUG),
            "low-stars": item(stargazers_count=3),
            "stale": item(pushed_at="2026-01-01T00:00:00Z"),
            "no-chinese-description": item(description="English only skill pack"),
            "not-a-skill": item(description="中文的某本书配套代码"),
        }
        for reason, candidate in cases.items():
            with self.subTest(reason=reason):
                ok, got = scan.gate(candidate, NOW)
                self.assertFalse(ok)
                self.assertEqual(got, reason)

    def test_missing_license_is_not_a_gate(self):
        self.assertTrue(scan.gate(item(license=None), NOW)[0])


class LedgerTest(unittest.TestCase):
    def test_new_repo_is_eligible(self):
        self.assertEqual(scan.eligible_by_ledger("a/b", 10, NOW, {}), (True, "new"))

    def test_cooloff_blocks(self):
        seen = {"a/b": {"first_seen": "2026-11-25", "stars": 10}}
        self.assertEqual(
            scan.eligible_by_ledger("a/b", 100, NOW, seen), (False, "cooling")
        )

    def test_needs_twenty_percent_growth(self):
        seen = {"a/b": {"first_seen": "2026-10-01", "stars": 100}}
        self.assertEqual(
            scan.eligible_by_ledger("a/b", 110, NOW, seen), (False, "no-growth")
        )
        self.assertEqual(
            scan.eligible_by_ledger("a/b", 125, NOW, seen), (True, "resurfaced")
        )


class RecentTest(unittest.TestCase):
    def rec(self, day, **over):
        base = {"last_seen": day, "desc": "中文 skill", "stars": 10, "license": "MIT"}
        base.update(over)
        return base

    def test_only_window_shows(self):
        seen = {
            "a/in": self.rec("2026-12-01"),
            "b/edge": self.rec("2026-11-25"),
            "c/out": self.rec("2026-11-20"),
        }
        names = [i["full_name"] for i in scan.recent_items(seen, NOW)]
        self.assertIn("a/in", names)
        self.assertIn("b/edge", names)
        self.assertNotIn("c/out", names)

    def test_display_is_capped(self):
        seen = {f"a/{n}": self.rec("2026-12-01", stars=n) for n in range(40)}
        self.assertEqual(len(scan.recent_items(seen, NOW)), scan.DISPLAY_MAX)

    def test_newest_first(self):
        seen = {"a/old": self.rec("2026-11-26"), "b/new": self.rec("2026-12-01")}
        self.assertEqual(scan.recent_items(seen, NOW)[0]["full_name"], "b/new")


class RenderTest(unittest.TestCase):
    def test_escapes_and_truncates(self):
        got = scan.clean_description("[x] *y* `z` " + "长" * 200)
        self.assertIn("\\[x\\]", got)
        self.assertIn("\\*y\\*", got)
        self.assertLessEqual(len(got), 91)

    def test_render_carries_provenance(self):
        text = scan.render([item(_reason="new")], "2026-12-01", [])
        self.assertIn("抓取日期 2026-12-01", text)
        self.assertIn("https://github.com/alice/tool", text)
        self.assertIn("MIT", text)
        self.assertIn("🆕", text)

    def test_empty_render_is_honest(self):
        self.assertIn("最近七天没有过门条目", scan.render([], "2026-12-01", []))

    def test_replace_block_is_surgical(self):
        src = f"head\n{scan.START}\nold\n{scan.END}\ntail"
        got = scan.replace_block(src, "new")
        self.assertEqual(got, f"head\n{scan.START}\nnew\n{scan.END}\ntail")

    def test_replace_appends_when_markers_absent(self):
        got = scan.replace_block("head\n", "new")
        self.assertIn(scan.START, got)
        self.assertTrue(got.startswith("head"))


class CliFixtureTest(unittest.TestCase):
    def test_fixture_run_only_keeps_qualified(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = scan.main(
                [
                    "--fixtures",
                    str(HERE.parent / "fixtures" / "search.json"),
                    "--today",
                    "2026-12-01",
                    "--dry-run",
                    "--limit",
                    "10",
                ]
            )
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("alice/good-skill", text)
        self.assertIn("bob/second-good", text)
        self.assertNotIn("carol/forked", text)
        self.assertNotIn("dave/archived", text)
        self.assertNotIn("erin/stale", text)
        self.assertNotIn("frank/low-stars", text)
        self.assertNotIn("grace/english", text)


if __name__ == "__main__":
    unittest.main()
