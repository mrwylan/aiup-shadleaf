<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# aiup-shadleaf

`aiup-shadleaf` is the AI Unified Process layer plugin for a server-rendered UI with Spring MVC, Thymeleaf, and
[Shadleaf](https://shadleaf.dev) — UI components as Thymeleaf tags in the look of shadcn/ui: the **UI layer** of a
project that combines one plugin per layer with [`aiup-core`](https://github.com/AI-Unified-Process/marketplace/tree/main/aiup-core). It builds the controllers, form objects,
and templates of a use case on top of the service layer of `aiup-spring-boot`, and tests them inside the JVM against
the real database.

Like Vaadin Flow, Shadleaf is a server-side UI: it calls the service layer directly and needs no API layer. Unlike
Vaadin Flow, it holds no UI state on the server: every page is one request, works without JavaScript, and scales
without sticky sessions. htmx 4 makes the pages faster where a project uses it.

## Skills

| Layer | Skill                                                   | Result                                                                                         |
|-------|---------------------------------------------------------|------------------------------------------------------------------------------------------------|
| UI    | [`/shadleaf-ui`](skills/shadleaf-ui/SKILL.md)           | `@Controller` classes with post/redirect/get, form objects with Bean Validation, Thymeleaf templates with `sl:*` components |
| UI    | [`/shadleaf-ui-test`](skills/shadleaf-ui-test/SKILL.md) | HtmlUnit page tests on MockMvc with JavaScript off, `UC<id><Name>PageTest`                     |
| E2E   | [`/shadleaf-e2e-test`](skills/shadleaf-e2e-test/SKILL.md) | Playwright for Java journeys in a real browser, app in the test process, `TC<id><Name>IT`      |

The skills are normally run by `aiup-core`, not one by one:

```text
/stack                     # records Shadleaf as the UI layer in docs/architecture/stack.md
/use-case-implement UC-001 # flyway-schema → jooq-persistence (or jpa-persistence) → spring-service → shadleaf-ui
/use-case-test UC-001      # shadleaf-ui-test (the integration layer) → shadleaf-e2e-test
/test-case-implement TC-001 # shadleaf-e2e-test: the journey, with the browser behaviour the page tests reported
/use-case-coverage UC-001  # the one audit, using the markers these skills keep in docs/architecture/stack.md
```

## Combinations

| Project                     | Plugins next to `aiup-core`                                                           |
|-----------------------------|---------------------------------------------------------------------------------------|
| Shadleaf, jOOQ              | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`, `aiup-shadleaf`                       |
| Shadleaf, JPA               | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`, `aiup-shadleaf`                        |
| Shadleaf and a REST API     | as above; `spring-rest` serves other clients, the pages call the service              |

`aiup-shadleaf` declares `aiup-spring-boot` as a plugin dependency: its pages call the service layer of
`spring-service`, or the repositories when the project decided against a service layer (aiup-core 3.28.0 or later).

**Testing in three tiers.** The page tests of `shadleaf-ui-test` run without JavaScript, inside the JVM against the
real database: forms, links, redirects, messages, business rules, and the htmx answers from the server's side. What
runs only in a browser — htmx swaps and history, dialogs and popovers, the Alpine parts of components, the project's
own scripts — they report, per page, as a demand for an E2E journey. `shadleaf-e2e-test` writes those journeys with
Playwright for Java, the application started in the test's own process, so external systems are replaced by the same
port fakes the page tests use.

## Install

`aiup-shadleaf` depends on `aiup-core` and `aiup-spring-boot` of the AI Unified Process marketplace; add both
marketplaces before installing it:

```text
/plugin marketplace add AI-Unified-Process/marketplace
/plugin install aiup-shadleaf --marketplace mrwylan/aiup-shadleaf
```

## MCP servers

Optional; see [rules/mcp-servers.md](rules/mcp-servers.md).

## Privacy

The plugin collects no data; the optional MCP servers are operated by third parties. See the
[Privacy Policy](https://github.com/mrwylan/aiup-shadleaf/blob/main/PRIVACY.md).
