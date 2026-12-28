---
name: docs-canvas
description: >-
  Produces plain Markdown that behaves like a navigable documentation canvas
  with a table of contents, collapsible sections via details/summary, embedded
  Mermaid diagrams, and cross-reference links.
---

# Docs Canvas (Markdown)

Produces plain Markdown — no HTML/JS artifact — that still behaves like a navigable documentation
canvas: a table of contents at the top, sections collapsed to a title + one-line summary by
default via GitHub-flavored `<details>`/`<summary>` (which renders as native expand/collapse in
GitHub, Cursor, VS Code preview, and most Markdown viewers), embedded Mermaid via fenced
`mermaid` code blocks, and cross-reference links between sections. This is the deliverable —
not a flat wall of headings.

## Workflow

### 1. Scope the content

- If the user points at a codebase/repo, read enough of it (entry points, module structure,
  README, existing `docs/`, config files, API route definitions) to draft an accurate outline.
  Don't guess at architecture — verify against the actual code.
- If given notes/a spec/an existing doc to reorganize, treat it as source material to restructure,
  not to summarize away detail from.
- For anything non-trivial (multi-module project, several API surfaces), draft the **outline
  first** — category → section → one-line-summary — and confirm with the user before writing the
  full doc. For small/single-purpose docs, skip confirmation and just build it.

### 2. Organize into the standard categories

Default top-level categories, in this order (omit any with no content — don't pad):

1. **Architecture** — system/module structure, data flow, key design decisions
2. **API Reference** — endpoints/functions/types, params, return values, errors
3. **Walkthroughs** — end-to-end scenarios ("how a request flows through the system")
4. **How-Tos** — task-oriented, procedural ("how to add a new endpoint")

Add custom categories if the project needs them (e.g. "Deployment", "Data Model").

Each section needs:

- A **title** (becomes a heading)
- A one-sentence **summary** — this is what's visible when the section is collapsed, so it must
  stand alone and actually convey the point, not just restate the title
- **Body content** in normal Markdown, nested inside the `<details>`
- Optional **Mermaid diagram(s)**
- Optional **cross-reference links** to other sections

### 3. One file, or several?

- **Single file** (`readme.md`) is the default — simplest to share, and the TOC keeps it
  navigable even at a few thousand lines.
- **Split into multiple files** when the project genuinely has that much content (e.g. a large API
  surface deserves its own `docs/api-reference.md`) or the user asks for it. In that case, write one
  `index.md` containing the full TOC linking out to `docs/architecture.md`, `docs/api-reference.md`,
  `docs/walkthroughs.md`, `docs/how-tos.md` (one per category, only for categories large enough to warrant
  it), and give each file its own short "back to index" link at the top and a local mini-TOC if it
  has more than ~6 sections. Create a root level `readme.md` file that links to the other files.

Default to a single file unless there's a clear reason not to — don't split preemptively.

### 4. Structure — follow `references/canvas-template.md`

That file is the exact skeleton and syntax contract: heading levels, `<details>` formatting,
anchor-link conventions for the TOC and cross-references, and the Mermaid fence format. Copy its
structure, replace the placeholder content, don't improvise a different layout.

Key mechanics (also documented inline in the template):

- **TOC**: a nested Markdown list at the top, grouped by category, each entry linking to that
  section's heading anchor (`- [Title](#slugified-title)`). Standard GFM auto-slug rules: lowercase,
  spaces → hyphens, strip punctuation.

- **Collapsible sections**:

  ```markdown
  <details>
  <summary><strong>Section Title</strong> — one-line summary goes here.</summary>

  Full body content in normal Markdown goes here, indented content is NOT required —
  just leave a blank line after the summary tag so Markdown inside renders correctly.

  </details>
  ```

  A blank line immediately after `<summary>...</summary>` is required in most renderers for the
  Markdown inside to render instead of showing as raw text.

- **Nested drill-down**: put a `<details>` block inside another section's body for sub-detail
  (e.g. per-endpoint request/response schemas inside an API Reference section) — same syntax,
  smaller scope.

- **Cross-references**: a short "**See also:**" line at the end of a section's body, linking to
  other section anchors — `**See also:** [Auth Flow](#auth-flow), [User Model](#user-model)`.

### 5. Choose Mermaid diagram types deliberately

Don't default to flowcharts for everything. Match the diagram to what it's showing:

| Content                                     | Diagram type                                    |
| ------------------------------------------- | ----------------------------------------------- |
| Module/service dependencies                 | `flowchart` (LR or TD)                          |
| Request/call sequence across components     | `sequenceDiagram`                               |
| Data model / schema relationships           | `erDiagram`                                     |
| Type/class relationships                    | `classDiagram`                                  |
| Object or request lifecycle, state machines | `stateDiagram-v2`                               |
| Deployment topology                         | `flowchart` with subgraphs per environment/host |

Keep each diagram focused — one concern per diagram. If a flowchart needs more than ~15 nodes to
express one idea, it's actually two diagrams; split it rather than cramming. Write diagrams as
fenced code blocks with the `mermaid` language tag:

````markdown
```mermaid
flowchart LR
  Client --> API
  API --> DB[(Database)]
```
````

```text

### 6. Updating an existing canvas doc

If the user wants an existing canvas doc updated:

1. Read the existing file(s).
2. Make the minimal edit — add/modify/remove the specific section(s) that changed. Don't
   regenerate sections that are still accurate; preserve any manual edits to content that isn't
   part of what changed.
3. Update the "Last updated" line near the top.
4. Update the TOC if sections were added/removed/renamed (anchors must stay in sync with headings).
5. Re-save and re-present the file(s).

## Progressive disclosure rules

- The **collapsed** state of every section must be independently useful — someone scanning the
  TOC + collapsed summaries should get an accurate mental model of the whole project without
  expanding anything.
- Nest detail inside detail: an API Reference section can contain per-endpoint `<details>` blocks
  so the top-level section isn't a wall of text when expanded.
- Never make progressive disclosure a hide-the-ball tactic — if something is essential to
  understanding the section's point, it belongs in the summary or the first visible line of the
  body, not buried behind a second toggle.

## Output

Save as a real Markdown file (`.md`) via file tools and present it — don't just print the Markdown
into the chat response. Treat this as a standalone deliverable the user will keep, commit, or
share.
```
