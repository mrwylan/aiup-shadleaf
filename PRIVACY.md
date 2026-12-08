<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Privacy Policy — aiup-shadleaf

**Last updated:** 2026-12-08
**Applies to:** the `aiup-shadleaf` plugin and the `aiup-shadleaf-marketplace` in this repository, all versions.
**Maintainer:** Jakob Albrecht ([github.com/mrwylan](https://github.com/mrwylan)). Contact: an issue in
[mrwylan/aiup-shadleaf](https://github.com/mrwylan/aiup-shadleaf/issues).

## Summary

- **The plugin collects nothing.** It consists of skill instructions (Markdown) and configuration files. It contains
  no executable code, no hooks, no telemetry, no analytics, and no backend of its own. The maintainer receives no
  data from your use of it.
- **Your AI agent does the work.** Everything the skills tell the agent to read, write, or look up is processed by
  the AI agent you run them in and by that agent's model provider, under your agreement with them.
- **Two optional third-party MCP servers** are configured by the plugin for documentation lookups: **Context7**
  (operated by Upstash) and **JavaDocs** (javadocs.dev). When your agent uses them, the lookup it formulates is sent
  to that operator. You can switch both off; the skills work without them.

## 1. What the plugin consists of

| Part                                                 | Runs code? | Sends data anywhere? |
|------------------------------------------------------|------------|----------------------|
| Skills `shadleaf-ui`, `shadleaf-ui-test`, `shadleaf-e2e-test` (Markdown) | No | No — they are instructions your agent reads |
| Manifests, rules, icon                               | No         | No                   |
| MCP server entries `context7`, `JavaDocs` (`.mcp.json`) | No, they are remote endpoints | Only when your agent calls them — see section 3 |

`claude plugin validate` reports the same: no hooks, no inline shell, no local MCP servers, no executables; the only
hosts the plugin names are `mcp.context7.com` and `www.javadocs.dev`.

## 2. Data processed by the plugin's maintainer

None. The plugin has no server, no account, no license check, and no update ping. Installing it clones this public
repository from GitHub; that download is governed by the
[GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).
If you open an issue or a pull request, what you write there is public on GitHub and is used only to answer it.

## 3. Data that leaves your machine when you use the plugin

### 3.1 Your AI agent and its model provider

The skills instruct your agent to read your project — use case specifications, `docs/`, source code, templates, and
configuration — and to write controllers, templates, and tests. That content is processed by your agent and its
model provider exactly as in any other session (for Claude Code: Anthropic, or the provider you configured). Their
terms and privacy policies apply; the plugin adds no recipient.

The skills also tell the agent never to copy a credential value — password, API key, token, connection string,
private key, `.env` entry — into generated code, tests, or its report, and to name only the file that holds it.

### 3.2 Context7 (optional MCP server, `https://mcp.context7.com/mcp`)

**Operator:** Upstash, Inc.
**What is sent:** the documentation query your agent formulates (for example a library name such as "Shadleaf" and
a topic), not your prompt, your code, or your conversation. Context7 also receives connection metadata such as an
MCP session ID, the name of the plugin connecting, and the MCP server version.
**What the operator does with it, by its own statements:** queries are used to rerank documentation with LLM
providers that do not train on that data, and are stored anonymously to measure and improve retrieval; source code,
prompts, and conversations are not stored; data is held in the United States and the European Union.
**Governing documents:** [Context7 Data Privacy](https://context7.com/docs/security/data-privacy),
[Context7 Addendum](https://upstash.com/trust/context7addendum.pdf),
[Upstash Privacy Policy](https://upstash.com/trust/privacy.pdf).

### 3.3 JavaDocs (optional MCP server, `https://www.javadocs.dev/mcp`)

**Operator:** the open-source project [jamesward/javadoccentral](https://github.com/jamesward/javadoccentral), which
indexes the Javadoc of artifacts on Maven Central.
**What is sent:** the lookup your agent formulates — Maven coordinates (group, artifact, version) and class, package,
or symbol names of public libraries.
**Privacy policy:** javadocs.dev publishes none as of the date above. Assume that requests, including your IP address
and the looked-up names, may be logged by the operator and its hosting provider. If that is not acceptable for your
organisation, switch this server off (section 4).

### 3.4 Public documentation the skills point to

The skills tell the agent to read the Shadleaf documentation of your project's version
(`https://shadleaf.dev/<version>/llms.txt`) and name further public references (docs.spring.io, github.com). If your
agent fetches them, it sends ordinary HTTPS requests — the URL, your IP address, and its user agent — to those sites,
whose own privacy policies apply. Without network access, the skills fall back to the Shadleaf starter jar in your
local Maven repository.

### 3.5 Your build

When the skills compile, render, or test your project (`./mvnw`), your build tool contacts the repositories your
project configures, as any build does. The plugin configures none of them. When `shadleaf-e2e-test` adds Playwright
for Java to a project (it asks first), the first test run downloads the browser from Microsoft's Playwright download
servers, as Playwright always does; the
[Microsoft Privacy Statement](https://privacy.microsoft.com/privacystatement) applies to that download.

## 4. Your choices

- **Switch off the MCP servers.** In Claude Code, disable `context7` and `JavaDocs` in the `/mcp` panel; in other
  agents, remove them from the agent's MCP configuration. The skills then read the Shadleaf documentation from
  `llms.txt` or from the starter jar.
- **Keep your agent offline** from public documentation by your agent's own network settings; the skills use the
  local starter jar instead.
- **Uninstall** the plugin at any time; it leaves no data behind outside your project.

## 5. Changes to this policy

This file is versioned with the plugin. A change that adds a recipient of data — a new MCP server, a hook, a script
that calls a network service — updates this policy in the same commit, and the commit history shows every change.

## 6. Contact

Questions about this policy: open an issue in [mrwylan/aiup-shadleaf](https://github.com/mrwylan/aiup-shadleaf/issues).
Questions about Context7 or JavaDocs go to their operators.
