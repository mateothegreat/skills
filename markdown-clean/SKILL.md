---
name: markdown-clean
description: Clean Markdown files by joining hard-wrapped lines and removing unnecessary whitespace. Use when asked to clean, unwrap, or tidy .md files, from one file up to a whole repository.
---

# Markdown Clean

Clean up Markdown files deterministically in a single Prettier pass — handles one file or hundreds in seconds. Do not rewrite files by hand.

## Rules

- Remove line breaks where sentences are not broken, so each paragraph and list item is one line.
- Remove unnecessary whitespace.
- Change whitespace and line breaks only. Keep words, links, code blocks, front matter, and HTML comments as they are.

## Workflow

1. Work from the target root (or repository root).

2. Run Prettier in one pass on the target paths or glob (default `"**/*.md"`):

   ```bash
   npx prettier --prose-wrap never --embedded-language-formatting off --log-level warn --write "**/*.md"
   ```

   (Prettier skips `node_modules` and anything in `.gitignore` / `.prettierignore`.)

3. Verify with `--check` using the same flags:

   ```bash
   npx prettier --prose-wrap never --embedded-language-formatting off --log-level warn --check "**/*.md"
   ```

4. Run `npx prettier --check "**/*.md"` without extra flags. If it fails, note that the repo Prettier config formats Markdown differently and suggest adding to `overrides`:

   ```json
   {
     "files": "*.md",
     "options": { "embeddedLanguageFormatting": "off", "proseWrap": "never" }
   }
   ```

5. If inside a git repo, report `git diff --shortstat` for the target paths; otherwise report the check results.
