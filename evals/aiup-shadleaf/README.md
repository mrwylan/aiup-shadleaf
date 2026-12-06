<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Evals of aiup-shadleaf

Evals are a condition for adopting `aiup-shadleaf` into the AI Unified Process marketplace. Each scenario follows the
upstream layout (`evals/<plugin>/<scenario>/` with `scenario.json`, `task.md`, `criteria.json`, `graders/`, and an
`inputs/` project), so the folder can move into the marketplace unchanged, and the upstream converter
`scripts/tessl_to_plugin_evals.py` turns it into a case for `claude plugin eval`.

## Scenarios

| Scenario                              | Skill              | Status  | What it proves                                                                                 |
|---------------------------------------|--------------------|---------|------------------------------------------------------------------------------------------------|
| `shadleaf-ui-on-service-handover`     | `shadleaf-ui`      | Written | Builds controller, form, and template of UC-020 from the service Handover only: no repository, post/redirect/get, the messages verbatim, alternative flows as field errors, an entry from the Guests view, no JavaScript or session state, a Handover |
| `shadleaf-ui-follows-mockup`          | `shadleaf-ui`      | Planned | Takes the layout from the mockup and the fields, rules, and messages from the specification     |
| `shadleaf-ui-htmx-enhancement`        | `shadleaf-ui`      | Planned | With htmx 4 in the project: fragment answers on the page's own URL, the plain request still works |
| `shadleaf-ui-test-spec-as-oracle`     | `shadleaf-ui-test` | Planned | Takes every expected value from the specification; a wrong message in the page fails the test   |

## Inputs come from the demo app

A scenario's `inputs/` is generated, never edited by hand: `scripts/sync_eval_inputs.py` copies the demo app
(`fixtures/hotel/`) and removes what the agent has to build. For `shadleaf-ui-on-service-handover` that is the UI of
UC-020 (its controller, its template, the Register button of the Guests view, its page test and test data), with UC-020
set back to `Approved`. The input is therefore a real project that compiles and passes its tests, and the agent's work
can be dropped back in and rendered.

## Checks

| Check                                         | What it ensures                                                                       |
|-----------------------------------------------|---------------------------------------------------------------------------------------|
| `scripts/check-against-upstream.sh`           | The upstream converter accepts the hand graders and writes every scenario as a case    |
| `scripts/sync_eval_inputs.py --check`         | Every `inputs/` is what the demo app gives                                             |
| `node scripts/prove_graders.mjs`              | The regex graders give the demo app's own UC-020 UI every point and a bad solution at most 30 |
| `mvn -f <scenario>/inputs/pom.xml verify`     | The agent starts from a project that builds and passes its tests                      |

CI runs all four on every push.
