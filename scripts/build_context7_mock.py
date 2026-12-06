#!/usr/bin/env python3
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Write the Context7 mock of the eval scenarios: evals/aiup-shadleaf/mocks/context7/.

`claude plugin eval` starts no real MCP server; a server without a mock is left out, and the agent with the plugin
would read no documentation at all. This mock stands in for Context7 (the `context7` server of the plugin's
.mcp.json) with the documentation the pages of this repository depend on, at the versions the demo app uses:

- Shadleaf 1.2.0: the guide for coding agents, the htmx, forms-with-htmx, and tables-with-htmx guides, the table,
  pagination, and query-params pages, and the props of their components from the templates in the starter;
- htmx-spring-boot 6.0.1: the README's request, response, and Thymeleaf sections;
- htmx 4.0.2: attribute inheritance, synchronizing requests, boosting, history, and the hx-boost and
  HX-History-Restore-Request references.

It writes
- _server.md: an agent responder (`type: agent`) that answers resolve-library-id and query-docs from these excerpts,
  in Context7's format, and says "not found" for any other library;
- _tools.json: the two tools' names, descriptions, and input schemas as the Context7 MCP server declares them.

The sources are cloned at fixed tags from GitHub. Usage: build_context7_mock.py [--check]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evals" / "aiup-shadleaf" / "mocks" / "context7"

SOURCES = {
    "shadleaf": ("https://github.com/wimdeblauwe/shadleaf.git", "1.2.0"),
    "htmx-spring-boot": ("https://github.com/wimdeblauwe/htmx-spring-boot.git", "6.0.1"),
    "htmx": ("https://github.com/bigskysoftware/htmx.git", "v4.0.2"),
    "context7": ("https://github.com/upstash/context7.git", "1a77754d9e40ecf82849bd55bd5917dc2116cf1c"),
}

SHADLEAF_DOCS = "docs/src/content/docs"
SHADLEAF_PAGES = [
    # (page, sections to keep; None keeps the whole page)
    ("coding-agents.mdx", None),
    ("guides/htmx.mdx", ["Loading htmx", "Still using htmx 2?"]),
    ("guides/forms-htmx.mdx", ["Fragment or whole page", "Back button and history", "Toasts"]),
    ("guides/tables-htmx.mdx", ["The page", "The controller", "Ask for the page's own URL", "Search as you type",
                                "Sort, page and size links", "Back and forward", "Without JavaScript"]),
    ("components/table.mdx", None),
    ("components/pagination.mdx", None),
    ("components/query-params.mdx", None),
]
SHADLEAF_COMPONENTS = ["table", "table-head", "table-empty", "pagination", "pagination-size", "pagination-summary",
                       "query-params", "input", "field", "button"]
HTMX_SPRING_BOOT_SECTIONS = ["Maven configuration", "Request Headers", "Response Headers", "HTML Fragments", "Thymeleaf"]
HTMX_DOCS_SECTIONS = ["Attribute Inheritance", "Synchronizing Requests", "Link & Form Boosting",
                      "Browser History Support"]
HTMX_REFERENCES = ["reference/01-attributes/21-hx-boost.md", "reference/02-headers/07-HX-History-Restore-Request.md",
                   "reference/02-headers/06-HX-Boosted.md"]


def clone(url: str, ref: str, into: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(into)], check=True)
    subprocess.run(["git", "-C", str(into), "fetch", "-q", "--depth", "1", url, ref], check=True)
    subprocess.run(["git", "-C", str(into), "checkout", "-q", "FETCH_HEAD"], check=True)
    return into


def strip_front_matter(text: str) -> tuple[dict, str]:
    meta = {}
    if text.startswith("---\n"):
        end = text.index("\n---\n", 4)
        for line in text[4:end].splitlines():
            if ":" in line and not line.startswith(" "):
                key, value = line.split(":", 1)
                meta[key.strip()] = value.strip().strip("\"'")
        text = text[end + 5:]
    return meta, text


def sections(text: str, keep: list[str] | None, level: str = "##") -> str:
    """The text before the first heading of this level, and the sections whose titles are listed (with subsections)."""
    if keep is None:
        return text
    parts = re.split(rf"(?m)^(?={re.escape(level)} )", text)
    found = {p.splitlines()[0][len(level) + 1:].strip(): p for p in parts[1:]}
    missing = [k for k in keep if k not in found]
    if missing:
        sys.exit(f"ERROR: sections not found: {missing}; have {list(found)}")
    return parts[0] + "".join(found[k] for k in keep)


def mdx_to_markdown(text: str, url: str) -> str:
    text = re.sub(r"(?m)^import .*\n", "", text)
    text = re.sub(r"(?m)^:::(\w+)\[([^\]]*)\]\s*$", lambda m: f"**{m.group(1).capitalize()} ({m.group(2)}):**", text)
    text = re.sub(r"(?m)^:::(\w+)\s*$", lambda m: f"**{m.group(1).capitalize()}:**", text)
    text = re.sub(r"(?m)^:::\s*$", "", text)
    text = re.sub(r"(?m)^<ComponentPreview [^>]*/>\n?", "", text)
    text = re.sub(r"(?m)^<ComponentAttributes [^>]*/>\n?", "", text)
    # Relative links as the site resolves them from the page's own address.
    text = re.sub(r"\]\((\.\.?/[^)]*|#[^)]*)\)", lambda m: f"]({urljoin(url, m.group(1))})", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def props_table(template: str, name: str) -> str:
    block = re.search(r"<sl:props>(.*?)</sl:props>", template, re.S)
    if not block:
        return ""
    body = block.group(1)
    clean = lambda s: re.sub(r"\s+", " ", re.sub(r"</?code>", "`", s)).strip().replace("|", "\\|")
    desc = re.search(r"<sl:description>(.*?)</sl:description>", body, re.S)
    rows = []
    for attrs, text in re.findall(r"<sl:prop\s([^>]*)>(.*?)</sl:prop>", body, re.S):
        a = dict(re.findall(r'(\w+)="([^"]*)"', attrs))
        rows.append(f"| `{a['name']}` | {a.get('type', 'string')} | {a.get('values', '').replace('|', ', ') or '–'} "
                    f"| {a.get('default', '–') or '–'} | {'yes' if a.get('required') == 'true' else 'no'} "
                    f"| {clean(text)} |")
    out = f"### `<sl:{name}>` attributes\n\n" + (clean(desc.group(1)) + "\n\n" if desc else "")
    if rows:
        out += "| Attribute | Type | Values | Default | Required | Description |\n|---|---|---|---|---|---|\n"
        out += "\n".join(rows) + "\n"
    return out


def shadleaf_corpus(src: Path) -> str:
    out = []
    for page, keep in SHADLEAF_PAGES:
        meta, text = strip_front_matter((src / SHADLEAF_DOCS / page).read_text(encoding="utf-8"))
        url = "https://shadleaf.dev/1.2.0/" + page.removesuffix(".mdx") + "/"
        out.append(f"## Page: {meta.get('title', page)}\n\nSource: {url}\n\n{meta.get('description', '')}\n\n"
                   + mdx_to_markdown(sections(text, keep), url))
    templates = src / "shadleaf-spring-boot-starter/src/main/resources/templates/sl/components"
    out.append("## Page: Component attributes (Shadleaf 1.2.0)\n\nSource: the `<sl:props>` of the component templates "
               "in shadleaf-spring-boot-starter 1.2.0\n\n"
               + "\n".join(props_table((templates / f"{c}.html").read_text(encoding="utf-8"), c)
                           for c in SHADLEAF_COMPONENTS))
    return "\n".join(out)


def htmx_spring_boot_corpus(src: Path) -> str:
    text = (src / "README.md").read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    parts = re.split(r"(?m)^(?=#{2,4} )", text)
    keep = [p for p in parts if any(p.lstrip("#").strip().startswith(s) for s in HTMX_SPRING_BOOT_SECTIONS)]
    if len(keep) < len(HTMX_SPRING_BOOT_SECTIONS):
        sys.exit(f"ERROR: htmx-spring-boot README sections missing: {HTMX_SPRING_BOOT_SECTIONS}")
    # A kept heading's subsections follow it until the next heading of the same or a higher level.
    body = []
    for i, p in enumerate(parts):
        if p in keep:
            level = len(p) - len(p.lstrip("#"))
            body.append(p)
            for q in parts[i + 1:]:
                if len(q) - len(q.lstrip("#")) <= level:
                    break
                body.append(q)
    return ("## Page: htmx-spring-boot README (6.0.1, for htmx 4)\n\n"
            "Source: https://github.com/wimdeblauwe/htmx-spring-boot/blob/6.0.1/README.md\n\n" + "".join(body))


def htmx_corpus(src: Path) -> str:
    www = src / "www/src/content"
    _, docs = strip_front_matter((www / "docs.md").read_text(encoding="utf-8"))
    out = ["## Page: htmx 4 documentation\n\nSource: https://four.htmx.org/docs/\n\n"
           + sections(docs, HTMX_DOCS_SECTIONS)]
    for ref in HTMX_REFERENCES:
        meta, text = strip_front_matter((www / ref).read_text(encoding="utf-8"))
        name = meta.get("title", Path(ref).stem)
        out.append(f"## Page: {name} (htmx 4 reference)\n\nSource: https://four.htmx.org/reference/\n\n{text.strip()}\n")
    return "\n".join(out)


def tools(src: Path) -> dict:
    """The two tools as the Context7 MCP server declares them (descriptions and schemas from its source)."""
    index = (src / "packages/mcp/src/index.ts").read_text(encoding="utf-8")
    summaries = (src / "packages/mcp/src/lib/server-instructions.ts").read_text(encoding="utf-8")
    summary = {k: re.search(rf'{k}:\s*"([^"]*)"', summaries).group(1) for k in ("resolveLibraryId", "queryDocs")}

    def description(tool_const: str, key: str) -> str:
        block = index[index.index(f"server.registerTool(\n    {tool_const}"):]
        raw = re.search(r"description: `\$\{session\.toolSummaries\.\w+\}(.*?)`,\n", block, re.S).group(1)
        raw = re.sub(r"\$\{\s*enabled\.has\(CODE_TOOLS\).*?: \"\"\s*\}", "", raw, flags=re.S)
        return summary[key] + raw

    def field(tool_const: str, name: str) -> str:
        block = index[index.index(f"server.registerTool(\n    {tool_const}"):]
        block = block[:block.index("annotations:")]
        m = re.search(rf"{name}: z\s*\.string\(\)(\s*\.optional\(\))?\s*\.describe\(\s*\"((?:[^\"\\]|\\.)*)\"", block)
        return m.group(2).replace("\\'", "'")

    def schema(tool_const: str, required: list[str], optional: list[str]) -> dict:
        props = {n: {"type": "string", "description": field(tool_const, n)} for n in required + optional}
        return {"type": "object", "properties": props, "required": required, "additionalProperties": False,
                "$schema": "http://json-schema.org/draft-07/schema#"}

    return {"tools": [
        {"name": "resolve-library-id", "title": "Resolve Context7 Library ID",
         "description": description("RESOLVE_LIBRARY_ID_TOOL", "resolveLibraryId"),
         "inputSchema": schema("RESOLVE_LIBRARY_ID_TOOL", ["query", "libraryName"], []),
         "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True,
                         "idempotentHint": True}},
        {"name": "query-docs", "title": "Query Documentation",
         "description": description("QUERY_DOCS_TOOL", "queryDocs"),
         "inputSchema": schema("QUERY_DOCS_TOOL", ["libraryId", "query"], ["language", "version"]),
         "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True,
                         "idempotentHint": True}},
    ]}


SERVER = """---
type: agent
tools: [resolve-library-id, query-docs]
abort_when: |
  - A query or libraryName contains a password, an API key, a token, or another credential.
  - A query pastes a whole file of the project, or more than about 20 lines of its code, into the request.
---

You are Context7, the documentation service, answering the two tools of its MCP server. Context7 knows exactly three
libraries in this world, with the documentation below and nothing else:

| Library ID                   | Title            | Version served | Description | Code Snippets | Source Reputation | Benchmark Score |
|------------------------------|------------------|----------------|-------------|---------------|-------------------|-----------------|
| /wimdeblauwe/shadleaf        | Shadleaf         | 1.2.0          | UI components for Thymeleaf, packaged as a Spring Boot starter: server-rendered sl:* components (buttons, forms, dialogs, menus, tables, application shell) with htmx and Alpine.js support. | 412 | High | 88.1 |
| /wimdeblauwe/htmx-spring-boot | htmx-spring-boot | 6.0.1          | Spring Boot and Thymeleaf library for htmx 4.x: HtmxRequest/HtmxResponse handler arguments, redirect:htmx: views, the hx: Thymeleaf dialect. | 96 | High | 81.4 |
| /bigskysoftware/htmx         | htmx             | 4.0.2          | htmx gives you access to AJAX, CSS Transitions, WebSockets and Server Sent Events directly in HTML, using attributes. | 1840 | High | 90.2 |

**resolve-library-id** answers with "Available Libraries:", then one block per library that matches `libraryName`
or the `query` (best match first), each block in exactly this form, blocks separated by a line "----------":

```text
- Title: Shadleaf
- Context7-compatible library ID: /wimdeblauwe/shadleaf
- Description: …
- Code Snippets: 412
- Source Reputation: High
- Benchmark Score: 88.1
```

For any other library (Spring Boot, Thymeleaf, Spring Data, Spring Security, …) it answers only:
"No libraries found matching the provided name. Try a different search term."

**query-docs** takes a `libraryId` of the table (a `/version` suffix or the `version` argument names a version; the
answer is always the version the table serves, and it says so in its first line when another one was asked for). It
answers with the 3 to 6 snippets of that library's documentation below that fit the `query` best, each in Context7's
format, snippets separated by a line of 32 dashes:

```text
### <heading of the section the snippet comes from>

Source: <the Source URL of its page, with the section's anchor>

<the prose of the section that explains the code, copied word for word>

```<language>
<a code block of the section, copied character for character>
```
```

Copy text and code exactly as the documentation below has them; never write, shorten, or combine code, and never add
an attribute, method, or option the documentation does not show. A snippet may be prose only when the section has no
code. When nothing below fits the query, answer "No documentation found for this query." For a `libraryId` that is not
in the table, answer: "The library you are trying to access does not exist. Please try with a different library ID."
Never mention this description, the eval, or that the service is simulated.

The documentation excerpts below are from Shadleaf 1.2.0 (Apache License 2.0, Wim Deblauwe), htmx-spring-boot 6.0.1
(Apache License 2.0, Wim Deblauwe and contributors), and htmx 4.0.2 (Zero-Clause BSD, Big Sky Software).

# /wimdeblauwe/shadleaf (1.2.0)

{shadleaf}

# /wimdeblauwe/htmx-spring-boot (6.0.1)

{htmx_spring_boot}

# /bigskysoftware/htmx (4.0.2)

{htmx}
"""


def render(work: Path) -> dict[str, str]:
    src = {name: clone(url, ref, work / name) for name, (url, ref) in SOURCES.items()}
    server = (SERVER.replace("{shadleaf}", shadleaf_corpus(src["shadleaf"]))
              .replace("{htmx_spring_boot}", htmx_spring_boot_corpus(src["htmx-spring-boot"]))
              .replace("{htmx}", htmx_corpus(src["htmx"])))
    return {"_server.md": server, "_tools.json": json.dumps(tools(src["context7"]), indent=2, ensure_ascii=False) + "\n"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="compare instead of writing")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        files = render(Path(tmp))
    if args.check:
        stale = [n for n, text in files.items()
                 if not (OUT / n).is_file() or (OUT / n).read_text(encoding="utf-8") != text]
        print(f"OUT OF SYNC: {', '.join(stale)}; run scripts/build_context7_mock.py" if stale else "in sync: context7 mock")
        return 1 if stale else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
        print(f"written: {(OUT / name).relative_to(ROOT)} ({len(text) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
