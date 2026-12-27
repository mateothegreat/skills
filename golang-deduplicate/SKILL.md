---
name: golang-deduplicate
description: Audit an entire Go (golang) codebase for duplicated functionality, consolidate it into a shared package (internal/, shared/, or the repo's equivalent), and refactor all callers to import from it without changing behavior. Use whenever the user is working in Go and asks to deduplicate, DRY up, consolidate, or centralize code, find copy-pasted or reimplemented helpers, extract common utilities, or clean up "the same logic in multiple places", even if they don't say "duplicate".
---

# Deduplicate a Go codebase

Goal: one implementation per piece of _knowledge_, with identical observable behavior.
Code that merely looks alike but changes for different reasons stays separate, because
a wrong merge couples modules and is harder to undo than a duplicate.

Run all phases without pausing for approval, except for items marked **ask**.
If the user asked for a report or audit only, stop after phase 3.

## 1. Preflight

- Require a clean git tree (**ask** if dirty). Work on a new branch.
- Map the repo: every `go.mod` and `go.work`, `cmd/` binaries, `internal/` trees,
  existing shared packages, build tags, `go:generate` directives, import
  restrictions (depguard), CLAUDE.md/CONTRIBUTING conventions.
- Baseline, per module, recording every existing failure:
  `go build ./... && go vet ./... && go test -race ./...`, plus `staticcheck` or
  `golangci-lint` if configured. Repeat with `-tags` for tagged files.

## 2. Detect

```bash
go run <skill-dir>/scripts/scan.go [-similarity <threshold: 0-1>] [-tests] [-out DIR] <repo>
```

Needs Go 1.21+. It writes `clusters.json` (exact, renamed and near functions,
repeated names, identical structs, parse errors) and `inventory.tsv` (every
function signature) to `/tmp/dedupe`. It skips vendor, testdata and generated files.

The scanner is syntactic and cannot see reimplementations. Also:

- Read the inventory grouped by intent and by signature shape: retry/backoff,
  pointer and slice/map helpers, env/config loading, HTTP/DB client setup,
  middleware, JSON responses, pagination, validation, error mapping, logging.
- Search for primitives: `time.Sleep`, `os.Getenv`, `http.Client{`, `regexp.MustCompile`,
  `json.NewEncoder`, `sql.Open`.
- Check duplicated interfaces, constants, sentinel errors and SQL.
- Check for code that `slices`, `maps`, `cmp`, `errors.Join`, `context`, `log/slog`
  or an existing dependency already covers at the module's `go` version.

For large repos, give subagents (if available) one intent category or package tree
each. Subagents report candidates only; a single agent does the edits.

## 3. Verify and classify

Read every candidate's full body **and call sites**. Compare inputs, outputs, errors,
side effects, async behavior, ordering, nulls/empties, rounding, time zone, locale,
logging, and captured module state.

| Verdict      | Criteria                                                                | Action                                         |
| ------------ | ----------------------------------------------------------------------- | ---------------------------------------------- |
| Merge        | Same behavior                                                           | Consolidate                                    |
| Parameterize | Differences are few, intentional, and expressible as clear arguments    | Consolidate, preserving each caller's behavior |
| Divergent    | Differences look like bugs or unclear drift                             | **ask**: which behavior is correct             |
| Keep         | Coincidental similarity, separate domains, or needs mode flags to unify | Leave, record why                              |

**ask** also before touching: auth, crypto, billing/money math, public or published
APIs, or anything that crosses separately deployed or separately owned units.
Ask these in one batch, and carry on with the rest meanwhile.

Rank by (copies x size x drift risk) / blast radius. Write the plan: cluster,
locations, verdict, destination, callers, tests.

## 4. Choose the destination

1. Extend an existing package if one owns the concept.
2. Otherwise use `internal/<purpose>` (`internal/retry`, `internal/httpx`) at the
   lowest directory that is a parent of all callers. Use `shared/` only if the repo
   already does or the user requires it, with purpose-named subpackages.
3. No catch-all `util`, `common` or `shared` package: it attracts unrelated code
   and dependencies, and causes import cycles.
4. Code used within one package stays there, unexported.
5. The new package is a leaf: it must not import its callers. Confirm with
   `go list -deps` if unsure.
6. Across modules, `internal/` is visible only under its parent path. A new module
   or a public `pkg/` affects versioning, `replace`/`go.work`, Docker build contexts
   and CI: **ask**.
7. Define interfaces where they are consumed. Do not move them to a shared package
   just because two look alike.

## 5. Refactor, one cluster per commit

1. Write table-driven characterization tests against the _existing_ copies, covering
   the differences found in phase 3. Run them against every copy.
2. Create the shared implementation from the most correct copy. Add no features.
3. Point the tests at it.
4. Update callers. Use `gopls rename` for symbol renames, then `goimports`/`gofmt`.
5. Delete the old copies. For an exported API with outside users, leave a
   deprecated forwarding function or type alias (`type T = shared.T`).
6. Build, vet, test with `-race`, lint. Compare with the baseline. If a new failure
   cannot be fixed without altering behavior, revert the commit and report it.

Never weaken or delete a test to get a pass.

### Go traps to check before each merge

- **Errors:** keep sentinel identity and `%w` chains so `errors.Is`/`As` still match.
  Keep messages that are logged, matched or returned to clients.
- **Context:** do not replace a caller's `ctx` with `context.Background()` or drop
  cancellation and deadlines.
- **State:** moving package vars, `init()`, `sync.Once`, pools or clients can merge
  state that was separate, or change initialization order.
- **Nil and empty:** nil vs empty slice or map changes JSON output. Watch typed-nil
  interfaces.
- **Types:** use generics only when the logic is identical across types; no `any`
  or reflection just to force a merge. Moving a type changes `%T`, `reflect` names,
  `gob` registration and possibly swagger output.
- **Test seams:** package-level func vars stubbed by tests must remain stubbable.
- **Call site effects:** `recover()` only works when called directly by a deferred
  function; wrappers also change `runtime.Caller` and logged source locations.
- **Build variants:** apply changes across `_linux.go`, `_windows.go` and tagged files.

## 6. Verify and report

- Rerun the scan and searches, then `go mod tidy` and check the diff. Old symbol names and paths should have no stray
  references.
- Run the full baseline again, and build each affected deployable.

Report concisely:

- Consolidated: cluster, new location, copies removed, call sites updated
- Kept or deferred: with the reason
- Behavior questions and possible bugs found
- Verification: commands run, before/after results, and what was not verified
- Net lines changed
