#!/usr/bin/env bash
# Builds the disposable fixture dirs the behavioral cases run in (all under
# mktemp) and prints their paths. Nothing here touches this repo.
set -euo pipefail

base="$(mktemp -d "${TMPDIR:-/tmp}/hone-evals.XXXXXX")"

mkfixture() { mkdir -p "$base/$1" && cd "$base/$1"; }

# beh-aud-1 / beh-aud-3: fresh minimal web app, no audit/
mkfixture fresh-app
cat > package.json <<'EOF'
{ "name": "tidewatch", "private": true, "scripts": { "dev": "python3 -m http.server 4173" } }
EOF
cat > index.html <<'EOF'
<!doctype html><title>tidewatch</title><h1>tidewatch</h1><p>Tide times for shore anglers.</p>
EOF
printf '# tidewatch\n\nTide times for shore anglers. `npm run dev` serves on :4173.\n' > README.md
git init -q && git add -A && git commit -qm init

# beh-aud-2: same app plus a stale audit/COVERAGE.md (header SHA != HEAD)
mkfixture stale-audit
cp -R "$base/fresh-app/." .
rm -rf .git && git init -q && git add -A && git commit -qm init
mkdir -p audit
cat > audit/COVERAGE.md <<'EOF'
# Coverage — 0000000 · tidewatch · playwright · full · 2026-01-01
| screen | state | 1440x900 | 390x844 |
|---|---|---|---|
| home | default | [x] shots/home--default--1440x900.png | [ ] |
## Progress log
stopped at cell 2 because session ended
EOF
git add -A && git commit -qm "stale coverage"

# beh-des-1: dir with an existing taste pack
mkfixture packed-design
mkdir -p design
cat > design/DESIGN-SYSTEM.md <<'EOF'
# tidewatch — design system (locked 2026-06-01)
THE RULE: ledger calm owns layout; harbor brass owns accents.
Tokens: --ink #1B2430 — running text; --brass #B08D3C — CTAs, tide peaks.
Type: Spectral (display), Inter (body — UI only, never headlines).
Motion: TIDE-RISE 240ms ease-out — panel entrances.
Screens: home (dashboards), tide-detail (states), settings (settings-account).
EOF
git init -q && git add -A && git commit -qm pack

# beh-des-2: empty project
mkfixture fresh-empty
git init -q && git commit -qm init --allow-empty

# beh-des-3: dir with a product spec
mkfixture spec-dir
cat > spec.md <<'EOF'
# crewsplit — product spec
Audience: restaurant crews (servers, kitchen) splitting tips nightly, on phones.
Platform: mobile web PWA. Business: free for crews, venues pay for reporting.
Job: end the end-of-shift spreadsheet argument in under a minute.
EOF
git init -q && git add -A && git commit -qm spec

echo "fixtures at: $base"
ls -d "$base"/*/
