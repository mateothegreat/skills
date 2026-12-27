---
name: document-go-file
description: Add or upgrade in-source documentation for a code file (Go, TypeScript, JavaScript, Python, Rust, Java and others), covering functions, methods, arguments, types, structs, interfaces, constants and variables, with purpose, value, impact, justification and usage examples. Use whenever the user asks to document, comment, annotate, or improve godoc, TSDoc, JSDoc, docstrings or rustdoc for a file or symbol, or says code is underdocumented or its comments are stale, even if they do not say "documentation skill". Not for READMEs, ADRs or other standalone documents.
---

# Code documentation

Write documentation that tells a competent reader what the code cannot: contracts, intent, consequences and traps. Be verbose where a symbol carries risk or design weight, and silent where the name and signature already say everything.

**Change comments only.** Never rename, reorder, refactor or fix code. Report bugs you find instead.

## 1. Gather evidence before writing

Read the whole file, then look outward:

- Callers and implementers, to learn real usage and which invariants callers rely on.
- Tests, for edge-case behavior.
- Existing comments, `git log` and `git blame`, linked issues and ADRs, for intent.

Every statement must trace to something you read. A confident, wrong "why" is worse than none, because readers act on it. If the reason for a design or value cannot be established, document the observable behavior, leave the rationale out, and list it as an open question in your report. Do not invent history, performance numbers or incidents.

## 2. Triage every symbol

| Tier  | Applies to                                                                                                             | Write                                                                                |
| ----- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Full  | Public API; side effects, I/O, concurrency, security or money paths; non-obvious algorithms; anything costly to misuse | Summary, purpose, value, impact, why it exists, arguments, returns, errors, examples |
| Brief | Simple exported symbols; private symbols with one non-obvious fact                                                     | 1 to 3 lines stating the contract or the reason                                      |
| None  | Self-evident private helpers, trivial accessors, loop variables                                                        | Nothing                                                                              |

Exported symbols get at least Brief where the language's linter expects a comment. A comment that only restates the name (`// GetUser gets a user`) is a defect: replace it or delete it.

## 3. Content of a Full block

- **Summary:** one sentence on what it does, readable alone in IDE hover.
- **Purpose:** the problem it solves.
- **Value:** what callers get that they would otherwise build or get wrong.
- **Impact:** what depends on it, its side effects and cost, and what breaks if it is misused, changed or removed.
- **Why it exists:** why this design over the obvious alternative. If nothing justifies the symbol (no callers, duplicates another), say so in your report, not in the source.
- **Arguments:** for each, the meaning, units, valid range, nil/zero/empty behavior, ownership and mutation. Never just repeat the type.
- **Returns and errors:** guarantees, the meaning of zero values, which errors occur and which are retryable.
- **Constraints:** concurrency safety, ordering, idempotency, cancellation, complexity, only where relevant.
- **Examples:** 1 to 3. Start with the common call; add an edge or failure case only if it teaches something new. Use real signatures and realistic values.

For types and structs, explain the role and lifecycle, whether the zero value is usable, and invariants across fields. Document fields that carry units, defaults or constraints. For constants and variables, say why this value and what changing it affects. For a group, document the group once and add member notes only where they differ.

Put purpose, value and impact in the file or package header once; a symbol repeats them only when its answer differs. Use one sentence per label.

## 4. Upgrading existing docs

- Keep accurate facts, especially warnings, links, ticket IDs and historical rationale.
- Where a comment contradicts the code, check which is wrong. Correct obvious drift; if the code looks wrong, leave the code and flag it.
- Preserve machine-read comments exactly: `//go:build`, `//go:embed`, `//go:generate`, `//nolint`, cgo preambles, `+kubebuilder` markers, swagger annotations, `@ts-expect-error`, `eslint-disable`, `# type:`, license headers and generated-file notices.
- Some doc comments are output: Kubernetes CRD descriptions, OpenAPI specs, CLI help, GraphQL schemas. Write those for the end user and say that regeneration is needed.
- Do not edit generated files. Point to the generator input.

## 5. Language conventions

Follow the repository's existing style first, then:

- **Go:** godoc comments beginning with the symbol name. Arguments go in prose or a list, since there are no param tags. Indent code blocks. Prefer `Example` functions in `_test.go` when asked to add files, because they are compiled.
- **TypeScript/JavaScript:** TSDoc `/** */` with `@param`, `@returns`, `@throws`, `@example`, `@deprecated`. Do not restate TypeScript types in braces; JavaScript does need JSDoc types.
- **Python:** docstrings in the project's style (Google if none), with doctest-style examples.
- **Rust:** `///` and `//!` with `# Errors`, `# Panics`, `# Safety`, `# Examples`.

## 6. Calibration example (Go, Full tier)

```go
// Backoff returns how long to wait before retry number attempt.
//
// Purpose: spreads retries so callers that failed together do not retry together.
//
// Value: callers get a capped, jittered policy without overflow handling.
//
// Impact: each wait is at most max. Removing the jitter would let callers
// retry in lockstep against a recovering dependency.
//
// Why it exists: exponential delay alone keeps callers synchronized.
//
// Arguments:
//   - attempt: zero-based retry count; negative behaves as 0.
//   - base: delay ceiling for attempt 0; base <= 0 yields no delay.
//   - max: upper bound on the ceiling; max <= 0 yields no delay.
//
// Returns a random duration in [0, min(base*2^attempt, max)].
// Safe for concurrent use.
//
// Examples:
//
// time.Sleep(Backoff(0, 100*time.Millisecond, 5*time.Second))  // up to 100ms
// time.Sleep(Backoff(20, 100*time.Millisecond, 5*time.Second)) // capped at 5s
func Backoff(attempt int, base, max time.Duration) time.Duration {
```

Brief tier, where one fact matters:

```ts
/** Kept below the proxy's 60s idle timeout so we close first and can retry. */
const REQUEST_TIMEOUT_MS = 55_000;
```

## 7. Verify

- Read the diff: only comments and docstrings changed, and no directive moved or vanished.
- Run the formatter, linter and type check or build that the project already uses.
- Run examples where the toolchain allows (`go test -run Example`, `python -m doctest`, `cargo test --doc`). Otherwise check each against the signature and say they were not executed.

## 8. Report

Briefly state: what was documented, what was deliberately skipped, stale comments corrected, suspected bugs or dead code, open "why" questions, and what was not verified.
