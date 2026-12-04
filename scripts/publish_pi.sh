#!/usr/bin/env bash
# Publish ONLY the slides and the answer deck (docs/site + diagrams + banners) to the Pi site. Never docs/reference.
# Result: https://muriloapps.dpdns.org/downloads/oncall-agent/   (Pi-specific; run after changing docs/site or docs/assets)
# The site pages name images as ../assets/..; the published folder is flat, so the prefix is dropped on the copy.
# --dry-run: stage the files in a temp folder, list them, and publish nothing.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
dry=0; [ "${1:-}" = "--dry-run" ] && dry=1
dest="$HOME/projects/downloads/oncall-agent"
[ "$dry" = 1 ] && dest="$(mktemp -d)"
mkdir -p "$dest"
cp docs/site/index.html docs/site/slides.css docs/site/app.js docs/site/sound.js docs/site/icons.js docs/site/playground-data.js docs/site/favicon.svg docs/site/deck.html docs/site/deck.css docs/site/deck.js docs/site/deck-data.js docs/site/og.png docs/site/apple-touch-icon.png "$dest/"
cp -r docs/assets/diagrams docs/assets/banners "$dest/"
[ -d docs/site/mocks ] && cp -r docs/site/mocks "$dest/"   # clickable mocks, e.g. mocks/journey/ (ADR 0014)
sed -i 's#\.\./assets/##g' "$dest/index.html" "$dest/deck.html"
if [ "$dry" = 1 ]; then echo "dry run, staged in $dest:"; (cd "$dest" && find . -type f | sort | head -20); exit 0; fi
sudo -n pi-web-deploy downloads
echo "https://muriloapps.dpdns.org/downloads/oncall-agent/"
echo "https://muriloapps.dpdns.org/downloads/oncall-agent/deck.html"
