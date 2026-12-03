#!/usr/bin/env bash
# Publish ONLY the slides and the answer deck (index.html, deck.html + diagrams + banners) to the Pi site. Never docs/reference.
# Result: https://muriloapps.dpdns.org/downloads/oncall-agent/   (Pi-specific; run after changing docs/ visuals)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
dest="$HOME/projects/downloads/oncall-agent"
mkdir -p "$dest"
cp docs/index.html docs/slides.css docs/app.js docs/sound.js docs/icons.js docs/playground-data.js docs/favicon.svg docs/deck.html docs/deck.css docs/deck.js docs/deck-data.js docs/og.png docs/apple-touch-icon.png "$dest/"
cp -r docs/diagrams docs/banners "$dest/"
sudo -n pi-web-deploy downloads
echo "https://muriloapps.dpdns.org/downloads/oncall-agent/"
echo "https://muriloapps.dpdns.org/downloads/oncall-agent/deck.html"
