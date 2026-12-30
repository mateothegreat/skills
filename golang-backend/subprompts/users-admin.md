# Sub-prompt: Users administration

Add the user administration endpoints to the `users` package: search users, read one user, and replace a user's roles.

## Options

| Option              | Source                                       |
| ------------------- | -------------------------------------------- |
| Required permission | `rbac.UserAdminPermission`                   |
| Page size           | Default 100, maximum 500, as named constants |
| Valid role names    | `rbac.GetRoles()`                            |

## Needs

`users-login`.

## Read first

In `requirements.md`: "User administration", "Search", "Layers", "Handler order", "Responses and status codes", "Routing", "Queries", "OpenAPI annotations".

## Files you own

- `rest/users/search.go`, `rest/users/get.go`, `rest/users/roles.go`
- `rest/users/*_test.go` for these files
- Three route lines in `rest/users/main.go`, and `ErrUserNotFound` in `rest/users/errors.go`

## Functionality

**Routes**

All three are in the session group and carry `rbac.RequirePermission(rbac.UserAdminPermission)` as route middleware.

| Method | Path               | Handler           | Application function                                               |
| ------ | ------------------ | ----------------- | ------------------------------------------------------------------ |
| GET    | `/users`           | `SearchHandler`   | `Search(params SearchParams) ([]types.User, error)`                |
| GET    | `/users/:id`       | `GetHandler`      | `Get(id string) (*types.User, error)`                              |
| PUT    | `/users/:id/roles` | `SetRolesHandler` | `SetRoles(userID string, roleNames []string) (*types.User, error)` |

Register `/users/me` before `/users/:id`.

**Search**

- Apply "Search" with the columns `email`, `first_name`, `last_name`, `full_name`, the sort column `email`, and the default direction ascending.
- Every returned user has the standard user preload.
- A query failure responds 500 with the message object `could not search users`.

**Get**

- `Get` returns `ErrUserNotFound` when no row matches. The handler maps it to 404 with the plain string `user not found`.
- Another failure responds 500 with the message object `could not load user`.

**Replace roles**

```go
type SetRolesRequest struct {
    Roles []string `json:"roles" validate:"required,dive,required"`
}
```

- Handler: bind (400 `invalid body`), validate (400 `validation failed`), then check each name against `rbac.GetRoles()`. An unknown name responds 400 with the message object `unknown role: <name>`.
- `SetRoles`: load the user (`ErrUserNotFound`). Resolve every role row before any write. In one transaction, delete all `UserRole` rows of the user and insert one per role. Reload the user with the standard preload and return it.
- The caller sends the complete set. An empty array revokes every role. A body without the `roles` key fails validation.
- Write an `Info` log with the group `users`, the message `roles replaced`, and the fields `user_id` and `roles`.
- A failure responds 500 with the message object `could not update roles`.

**Tests**

- Each route without a token responds 401. Each route with a user who lacks the permission responds 403 with the permission name in the body.
- With `TEST_DATABASE_URI`: search finds a user by part of the email in a different letter case; `size=0`, `size=abc`, and `size=9999` fall back to the default; `sort=desc` reverses the order; a search with no match returns `[]`.
- With `TEST_DATABASE_URI`: get returns the user with roles; an unknown id responds 404.
- With `TEST_DATABASE_URI`: replace roles with a new set, with an empty array, with an unknown role (400, and the stored roles do not change), without the `roles` key (400), and for an unknown user (404).

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./users/...`.
- With the server running: `curl -s -o /dev/null -w '%{http_code}' localhost:{{HTTP_PORT}}/users` prints `401`.

## Out of scope

Creating and deleting users, password reset, and profile editing.
