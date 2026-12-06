#!/usr/bin/env bash
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
#
# Builds the overlay: a clone of the AI Unified Process marketplace with aiup-shadleaf and its eval scenarios copied
# in and registered as an upstream layer plugin is (marketplace entry, layer catalog row, publish matrix). The
# upstream checks and the upstream eval tooling then work on aiup-shadleaf as on any plugin of the marketplace, with
# aiup-core and aiup-spring-boot next to it.
#
# Usage: scripts/build-overlay.sh <target dir>                 (clones upstream main)
#        UPSTREAM_REF=<branch|tag> scripts/build-overlay.sh <target dir>
#        UPSTREAM_DIR=<existing clone> scripts/build-overlay.sh <target dir>   (no network; the clone is copied)
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
target=${1:?usage: build-overlay.sh <target dir>}
upstream=${UPSTREAM:-https://github.com/AI-Unified-Process/marketplace.git}
ref=${UPSTREAM_REF:-main}

if [ -e "$target" ]; then
  echo "build-overlay.sh: $target exists" >&2
  exit 1
fi
if [ -n "${UPSTREAM_DIR:-}" ]; then
  cp -r "$UPSTREAM_DIR" "$target"
else
  git clone --quiet --depth 1 --branch "$ref" "$upstream" "$target"
fi
echo "Upstream: $(git -C "$target" log -1 --format='%h %cs %s' 2>/dev/null || echo "$UPSTREAM_DIR")"

rm -rf "$target/aiup-shadleaf" "$target/evals/aiup-shadleaf"
cp -r "$root/aiup-shadleaf" "$target/aiup-shadleaf"
mkdir -p "$target/evals"
cp -r "$root/evals/aiup-shadleaf" "$target/evals/aiup-shadleaf"
python3 "$root/scripts/overlay_upstream.py" "$target"
