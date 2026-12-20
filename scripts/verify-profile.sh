#!/usr/bin/env bash
# Acceptance harness for the JEY CODE datasheet profile.
#
# Exits 0 only when every expectation in S13 holds. Names each expectation that
# fails, so a red run tells you exactly what is missing rather than "something
# went wrong".
set -uo pipefail

cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)" || exit 2

FAIL=0
ok()  { printf '  ok    %s\n' "$1"; }
bad() { printf '  FAIL  %s\n' "$1"; FAIL=1; }
step() { printf '\n%s\n' "$1"; }

SECTIONS=(
  '## 1 · Features'
  '## 2 · General Description'
  '## 3 · Absolute Maximum Ratings'
  '## 4 · Electrical Characteristics'
  '## 5 · Functional Block Diagram'
  '## 6 · Typical Performance Characteristics'
  '## 7 · Pin Configuration and Function'
  '## 8 · Ordering Information'
  '## 9 · Revision History'
  '## 10 · Notices'
)

step '1. README present'
if [ -s README.md ]; then ok 'README.md'; else bad 'README.md missing or empty'; fi

if [ -s README.md ]; then

  step '2. Datasheet sections, each exactly once'
  for s in "${SECTIONS[@]}"; do
    n=$(grep -c -F -- "$s" README.md)
    if [ "$n" = 1 ]; then ok "$s"; else bad "$s (found $n, expected 1)"; fi
  done

  step '3. Art files are well-formed XML'
  shopt -s nullglob
  svgs=(assets/*.svg)
  shopt -u nullglob
  if [ ${#svgs[@]} -eq 0 ]; then
    bad 'no SVG art found in assets/'
  else
    if command -v xmllint >/dev/null 2>&1; then
      for f in "${svgs[@]}"; do
        if xmllint --noout "$f" 2>/dev/null; then ok "$f"; else bad "$f is not well-formed XML"; fi
      done
    else
      for f in "${svgs[@]}"; do
        if python3 -c 'import sys,xml.etree.ElementTree as E;E.parse(sys.argv[1])' "$f" 2>/dev/null; then
          ok "$f (stdlib parser)"
        else
          bad "$f is not well-formed XML"
        fi
      done
    fi
  fi

  step '4. Every referenced asset exists on disk'
  refs=$(grep -oE 'assets/[A-Za-z0-9._/-]+\.svg' README.md | sort -u)
  if [ -z "$refs" ]; then
    bad 'README.md references no asset'
  else
    for r in $refs; do
      if [ -f "$r" ]; then ok "$r"; else bad "$r is referenced but missing"; fi
    done
  fi

  step '5. Every <picture> carries a dark and a light source'
  pic_report=$(awk '
    /<picture>/ { n++; inb=1; d=0; l=0; next }
    inb && /-dark\.svg/  { d=1 }
    inb && /-light\.svg/ { l=1 }
    /<\/picture>/ {
      inb=0
      if (d==0) print "picture #" n ": no dark source"
      if (l==0) print "picture #" n ": no light source"
      d=0; l=0
    }
    END { if (n==0) print "no <picture> block found in README.md" }
  ' README.md)
  if [ -n "$pic_report" ]; then
    while IFS= read -r line; do bad "$line"; done <<< "$pic_report"
  else
    ok 'all <picture> blocks are theme-paired'
  fi

  step '6. No third-party image host'
  md_imgs=$(grep -nE '!\[[^]]*\]\(https?://' README.md)
  html_imgs=$(grep -nE 'src="https?://' README.md)
  if [ -n "$md_imgs" ] || [ -n "$html_imgs" ]; then
    [ -n "$md_imgs" ] && printf '%s\n' "$md_imgs" | while IFS= read -r l; do bad "markdown image from a remote host: $l"; done
    [ -n "$html_imgs" ] && printf '%s\n' "$html_imgs" | while IFS= read -r l; do bad "html image from a remote host: $l"; done
    FAIL=1
  else
    ok 'every image is a file in this repository'
  fi

  step '7. External links answer 200'
  if [ "${SKIP_LINK_CHECK:-0}" = "1" ]; then
    ok 'skipped (SKIP_LINK_CHECK=1)'
    urls=''
  else
  urls=$(grep -oE 'https?://[A-Za-z0-9._~:/?#@!$&()*+,;=%-]+' README.md | sed -E 's/[].,)]+$//' | sort -u)
  if [ -z "$urls" ]; then
    bad 'README.md links nowhere'
  else
    for u in $urls; do
      code=$(curl -s -o /dev/null -L --max-time 25 -w '%{http_code}' "$u" 2>/dev/null)
      if [ "$code" = '200' ]; then ok "$code  $u"; else bad "$code  $u"; fi
    done
  fi
  fi

  step '8. Grid constants agree between gen-curves.py and the hand-authored art'
  grid_report=$(python3 -c '
import re, sys

# GRID in scripts/gen-curves.py is the single source of truth; the four
# hand-authored SVGs must carry the same gridMinor/gridMajor strokes.
gen = open("scripts/gen-curves.py", encoding="utf-8").read()
m = re.search(r"GRID = \{(.*?)\n\}", gen, re.S)
if not m:
    print("GRID dict not found in scripts/gen-curves.py")
    sys.exit(1)
want = {}
for mode in ("dark", "light"):
    mm = re.search(
        mode + r"\": \{\"minor\": \"(#[0-9A-Fa-f]{6})\", \"major\": \"(#[0-9A-Fa-f]{6})\"\}",
        m.group(1))
    if not mm:
        print("GRID." + mode + " minor/major not parseable in scripts/gen-curves.py")
        sys.exit(1)
    want[mode] = {"minor": mm.group(1).upper(), "major": mm.group(2).upper()}

for mode in ("dark", "light"):
    for name in ("hero", "blocks"):
        path = "assets/" + name + "-" + mode + ".svg"
        try:
            src = open(path, encoding="utf-8").read()
        except OSError as exc:
            print(path + ": cannot read (" + str(exc) + ")")
            continue
        for kind, pid in (("minor", "gridMinor"), ("major", "gridMajor")):
            pm = re.search(
                r"<pattern id=\"" + pid + r"\"[^>]*>\s*<path[^>]*stroke=\"(#[0-9A-Fa-f]{6})\"",
                src)
            if not pm:
                print(path + ": " + pid + " pattern stroke not found")
                continue
            got = pm.group(1).upper()
            exp = want[mode][kind]
            if got != exp:
                print(path + ": " + pid + " stroke " + got + " != GRID." + mode + "." + kind + " " + exp)
' )
  if [ -n "$grid_report" ]; then
    while IFS= read -r line; do bad "$line"; done <<< "$grid_report"
  else
    ok 'GRID in gen-curves.py matches gridMinor/gridMajor strokes in hero-*/blocks-*'
  fi

  step '9. Section 4 snapshot matches the live GitHub API'
  gh_args=(-s -m 10 -H 'Accept: application/vnd.github+json' -H 'User-Agent: jey-code-datasheet' -w $'\n%{http_code}')
  if [ -n "${GITHUB_TOKEN:-}" ]; then
    gh_args+=(-H "Authorization: Bearer $GITHUB_TOKEN")
  fi
  gh_out=$(curl "${gh_args[@]}" 'https://api.github.com/users/Javi3Code/repos?per_page=100&type=owner' 2>/dev/null)
  gh_code=${gh_out##*$'\n'}
  gh_body=${gh_out%$'\n'*}
  if [ "$gh_code" != '200' ]; then
    bad "GitHub API returned ${gh_code:-no response} (expected 200)"
  else
    # shellcheck disable=SC2016  # the python below must not undergo shell expansion
    api_report=$(printf '%s' "$gh_body" | python3 -c '
import json, re, sys

# Same filter as scripts/gen-curves.py: non-fork repos of the owner, distinct
# non-null languages, summed stars.
try:
    repos = json.load(sys.stdin)
except ValueError:
    print("GitHub API response is not valid JSON")
    sys.exit(1)
if not isinstance(repos, list):
    print("GitHub API response is not a repository list")
    sys.exit(1)
repos = [r for r in repos if not r["fork"]]
live = {
    "R[PUB]": len(repos),
    "★": sum(r["stargazers_count"] for r in repos),
    "λ": len({r["language"] for r in repos if r["language"]}),
}
readme = open("README.md", encoding="utf-8").read()
parts = readme.split("## 4 · Electrical Characteristics", 1)
if len(parts) < 2:
    print("README.md has no section 4 heading")
    sys.exit(1)
sec = parts[1].split("\n## ", 1)[0]
for sym, want in live.items():
    m = re.search(r"\| `" + re.escape(sym) + r"` \|[^|]*\| *([0-9]+) *\|", sec)
    if not m:
        print("README.md section 4 has no row for " + sym)
        continue
    got = int(m.group(1))
    if got != want:
        print("README.md section 4 " + sym + " = " + str(got) + ", live GitHub API says " + str(want))
' )
    if [ -n "$api_report" ]; then
      while IFS= read -r line; do bad "$line"; done <<< "$api_report"
    else
      ok 'section 4 snapshot matches the live GitHub API'
    fi
  fi

fi

printf '\n'
if [ "$FAIL" -eq 0 ]; then
  printf 'GREEN  the sheet is complete and every reference resolves\n'
  exit 0
fi
printf 'RED    at least one expectation above failed\n'
exit 1
