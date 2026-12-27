# Sub-prompt: Sessions and authentication

Build the `sessions` package and the session middleware. Together they issue a signed token for a user and turn a token on a request back into a loaded session.

## Options

| Option         | Source                                                   |
| -------------- | -------------------------------------------------------- |
| Token lifetime | `session.duration` from the configuration, in hours      |
| Key pair       | `conf.PasetoKeys`                                        |
| Token sources  | `Authorization` header, then the `token` query parameter |

## Needs

`service-core`, `database`, `observability`.

## Read first

In `requirements.md`: "PASETO tokens", "Echo", "Request pipeline", "Sessions and tokens", "Responses and status codes", "Tracing", "Logging".

## Files you own

- `rest/sessions/session.go`, `rest/sessions/session_test.go`
- `rest/middleware/auth.go`, `rest/middleware/auth_test.go`
- `rest/go.mod`, `rest/go.sum` (the token library)

## Functionality

**Package** `sessions`

```go
func NewSession(userID string) (*types.Session, error)    // inserts a Session row
func HydrateSession(id string) (*types.Session, error)    // loads the row with User and User.Roles.Role.Permissions
func Issue(userID string) (token string, err error)       // NewSession, then sign
```

- `Issue` signs `types.Session{ID: session.ID}` with the secret key. The expiry is now plus the configured lifetime. The token carries the session id and nothing else about the user.
- `Issue` is the only function in the service that signs a token.
- Each function returns a wrapped error. `HydrateSession` returns an error when the row does not exist.

**Package** `middleware`

```go
func SessionMiddleware() echo.MiddlewareFunc
```

- Implement the four verify steps under "Sessions and tokens".
- Every failure returns `echo.NewHTTPError(http.StatusUnauthorized, "invalid or expired session")`. The text is the same for a missing token, a malformed token, an expired token, a bad signature, and an unknown session.
- On success, call `c.Set("session", session)` and then `next`. Handlers read it with `c.Get("session").(*types.Session)`.
- This middleware is the only place in the service that parses a token.

**Tracing**

- Start a span `session middleware` from the request context, with the child spans `parse token` and `hydrate session`.
- Add an event that says where the token was found (header or query).
- On success, set the attributes `user` (user id) and `email`. On failure, set the span status to error with the internal reason.
- Never put the token, or any part of it, in a span, a log, or an error.

**Tests**

Generate a key pair inside the test and assign `conf.PasetoKeys` and `conf.Config`. Do not read configuration files.

- No token responds 401 with the body `{"message":"invalid or expired session"}`.
- A malformed token, a token signed with another key, and an expired token each respond 401 with the same body.
- With `TEST_DATABASE_URI`: `Issue` creates one session row; the token passes the middleware from the header and from the query parameter; the handler receives a session whose user has roles and permissions loaded.
- With `TEST_DATABASE_URI`: a valid token for a session id that is not in the database responds 401 with the same body.
- The decoded token payload contains the session id and no email.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./sessions/...` and `./middleware/...`.
- `grep -rn 'PasetoParse' --include='*.go' . | grep -v _test.go` lists only `middleware/auth.go`.
- `grep -rn 'PasetoSign' --include='*.go' . | grep -v _test.go` lists only `sessions/session.go`.

## Out of scope

Login endpoints, permission checks, and session revocation.
