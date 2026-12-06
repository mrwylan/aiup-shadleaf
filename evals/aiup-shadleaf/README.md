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

## Running them

The workflow **Run evals** (`.github/workflows/run-evals.yml`) runs the scenarios with `claude plugin eval`, started
by hand: Actions → Run evals → Run workflow, or `gh workflow run run-evals.yml`. It needs the repository secret
`CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`) or `ANTHROPIC_API_KEY`.

1. It builds the overlay (`scripts/build-overlay.sh`): the marketplace at `upstream_ref`, with aiup-shadleaf and these
   scenarios in it, so `aiup-core`, `aiup-spring-boot`, and the eval tooling are the marketplace's own.
2. The upstream converter turns the scenarios into cases; `claude plugin eval` runs each, with the plugin and, with
   `ablation: with-without`, without it; `check_plugin_eval_result.py` decides on the result (`min_score`).
3. The render check (`scripts/render-check-runs.sh`) runs `mvn verify` in every run's workspace: the input's tests
   and `RenderSmokeTest`, which renders every page, the agent's new ones included. A run with the plugin whose
   project does not build fails the job; runs without it are reported.

The artifact `eval-aiup-shadleaf-<n>` holds `eval-result.json`, `eval-report.html`, and every run's trace and
workspace. The job summary shows the scores and the render check.

## Results

**2026-12-06**, upstream `872714b`, Claude Code 2.1.330, `claude-opus-5-5`, one run per arm (4 minutes, $1.78):

| Scenario                          | With the plugin | Without | Δ     | Render check (with / without) |
|-----------------------------------|-----------------|---------|-------|-------------------------------|
| `shadleaf-ui-on-service-handover` | 1.00            | 0.90    | +0.10 | pass / pass                   |

- With the plugin the agent called `aiup-shadleaf:shadleaf-ui`, mapped A1 and A2 to field errors, ended with a complete
  Handover, and said plainly that nothing was compiled or rendered. It could not read the Shadleaf documentation:
  `shadleaf.dev` is blocked in the eval sandbox, the MCP servers have no mocks and do not start, and no starter jar is
  on disk. It used only the props the project's templates already use, and its page rendered.
- Without the plugin the agent lost the A1 field error (it showed "Email already registered" as a form error) and the
  Handover format (judged FAIL three times). Its page rendered too.
- The baseline is high because the demo app's other pages show every convention to copy. The plugin's contribution
  shows where the existing code teaches nothing: the Handover, field errors for an alternative flow, honesty about
  what was not verified. A scenario without pages to imitate would measure it better.

## Checks

| Check                                         | What it ensures                                                                       |
|-----------------------------------------------|---------------------------------------------------------------------------------------|
| `scripts/check-against-upstream.sh`           | The upstream converter accepts the hand graders and writes every scenario as a case    |
| `scripts/sync_eval_inputs.py --check`         | Every `inputs/` is what the demo app gives                                             |
| `node scripts/prove_graders.mjs`              | The regex graders give the demo app's own UC-020 UI every point and a bad solution at most 30 |
| `mvn -f <scenario>/inputs/pom.xml verify`     | The agent starts from a project that builds and passes its tests                      |

CI runs all four on every push.
