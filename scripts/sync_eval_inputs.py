#!/usr/bin/env python3
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Derive the inputs/ of the eval scenarios from the demo app in fixtures/hotel.

Each scenario starts from a copy of the demo app and has removed what the agent under test has to build, so its input
is a real, consistent project that compiles once the agent's work is added. The scenarios and what each removes are
listed in SCENARIOS below.

It also keeps the skills' references that are copies of demo app files (REFERENCE_COPIES) identical to them.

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

# The guest search with htmx (UC-021, NFR-005), taken back to the plain page: the template, the controller, and the
# page test's htmx tests. The layout keeps loading htmx.
UC021_HTMX_PAGE = [
    ("src/main/resources/templates/guests/list.html",
     r"\n *<!--/\* NFR-005:.*?\*/-->(\n *<form id=\"guest-search\"[^\n]*?th:action=\"@\{/guests\}\")\n[^>]*>", r"\1>"),
    ("src/main/resources/templates/guests/list.html",
     r"\n *<!--/\* Swapped by htmx:.*?\*/-->(\n *<div id=\"guest-results\")[^>]*>", r"\1>"),
    ("src/main/java/com/example/hotel/guest/ui/FindGuestController.java",
     r"\n\nimport io\.github\.wimdeblauwe\.htmx\.spring\.boot\.mvc\.HtmxRequest;", ""),
    ("src/main/java/com/example/hotel/guest/ui/FindGuestController.java",
     r"/\*\*\n \* (UC-021 Find Guest\. [^\n]*?\(step 2\)\.) With htmx.*?\*/", r"/** \1 */"),
    ("src/main/java/com/example/hotel/guest/ui/FindGuestController.java",
     r"Pageable pageable,\n\s*HtmxRequest htmxRequest, Model model\)", "Pageable pageable, Model model)"),
    ("src/main/java/com/example/hotel/guest/ui/FindGuestController.java",
     r"return wantsFragment\(htmxRequest\) \? \"guests/list :: results\" : \"guests/list\";", 'return "guests/list";'),
    ("src/main/java/com/example/hotel/guest/ui/FindGuestController.java",
     r"\n\n    /\*\*\n     \* An htmx request for part of the page\..*?\n    \}\n(?=\n    /\*\* Only the columns)", "\n"),
    ("src/test/java/com/example/hotel/guest/ui/UC021FindGuestPageTest.java",
     r"\nimport org\.springframework\.test\.web\.servlet\.assertj\.MockMvcTester;", ""),
    ("src/test/java/com/example/hotel/guest/ui/UC021FindGuestPageTest.java",
     r"\n\n    @Autowired\n    MockMvcTester mvc;", ""),
    ("src/test/java/com/example/hotel/guest/ui/UC021FindGuestPageTest.java",
     r"    @Test\n    @UseCase\(id = \"UC-021\"\)\n    void answers_an_htmx_search_.*?(?=    private HtmlPage search)", ""),
]

# No htmx at all: the project before the stack took it in (pom, layout, stack file, NFR-005).
WITHOUT_HTMX = UC021_HTMX_PAGE + [
    ("pom.xml", r"\n *<htmx-spring-boot\.version>.*?<htmx\.version>[^\n]*", ""),
    ("pom.xml", r"\n *<dependency>\n *<groupId>io\.github\.wimdeblauwe</groupId>\n *<artifactId>htmx-spring-boot-thymeleaf"
                r".*?<artifactId>webjars-locator-lite</artifactId>\n *</dependency>", ""),
    ("src/main/resources/templates/layout/head.html",
     r"\n *<!--/\* htmx 4 from its WebJar.*?hx-alpine-compat\.min\.js\}\" defer></script>", ""),
    ("docs/architecture/stack.md", r"\| Shadleaf 1\.2, htmx 4 \|", "| Shadleaf 1.2         |"),
    ("docs/architecture/stack.md", r"\nThe layout loads htmx 4 from its WebJar.*?what a requirement asks for\.", ""),
    ("docs/requirements.md", r"\n\| NFR-005 \|[^\n]*", ""),
    ("docs/use_cases/UC-021-find-guest.md", r", \[NFR-005\]\(\.\./requirements\.md\)", ""),
]

UC020_UI = {
    "remove": [
        "src/main/java/com/example/hotel/guest/ui/RegisterGuestController.java",
        "src/main/resources/templates/guests/register.html",
        "src/test/java/com/example/hotel/guest/ui/UC020RegisterGuestPageTest.java",
        "src/test/resources/db/migration/R__uc020_register_guest.sql",
    ],
    # (file, regex, replacement): the regex must match exactly once
    "edit": WITHOUT_HTMX + [
        ("src/main/resources/templates/guests/list.html",
         r"\n *<!--/\* UC-020 Register Guest \*/-->\n *<sl:button[^>]*>.*?</sl:button>", ""),
        ("docs/use_cases/UC-020-register-guest.md",
         r"\*\*Status:\*\* Implemented  ", "**Status:** Approved  "),
        ("docs/requirements.md",
         r"(\| FR-004 \|[^\n]*\| )Implemented \|", r"\1Open        |"),
    ],
}

UC021_HTMX = {
    "remove": [],
    "edit": UC021_HTMX_PAGE + [
        ("docs/requirements.md", r"(\| NFR-005 \|[^\n]*\| )Implemented \|", r"\1Open        |"),
    ],
}

# UC-020 implemented but untested, with one seeded defect: the page confirms with "Guest saved" where step 5 of the
# specification says "Guest registered". The tests must take the value from the specification and fail on it. The
# Markers table lacks this layer's test rows, which the skill adds.
UC020_UI_TEST = {
    "remove": [
        "src/test/java/com/example/hotel/guest/ui/UC020RegisterGuestPageTest.java",
        "src/test/resources/db/migration/R__uc020_register_guest.sql",
    ],
    "edit": [
        ("src/main/java/com/example/hotel/guest/ui/RegisterGuestController.java",
         r'Toast\.success\("Guest registered"\)', 'Toast.success("Guest saved")'),
        ("docs/architecture/stack.md", r"\n\| UI +\| shadleaf-ui-test +\| Test \|[^\n]*", ""),
        ("docs/architecture/stack.md", r"\n\| UI +\| shadleaf-ui-test +\| Name \|[^\n]*", ""),
    ],
}

# shadleaf-e2e-test-journey: the demo app without its journey (E2E_FILES, always left out), its base class, and the
# @TestCase annotation, and without the skill's Markers rows. The build keeps Playwright for Java and Failsafe, so
# the run tests the journey, not the dependency question.
TC001_E2E = {
    "remove": [],
    "edit": [
        ("docs/architecture/stack.md", r"\n\| E2E +\| shadleaf-e2e-test +\| Test \| `@DisplayName[^\n]*", ""),
        ("docs/architecture/stack.md", r"\n\| E2E +\| shadleaf-e2e-test +\| Test \| `@TestCase[^\n]*", ""),
        ("docs/architecture/stack.md", r"\n\| E2E +\| shadleaf-e2e-test +\| Name \|[^\n]*", ""),
    ],
}

# shadleaf-ui-test-browser-gap: the demo app without the page test of UC-021 and with TC-001 as it was before the
# search as you type: no journey goes through the htmx search, so the page tests must report it as an E2E gap.
TC001 = "docs/test_cases/TC-001-register-guest-and-book-room.md"
UC021_BROWSER_GAP = {
    "remove": [
        "src/test/java/com/example/hotel/guest/ui/UC021FindGuestPageTest.java",
    ],
    "edit": [
        (TC001, r"registers a new guest, finds them with the search as you type, and books", "registers a new guest and books"),
        (TC001, r"verifying that a guest registered at the desk can be found and booked", "verifying that a guest registered at the desk can be booked"),
        (TC001, r"\n\| 2    \| Find guest [^\n]*", ""),
        (TC001, r"\| 3    \| Book room ", "| 2    | Book room "),
        (TC001, r"\| 4    \| Verify confirmation ", "| 3    | Verify confirmation "),
        (TC001, r"shown after step 3\.", "shown after step 2."),
    ],
}

SCENARIOS = {
    "shadleaf-ui-on-service-handover": UC020_UI,
    "shadleaf-ui-htmx-enhancement": UC021_HTMX,
    "shadleaf-ui-test-spec-as-oracle": UC020_UI_TEST,
    "shadleaf-e2e-test-journey": TC001_E2E,
    "shadleaf-ui-test-browser-gap": UC021_BROWSER_GAP,
}


# The E2E journey runs Chromium; no scenario tests the E2E layer, and an eval workspace has no browser. Every input
# leaves it out, so its build needs none (the pom keeps Playwright; Failsafe finds no *IT).
E2E_FILES = [
    "src/test/java/com/example/hotel/base/e2e/BrowserTestSupport.java",
    "src/test/java/com/example/hotel/e2e/TC001RegisterGuestAndBookRoomIT.java",
    "src/test/java/com/example/hotel/usecase/TestCase.java",
]


def build(spec: dict, target: Path) -> None:
    shutil.copytree(FIXTURE, target, ignore=lambda d, names: [n for n in names if n in ALWAYS_SKIP])
    for rel in E2E_FILES + spec["remove"]:
        path = target / rel
        if not path.is_file():
            sys.exit(f"ERROR: {rel} is not a file of the demo app")
        path.unlink()
        # Git keeps no empty directories: drop the ones the removal leaves behind.
        parent = path.parent
        while parent != target and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent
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


# Skill references that are demo app files wrapped in Markdown (skill folders hold only .md and .py files).
SKILLS = ROOT / "aiup-shadleaf" / "skills"
REFERENCE_COPIES = {
    "shadleaf-e2e-test/references/BrowserTestSupport.java.md":
        "src/test/java/com/example/hotel/base/e2e/BrowserTestSupport.java",
    "shadleaf-e2e-test/references/TC001RegisterGuestAndBookRoomIT.java.md":
        "src/test/java/com/example/hotel/e2e/TC001RegisterGuestAndBookRoomIT.java",
}
REFERENCE_HEADER = """<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# {name}

The source file `{name}` of the plugin's demo app, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `{name}`.

```java
"""


def reference_copy(source: str) -> str:
    name = Path(source).name
    return REFERENCE_HEADER.format(name=name) + (FIXTURE / source).read_text(encoding="utf-8") + "```\n"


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
    for reference, source in REFERENCE_COPIES.items():
        path, text = SKILLS / reference, reference_copy(source)
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                failed = True
                print(f"OUT OF SYNC: {reference} differs from fixtures/hotel/{source}")
            else:
                print(f"in sync: {reference}")
        else:
            path.write_text(text, encoding="utf-8")
            print(f"written: {path.relative_to(ROOT)}")
    if failed:
        print("Run scripts/sync_eval_inputs.py and commit the result.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
