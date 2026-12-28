# Sub-prompt: Users login

Build the `users` package with password login and the current-user endpoint. This sub-prompt creates the package and its router; the other user sub-prompts add routes to it.

## Options

| Option         | Source                                     |
| -------------- | ------------------------------------------ |
| Token lifetime | Session options; see "Sessions and tokens" |

This feature has no options of its own.

## Needs

`http-server`.

## Read first

In `requirements.md`: "Password login", "Sessions and tokens", "Layers", "Handler order", "Responses and status codes", "Routing", "OpenAPI annotations", "Logging", "Tracing".

## Files you own

- `rest/users/main.go`: package comment, `Router`
- `rest/users/errors.go`: sentinel errors
- `rest/users/login.go`, `rest/users/me.go`
- `rest/users/*_test.go` for these files
- One registration line in `rest/http/echo.go`: `users.Router(e)`
- `rest/go.mod`, `rest/go.sum` (bcrypt)

## Functionality

**Routes**

| Method | Path           | Auth    | Handler        |
| ------ | -------------- | ------- | -------------- |
| POST   | `/users/login` | public  | `LoginHandler` |
| GET    | `/users/me`    | session | `MeHandler`    |

`Router` registers the public route on `e` and creates the group `/users` with `SessionMiddleware`. Later sub-prompts add routes to the same function. Keep `/me` before any `/:id` route.

**Login**

```go
type LoginRequest struct {
    Email    string `json:"email" validate:"required,email"`
    Password string `json:"password" validate:"required"`
}
type LoginResult struct { Token string `json:"token"` }

var ErrInvalidCredentials = errors.New("invalid credentials")
func Login(email, password string) (token string, err error)
```

- `LoginHandler`: bind (400 `invalid body`), validate (400 `validation failed`), call `Login`, respond 200 with `LoginResult`.
- `Login`: load the user by email with the standard user preload. Return `ErrInvalidCredentials` when the user does not exist, when the stored hash is empty, and when `bcrypt.CompareHashAndPassword` fails. Otherwise return `sessions.Issue(user.ID)`.
- `ErrInvalidCredentials` maps to 401 with the plain string `invalid email address or password`. The status and the body are the same for the three causes, so a caller cannot learn which accounts exist.
- Any other error maps to 500 with the message object `could not log in`.
- Start a span `login` from the request context. Set its status to error with the internal cause. On success, add an event with the user id.
- Never log the password or the token.

**Current user**

- `MeHandler` responds 200 with `session.User`. The user carries its roles and permissions, and its password hash is hidden by the model's JSON tag.

**Tests**

- A malformed body responds 400 with the message object. A missing or malformed email responds 400 `validation failed`.
- With `TEST_DATABASE_URI`: an unknown email, a user with an empty hash, and a wrong password each respond 401 with the same body.
- With `TEST_DATABASE_URI`: a correct password responds 200; the token opens `GET /users/me`; the body contains the email and the roles and does not contain the key `password`.
- `GET /users/me` without a token responds 401.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./users/...` and `./http/...`.
- With the server running: `curl -s -X POST localhost:{{HTTP_PORT}}/users/login -H 'Content-Type: application/json' -d '{"email":"nobody@example.com","password":"x"}'` prints `"invalid email address or password"` with the status 401.

## Out of scope

User creation (it belongs to `admin-cli`), user administration, OAuth, logout, and password change.
