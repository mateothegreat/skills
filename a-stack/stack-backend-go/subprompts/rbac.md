# Sub-prompt: Role-based access control

Build the `rbac` package: the role and permission constants, the idempotent seeding of roles, and the checks that handlers and routes use.

## Options

| Option                         | Source                         |
| ------------------------------ | ------------------------------ |
| Roles and their permissions    | `rbac.roles` in `{{APP_SPEC}}` |
| Default role                   | `rbac.default_role`            |
| Super role                     | `rbac.super_role`; optional    |
| User administration permission | `rbac.user_admin_permission`   |

## Needs

`database`.

## Read first

In `requirements.md`: "Role-based access control", "Built-in models", "Request pipeline", "Responses and status codes", "Logging".

## Files you own

- `rest/rbac/main.go`: types, constants, `GetRoles`, `GetPermissions`
- `rest/rbac/permissions.go`: the checks and the middleware
- `rest/rbac/ensure.go`: seeding
- `rest/rbac/*_test.go`

## Functionality

```go
type RoleType string

func GetRoles() []string                       // role names in specification order
func GetPermissions(role string) []string      // nil for an unknown role

func EnsureDefaultRoles() error

func UserMissingPermissions(user *types.User, permissions ...string) []string
func HasPermission(c *echo.Context, permissions ...string) []string   // the missing permissions
func HasAnyRole(c *echo.Context, roles ...RoleType) bool
func RequirePermission(permissions ...string) echo.MiddlewareFunc
```

**Constants**

- One `RoleType` constant per role, named `Role<Name>`.
- One string constant per permission. The name is the permission in camel case: `<resource>.<action>` becomes `<Resource><Action>`.
- `DefaultRole`, `SuperRole` (empty when the specification has none), and `UserAdminPermission`.
- No other package writes a role name or a permission name as a string literal. They import these constants.

**Behavior**

- Implement each function as described under "Role-based access control".
- `EnsureDefaultRoles` may run at every start. It creates what is missing and repairs a role whose permission set differs from the specification. It does not delete roles or permissions that are not in the specification.
- `RequirePermission` reads the session that `SessionMiddleware` stored. With a `SuperRole`, a user who holds it passes without a permission check. A request without a session is treated as missing every permission.
- The 403 body is the plain JSON string `"<missing names joined by ', '> permissions required"`. The `Debug` log has the group `rbac` and the fields `missing` and `path`.

**Tests**

- `GetRoles` and `GetPermissions` return exactly the specification. An unknown role returns nil.
- `UserMissingPermissions`: a user with no role, one role, and two roles whose permissions overlap.
- `RequirePermission` with a session placed in the context by the test: a permitted user reaches the handler; a user without the permission receives 403 and the exact body; a request without a session receives 403; with a super role, its holder passes for any permission.
- With `TEST_DATABASE_URI`: `EnsureDefaultRoles` run twice leaves one row per role and per permission; after a test removes one permission from a role, a further run restores it.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./rbac/...`.
- Every permission string in `{{APP_SPEC}}` appears exactly once as a constant in `rbac/main.go`.

## Out of scope

Ownership rules (they belong to each endpoint), user creation, and role assignment endpoints.
