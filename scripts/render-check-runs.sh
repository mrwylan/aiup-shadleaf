#!/usr/bin/env bash
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
#
# The second stage of the evals: builds what each run left behind. The graders read the agent's files; they cannot
# tell whether the pages render, and Shadleaf checks a component's props only while it renders. Each run's workspace
# is the scenario's input project with the agent's work in it, so `mvn verify` there compiles it, runs the input's
# tests, and RenderSmokeTest renders every GET page, the agent's new ones included.
#
# Usage: scripts/render-check-runs.sh <runs folder>     (build/runs of collect_plugin_eval_runs.py)
# Fails when a run with the plugins does not build; runs without them are reported only. Also lists each run's MCP
# tool calls from its trace.jsonl, which shows whether the agent read the documentation (the Context7 mock).
# Needs Java, Maven, Docker.
set -uo pipefail

runs=${1:?usage: render-check-runs.sh <runs folder>}
summary=${GITHUB_STEP_SUMMARY:-/dev/null}
fail=0
count=0

{
  echo "### Render check"
  echo
  echo "| Run | MCP calls | Build, tests, every page rendered |"
  echo "|-----|-----------|-----------------------------------|"
} >> "$summary"

for run in "$runs"/*/*/; do
  [ -d "$run/workspace" ] || continue
  name=${run#"$runs"/}
  name=${name%/}
  count=$((count + 1))
  # "mcp__plugin_aiup-shadleaf_context7__query-docs" counted as "context7 query-docs ×2"
  mcp=$(grep -ohE '"name": ?"mcp__[^"]+"' "$run/trace.jsonl" 2>/dev/null | sed -E 's/.*"mcp__(plugin_[^_]+_)?([^"]*)"/\2/; s/__/ /' |
        sort | uniq -c | awk '{printf "%s%s %s ×%s", (NR > 1 ? ", " : ""), $2, $3, $1}')
  mcp=${mcp:-none}
  # The project is the shallowest folder with a pom.xml (the agent's build output was left out when it was kept).
  pom=$(find "$run/workspace" -name pom.xml -not -path '*/target/*' -printf '%d %p\n' 2>/dev/null | sort -n | head -1 |
        cut -d' ' -f2-)
  if [ -z "$pom" ]; then
    result="no project found"
  else
    copy=$(mktemp -d)
    cp -r "$(dirname "$pom")"/. "$copy"
    log="$copy.log"
    if mvn -B -ntp -f "$copy/pom.xml" verify > "$log" 2>&1; then
      tests=$(grep -E "^\[INFO\] Tests run: [0-9]+, Failures: 0, Errors: 0, Skipped: [0-9]+$" "$log" | tail -1 | sed 's/^\[INFO\] //')
      pages=$(grep -oE "^RENDERED GET [^ ]+ [0-9]+" "$log" | sed 's/^RENDERED GET //' | sort -u | paste -sd ';' - | sed 's/;/; /g')
      result="pass (${tests:-no test summary}; rendered: ${pages:-none listed})"
      echo "::group::$name: rendered pages"
      grep -E "^RENDERED GET" "$log" | sort -u
      echo "::endgroup::"
    else
      result="FAIL"
      echo "::group::$name: mvn verify failed"
      grep -E "Tests run:.*(Failures: [1-9]|Errors: [1-9])|\[ERROR\]|ShadleafComponentException|Exception processing template" "$log" |
        head -40
      echo "::endgroup::"
    fi
  fi
  echo "$name: MCP calls: $mcp; $result"
  echo "| $name | $mcp | $result |" >> "$summary"
  if [[ $result != pass* ]] && [[ $name == */with-* ]]; then
    fail=1
  fi
done

if [ "$count" -eq 0 ]; then
  echo "render-check-runs.sh: no run with a workspace in $runs"
  exit 1
fi
exit "$fail"
