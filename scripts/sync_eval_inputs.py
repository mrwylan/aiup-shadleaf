#!/usr/bin/env python3
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Derive the inputs/ of the eval scenarios from the demo app in fixtures/hotel.

Each scenario starts from a copy of the demo app and has removed what the agent under test has to build, so its input
is a real, consistent project that compiles once the agent's work is added. The scenarios and what each removes are
listed in SCENARIOS below.

Usage: sync_eval_inputs.py            write every scenario's inputs/
       sync_eval_inputs.py --check    exit 1 when an inputs/ differs from what this script would write (CI)
"""
from __future__ import annotations

import argparse
import filecmp
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "fixtures" / "hotel"
EVALS = ROOT / "evals" / "aiup-shadleaf"

# Never part of an input: the demo app's README describes the solution, target/ is build output.
ALWAYS_SKIP = {"README.md", "target"}

UC020_UI = {
    "remove": [
        "src/main/java/com/example/hotel/guest/ui/RegisterGuestController.java",
        "src/main/resources/templates/guests/register.html",
        "src/test/java/com/example/hotel/guest/ui/UC020RegisterGuestPageTest.java",
        "src/test/resources/db/migration/R__uc020_register_guest.sql",
    ],
    # (file, regex, replacement): the regex must match exactly once
    "edit": [
        ("src/main/resources/templates/guests/list.html",
         r"\n *<!--/\* UC-020 Register Guest \*/-->\n *<sl:button[^>]*>.*?</sl:button>", ""),
        ("docs/use_cases/UC-020-register-guest.md",
         r"\*\*Status:\*\* Implemented  ", "**Status:** Approved  "),
        ("docs/requirements.md",
         r"(\| FR-004 \|[^\n]*\| )Implemented \|", r"\1Open        |"),
    ],
}

SCENARIOS = {
    "shadleaf-ui-on-service-handover": UC020_UI,
}


def build(spec: dict, target: Path) -> None:
    shutil.copytree(FIXTURE, target, ignore=lambda d, names: [n for n in names if n in ALWAYS_SKIP])
    for rel in spec["remove"]:
        path = target / rel
        if not path.is_file():
            sys.exit(f"ERROR: {rel} is not a file of the demo app")
        path.unlink()
    for rel, pattern, replacement in spec["edit"]:
        path = target / rel
        text = path.read_text(encoding="utf-8")
        new, n = re.subn(pattern, replacement, text, flags=re.S)
        if n != 1:
            sys.exit(f"ERROR: {rel}: {pattern!r} matched {n} times, expected once")
        path.write_text(new, encoding="utf-8")


def differences(a: Path, b: Path) -> list[str]:
    cmp = filecmp.dircmp(a, b)
    found = [f"only in {Path(cmp.left).relative_to(a.parent)}: {n}" for n in cmp.left_only]
    found += [f"only in {Path(cmp.right).relative_to(b.parent)}: {n}" for n in cmp.right_only]
    found += [f"differs: {n}" for n in cmp.diff_files]
    for sub in cmp.common_dirs:
        found += differences(a / sub, b / sub)
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="compare instead of writing")
    args = ap.parse_args()
    failed = False
    for name, spec in SCENARIOS.items():
        inputs = EVALS / name / "inputs"
        if args.check:
            with tempfile.TemporaryDirectory() as tmp:
                expected = Path(tmp) / "inputs"
                build(spec, expected)
                diff = differences(expected, inputs) if inputs.is_dir() else ["inputs/ missing"]
            if diff:
                failed = True
                print(f"OUT OF SYNC: {name}: " + "; ".join(diff[:10]))
            else:
                print(f"in sync: {name}")
        else:
            if inputs.exists():
                shutil.rmtree(inputs)
            build(spec, inputs)
            print(f"written: {inputs.relative_to(ROOT)}")
    if failed:
        print("Run scripts/sync_eval_inputs.py and commit the result.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
