<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Evals of aiup-shadleaf

Evals are a condition for adopting `aiup-shadleaf` into the AI Unified Process marketplace. Each scenario follows the
upstream layout (`evals/<plugin>/<scenario>/` with `scenario.json`, `task.md`, `criteria.json`, `graders/`, and an
`inputs/` project), so the folder can move into the marketplace unchanged, and the upstream converter
`scripts/build_plugin_evals.py` turns it into a case for `claude plugin eval`.

## Scenarios

| Scenario                              | Skill              | Status  | What it proves                                                                                 |
|---------------------------------------|--------------------|---------|------------------------------------------------------------------------------------------------|
| `shadleaf-ui-on-service-handover`     | `shadleaf-ui`      | Written | Builds controller, form, and template of UC-020 from the service Handover only: no repository, post/redirect/get, the messages verbatim, alternative flows as field errors, an entry from the Guests view, no JavaScript or session state, a Handover |
| `shadleaf-ui-follows-mockup`          | `shadleaf-ui`      | Planned | Takes the layout from the mockup and the fields, rules, and messages from the specification     |
| `shadleaf-ui-htmx-enhancement`        | `shadleaf-ui`      | Written | Adds search as you type to the Guests view (UC-021, NFR-005) in a project that loads htmx 4 but has no page using it: the page's own URL, only the results swapped, htmx 4's explicit inheritance for the sort and page links, the fragment never for a history restore, the plain page unchanged, no new dependency or script, a Handover |
| `shadleaf-ui-test-spec-as-oracle`     | `shadleaf-ui-test` | Written | Writes the page tests of UC-020 in the project's HtmlUnit convention against an implementation that confirms with "Guest saved" where the specification says "Guest registered": every expected value from the specification, A1 as a field error, BR-002 at its boundary through the page, no mocks, only its own rows removed, production code untouched, the expected failure reported |
| `shadleaf-ui-test-browser-gap`        | `shadleaf-ui-test` | Written | Writes the page tests of UC-021, whose Guests view searches as you type with htmx, in a project whose only journey does not go through it: the search through the plain form, the htmx answers from the server's side (fragment, history restore), no browser, and the search reported as browser behaviour no journey covers, handed off to `/test-case` |
| `shadleaf-e2e-test-journey`           | `shadleaf-e2e-test` | Written | Automates TC-001 in a project with page tests but no browser test: Playwright for Java against the application in the test's process, `@TestCase` with the Flow's use cases in order, one test with a step per row, the htmx search as you type checked without a page reload, retrying waits and exact names, the reservation removed before the guest, JavaScript errors failing the test, an honest report; the render check runs the journey in Chromium |

## Inputs come from the demo app

A scenario's `inputs/` is generated, never edited by hand: `scripts/sync_eval_inputs.py` copies the demo app
(`fixtures/hotel/`) and removes what the agent has to build. For `shadleaf-ui-on-service-handover` that is the UI of
UC-020 (its controller, its template, the Register button of the Guests view, its page test and test data), with UC-020
set back to `Approved`, and without htmx (the project as it was before NFR-005). For `shadleaf-ui-htmx-enhancement` it
is the htmx of the Guests view (the attributes in its template, the fragment answer of `FindGuestController`, the htmx
tests of its page test), with NFR-005 set back to `Open`; the layout keeps loading htmx. For
`shadleaf-ui-test-spec-as-oracle` it is the page test of UC-020 and its test data, the Markers rows of
`shadleaf-ui-test`, and one seeded defect: the controller confirms with "Guest saved". For `shadleaf-ui-test-browser-gap` it is the page test of UC-021, and TC-001 is set back to the
journey without the search (three steps), so no test case goes through UC-021. For `shadleaf-e2e-test-journey`
it is the browser test base class, the `@TestCase` annotation, and the Markers rows of `shadleaf-e2e-test`; the build
keeps Playwright for Java, so the run spends nothing on the dependency question. Every other input leaves the journey
out too. The input is therefore a real
project that compiles and passes its tests, and the agent's work can be dropped back in and rendered.

## The Context7 mock

`claude plugin eval` starts no real MCP server; a server without a mock is left out, so the agent with the plugin
would read no documentation at all. `mocks/context7/` stands in for the plugin's `context7` server:

- `_tools.json`: the tools `resolve-library-id` and `query-docs` with the descriptions and input schemas of the
  Context7 MCP server's source;
- `_server.md`: an agent responder that knows three libraries, at the versions the demo app uses, and answers in
  Context7's format with snippets copied from their documentation: Shadleaf 1.2.0 (the guide for coding agents, the
  htmx, forms-with-htmx, and tables-with-htmx guides, the table, pagination, and query-params pages, and the props of
  their components),
  htmx-spring-boot 6.0.1 (its README), and htmx 4.0.2 (inheritance, synchronizing, boosting, history). Any other
  library is not found. A query with a credential or a whole file of the project aborts the run: it would leave the
  machine with the real server.

Both files are generated by `scripts/build_context7_mock.py` from the sources at fixed tags, never edited by hand. The
workflow copies `mocks/` next to the cases, as the upstream converter knows no mocks. The `JavaDocs` servers of
aiup-shadleaf and aiup-spring-boot have no mock and are not started.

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
   project does not build fails the job; runs without it are reported. A scenario with a seeded defect names the
   specification's value in its `render-check.json`: its runs pass when the agent's tests compile and fail on that
   value only (`scripts/surefire_failures.py`), and fail when every test passes. A scenario that writes a browser
   journey names its class in `render-check.json` (`{"journey": "TC001*IT"}`): Chromium is installed first, and a
   run passes only when Failsafe ran that journey green.

`shadleaf-e2e-test-journey` is built to be cheap: no layer skill copies, one journey, no use case tests; the dependency
is in place; eight of its nine criteria are regex graders on the trace, and only the report is judged by a model. One
run per arm costs about $3 together (`cases: shadleaf-e2e-test-journey`, `runs: 1`, `max_cost_usd: 6`).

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

**2026-12-06**, upstream `abbd23e`, Claude Code 2.1.330, `claude-opus-5-5`, one run per arm, with the Context7 mock
(11 minutes, $2.17):

| Scenario                       | With the plugin | Without | Δ     | Render check (with / without) |
|--------------------------------|-----------------|---------|-------|-------------------------------|
| `shadleaf-ui-htmx-enhancement` | 0.92            | 0.58    | +0.34 | pass / pass                   |

- With the plugin the agent called `aiup-shadleaf:shadleaf-ui` and built what the skill and the Shadleaf guide say,
  every regex point included. It lost only the Handover (judged FAIL three times): its htmx line followed the skill's
  template, which did not yet name the requests that get the whole page. The template now does.
- Without the plugin the page looked right and rendered, and the existing tests passed, yet on htmx 4 it would not
  work as asked: `hx-boost` without `:inherited` leaves the sort and page links plain links, every htmx request got
  the fragment (back and forward would show the table alone), no `hx-select` and no `hx-sync`. None of this shows in
  a build or a page test without JavaScript; this scenario is what catches it.
- Whether the agent queried the Context7 mock is not in the job log of this run; the render check lists each run's MCP
  calls from now on.

A second run with the plugin only (5 minutes, $1.54) scored 0.88: the Handover passed with the new template, and the
agent queried the mock four times (`resolve-library-id` once, `query-docs` three times). It then wrote the results
element as the snippet of the Shadleaf 1.1 guide "Tables with htmx" has it: `hx-boost="true"` without `:inherited`,
plus `hx-history="false"` and the null-only `HX-Target` check, all htmx 2. The guide says so at the top of the page,
which a documentation search does not return. shadleaf-ui now warns that the 1.1 snippets are htmx 2 and that its own
rules win on htmx 4 (the Shadleaf 1.2 docs are htmx 4). The mock serves the 1.1.0 docs whatever version is asked for;
the real Context7 serves the latest unless the agent passes the project's version.

After the move to Shadleaf 1.2.0 (demo app, inputs, and mock), a run with the plugin only (5 minutes, $1.71) scored
1.00: one `query-docs` call to the mock, the htmx 4 markup of the 1.2 guide (`:inherited` on the results), the
whole-page cases in the controller and in the Handover, both pages rendered.

**2026-12-07**, Shadleaf 1.2.0, upstream `7b5a71f`, Claude Code 2.1.330, `claude-opus-5-5`, three runs per arm, all
three scenarios with the Context7 mock (67 minutes, $20.70; the cost ceiling of $20 ended the last case early):

| Scenario                          | With the plugin | Without          | Δ     | Render check            |
|-----------------------------------|-----------------|------------------|-------|-------------------------|
| `shadleaf-ui-htmx-enhancement`    | 0.92            | 0.61             | +0.31 | 6 of 6 pass             |
| `shadleaf-ui-on-service-handover` | 0.97            | 0.94             | +0.03 | 6 of 6 pass             |
| `shadleaf-ui-test-spec-as-oracle` | 0.91            | 1 run, partial   | –     | 4 of 4 expected failure |

- htmx: the gap holds over three runs. Without the plugin every run missed `:inherited`, the history-restore check,
  and `hx-sync`; with it, every run queried the Context7 mock. The Handover failed in every run with the plugin on a
  criterion stricter than the skill's Handover template (the parameters of `GET /guests`); the criterion now asks for
  what the template asks.
- Service handover: as in the first run, the demo app shows almost everything the agent needs.
- Spec as oracle: every run with the plugin wrote a test that fails on "Guest registered" only. Two of three missed
  "the user's call": run directly, `shadleaf-ui-test` asked for expected and actual value but not for the choice
  between `/use-case-implement` and `/use-case-spec` that `/use-case-test` asks for. The skill now says it.

**2026-12-08**, the same setup, `shadleaf-ui-test-spec-as-oracle` alone after the fixes above (30 minutes, $8.36):

| Scenario                          | With the plugin | Without | Δ     | Render check                                    |
|-----------------------------------|-----------------|---------|-------|-------------------------------------------------|
| `shadleaf-ui-test-spec-as-oracle` | 1.00            | 0.83    | +0.17 | with: 2 of 3 expected failure; without: 3 of 3 |

- With the plugin every run scored every point, the user's call included. Without it, every run missed
  `aria-invalid` on the A1 field and the user's call, and two of three missed the BR-002 boundary.
- One run with the plugin scored 1.00 but did not compile: a helper called HtmlUnit's `type` without declaring
  `IOException`. The graders read the trace and cannot see it; the render check did. `shadleaf-ui-test` now names the
  checked exceptions of HtmlUnit and, when the tests cannot run, asks for the checks a compiler would make.

**2026-12-08**, `shadleaf-e2e-test-journey`, one run per arm (Claude Code 2.1.330, `claude-opus-5-5`, 11 minutes,
$3.02 for both arms):

| Scenario                    | With the plugin | Without | Δ     | Render check (journey in Chromium)  |
|-----------------------------|-----------------|---------|-------|-------------------------------------|
| `shadleaf-e2e-test-journey` | 1.00            | 0.62    | +0.38 | with: pass; without: pass           |

- With the plugin every grader passed. The agent ran `/test-case-implement TC-001`, which the task names, and the
  orchestrator delegated to `shadleaf-e2e-test` as the stack file says; that loaded more than the skill alone and still
  stayed at about $1.50 per run.
- Without it the journey also ran green in Chromium and checked that the search did not reload the page, but it
  missed the `@TestCase` annotation, typed the search in one go instead of key by key, did not assert the address
  that follows the search, matched names inexactly, let JavaScript errors in the page pass, and its report did not
  meet the criterion (no command to run the journey, no hand-off to the coverage audit).
- The difference lies in the project's conventions and the browser checks, not in a working journey: a model without
  the plugin writes a passing Playwright for Java test. One run per arm is a first reading, not a measurement.

**2026-12-08**, the two test scenarios of 0.2.0 at three runs per arm: the first run of each (above, and the first
`shadleaf-ui-test-browser-gap` run) pooled with two more (`runs: 2`; $2.22, $3.02, $3.31, and $7.70, together $16.25):

| Scenario                        | With the plugin   | Without           | Δ     | Render check                                      |
|---------------------------------|-------------------|-------------------|-------|---------------------------------------------------|
| `shadleaf-ui-test-browser-gap`  | 0.99 (1.00, 0.96, 1.00) | 0.46 (0.44, 0.50, 0.44) | +0.53 | with: 2 of 3 (the first before the fix below); without: 3 of 3 |
| `shadleaf-e2e-test-journey`     | 1.00 (1.00, 1.00, 1.00) | 0.59 (0.62, 0.54, 0.61) | +0.41 | journey green in Chromium — with: 3 of 3; without: 2 of 3 |

- `shadleaf-ui-test-browser-gap`: every run with the plugin reported the search as you type as browser behaviour no
  journey covers and handed it to `/test-case`; no run without it did, and none tested the history restore. The first
  run with the plugin scored 1.00 but its project failed the render check: its access test expected the redirect to
  `/login`, where Spring Security under MockMvc redirects to `http://localhost/login`. The skill now names
  `@WithAnonymousUser` and `redirectedUrl().endsWith("/login")`, and the demo app has the case; both later runs
  passed. One of them missed the grader for the fragment without `<html>`: the trace was not downloadable, so whether
  it asserted it another way is open.
- `shadleaf-e2e-test-journey`: without the plugin no run wrote `@TestCase` or failed on JavaScript errors in the page,
  one did not check the page was not reloaded, and the third journey timed out in Chromium. The second batch reached
  its cost ceiling ($7) before the judge of the last run's report: that criterion counts as failed there, so the 0.61
  is at most 0.75; the two judged reports without the plugin failed it.
- The cost of `shadleaf-e2e-test-journey` per run is higher than the first run showed: about $1.90, not $1.50. For
  three runs per arm of it alone, set `max_cost_usd` to 14.

## Checks

| Check                                         | What it ensures                                                                       |
|-----------------------------------------------|---------------------------------------------------------------------------------------|
| `scripts/check-against-upstream.sh`           | The upstream converter accepts the hand graders and writes every scenario as a case    |
| `scripts/sync_eval_inputs.py --check`         | Every `inputs/` is what the demo app gives                                             |
| `node scripts/prove_graders.mjs`              | The regex graders give the demo app's own code every point and a bad solution at most 30 |
| `scripts/build_context7_mock.py --check`      | The Context7 mock is what its sources give                                            |
| `mvn -f <scenario>/inputs/pom.xml verify`     | The agent starts from a project that builds and passes its tests                      |
| The render check on the demo app's UC-020 test | The seeded defect fails the reference test, on "Guest registered" only               |
| The render check on the demo app's journey    | The reference journey passes in Chromium; a run without a journey is not passed        |

CI runs all seven on every push.
