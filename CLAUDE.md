<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# CLAUDE.md

Guidance for working in this repository: the `aiup-shadleaf` layer plugin of the AI Unified Process, maintained
outside the [marketplace](https://github.com/AI-Unified-Process/marketplace) until its adoption (README, "Roadmap").

## Keep it adoption-ready

- `aiup-shadleaf/` must stay a folder the marketplace can take over by copying it. Follow the upstream conventions,
  above all [`docs/guides/layer-skill.md`](https://github.com/AI-Unified-Process/marketplace/blob/main/docs/guides/layer-skill.md)
  and the marketplace's `CLAUDE.md`: skill structure, Scope, Run Directly, Handover, Markers, DO NOT, Workflow.
- Never change `aiup-core` behaviour from here. A gap in the core is raised upstream as an issue or pull request.
- Skills, references, and manifests are written in English.
- Every Markdown file starts with the copyright header comment; every script carries it as comments. Exception: the
  files of the demo app's sample project in `fixtures/hotel/` (its `docs/`, sources, and resources) carry none, as in
  the upstream eval inputs; its README does.
- A skill links only to files inside its own skill folder (`check-skill-links.sh`); anything else is named, not
  linked.
- The `@UseCase` annotation block in `shadleaf-ui-test` must stay identical to the one in the upstream layer test
  skills (`check-usecase-annotation.sh`).
- `references/layer.md` is the layer catalog row `/stack` discovers; keep it in the upstream format.

## Manifests and versions

- Three manifests carry the same `version` and `description`: `.claude-plugin/plugin.json`, `plugin.json`, and the
  entry in `.claude-plugin/marketplace.json` (description only). Bump them together.
- Dependencies live in `.claude-plugin/plugin.json` only, as `{name, marketplace, version}` with the marketplace
  `ai-unified-process-marketplace` and a `>=MAJOR.MINOR.PATCH` constraint.
- `mcp.json` mirrors `.mcp.json` with `streamable-http` for `http`.

## Privacy

`PRIVACY.md` lists every recipient of data the plugin causes. A change that adds one — an MCP server, a hook, a script
that calls a network service, a URL the skills tell the agent to fetch — updates `PRIVACY.md` in the same commit,
along with `rules/mcp-servers.md` for a server. `plugin.json` keeps `privacyPolicyUrl`, `documentationUrl`, and
`supportUrl`, and the plugin passes `--profile directory --strict`.

## Check every change

```bash
claude plugin validate --strict .
claude plugin validate --strict --profile directory ./aiup-shadleaf
bash scripts/check-against-upstream.sh
```

All three must pass before a commit; CI runs them on every push and weekly against the current upstream `main`.

## The demo app (`fixtures/hotel/`)

A Spring Boot application built the way the layer skills build it, with the hotel use cases of the upstream evals
(UC-020, UC-021, UC-030, UC-031). It is the demo of the plugin and the source of the eval fixtures, so it follows the
skills exactly: change a skill's convention and the demo app in the same commit. `mvn -f fixtures/hotel/pom.xml verify`
must pass (CI job `hotel-fixture`; Docker for Testcontainers).

The `inputs/` of the eval scenarios are generated from it: after a change to `fixtures/hotel/`, run
`python3 scripts/sync_eval_inputs.py` and commit the result; never edit an `inputs/` by hand. The same script keeps the
Java references of `shadleaf-e2e-test` identical to the demo app's files they wrap. The demo app's E2E journey runs
Chromium (Playwright for Java, installed in CI before `mvn verify`); the scenario inputs leave it out. A change to a scenario's
graders or to the demo app's UC-020 UI, its UC-020 page test, or its UC-021 search must keep
`node scripts/prove_graders.mjs` passing.

`evals/aiup-shadleaf/mocks/context7/` stands in for Context7 in the eval runs; `scripts/build_context7_mock.py`
generates it from the documentation at the versions the demo app uses. After moving the demo app to another Shadleaf,
htmx-spring-boot, or htmx version, change the tags there, rerun it, and commit the result. The eval scenarios and mocks
carry no copyright header, as upstream's.

## Shadleaf facts the skills rely on

- Shadleaf follows semantic versioning since 1.0.0. Its API is the components, props, message keys, and styling hooks;
  markup outside the hooks may change in a minor release, so tests never locate elements by library classes.
- Props are checked only while a page renders, not at compile time.
- Documentation for agents: `https://shadleaf.dev/<version>/llms.txt`; offline, the component templates in the
  starter jar declare their props in `<sl:props>`.
