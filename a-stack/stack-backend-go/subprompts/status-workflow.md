# Sub-prompt: Status workflow

Build the transition endpoint for one workflow: a state machine on one field of one model. The orchestrator runs this sub-prompt once per entry under `workflows`.

## Options

All options come from one entry under `workflows` in `{{APP_SPEC}}`.

| Option                   | Meaning                                                                           |
| ------------------------ | --------------------------------------------------------------------------------- |
| `model`, `field`, `enum` | Where the state lives. The model's `package` is the domain package.               |
| `initial`                | The value a new record receives. `types-module` has built it into the model.      |
| `transitions`            | The allowed next values for each value. `types-module` has built `CanTransition`. |
| `route`                  | Method, exact path, and the permission for `RequirePermission`                    |
| `audit`                  | Write a `STATUS_CHANGED` entry for each transition                                |

## Needs

`http-server`. `audit-log` when `audit` is true. The `get` endpoint of the model, when one exists; otherwise this sub-prompt creates the package.

## Read first

In `requirements.md`: "Status workflow", "GORM and the PostgreSQL driver", "Layers", "Handler order", "Responses and status codes", "OpenAPI annotations", and "Audit log" when `audit` is true.

## Files you own

- `rest/<package>/status.go` and its test file. When the model is not the primary model of the package, name them `<model>_status.go`.
- One route line in `rest/<package>/main.go`
- `ErrInvalidTransition` and, when missing, `Err<Model>NotFound` in `rest/<package>/errors.go`

## Functionality

**Request**

```go
type ChangeStatusRequest struct {
    Status      types.<Enum> `json:"status" validate:"required"`
    Description string       `json:"description" validate:"max=255"`
}
```

**Handler** (`ChangeStatusHandler`)

1. Bind the body: 400 message object `invalid body`.
2. Run the validator: 400 message object `validation failed`.
3. Check `Status.Valid()`: 400 plain string `invalid status value`.
4. Read the session. The actor is the session user id.
5. Call `ChangeStatus`.
6. Map `Err<Model>NotFound` to 404 `<model> not found`, and `ErrInvalidTransition` to 409 with the error text. Send any other error through `util.HandleException` with 500 and `could not change status`.
7. Respond 200 with the record.

**Application function**

```go
var ErrInvalidTransition = errors.New("invalid status transition")
func ChangeStatus(id string, to types.<Enum>, description, actor string) (*types.<Model>, error)
```

- Implement the five steps under "Status workflow" in one transaction.
- Load the record with `Clauses(clause.Locking{Strength: "UPDATE"})` inside the transaction. The lock makes the check and the update one unit, so two concurrent requests cannot both pass the check.
- The wrapped error text is `invalid status transition: <from> -> <to>`.
- With `audit`, call `audit.StatusChanged` with the transaction handle. The subject follows the same rule as for resource endpoints.
- After the commit, write a `Debug` log with the record id, `from`, and `to`.
- The function does not check permissions and does not take the Echo context.

**Tests**

- No token: 401. A user without the permission: 403.
- A malformed body: 400. An unknown value: 400 `invalid status value`. A description longer than 255 characters: 400.
- With `TEST_DATABASE_URI`: for every pair in `transitions`, the transition responds 200 and the stored value changes.
- With `TEST_DATABASE_URI`: a transition to the current value responds 200 and writes no audit entry.
- With `TEST_DATABASE_URI`: a pair that is not in `transitions` responds 409 with `invalid status transition: <from> -> <to>`, and the stored value does not change. Test at least one final value.
- With `TEST_DATABASE_URI`: an unknown id responds 404.
- With `TEST_DATABASE_URI` and `audit`: one `STATUS_CHANGED` entry per transition, with the old value, the new value, the actor, and the caller's description or the default text.
- With `TEST_DATABASE_URI`: two concurrent calls that request different allowed transitions from the same value end with exactly one success and one `ErrInvalidTransition`, unless the second transition is also allowed from the new value.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./<package>/...`.
- With the server running: a request to the route without a token prints the status `401`.

## Out of scope

Changes to the transition map (they belong to `types-module`), side effects of a transition such as notifications, and automatic transitions.
