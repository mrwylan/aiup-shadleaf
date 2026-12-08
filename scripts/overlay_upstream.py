#!/usr/bin/env python3
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Register aiup-shadleaf in a clone of the AI Unified Process marketplace.

Adds what an upstream layer plugin has outside its own folder, so the upstream checks can run against it:
the marketplace.json entry, the Plugins row of the layer catalog (taken from references/layer.md), the release.yml
matrix entry and paths filter, the plugin choice of run-evals.yml, and the skills in the catalogue, the specification
diff list, and the plugin selection of both aiup-generate implementations (with the layer skills that move no status in
NO_STATUS of check-generate-catalogue.sh). It drops what only this repository uses from the eval folder (its README,
the render-check.json files, and the MCP mocks, which the upstream converter does not know and its eval plan would
take for a scenario). The result is what the adoption pull request contains.
Usage: overlay_upstream.py <marketplace clone>
"""
import json
import re
import shutil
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

    release = root / ".github/workflows/release.yml"
    text = release.read_text(encoding="utf-8")
    if f"'{PLUGIN}/**'" not in text:
        text = re.sub(r"(\n(\s*)- 'aiup-core/\*\*')", rf"\1\n\2- '{PLUGIN}/**'", text, count=1)
        text = re.sub(r"(plugin:\s*\[)", rf"\1{PLUGIN}, ", text, count=1)
        release.write_text(text, encoding="utf-8")

    evals = root / "evals" / PLUGIN
    for extra in [evals / "README.md", *evals.glob("*/render-check.json")]:
        extra.unlink(missing_ok=True)
    shutil.rmtree(evals / "mocks", ignore_errors=True)

    run_evals = root / ".github/workflows/run-evals.yml"
    text = run_evals.read_text(encoding="utf-8")
    if f"- {PLUGIN}\n" not in text:
        choices = re.search(r"\n( *)- aiup-core\n", text)
        indent = choices.group(1)
        names = sorted(set(re.findall(rf"\n{indent}- (aiup-[\w-]+)", text)) | {PLUGIN})
        before = names[names.index(PLUGIN) - 1]
        text = text.replace(f"\n{indent}- {before}\n", f"\n{indent}- {before}\n{indent}- {PLUGIN}\n", 1)
        run_evals.write_text(text, encoding="utf-8")

    skills = sorted(p.parent.name for p in (root / PLUGIN).glob("skills/*/SKILL.md"))
    for implementation in ["pipelines/aiup-generate.sh", ".github/workflows/aiup-generate.yml"]:
        path = root / implementation
        text = path.read_text(encoding="utf-8")
        if f"{PLUGIN}/" in text:
            continue
        # the catalogue: one case per plugin/skill, after the last layer plugin's skills
        last = re.search(r"\n( *)aiup-vaadin/vaadin-e2e-test\) ;;", text)
        text = text.replace(last.group(0), last.group(0) + "".join(f"\n{last.group(1)}{PLUGIN}/{s}) ;;" for s in skills), 1)
        # the skills that read the specification diff
        text = text.replace("| nextjs-ui-test | vaadin-e2e-test |",
                            "| nextjs-ui-test | " + " | ".join(skills) + " | vaadin-e2e-test |", 1)
        # the plugin selection from the stack file's Layers table
        nextjs = re.search(r"\n( *)aiup-nextjs:nextjs-ui aiup-nextjs:nextjs-ui-test", text)
        text = text.replace(nextjs.group(0), nextjs.group(0) + f"\n{nextjs.group(1)}" +
                            " ".join(f"{PLUGIN}:{s}" for s in skills), 1)
        path.write_text(text, encoding="utf-8")
    check = root / "scripts/check-generate-catalogue.sh"
    text = check.read_text(encoding="utf-8")
    if f'"{skills[0]}"' not in text:
        text = text.replace('"nextjs-ui", "nextjs-ui-test",\n}',
                            '"nextjs-ui", "nextjs-ui-test",\n    ' + ", ".join(f'"{s}"' for s in skills) + ",\n}", 1)
        check.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
