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
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

bash "$root/scripts/build-overlay.sh" "$work/marketplace"

cd "$work/marketplace"
fail=0
for check in check-skill-frontmatter check-skill-links check-copyright-headers check-usecase-annotation \
             check-layer-catalog validate-plugin-manifests check-path-clashes check-generate-catalogue; do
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
if output=$(python3 scripts/build_plugin_evals.py --check 2>&1) &&
   output=$(python3 scripts/build_plugin_evals.py aiup-shadleaf --out "$work/plugin-evals" 2>&1) &&
   printf '%s\n' "$output" | grep -qx "$scenarios scenario(s) written to $work/plugin-evals" &&
   ! printf '%s\n' "$output" | grep -q "not written"; then
  echo "PASS: eval scenarios ($scenarios) convert to claude plugin eval cases"
else
  echo "FAIL: eval scenarios"
  printf '%s\n' "$output" | sed 's/^/    /'
  fail=1
fi
if output=$(python3 scripts/eval_plan.py --self-test 2>&1); then
  echo "PASS: eval_plan --self-test"
else
  echo "FAIL: eval_plan --self-test"
  printf '%s\n' "$output" | grep -E 'FAIL' | sed 's/^/    /'
  fail=1
fi

# The stack files of the scenario inputs against the stack template and the markers references, the hand graders,
# and the plugin choice of run-evals.yml.
if output=$(bash scripts/sync-eval-fixtures.sh --check 2>&1); then
  echo "PASS: sync-eval-fixtures --check"
else
  echo "FAIL: sync-eval-fixtures --check"
  printf '%s\n' "$output" | grep -E 'DRIFT|ERROR|shadleaf' | sed 's/^/    /'
  fail=1
fi
exit "$fail"
