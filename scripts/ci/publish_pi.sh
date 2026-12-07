#!/usr/bin/env bash
case "${1:-}" in -h | --help) printf 'Usage: %s [args]\n' "$0"; sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac  # help runs nothing
# Publish ONLY the one deck (docs/site + diagrams + banners) and the journey reports to the Pi site. Never docs/reference.
# Result: https://muriloapps.dpdns.org/downloads/oncall-agent/   (Pi-specific; run after changing docs/site or docs/assets)
# The site pages name images as ../assets/..; the published folder is flat, so the prefix is dropped on the copy.
# No root needed: the folder belongs to you after the one-time setup printed when it is not writable.
# --dry-run: stage the files in a temp folder, list them, and publish nothing.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
. scripts/lib/ui.sh
dry=0; [ "${1:-}" = "--dry-run" ] && dry=1
dest="${PUBLISH_DEST:-/var/www/html/downloads/oncall-agent}"
stage="$(mktemp -d)"
step publish to the Pi site
cp docs/site/index.html docs/site/favicon.svg docs/site/deck.html docs/site/deck.css docs/site/deck.js docs/site/deck-data.js docs/site/og.png docs/site/apple-touch-icon.png "$stage/"
ok "copy site files"
cp -r docs/assets/diagrams docs/assets/banners "$stage/"
ok "copy diagrams and banners"
if [ -d build/journey ]; then cp -r build/journey "$stage/"; ok "copy journey reports"; fi   # scripts/dev.sh journey --publish
# The deck links every saved run (journey/runs/<model>/<case>/<n>/report.html): render what is missing here, offline and free,
# so a publish never drops them, whichever folder it runs from (rsync --delete removes what the stage lacks).
if scripts/dev.sh journey --runs --out "$stage/journey" >/dev/null; then ok "render journey and run pages"; else fail "render journey and run pages"; fi
if [ -d docs/site/mocks ]; then cp -r docs/site/mocks "$stage/"; ok "copy mocks"; fi   # e.g. mocks/journey/ (ADR 0014)
sed -i 's#\.\./assets/##g' "$stage/index.html" "$stage/deck.html" "$stage/deck.js"
ok "fix image paths"
if [ "$dry" = 1 ]; then
  ok "stage in a temp folder, nothing published (dry run)"
  echo "          staged in $stage:"
  (cd "$stage" && find . -type f | sort | sed -n '1,20p' | sed 's/^/          /')
  summary; exit
fi
[ -d "$dest" ] || mkdir -p "$dest" 2>/dev/null || true
if [ ! -w "$dest" ]; then
  fail "$dest is not writable"
  echo "          one-time setup: sudo chown -R \$USER $dest"
  echo "$UI_FAIL failed. Nothing published."
  exit 1
fi
if rsync -rt --delete "$stage"/ "$dest"/ && chmod -R a+rX "$dest"; then ok "copy to $dest"; else fail "copy to $dest"; fi
summary
echo "https://muriloapps.dpdns.org/downloads/oncall-agent/"
echo "https://muriloapps.dpdns.org/downloads/oncall-agent/deck.html"
