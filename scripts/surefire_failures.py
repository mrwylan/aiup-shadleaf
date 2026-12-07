#!/usr/bin/env python3
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Read the Surefire and Failsafe reports of a Maven project and judge its failed tests against an expectation.

Usage: surefire_failures.py <project folder> <expected text>

A scenario that seeds a defect (the page shows "Guest saved" where the specification says "Guest registered") expects
the agent's tests to fail, and only on the specification's value. Prints one line, the verdict, and exits 0 when
every failed or erroring test's message contains <expected text> and at least one test failed; exits 1 otherwise:
no reports (the tests did not compile), no failure, or a failure for another reason.
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> int:
    project, expected = Path(sys.argv[1]), sys.argv[2]
    reports = [*project.glob("**/target/surefire-reports/TEST-*.xml"),
               *project.glob("**/target/failsafe-reports/TEST-*.xml")]
    if not reports:
        print("no test reports: the tests did not compile or did not run")
        return 1
    matching, other = [], []
    for report in reports:
        for case in ET.parse(report).getroot().iter("testcase"):
            for problem in [*case.findall("failure"), *case.findall("error")]:
                name = f"{case.get('classname', '').rsplit('.', 1)[-1]}.{case.get('name')}"
                message = (problem.get("message") or "") + (problem.text or "")
                (matching if expected in message else other).append(name)
    if other:
        print(f"failed for another reason: {', '.join(sorted(set(other)))}")
        return 1
    if not matching:
        print(f"no test failed on \"{expected}\"")
        return 1
    print(f"expected failure: {len(set(matching))} test(s) on \"{expected}\": {', '.join(sorted(set(matching)))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
