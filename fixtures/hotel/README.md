<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Hotel — demo application and eval fixture

A small hotel front desk built the way the AI Unified Process layer skills build it, with `aiup-shadleaf` as the UI
layer. It is two things at once:

- **The demo app** of `aiup-shadleaf`: a complete, running Spring Boot application with Shadleaf pages, specified,
  implemented, and tested use case by use case.
- **The source of the eval fixtures** in `evals/aiup-shadleaf/`: a scenario takes a copy of this project and removes
  what the agent under test has to build (for example the UI of UC-020), so its input is a real, consistent project.
  Because the app compiles and its pages render, the output of an eval run can be dropped back in and checked by the
  build (`RenderSmokeTest`).

The use cases are the hotel examples of the
[AI Unified Process marketplace](https://github.com/AI-Unified-Process/marketplace) evals, so the Shadleaf pages can be
compared with the Vaadin views built from the same specifications.

## Use cases

| Use case                                                         | Page                                   | Controller                     |
|------------------------------------------------------------------|----------------------------------------|--------------------------------|
| [UC-020 Register Guest](docs/use_cases/UC-020-register-guest.md) | `GET /guests/new`, `POST /guests`      | `RegisterGuestController`      |
| [UC-021 Find Guest](docs/use_cases/UC-021-find-guest.md)         | `GET /guests` (htmx: the results alone) | `FindGuestController`         |
| [UC-030 Book Room](docs/use_cases/UC-030-book-room.md)           | `GET /reservations/new`, `POST /reservations` | `BookRoomController`    |
| [UC-031 Search Reservations](docs/use_cases/UC-031-search-reservations.md) | `GET /reservations`          | `SearchReservationsController` |

Test case [TC-001](docs/test_cases/TC-001-register-guest-and-book-room.md) chains UC-020 and UC-030; its browser test
is not written yet (E2E scope: test cases only).

## Stack

Spring Boot 4.1, Shadleaf 1.2.0, Thymeleaf, Spring Security (form login), Spring Data JPA, Flyway, PostgreSQL —
recorded for the agents in [`docs/architecture/stack.md`](docs/architecture/stack.md). Every page is plain
post/redirect/get, the baseline every Shadleaf page must meet. htmx 4 (from its WebJar, with htmx-spring-boot) speeds
up one page, as NFR-005 asks: the guest search updates the results while the agent types, and its sort and page links
swap only the table. No Node in the build.

## Run

Needs Java 21, Maven, and Docker:

```bash
mvn spring-boot:test-run      # starts PostgreSQL in Testcontainers, with the test data
```

Open http://localhost:8080 and sign in as `frontdesk` with the password `frontdesk` (a demo account, kept in memory).
Reservations from the test data arrive in March 2030.

## Test

```bash
mvn verify
```

The page tests (`UC<id><Name>PageTest`) drive the pages with HtmlUnit on MockMvc, JavaScript off, against the real
services and a PostgreSQL database in Testcontainers, as `shadleaf-ui-test` writes them. `RenderSmokeTest` renders every
page once, because Shadleaf checks a component's props only while it renders.

The journey `TC001RegisterGuestAndBookRoomIT` runs TC-001 in Chromium with Playwright for Java, as `shadleaf-e2e-test`
writes it, the application started in the test's own process: it registers a guest, finds them with the search as you
type (the htmx swap no page test sees), and books a room. Failsafe runs it in `mvn verify`; the first run downloads the
browser (`-Dheaded=true` shows it).
