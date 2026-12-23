#!/usr/bin/env bash
# build-art.sh — derive the light "datasheet paper" variants from the hand-drawn dark art.
#
# The two variants are the same geometry with a different palette, so deriving the
# light files guarantees the pair never drifts. Edit the -dark.svg, run this, commit both.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 - <<'PY'
import pathlib
import re

PALETTE = {
    "#0B0E11": "#F6F3EC",  # background  -> cream paper
    "#11161C": "#FFFFFF",  # panel       -> white
    "#E6EDF3": "#14181C",  # ink         -> near-black
    "#8B98A5": "#5A6672",  # dim
    "#39D353": "#0B7A3B",  # trace green -> ink green
    "#58A6FF": "#0550AE",  # signal blue
    "#21262D": "#D8D3C6",  # hairline
    "#14203A": "#E7ECF5",  # grid minor stroke -> light grid minor (matches gen-curves.py GRID)
    "#1B2C4E": "#DCE4F0",  # grid major stroke -> light grid major (matches gen-curves.py GRID)
}
PATTERN = re.compile("|".join(map(re.escape, PALETTE)))

for src in sorted(pathlib.Path("assets").glob("*-dark.svg")):
    text = PATTERN.sub(lambda m: PALETTE[m.group(0)], src.read_text())
    out = src.with_name(src.name.replace("-dark.svg", "-light.svg"))
    out.write_text(text)
    print(f"wrote {out}")
PY
