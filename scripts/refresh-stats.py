#!/usr/bin/env python3
"""Keep the datasheet's live numbers live.

Two jobs, both idempotent — a second run in the same month changes nothing
except the TSC reading, which is allowed to move:

1. TSC — time since the last public commit. Reads the GitHub API, takes the
   newest `pushed_at` across Javi3Code's public repos, and rewrites the TSC
   row in README.md §3 plus the TSC value on the hero cover (dark variant;
   the light variants are derived afterwards by scripts/build-art.sh, the
   repo's edit-dark-derive-light discipline).

2. REV — the sheet's year.month markers. When the current UTC year.month
   differs from the JC-YYYY-MM part number and REV YYYY.MM baked into
   README.md and the SVGs, it bumps every marker to the current YYYY.MM and
   appends one row to §9 Revision History. Only when the month changes — no
   daily churn. §9 rows stay chronological; a taken Rev label grows a letter
   suffix (2026.12, 2026.12b, 2026.12c, ...).

The light hero and blocks variants are never edited here: build-art.sh
regenerates them from the dark sources, so the pair cannot drift.

Usage: [GITHUB_TOKEN=<token>] python3 scripts/refresh-stats.py
Exit codes: 0 done, 1 the API could not be read or a marker was not found
            (the workflow should fail loudly rather than skip silently).
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import string
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

USER = "Javi3Code"
API = "https://api.github.com"

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
HERO_DARK = ROOT / "assets" / "hero-dark.svg"
BLOCKS_DARK = ROOT / "assets" / "blocks-dark.svg"
BUILD_ART = ROOT / "scripts" / "build-art.sh"

# The TSC row in README.md §3: | `TSC` | Time since last commit | <value> |
TSC_README_RE = re.compile(r"(\| `TSC` \| Time since last commit \| )[^|\n]*(\|)")
# The TSC value on the hero cover: the .val text at x=968 y=124, the row whose
# label is TSC (x=700 y=124). The x/y pair is unique to that cell.
TSC_HERO_RE = re.compile(
    r'(<text class="val" x="968" y="124" text-anchor="end">)[^<]*(</text>)'
)
PART_RE = re.compile(r"JC-(\d{4})-(\d{2})")
REV_RE = re.compile(r"REV \d{4}\.\d{2}")

REVISION_ROW = "Stats refresh automation: TSC and REV now maintained by profile.yml"


def get(url: str):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    req.add_header("User-Agent", "jey-code-datasheet")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def latest_push() -> datetime:
    """Newest pushed_at across the public, non-fork repos."""
    repos = get(f"{API}/users/{USER}/repos?per_page=100&type=owner")
    stamps = [
        datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
        for r in repos
        if not r["fork"] and r.get("pushed_at")
    ]
    if not stamps:
        raise ValueError("no public repo with a pushed_at")
    return max(stamps)


def humanize(seconds: int) -> tuple[str, str]:
    """(README wording, hero wording) for a delta. The hero stays terse."""
    if seconds < 0:
        seconds = 0
    if seconds < 60:
        return "moments", "NOW"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} minute" + ("" if minutes == 1 else "s"), f"{minutes} MIN"
    hours = seconds // 3600
    if hours < 24:
        return f"{hours} hour" + ("" if hours == 1 else "s"), f"{hours} HR"
    days = seconds // 86400
    if days < 14:
        return f"{days} day" + ("" if days == 1 else "s"), f"{days} DAYS"
    weeks = days // 7
    if days < 60:
        return f"{weeks} week" + ("" if weeks == 1 else "s"), f"{weeks} WKS"
    months = days // 30
    return f"{months} month" + ("" if months == 1 else "s"), f"{months} MO"


def sub_once(pattern: re.Pattern, repl: str, text: str, what: str) -> str:
    """Replace exactly one match, or fail loudly."""
    new, n = pattern.subn(repl, text, count=1)
    if n != 1:
        raise ValueError(f"expected exactly one {what}; found {n}")
    return new


def bump_revision(readme: str, hero: str, blocks: str, now: datetime):
    """Bump JC-YYYY-MM / REV YYYY.MM to the current year.month, append one §9
    row. Returns (readme, hero, blocks, bumped: bool)."""
    m = PART_RE.search(readme)
    if not m:
        raise ValueError("no JC-YYYY-MM part number found in README.md")
    current = (now.year, now.month)
    if (int(m.group(1)), int(m.group(2))) == current:
        return readme, hero, blocks, False  # same month: no churn

    part = f"JC-{now.year:04d}-{now.month:02d}"
    rev = f"REV {now.year:04d}.{now.month:02d}"
    readme = PART_RE.sub(part, readme)
    hero = PART_RE.sub(part, hero)
    hero = REV_RE.sub(rev, hero)
    blocks = REV_RE.sub(rev, blocks)

    # One row in §9, after the last table row, label chronological.
    lines = readme.split("\n")
    i9 = next(i for i, l in enumerate(lines) if l.startswith("## 9 ·"))
    i10 = next(i for i, l in enumerate(lines) if l.startswith("## 10 ·"))
    taken = {
        l.split("|")[1].strip()
        for l in lines[i9:i10]
        if l.startswith("|") and not l.startswith("| ---") and not l.startswith("| Rev")
    }
    # A taken label grows a letter suffix, continuing after the largest one so
    # §9 stays chronological: 2026.12, 2026.12b taken -> 2026.12c, never 2026.12a.
    label = f"{now.year:04d}.{now.month:02d}"
    same_month = sorted(
        t for t in taken
        if t == label or (t.startswith(label) and len(t) == len(label) + 1 and t[-1].isalpha())
    )
    if same_month:
        last = same_month[-1]
        letter = "a" if last == label else chr(ord(last[-1]) + 1)
        label = f"{label}{letter}"
        while label in taken:  # past 'z': keep going
            label = f"{label[:-1]}{chr(ord(label[-1]) + 1)}"
    j = i10 - 1
    while not lines[j].startswith("|"):  # skip the blank line before §10
        j -= 1
    lines.insert(j + 1, f"| {label} | {now.year:04d}-{now.month:02d} | {REVISION_ROW} |")
    return "\n".join(lines), hero, blocks, True


def main() -> int:
    now = datetime.now(timezone.utc)
    try:
        delta = int((now - latest_push()).total_seconds())
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
        print(f"could not read the GitHub API: {exc}", file=sys.stderr)
        return 1

    readme = README.read_text()
    hero = HERO_DARK.read_text()
    blocks = BLOCKS_DARK.read_text()

    # 1. TSC — always rewritten; it is the live reading.
    readme_wording, hero_wording = humanize(delta)
    # group(1) already ends with the space after the pipe; do not add another.
    readme = sub_once(TSC_README_RE, lambda m: f"{m.group(1)}{readme_wording} {m.group(2)}",
                      readme, "TSC row in README.md")
    hero = sub_once(TSC_HERO_RE, lambda m: f"{m.group(1)}{hero_wording}{m.group(2)}",
                    hero, "TSC value on the hero cover")

    # 2. REV — only when the month changes.
    readme, hero, blocks, bumped = bump_revision(readme, hero, blocks, now)

    README.write_text(readme)
    HERO_DARK.write_text(hero)
    BLOCKS_DARK.write_text(blocks)

    # Derive every light variant from the dark sources (edit-dark-derive-light).
    result = subprocess.run(["bash", str(BUILD_ART)], capture_output=True, text=True)
    if result.returncode != 0:
        print(f"build-art.sh failed: {result.stderr}", file=sys.stderr)
        return 1

    print(f"TSC: {readme_wording} (hero: {hero_wording}) — last push {delta}s ago")
    print(f"REV: {'bumped to ' + f'{now.year:04d}.{now.month:02d}' if bumped else 'unchanged (same month)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())