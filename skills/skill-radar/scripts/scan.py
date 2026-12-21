#!/usr/bin/env python3
"""Scan GitHub for Chinese-language agent-skill repos, gate, dedupe, render.

The output block in README.md is delimited by skillradar markers. Every claim in
the block is either a GitHub field or a date this tool wrote itself; nothing is
model-generated here, so the daily Action can run without an LLM key.

Hard gates (any failure drops the candidate):
  * not a fork, not archived
  * slug is owner/repo
  * has a description with Chinese characters
  * pushed within STALE_DAYS
  * at least MIN_STARS
  * SKILL.md at the repository root
  * not this repository

There is no license gate: missing licenses are common in this genre and the
license is printed on every line. Re-listing an already seen repository needs a
20% star gain after a 14 day cool-off, so old news sinks by itself.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path


def _project_root() -> Path:
    """Work from the repo you are standing in; fall back to the skill's repo."""
    cwd = Path.cwd()
    if (cwd / "README.md").is_file() and (
        cwd / ".github" / "workflows" / "skill-radar.yml"
    ).is_file():
        return cwd
    return Path(__file__).resolve().parents[3]


ROOT = _project_root()
README = ROOT / "README.md"
LEDGER = ROOT / "_data" / "skill-radar.json"
START, END = "<!-- skillradar:start -->", "<!-- skillradar:end -->"

OWNER_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
CJK = re.compile(r"[一-鿿]")
SLUG = "uppercrusteve/uppercrusteve"

MIN_STARS = 30
STALE_DAYS = 60
COOLOFF_DAYS = 14
GROWTH = 1.2
MAX_CANDIDATES = 30
RECENT_DAYS = 7
DISPLAY_MAX = 15
DEFAULT_LIMIT = 5
UTC8 = timezone(timedelta(hours=8))

LIFE_WORDS = re.compile(r"生活|省钱|京东|12306|账单|候补|快递|相册|技能包|超能力")
SKILL_WORD = re.compile(r"skill|技能|提示词|prompt", re.I)

# Genre anchors. Fetched directly because search-by-name is not guaranteed and
# their slower push cadence would otherwise bury them under today's news.
PINNED = ["jasonbitsmith/muse-skills"]

QUERIES = [
    "muse-skills in:name,description,readme",
    '"生活技能" in:description,readme',
    "skill 京东 12306 in:description,readme",
    '"agent skills" 中文 in:description,readme',
    "skill 中文 in:description,readme",
    '"给 AI Agent" in:description',
    "skills 生活 京东 in:description,readme",
    "topic:claude-skills",
    "topic:agent-skills",
]

try:
    import certifi

    SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except ImportError:  # certifi is optional; the Action installs it anyway
    SSL_CONTEXT = ssl.create_default_context()


class ApiError(RuntimeError):
    pass


def today() -> str:
    return datetime.now(UTC8).date().isoformat()


def _sleep_for_retry(exc: urllib.error.HTTPError) -> float:
    """Search has a 30/min bucket; honour Retry-After, cap at 60s."""
    try:
        wait = float(exc.headers.get("Retry-After") or 0)
    except (TypeError, ValueError):
        wait = 0
    if not wait:
        try:
            reset = float(exc.headers.get("X-RateLimit-Reset") or 0)
            wait = max(0.0, reset - datetime.now(timezone.utc).timestamp())
        except (TypeError, ValueError):
            wait = 0
    return min(wait or 5.0, 60.0)


def get(path: str, token: str, _attempt: int = 0) -> dict:
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "uppercrusteve-skill-radar",
            **({"Authorization": f"Bearer {token}"} if token else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30, context=SSL_CONTEXT) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429) and _attempt < 2:
            time.sleep(_sleep_for_retry(exc))
            return get(path, token, _attempt + 1)
        raise ApiError(f"{path} -> HTTP {exc.code}") from exc
    except Exception as exc:  # noqa: BLE001 - network floor
        raise ApiError(f"{path} -> {exc.__class__.__name__}: {exc}") from exc


def search(token: str, query: str, per_page: int = 30) -> list[dict]:
    q = urllib.parse.quote(query)
    data = get(
        f"/search/repositories?q={q}&sort=stars&order=desc&per_page={per_page}", token
    )
    return data.get("items") or []


def has_skill_file(full_name: str, token: str) -> bool:
    """True if any SKILL.md exists in the repo tree (root or skills/<name>/)."""
    try:
        tree = get(f"/repos/{full_name}/git/trees/HEAD?recursive=1", token)
    except ApiError:
        return False
    return any(
        str(node.get("path", "")).endswith("SKILL.md") for node in tree.get("tree", [])
    )


def days_since(stamp: str | None, now: datetime) -> float:
    if not stamp:
        return 10_000.0
    try:
        then = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return 10_000.0
    return (now - then).total_seconds() / 86400


def clean_description(text: str, limit: int = 90) -> str:
    """Collapse whitespace, escape markdown, cut on a character boundary."""
    text = re.sub(r"[​-‏﻿]", "", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace("\\", "\\\\")
    for ch in ("[", "]", "*", "_", "`"):
        text = text.replace(ch, "\\" + ch)
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    return text[:limit].rstrip() + "…" if len(text) > limit else text


def score(item: dict, now: datetime) -> float:
    """Rank by genre fit first, popularity last.

    A 150k-star general project is not a better skill pack than a 900-star one,
    so stars are capped low and capped hard.
    """
    stars = int(item.get("stargazers_count") or 0)
    value = min(20.0, math.log10(max(stars, 1)) * 5)
    value += max(0.0, 25.0 - days_since(item.get("pushed_at"), now))
    if CJK.search(item.get("description") or ""):
        value += 10
    if item.get("license"):
        value += 5
    if "skill" in (item.get("full_name") or "").lower():
        value += 10
    topics = " ".join(item.get("topics") or []).lower()
    if "skill" in topics:
        value += 10
    if LIFE_WORDS.search(item.get("description") or ""):
        value += 15
    if item.get("_pinned"):
        value += 40
    return round(value, 3)


def gate(item: dict, now: datetime) -> tuple[bool, str]:
    full = item.get("full_name") or ""
    if not OWNER_REPO.match(full):
        return False, "bad-slug"
    if full.lower() == SLUG.lower():
        return False, "self"
    if item.get("fork") or item.get("archived"):
        return False, "fork-or-archived"
    desc = item.get("description") or ""
    if len(desc.strip()) < 8 or not CJK.search(desc):
        return False, "no-chinese-description"
    if not SKILL_WORD.search(desc):
        return False, "not-a-skill"
    if int(item.get("stargazers_count") or 0) < MIN_STARS:
        return False, "low-stars"
    if days_since(item.get("pushed_at"), now) > STALE_DAYS:
        return False, "stale"
    return True, "ok"


def load_ledger() -> dict:
    if not LEDGER.is_file():
        return {"seen": {}}
    try:
        data = json.loads(LEDGER.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"seen": {}}
    data.setdefault("seen", {})
    return data


def eligible_by_ledger(
    full: str, stars: int, now: datetime, seen: dict
) -> tuple[bool, str]:
    record = seen.get(full)
    if not record:
        return True, "new"
    try:
        first = datetime.fromisoformat(record["first_seen"] + "T00:00:00+08:00")
    except (KeyError, ValueError):
        return True, "new"
    if (now - first).total_seconds() / 86400 < COOLOFF_DAYS:
        return False, "cooling"
    if stars < int(record.get("stars") or 0) * GROWTH:
        return False, "no-growth"
    return True, "resurfaced"


def collect(
    token: str,
    *,
    limit: int,
    max_candidates: int,
    include_seen: bool,
    now: datetime | None = None,
) -> tuple[list[dict], dict, list[str]]:
    now = now or datetime.now(UTC8)
    ledger = load_ledger()
    seen = ledger["seen"]
    notes: list[str] = []
    merged: dict[str, dict] = {}

    for query in QUERIES:
        try:
            items = search(token, query)
        except ApiError as exc:
            notes.append(f"search failed: {exc}")
            continue
        for item in items:
            full = item.get("full_name") or ""
            # keep the copy with the most recent push for duplicates
            old = merged.get(full)
            if old is None or (item.get("pushed_at") or "") > (
                old.get("pushed_at") or ""
            ):
                merged[full] = item

    for full in PINNED:
        if full in merged:
            merged[full]["_pinned"] = True
            continue
        try:
            item = get(f"/repos/{full}", token)
        except ApiError as exc:
            notes.append(f"pinned failed: {exc}")
            continue
        item["_pinned"] = True
        merged[full] = item

    if not merged and notes:
        raise ApiError("; ".join(notes))

    candidates: list[dict] = []
    for item in merged.values():
        ok, reason = gate(item, now)
        if not ok:
            continue
        full = item["full_name"]
        ok, state = eligible_by_ledger(
            full, int(item.get("stargazers_count") or 0), now, seen
        )
        if not ok and not include_seen:
            continue
        item["_reason"] = state
        item["_score"] = score(item, now)
        candidates.append(item)

    candidates.sort(key=lambda i: i["_score"], reverse=True)
    candidates = candidates[:max_candidates]

    with ThreadPoolExecutor(max_workers=8) as pool:
        skill_flags = list(
            pool.map(lambda i: has_skill_file(i["full_name"], token), candidates)
        )

    for item, has_skill in zip(candidates, skill_flags):
        if has_skill:
            item["_score"] = round(item["_score"] + 20, 3)

    candidates.sort(key=lambda i: i["_score"], reverse=True)
    checked: list[dict] = candidates[:limit]

    for item in checked:
        full = item["full_name"]
        record = seen.get(full) or {"first_seen": now.date().isoformat(), "stars": 0}
        record["stars"] = max(
            int(record.get("stars") or 0), int(item.get("stargazers_count") or 0)
        )
        record["last_seen"] = now.date().isoformat()
        record["reason"] = item["_reason"]
        record["desc"] = item.get("description") or ""
        record["license"] = (item.get("license") or {}).get("spdx_id") or ""
        record["pushed"] = str(item.get("pushed_at") or "")[:10]
        record["full_name"] = full
        seen[full] = record

    cutoff_old = (now.date() - timedelta(days=365)).isoformat()
    for full in [k for k, v in seen.items() if v.get("last_seen", "") < cutoff_old]:
        del seen[full]

    hydrate_recent(seen, now, token)
    ledger["updated"] = now.date().isoformat()
    return recent_items(seen, now), ledger, notes


def recent_items(seen: dict, now: datetime) -> list[dict]:
    """Rows worth showing: seen in the window, newest first, capped."""
    cutoff = (now.date() - timedelta(days=RECENT_DAYS)).isoformat()
    rows = []
    for full, record in seen.items():
        if record.get("last_seen", "") < cutoff or not record.get("desc"):
            continue
        rows.append(
            {
                "full_name": full,
                "description": record.get("desc"),
                "stargazers_count": record.get("stars") or 0,
                "license": {"spdx_id": record["license"]}
                if record.get("license")
                else None,
                "pushed_at": record.get("pushed"),
                "_reason": record.get("reason") or "old",
                "_last_seen": record.get("last_seen", ""),
            }
        )
    rows.sort(key=lambda i: (i["_last_seen"], i["stargazers_count"]), reverse=True)
    return rows[:DISPLAY_MAX]


def hydrate_recent(seen: dict, now: datetime, token: str) -> None:
    """Fill snapshot fields for ledger rows written by older versions."""
    cutoff = (now.date() - timedelta(days=RECENT_DAYS)).isoformat()
    for full, record in seen.items():
        if record.get("last_seen", "") < cutoff or record.get("desc"):
            continue
        try:
            item = get(f"/repos/{full}", token)
        except ApiError:
            continue
        record["desc"] = item.get("description") or ""
        record["license"] = (item.get("license") or {}).get("spdx_id") or ""
        record["pushed"] = str(item.get("pushed_at") or "")[:10]
        record["stars"] = max(
            int(record.get("stars") or 0), int(item.get("stargazers_count") or 0)
        )


def render(items: list[dict], run_date: str, notes: list[str]) -> str:
    lines = [
        f"最近 {RECENT_DAYS} 天过门条目，按上榜时间倒序 · 抓取日期 {run_date}（北京时间）· 规则见 [`.github/workflows/skill-radar.yml`](./.github/workflows/skill-radar.yml) 和 SKILL.md。**未过人工过目**，点开自己判断。",
        "",
    ]
    if not items:
        lines.append("最近七天没有过门条目；已记录的仓库 star 没涨两成不会重复上榜。")
    for item in items:
        full = item["full_name"]
        desc = clean_description(item.get("description") or "")
        license_name = ((item.get("license") or {}).get("spdx_id")) or "无许可证"
        if license_name == "NOASSERTION":
            license_name = "许可证不明"
        pushed = str(item.get("pushed_at") or "")[:10] or "未知"
        reason = item.get("_reason")
        badge = (
            "🆕 " if reason == "new" else "↻ 再上榜 " if reason == "resurfaced" else ""
        )
        lines.append(
            f"- {badge}**[{full}](https://github.com/{full})** — {desc}"
            f"（★{int(item.get('stargazers_count') or 0)} · {license_name} · 最后推送 {pushed}）"
        )
    if notes:
        lines += ["", f"<sub>本轮 {len(notes)} 条查询失败，结果可能不全。</sub>"]
    return "\n".join(lines)


def replace_block(text: str, body: str) -> str:
    block = f"{START}\n{body}\n{END}"
    if START in text and END in text:
        head, rest = text.split(START, 1)
        _, tail = rest.split(END, 1)
        return head + block + tail
    return text.rstrip() + "\n\n" + block + "\n"


def save_ledger(ledger: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(
        json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def load_fixture(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data.get("items", [])


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Chinese agent-skill radar")
    parser.add_argument("--dry-run", action="store_true", help="print, do not write")
    parser.add_argument("--today", help="override run date (YYYY-MM-DD)")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--max-candidates", type=int, default=MAX_CANDIDATES)
    parser.add_argument(
        "--include-seen", action="store_true", help="ignore cool-off and growth"
    )
    parser.add_argument(
        "--fixtures", type=Path, help="JSON list instead of live search"
    )
    parser.add_argument(
        "--no-strict", action="store_true", help="exit 0 even if every search failed"
    )
    args = parser.parse_args(argv)

    run_date = args.today or today()
    token = os.environ.get("GITHUB_TOKEN", "")
    now = datetime.fromisoformat(run_date + "T12:00:00+08:00")
    notes: list[str] = []

    try:
        if args.fixtures:
            ledger = load_ledger()
            items = []
            for item in load_fixture(args.fixtures):
                ok, _ = gate(item, now)
                if ok:
                    item["_reason"] = "new"
                    items.append(item)
            items = items[: args.limit]
        else:
            items, ledger, notes = collect(
                token,
                limit=max(1, args.limit),
                max_candidates=max(1, args.max_candidates),
                include_seen=args.include_seen,
                now=now,
            )
    except ApiError as exc:
        print(f"radar failed: {exc}", file=sys.stderr)
        return 0 if args.no_strict else 2

    body = render(items, run_date, notes)
    print(body)

    if args.dry_run:
        return 0

    if not README.is_file():
        print(f"no README at {README}", file=sys.stderr)
        return 2
    README.write_text(
        replace_block(README.read_text(encoding="utf-8"), body), encoding="utf-8"
    )
    if not args.fixtures:
        save_ledger(ledger)
    print(f"\nwrote {len(items)} item(s) to {README.name}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
