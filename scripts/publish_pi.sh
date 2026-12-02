#!/usr/bin/env bash
# Publish ONLY the slides (index.html + diagrams + banners) to the Pi site. Never docs/reference.
# Result: https://muriloapps.dpdns.org/downloads/sap-agent/   (Pi-specific; run after changing docs/ visuals)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
dest="$HOME/projects/downloads/sap-agent"
mkdir -p "$dest"
cp docs/index.html "$dest/index.html"
cp -r docs/diagrams docs/banners "$dest/"
sudo -n pi-web-deploy downloads
echo "https://muriloapps.dpdns.org/downloads/sap-agent/"
