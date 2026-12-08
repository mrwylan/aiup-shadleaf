<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# aiup-shadleaf

A layer plugin for the [AI Unified Process](https://unifiedprocess.ai): the **UI layer** built with
[Shadleaf](https://shadleaf.dev) — server-rendered Spring MVC and Thymeleaf pages with `sl:*` components in the look
of shadcn/ui. It plugs into the layered construction of the
[AI Unified Process marketplace](https://github.com/AI-Unified-Process/marketplace): `/stack` records Shadleaf as the
UI layer, `/use-case-implement` builds a use case's pages on top of the service layer, and `/use-case-test` tests them
inside the JVM against the real database.

Like Vaadin Flow, a Shadleaf UI calls the service layer directly and needs no API layer. Unlike Vaadin Flow, it keeps
no UI state on the server: every page is one request, works without JavaScript, and scales without sticky sessions.
htmx 4 makes the pages faster where a project already uses it.

> **Status: 0.2.0, maintained outside the marketplace.** The plugin is developed here until Shadleaf 1.x has proven
> stable and the plugin has evals; then it moves into the AI Unified Process marketplace. See
> [Roadmap](#roadmap) and [marketplace issue #82](https://github.com/AI-Unified-Process/marketplace/issues/82).

## Skills

| Layer | Skill                                                                 | Result                                                                                         |
|-------|-----------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| UI    | [`/shadleaf-ui`](aiup-shadleaf/skills/shadleaf-ui/SKILL.md)           | `@Controller` classes with post/redirect/get, form objects with Bean Validation, Thymeleaf templates with `sl:*` components |
| UI    | [`/shadleaf-ui-test`](aiup-shadleaf/skills/shadleaf-ui-test/SKILL.md) | HtmlUnit page tests on MockMvc with JavaScript off, `UC<id><Name>PageTest`                     |
| E2E   | [`/shadleaf-e2e-test`](aiup-shadleaf/skills/shadleaf-e2e-test/SKILL.md) | Playwright for Java journeys in a real browser, app in the test process, `TC<id><Name>IT`      |

## Install

`aiup-shadleaf` depends on `aiup-core` and `aiup-spring-boot` from the AI Unified Process marketplace. Add both
marketplaces, then install the plugin:

```text
/plugin marketplace add AI-Unified-Process/marketplace
/plugin marketplace add mrwylan/aiup-shadleaf
/plugin install aiup-shadleaf@aiup-shadleaf-marketplace
```

Install the other layer plugins of your stack from the AI Unified Process marketplace as usual, for example
`aiup-flyway`, `aiup-jooq` (or `aiup-jpa`), and `aiup-playwright` for the E2E layer.

## Use

The skills are normally run by `aiup-core`, not one by one:

```text
/stack                     # records Shadleaf as the UI layer in docs/architecture/stack.md
/use-case-implement UC-001 # flyway-schema → jooq-persistence (or jpa-persistence) → spring-service → shadleaf-ui
/use-case-test UC-001      # shadleaf-ui-test (the integration layer) → the E2E test skill of the stack file
/use-case-coverage UC-001  # the audit, using the markers these skills keep in docs/architecture/stack.md
```

## Repository layout

```text
.claude-plugin/marketplace.json   # this repository as a Claude Code marketplace with one plugin
aiup-shadleaf/                    # the plugin, laid out exactly as in the upstream marketplace
├── .claude-plugin/plugin.json    #   Claude Code manifest (dependencies on aiup-core and aiup-spring-boot)
├── plugin.json, mcp.json         #   Agent Plugins manifest and MCP servers
├── rules/mcp-servers.md
└── skills/
    ├── shadleaf-ui/              #   build skill: SKILL.md, references/layer.md, markers.md, worked-example.md
    └── shadleaf-ui-test/         #   test skill: SKILL.md, references/markers.md
evals/aiup-shadleaf/              # eval scenarios, inputs generated from the demo app
fixtures/hotel/                   # demo app and source of the eval fixtures: hotel front desk, 4 use cases
scripts/check-against-upstream.sh # runs the marketplace's own checks against this plugin
scripts/build-overlay.sh          # the marketplace with this plugin in it, for the checks and the evals
scripts/render-check-runs.sh      # second eval stage: builds every run's project and renders its pages
PRIVACY.md                        # privacy policy (plugin.json privacyPolicyUrl)
```

The plugin folder is laid out as an upstream layer plugin, so the adoption is a folder copy plus the rows the
marketplace keeps outside plugin folders.

## Develop

Follow the upstream guide for layer skills,
[`docs/guides/layer-skill.md`](https://github.com/AI-Unified-Process/marketplace/blob/main/docs/guides/layer-skill.md),
and check every change with both validations — CI runs them on every push and weekly against the current upstream:

```bash
claude plugin validate --strict .                 # the marketplace and the plugin, as Claude Code loads them
claude plugin validate --strict --profile directory ./aiup-shadleaf   # incl. the plugin directory's checks
bash scripts/check-against-upstream.sh            # the upstream checks: frontmatter, skill links, copyright
                                                  # headers, @UseCase annotation, layer catalog, manifests, paths
```

For the eval scenarios, also run `python3 scripts/sync_eval_inputs.py --check` and `node scripts/prove_graders.mjs`
(see [`evals/aiup-shadleaf`](evals/aiup-shadleaf/README.md)).

`check-against-upstream.sh` clones the marketplace (`UPSTREAM_REF` selects a branch or tag, `UPSTREAM_DIR` an existing
clone), copies the plugin in, adds the rows an upstream plugin has (marketplace entry, layer catalog row, release
matrix), and runs the upstream scripts. It needs `git`, `jq`, and `python3`.

## Demo app

[`fixtures/hotel/`](fixtures/hotel/README.md) is a hotel front desk built with Shadleaf the way the layer skills build
it: four use cases from specification to tested pages, on Spring Boot 4.1, Spring Data JPA, Flyway, and PostgreSQL.
Run it with `mvn -f fixtures/hotel/pom.xml spring-boot:test-run` (needs Docker). It is also the source of the eval
fixtures.

## Roadmap

Agreed with the marketplace maintainer in
[issue #82](https://github.com/AI-Unified-Process/marketplace/issues/82):

1. **aiup-core first.** Done for the wording: aiup-core 3.28.0
   ([#88](https://github.com/AI-Unified-Process/marketplace/pull/88),
   [#93](https://github.com/AI-Unified-Process/marketplace/pull/93)) lets any UI that runs in process sit on the
   persistence layer and chooses the E2E plugin by process. Still to come, each as its own pull request: business rule
   markers defined by their text with the comment syntax per layer, and a `Calls` column in `references/layer.md`
   (its own release).
2. **Follow aiup-core here.** Done for 3.28.0: the dependency, "Without a Service Layer" in `shadleaf-ui`, and the
   E2E test skill `shadleaf-e2e-test` (Playwright for Java, in process). After the next releases: the comment syntax
   in the `markers.md` files and the `Calls` column in `layer.md`.
3. **Evals.** Three scenarios in [`evals/aiup-shadleaf`](evals/aiup-shadleaf/README.md), measured with three runs per
   arm; the workflow **Run evals** runs them with `claude plugin eval`, with and without the plugin, and builds every
   run's project.
4. **Adoption.** The plugin moves into the marketplace with its rows in the layer catalog, the release matrix, and
   the paths filter.

## Privacy

The plugin collects no data and runs no code of its own; its two optional MCP servers, Context7 and JavaDocs, are
operated by third parties. What is sent where, and how to switch it off: [Privacy Policy](PRIVACY.md).

## License

Apache License, Version 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE). Part of the AI Unified Process; the
copyright line "Simon Martinelli and the AI Unified Process contributors" covers the contributors of this plugin.
