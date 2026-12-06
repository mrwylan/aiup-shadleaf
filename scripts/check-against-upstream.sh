#!/usr/bin/env bash
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
#
# Runs the AI Unified Process marketplace's own checks against aiup-shadleaf: clones the upstream marketplace,
# copies the plugin in, registers it as an upstream layer plugin would be registered, and runs the upstream
# scripts. Keeps the plugin ready for adoption into the marketplace (see README, "Roadmap").
#
# The eval scenarios in evals/aiup-shadleaf are checked the same way, with the upstream converter.
#
# Usage: scripts/check-against-upstream.sh            (upstream main)
#        UPSTREAM_REF=<branch|tag> scripts/check-against-upstream.sh
#        UPSTREAM_DIR=<existing clone> scripts/check-against-upstream.sh   (no network; the clone is copied)
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
upstream=${UPSTREAM:-https://github.com/AI-Unified-Process/marketplace.git}
ref=${UPSTREAM_REF:-main}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

if [ -n "${UPSTREAM_DIR:-}" ]; then
  cp -r "$UPSTREAM_DIR" "$work/marketplace"
else
  git clone --quiet --depth 1 --branch "$ref" "$upstream" "$work/marketplace"
fi
echo "Upstream: $(git -C "$work/marketplace" log -1 --format='%h %cs %s' 2>/dev/null || echo "$UPSTREAM_DIR")"

rm -rf "$work/marketplace/aiup-shadleaf" "$work/marketplace/evals/aiup-shadleaf"
cp -r "$root/aiup-shadleaf" "$work/marketplace/aiup-shadleaf"
mkdir -p "$work/marketplace/evals"
cp -r "$root/evals/aiup-shadleaf" "$work/marketplace/evals/aiup-shadleaf"
python3 "$root/scripts/overlay_upstream.py" "$work/marketplace"

cd "$work/marketplace"
fail=0
for check in check-skill-frontmatter check-skill-links check-copyright-headers check-usecase-annotation \
             check-layer-catalog validate-plugin-manifests check-path-clashes; do
  if [ ! -f "scripts/$check.sh" ]; then
    echo "SKIP: $check (not in this upstream version)"
    continue
  fi
  if output=$(bash "scripts/$check.sh" 2>&1); then
    echo "PASS: $check"
  else
    echo "FAIL: $check"
    printf '%s\n' "$output" | grep -iE 'error|fail|shadleaf' | sed 's/^/    /'
    fail=1
  fi
done

# The eval scenarios: the upstream converter validates the hand graders and must write every scenario as a case for
# claude plugin eval, with the plugin's dependencies loaded.
scenarios=$(find evals/aiup-shadleaf -mindepth 2 -maxdepth 2 -name task.md | wc -l)
if output=$(python3 scripts/tessl_to_plugin_evals.py --check 2>&1) &&
   output=$(python3 scripts/tessl_to_plugin_evals.py aiup-shadleaf --out "$work/plugin-evals" 2>&1) &&
   printf '%s\n' "$output" | grep -qx "$scenarios scenario(s) written to $work/plugin-evals" &&
   ! printf '%s\n' "$output" | grep -q "not written"; then
  echo "PASS: eval scenarios ($scenarios) convert to claude plugin eval cases"
else
  echo "FAIL: eval scenarios"
  printf '%s\n' "$output" | sed 's/^/    /'
  fail=1
fi
exit "$fail"
