# Sub-prompt: Resource endpoint

Build one REST endpoint for one model: the route, the handler, the application function, and their tests. The orchestrator runs this sub-prompt once per entry under `endpoints`. It also runs alone to add an endpoint to a finished build.

## Options

All options come from one entry under `endpoints` in `{{APP_SPEC}}`, and from the model the entry names.

| Option      | Meaning                                                                        |
| ----------- | ------------------------------------------------------------------------------ |
| `model`     | The model the endpoint serves. Its `package` is the domain package.            |
| `action`    | `create`, `get`, `search`, `update`, or `delete`                               |
| `route`     | Method, exact path, and the permission for `RequirePermission`, or `none`      |
| `public`    | `true` skips `SessionMiddleware`                                               |
| `parent`    | The record is a child of another model, addressed as `/<parents>/:id/...`      |
| `input`     | Fields of the request struct with their `validate` tags                        |
| `set_owner` | On `create`, the owner field takes the session user id                         |
| `ownership` | On `update` and `delete`, the caller must own the record or hold a bypass role |
| `search`    | Columns, sort column, default direction, default and maximum page size         |
| `audit`     | Write audit entries for this action                                            |

## Needs

`http-server`. `audit-log` when `audit` is true. The `get` endpoint of the same model, when the action is `update` or `delete` and the model has one.

## Read first

In `requirements.md`: "Resource endpoints", "Search" or "Partial update" as the action needs, "Layers", "Handler order", "Responses and status codes", "Routing", "Queries", "OpenAPI annotations", "Logging", and "Audit log" when `audit` is true.

## Files you own

- `rest/<package>/main.go`: create it with the package comment and `Router` when the package is new; otherwise add one route line
- `rest/<package>/errors.go`: add the sentinel errors this endpoint needs
- The action file and its test file, named by the rule under "Resource endpoints"
- One registration line in `rest/http/echo.go`, only when the package is new

## Functionality

**Router**

- A new package gets `Router(e *echo.Echo)` with two groups on the empty prefix: one with `SessionMiddleware` and one public. Add the route to the group that `public` selects.
- Pass `rbac.RequirePermission(<constant>)` as route middleware when the entry names a permission.
- Keep static segments before parameter segments of the same depth. Do not reorder the routes that other instances added.

**Handler**

Build the handler in the order under "Handler order". Include only the steps that the entry needs:

1. Read the session, when the action needs the user id (`set_owner`, `ownership`, or `audit`).
2. For `update` and `delete` with `ownership`: load the stored record through the application `Get` function, then check that the owner field equals the session user id or that `rbac.HasAnyRole` holds for a bypass role.
3. Bind the body, for `create` and `update`.
4. Run `util.GetValidator().Struct`.
5. Check each enum field with `Valid()`.
6. Call the application function.
7. Map each sentinel error to its response. Send every other error through `util.HandleException` with the status 500 and a short stable message.

**Application function**

- `create`: with `parent`, check that the parent exists and set the foreign key. Insert the record. Return the inserted record.
- `get`: load by id with the model's `preloads`. Return `Err<Model>NotFound` when no row matches.
- `search`: implement "Search" with the entry's `search` options.
- `update`: implement "Partial update" over the entry's `input` fields. Return the reloaded record.
- `delete`: load the record, then delete the row. Return `Err<Model>NotFound` when no row matches.
- The function takes the actor as a plain string when `audit` is true. It never takes the Echo context.
- Inside the function, translate `gorm.ErrRecordNotFound` to the sentinel error. Wrap every other error with the operation name.

**Audit**, when `audit` is true

- The subject is the model itself when it is listed under `audit.subjects`. It is the parent when the model is listed under `audit.children`.
- `create` writes `Created` or `ChildCreated`. `update` writes one `FieldChanged` or `ChildFieldChanged` per changed field. `delete` writes `Deleted` or `ChildDeleted`.
- Call the `audit` package after the mutation succeeds.

**Messages**

| Case                   | Response                                                           |
| ---------------------- | ------------------------------------------------------------------ |
| Bind fails             | 400 message object `invalid body`                                  |
| Validator fails        | 400 message object `validation failed`                             |
| Enum value not allowed | 400 plain string `invalid <field> value`                           |
| Ownership rule fails   | 403 plain string `only the <model> owner or a <role> can <action>` |
| Record not found       | 404 plain string `<model> not found`                               |
| Parent not found       | 404 plain string `<parent> not found`                              |
| Unexpected error       | 500 message object `could not <action> <model>`                    |

Use the lower-case model name in each message.

**Annotations and logs**

- Add the swag comment block to the handler, with one `@Failure` line per status the handler can return.
- Write a `Debug` log with the package name as the group after each successful `create`, `update`, and `delete`, and after each `search`.

**Tests**

Write handler tests with `httptest` against a router built by `Router`. A test that needs a session creates a user with the right role and sends a real token from `sessions.Issue`. Cover each case that applies to the action:

- No token: 401. A user without the permission: 403 with the permission name.
- Success: the status and the body.
- Each row of the messages table that the endpoint can produce.
- `create` with `set_owner`: the stored owner is the session user.
- `update`: a body that changes nothing performs no write and returns 200; a body that changes two fields writes both; with `audit`, exactly one entry exists per changed field.
- `update` and `delete` with `ownership`: the owner succeeds, a user with a bypass role succeeds, another user receives 403.
- `search`: a match in a different letter case; no match returns `[]`; the size fallback; the sort direction.
- `delete`: a second delete of the same id responds 404.

Tests that touch the database skip without `TEST_DATABASE_URI` and remove their rows.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./<package>/...` and `./http/...`.
- With the server running: a request to the route without a token prints the status `401` (or the success status for a public route).
- `go doc ./<package>` lists the handler, the application function, and the sentinel errors, each with a doc comment.

## Out of scope

Status transitions (see `status-workflow`), file uploads (see `file-attachments`), and any change to the model. A model change belongs to `types-module`.
