#!/usr/bin/env python3
"""Regenerate the performance curves on the JEY CODE datasheet.

Reads the public GitHub API, then rewrites `assets/curves-dark.svg` and
`assets/curves-light.svg`. The output is deterministic: it embeds data only, never a
timestamp, so the scheduled workflow commits nothing when the numbers have not moved.

Usage: GITHUB_TOKEN=<token> python3 scripts/gen-curves.py
Exit codes: 0 written, 1 the API could not be read (the workflow should fail loudly).
"""

from __future__ import annotations

import collections
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

USER = "Javi3Code"
API = "https://api.github.com"

PALETTE = {
    "dark": {
        "bg": "#070B14",
        "ink": "#E6EDF3",
        "dim": "#7C8AA0",
        "hair": "#1C2A44",
        "trace": "#22D3EE",
        "signal": "#8B5CF6",
    },
    "light": {
        "bg": "#F8FAFC",
        "ink": "#0F172A",
        "dim": "#5B6B84",
        "hair": "#E2E8F0",
        "trace": "#4F46E5",
        "signal": "#7C3AED",
    },
}

# blueprint grid, same values as assets/hero-*.svg and assets/blocks-*.svg
GRID = {
    "dark": {"minor": "#14203A", "major": "#1B2C4E"},
    "light": {"minor": "#E7ECF5", "major": "#DCE4F0"},
}

W, H = 1000, 380
PLOT_L, PLOT_R = 96, 960


def get(url: str) -> object:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    req.add_header("User-Agent", "jey-code-datasheet")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def collect() -> dict:
    user = get(f"{API}/users/{USER}")
    repos = get(f"{API}/users/{USER}/repos?per_page=100&type=owner")
    repos = [r for r in repos if not r["fork"]]

    per_year = collections.Counter(r["created_at"][:4] for r in repos)
    if per_year:  # keep empty years visible: a gap is data, not a skipped bar
        first, last = min(per_year), max(per_year)
        for year in range(int(first), int(last) + 1):
            per_year.setdefault(str(year), 0)
    languages = collections.Counter(r["language"] for r in repos if r["language"])
    return {
        "repos": len(repos),
        "stars": sum(r["stargazers_count"] for r in repos),
        "followers": user["followers"],
        "languages": len(languages),
        "per_year": dict(sorted(per_year.items())),
    }


def esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def curve_svg(data: dict, mode: str) -> str:
    c = PALETTE[mode]
    g = GRID[mode]
    years = list(data["per_year"].keys())
    counts = [data["per_year"][y] for y in years]

    slot = (PLOT_R - PLOT_L) / max(len(years), 1)
    bar_w = min(slot * 0.44, 54)

    # panel (a): repositories created per year
    a_top, a_base = 116, 232
    a_max = max(counts) if counts else 1
    a_max = int(-(-a_max // 5) * 5) or 5  # round up to a multiple of 5
    bars, labels = [], []
    for i, (year, count) in enumerate(zip(years, counts)):
        cx = PLOT_L + slot * (i + 0.5)
        h = (count / a_max) * (a_base - a_top)
        bars.append(
            f'<rect x="{cx - bar_w / 2:.1f}" y="{a_base - h:.1f}" width="{bar_w:.1f}" '
            f'height="{h:.1f}" fill="{c["trace"]}" fill-opacity="0.85"/>'
        )
        labels.append(
            f'<text class="v" x="{cx:.1f}" y="{a_base - h - 6:.1f}" text-anchor="middle">{count}</text>'
            f'<text class="k" x="{cx:.1f}" y="{a_base + 16:.1f}" text-anchor="middle">{year}</text>'
        )
    grid = []
    for tick in (0, a_max // 2, a_max):
        y = a_base - (tick / a_max) * (a_base - a_top)
        grid.append(f'<path class="hair" d="M{PLOT_L} {y:.1f}H{PLOT_R}"/>')
        grid.append(f'<text class="v" x="{PLOT_L - 12}" y="{y + 3:.1f}" text-anchor="end">{tick}</text>')

    # panel (b): cumulative public repositories
    b_top, b_base = 296, 352
    total = sum(counts) or 1
    run, pts = 0, []
    for i, count in enumerate(counts):
        run += count
        cx = PLOT_L + slot * (i + 0.5)
        cy = b_base - (run / total) * (b_base - b_top)
        pts.append((cx, cy, run))
    path = " ".join(
        ("M" if i == 0 else "L") + f"{x:.1f} {y:.1f}" for i, (x, y, _) in enumerate(pts)
    )
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{c["trace"]}"/>' for x, y, _ in pts)
    last_x, last_y, last_v = pts[-1]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="cTitle cDesc">
  <title id="cTitle">JEY CODE — typical performance characteristics</title>
  <desc id="cDesc">Public repositories created per year and the cumulative total, read from the GitHub API: {data['repos']} repositories across {len(years)} years.</desc>
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace; }}
    .lbl  {{ font-size: 9px; letter-spacing: 1.7px; fill: {c['dim']}; }}
    .tiny {{ font-size: 7px; letter-spacing: 1.1px; fill: {c['dim']}; }}
    .k    {{ font-size: 8px; letter-spacing: 1.2px; fill: {c['dim']}; }}
    .v    {{ font-size: 9px; letter-spacing: .4px; fill: {c['ink']}; }}
    .hair {{ stroke: {c['hair']}; stroke-width: 1; fill: none; }}
    .axis {{ stroke: {c['dim']}; stroke-opacity: .6; stroke-width: 1; fill: none; }}
    .dim  {{ stroke: {c['dim']}; stroke-opacity: .6; stroke-width: 1; fill: none; }}
    .curve {{ fill: none; stroke: {c['trace']}; stroke-width: 1.6; stroke-linejoin: round; }}
    .draw {{ stroke-dasharray: 100; stroke-dashoffset: 100; animation: draw 2.4s ease-out forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .draw {{ animation: none; stroke-dashoffset: 0; }} }}
  </style>

  <defs>
    <pattern id="gridMinor" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0H0V24" fill="none" stroke="{g['minor']}" stroke-width="1" opacity="{'0.5' if mode == 'dark' else '0.8'}"/>
    </pattern>
    <pattern id="gridMajor" width="120" height="120" patternUnits="userSpaceOnUse">
      <path d="M120 0H0V120" fill="none" stroke="{g['major']}" stroke-width="1" opacity="{'0.55' if mode == 'dark' else '0.8'}"/>
    </pattern>
  </defs>

  <rect width="{W}" height="{H}" fill="{c['bg']}"/>
  <rect width="{W}" height="{H}" fill="url(#gridMinor)"/>
  <rect width="{W}" height="{H}" fill="url(#gridMajor)"/>

  <!-- registration crosses -->
  <g class="dim" stroke-opacity=".5">
    <path d="M16 24H32M24 16V32"/>
    <path d="M968 24H984M976 16V32"/>
    <path d="M16 356H32M24 348V364"/>
    <path d="M968 356H984M976 348V364"/>
  </g>

  <g class="mono">
    <text class="lbl" x="32" y="40">FIG. 3 — TYPICAL PERFORMANCE CHARACTERISTICS</text>
    <text class="tiny" x="968" y="40" text-anchor="end">GENERATED — DO NOT EDIT</text>
  </g>
  <path class="hair" d="M32 52H968"/>

  <g class="mono">
    <text class="lbl" x="32" y="88">(a) REPOSITORIES CREATED PER YEAR</text>
    {''.join(grid)}
    {''.join(bars)}
    <path class="axis" d="M{PLOT_L} {a_base}H{PLOT_R}"/>
    {''.join(labels)}
  </g>

  <g class="mono">
    <text class="lbl" x="32" y="272">(b) CUMULATIVE PUBLIC REPOSITORIES</text>
    <path class="axis" d="M{PLOT_L} {b_base}H{PLOT_R}"/>
    <path class="curve draw" pathLength="100" d="{path}"/>
    {dots}
    <text class="v" x="{last_x + 10:.1f}" y="{last_y + 3:.1f}">{last_v}</text>
  </g>

  <path class="hair" d="M32 366H968"/>
  <g class="mono">
    <text class="tiny" x="32" y="378">SOURCE api.github.com/users/{USER} · {data['repos']} PUBLIC REPOSITORIES · {data['languages']} LANGUAGES · {data['stars']} STARS</text>
    <text class="tiny" x="968" y="378" text-anchor="end">ALL DIMENSIONS IN px</text>
  </g>
</svg>
"""


def main() -> int:
    try:
        data = collect()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
        print(f"could not read the GitHub API: {exc}", file=sys.stderr)
        return 1

    assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
    assets.mkdir(exist_ok=True)
    for mode in ("dark", "light"):
        out = assets / f"curves-{mode}.svg"
        svg = curve_svg(data, mode)
        # collapse accidental blank-line growth so repeated runs stay byte-identical
        svg = re.sub(r"\n{3,}", "\n\n", svg)
        out.write_text(svg)
        print(f"wrote {out.relative_to(assets.parent)} ({len(svg)} bytes)")
    print(f"data: {data}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
