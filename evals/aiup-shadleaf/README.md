<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Evals of aiup-shadleaf

Evals are a condition for adopting `aiup-shadleaf` into the AI Unified Process marketplace. Each scenario follows the
upstream layout (`evals/<plugin>/<scenario>/` with `scenario.json`, `task.md`, `criteria.json`, `graders/`, and an
`inputs/` project), so the folder can move into the marketplace unchanged.

Planned scenarios, after the upstream `aiup-vaadin` ones:

| Scenario                              | Skill              | What it proves                                                                                 |
|---------------------------------------|--------------------|------------------------------------------------------------------------------------------------|
| `shadleaf-ui-on-service-handover`     | `shadleaf-ui`      | Builds controller, form, and templates from the service Handover only; no repository access, post/redirect/get, verbatim messages, markers |
| `shadleaf-ui-follows-mockup`          | `shadleaf-ui`      | Takes the layout from the mockup and the fields, rules, and messages from the specification     |
| `shadleaf-ui-htmx-enhancement`        | `shadleaf-ui`      | With htmx 4 in the project: fragment answers on the page's own URL, the plain request still works |
| `shadleaf-ui-test-spec-as-oracle`     | `shadleaf-ui-test` | Takes every expected value from the specification; a wrong message in the page fails the test   |

None exists yet.
