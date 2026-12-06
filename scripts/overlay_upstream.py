#!/usr/bin/env python3
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Register aiup-shadleaf in a clone of the AI Unified Process marketplace.

Adds what an upstream layer plugin has outside its own folder, so the upstream checks can run against it:
the marketplace.json entry, the Plugins row of the layer catalog (taken from references/layer.md), and the
publish-tessl.yml matrix entry and paths filter. Usage: overlay_upstream.py <marketplace clone>
"""
import json
import re
import sys
from pathlib import Path

PLUGIN = "aiup-shadleaf"


def cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def main(root: Path) -> None:
    claude = json.loads((root / PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))

    marketplace = root / ".claude-plugin/marketplace.json"
    data = json.loads(marketplace.read_text(encoding="utf-8"))
    if not any(p["name"] == PLUGIN for p in data["plugins"]):
        data["plugins"].append({"name": PLUGIN, "source": f"./{PLUGIN}", "description": claude["description"]})
        marketplace.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    layer_rows = [line for line in (root / PLUGIN).glob("skills/*/references/layer.md")
                  for line in line.read_text(encoding="utf-8").splitlines() if line.startswith(f"| `{PLUGIN}`")]
    catalog = root / "aiup-core/skills/stack/references/layer-catalog.md"
    lines = catalog.read_text(encoding="utf-8").splitlines()
    header = next(i for i, l in enumerate(lines)
                  if l.startswith("| Plugin") and "Test skill" in l and "Tests run" in l)
    end = header + 2
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    existing = {tuple(cells(l)[:3]) for l in lines[header + 2:end]}
    new = ["| " + " | ".join(cells(r)[:5]) + " |" for r in layer_rows if tuple(cells(r)[:3]) not in existing]
    lines[end:end] = new
    catalog.write_text("\n".join(lines) + "\n", encoding="utf-8")

    publish = root / ".github/workflows/publish-tessl.yml"
    text = publish.read_text(encoding="utf-8")
    if f"'{PLUGIN}/**'" not in text:
        text = re.sub(r"(\n(\s*)- 'aiup-core/\*\*')", rf"\1\n\2- '{PLUGIN}/**'", text, count=1)
        text = re.sub(r"(plugin:\s*\[)", rf"\1{PLUGIN}, ", text, count=1)
        publish.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
