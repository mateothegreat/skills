# Sub-prompt: Users OAuth with Entra ID

Add sign-in with Microsoft Entra ID to the `users` package: the OAuth 2.0 authorization code flow with PKCE, user provisioning by email, and the hand-over of a session token to the front end.

## Options

| Option                               | Source                                                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------ |
| Directory, application, redirect URL | `oauth.entra.tenantId`, `clientId`, `redirectUrl`; all three are needed to enable the flow |
| Client secret                        | `oauth.entra.clientSecret`; empty for a public client                                      |
| Front-end URL                        | `oauth.entra.appLoginUrl`; empty switches to JSON responses                                |
| Role for a new user                  | `rbac.DefaultRole`                                                                         |
| State cookie name                    | `{{PROJECT_NAME}}_entra_state`                                                             |
| Scopes                               | `openid profile email`                                                                     |

## Needs

`users-login`.

## Read first

In `requirements.md`: "Entra ID login", "Sessions and tokens", "Echo", "Layers", "Responses and status codes", "Logging", "Secrets", "OpenAPI annotations".

## Files you own

- `rest/users/entra.go`, `rest/users/entra_test.go`
- Two route lines in `rest/users/main.go`

## Functionality

**Routes**

| Method | Path                          | Auth   | Handler                |
| ------ | ----------------------------- | ------ | ---------------------- |
| GET    | `/users/oauth/entra`          | public | `EntraInitiateHandler` |
| GET    | `/users/oauth/entra/callback` | public | `EntraCallbackHandler` |

**Flow**

- Implement the initiate steps, the callback steps, the failure rule, and the upsert rule exactly as under "Entra ID login".
- State and verifier travel only in the cookie. The service keeps no server-side state for the flow.
- Treat the cookie content as untrusted input: decode it defensively and compare the state with the query parameter.
- Delete the cookie on every exit from the callback, success or failure, so that a verifier cannot be used twice.

**Application functions**

```go
// Exchanges the code for tokens. Returns an error for a transport failure,
// a provider error, or a response without an id_token.
func exchangeEntraCode(ctx context.Context, code, verifier string) (*entraTokenResponse, error)

// Decodes the payload segment of the id_token. Does not verify the signature.
func parseIDTokenClaims(idToken string) (*entraIDTokenClaims, error)

// Finds or creates the user by email and refreshes the names.
func UpsertOAuthUser(email, firstName, lastName, fullName string) (*types.User, error)
```

- The provider base URL `https://login.microsoftonline.com` is a package variable so that a test can point it to a local server.
- The HTTP client for the exchange has a timeout of 15 seconds and uses the request context.
- `UpsertOAuthUser` creates the user and the role link in one transaction. It returns the user with the standard preload.
- The handler issues the token with `sessions.Issue`.

**Logging**

- `Warn`, group `users.entra`: the provider returned an error (fields: the error code and description).
- `Error`, group `users.entra`: the exchange or the upsert failed (field: the error text).
- `Info`, group `users.entra`: a user was provisioned (fields: id, email).
- Never log, and never put in an error: the authorization code, the verifier, the client secret, any token, or the body of the token response.

**Failure reasons**

The reason is a short fixed phrase: the provider's `error` value, `missing state cookie`, `invalid state cookie`, `state mismatch`, `missing code`, `token exchange failed`, `invalid id token`, `id token missing email`, `user provisioning failed`, `session create failed`. URL-encode it in the redirect.

**Tests**

- The PKCE challenge of the verifier `dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk` is `E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM` (RFC 7636, appendix B).
- Initiate without configuration responds 500.
- Initiate with configuration responds 302 to the authorize URL with every required parameter, and sets a cookie that is `HttpOnly`, has the path `/`, and expires in about 10 minutes.
- Callback: a provider error, a missing cookie, a malformed cookie, a state mismatch, and a missing code each redirect to the front-end URL with the matching `error` value and delete the cookie.
- `parseIDTokenClaims` reads a hand-built token and rejects a token without three segments.
- With `TEST_DATABASE_URI` and a local fake token endpoint: a first sign-in creates the user with an empty password and the default role, and redirects with `token` and `return`; the token opens `GET /users/me`. A second sign-in with a changed name updates the stored names and keeps the roles.
- With an empty front-end URL: success responds 200 with `{"token": ...}` and failure responds 401.
- A fake token endpoint that returns malformed JSON produces `token exchange failed`, and the captured log output does not contain the response body.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./users/...`.
- With the server running and the OAuth values empty: `curl -s -o /dev/null -w '%{http_code}' localhost:{{HTTP_PORT}}/users/oauth/entra` prints `500`.

A sign-in against a real Entra directory needs an application registration. Report it as not verified.

## Out of scope

Calls to Microsoft Graph, refresh tokens, group-to-role mapping, other identity providers, and the application registration.
