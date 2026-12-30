# Sub-prompt: Audit log

Build the `audit` package: the writer of the append-only change history. Endpoints, workflows, and the attachments feature call it after a mutation. It never fails the caller.

## Options

| Option   | Source                                                             |
| -------- | ------------------------------------------------------------------ |
| Subjects | `audit.subjects` in `{{APP_SPEC}}`: the models that own a trail    |
| Children | `audit.children`: a child model writes to the trail of its subject |

## Needs

`http-server`. The `Log` model and the `LogKind` constants come from `types-module`.

## Read first

In `requirements.md`: "Audit log", "GORM and the PostgreSQL driver", "Package dependencies", "Logging".

## Files you own

- `rest/audit/audit.go`
- `rest/audit/audit_test.go`

## Functionality

```go
// Subject names the record that owns the trail.
type Subject struct {
    Type string // table name of the subject model
    ID   string
}

func Created(tx *gorm.DB, s Subject, actor, model string)
func FieldChanged(tx *gorm.DB, s Subject, actor, field, oldValue, newValue string)
func Deleted(tx *gorm.DB, s Subject, actor, model string)
func StatusChanged(tx *gorm.DB, s Subject, actor, field, from, to, description string)

func ChildCreated(tx *gorm.DB, s Subject, actor, child, childID, label string)
func ChildFieldChanged(tx *gorm.DB, s Subject, actor, child, field, newValue string)
func ChildDeleted(tx *gorm.DB, s Subject, actor, child, childID, label string)
```

- Each function writes exactly one `Log` row with the kind, field, old value, new value, and description from the table under "Audit log".
- `tx` is the open transaction of the caller. When it is nil, the function uses `database.DB`.
- When `tx` is not nil, run the insert inside a nested `tx.Transaction(...)`. GORM implements the nested call with a savepoint. Without it, a failed insert makes PostgreSQL abort the caller's whole transaction, and the mutation fails with the audit entry.
- An empty `actor` is stored as `system`.
- The description is cut to 255 characters. Cut on a character boundary, not in the middle of a multi-byte character.
- A failed insert writes an `Error` log with the group `audit` and the fields `subject_type`, `subject_id`, `kind`, `field`, and `error`. The function returns nothing and never panics.
- `StatusChanged` uses the caller's description when it is not empty, otherwise `status changed: <from> -> <to>`.
- `child` is the lower-case child model name. The kind is the matching `LogKind` constant from the `types` module.
- The package holds no state and imports only `database`, `types`, `multilog`, and GORM. A domain package calls it; it never calls a domain package.

**How callers use it**

- A create writes one `Created` entry.
- An update writes one `FieldChanged` entry per field whose value actually changed. The caller compares the values; this package does not.
- A mutation inside a transaction passes the transaction handle, so the entry commits or rolls back with the mutation.
- The subject's preloads include `Logs` and `Logs.Actor`, so a read of the subject returns its trail.

**Tests**

- An empty actor becomes `system`.
- A description of 300 characters is stored with 255. A description with multi-byte characters stays valid UTF-8.
- With `TEST_DATABASE_URI`: each function writes one row whose columns match the table under "Audit log".
- With `TEST_DATABASE_URI`: an entry written through a transaction that rolls back does not exist afterward.
- With `TEST_DATABASE_URI`: inside an open transaction, an audit write that fails (for example, a subject id longer than the column) does not panic, and a later statement in the same transaction still succeeds and commits.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./audit/...`.
- `go list -deps ./audit | grep '{{MODULE_PREFIX}}-rest/'` lists only `audit` and `database`.

## Out of scope

Endpoints that read the trail on its own, retention, and the decision about which actions are audited. Each feature turns its entries on with `audit: true`.
