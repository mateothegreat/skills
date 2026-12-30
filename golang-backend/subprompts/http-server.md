# Sub-prompt: HTTP server

Build the process entrypoint: the Echo router with its global middleware, the startup and shutdown sequence, and `main.go`. After this sub-prompt the service starts, answers the health probes, and stops cleanly. Later sub-prompts register their routers here.

## Options

| Option                    | Source                                                             |
| ------------------------- | ------------------------------------------------------------------ |
| Port                      | `port` from the configuration; an argument to `Start` overrides it |
| CORS origins              | `cors.allowedOrigins` from the configuration                       |
| Storage directory step    | Included when `{{APP_SPEC}}` has `attachments`                     |
| API title and description | `{{API_TITLE}}`, `{{API_DESCRIPTION}}`, `{{HTTP_PORT}}`            |

## Needs

`service-core`, `database`, `observability`, `sessions-auth`, `rbac`.

## Read first

In `requirements.md`: "Echo", "Processes", "Startup sequence", "Request pipeline", "Routing", "OpenAPI document", "Logging".

## Files you own

- `rest/http/echo.go`, `rest/http/echo_test.go`
- `rest/server/server.go`
- `rest/main.go`

## Functionality

**Package `http`** (directory `rest/http`; importers give it an alias)

```go
func NewEcho() *echo.Echo
```

- Add the global middleware in this order: `monitoring.OtelMiddleware`, then CORS.
- CORS allows the configured origins, the methods GET, POST, PUT, PATCH, DELETE, OPTIONS, and the headers `Origin`, `X-Requested-With`, `Content-Type`, `Accept`, `Authorization`. It does not allow credentials.
- Call `monitoring.HealthRouter(e)`.
- Leave one clearly marked block for router registration. Each later sub-prompt adds exactly one line there, for example `users.Router(e)`. Keep the block sorted in the order the lines arrive.

**Package `server`**

```go
func Start(port int)                                 // blocks until SIGINT or SIGTERM
func StartContext(ctx context.Context, port int)     // same stack, until ctx is canceled
```

- `Start` creates a context with `signal.NotifyContext` for `os.Interrupt` and `syscall.SIGTERM` and calls `StartContext`.
- `StartContext` runs the eight steps under "Startup sequence" in order.
- Register the console logger with the level `TRACE` and the text format, only when no console logger is registered.
- Serve with `echo.StartConfig{Address: ":<port>"}.Start(ctx, e)`.
- After the server returns: call the tracer shutdown function with a fresh context that has a timeout, then `database.Disconnect()`. Run both even when the server returned an error.
- A server error other than a normal shutdown is `multilog.Fatal` with the group `server`.
- Write an `Info` log with the port before serving and an `Info` log after shutdown.

**`main.go`**

- Calls `server.Start(0)`.
- Carries the general OpenAPI annotations: `@title {{API_TITLE}}`, `@version 1.0`, `@description {{API_DESCRIPTION}}`, `@host localhost:{{HTTP_PORT}}`, `@BasePath /`, and the security definition `BearerAuth` (API key in the header `Authorization`, described as `Bearer <token>`).

**Tests**

Assign `conf.Config` in the test. Do not read configuration files.

- `NewEcho` serves `/livez` with 200.
- A preflight `OPTIONS` request from an allowed origin receives the `Access-Control-Allow-Origin` header. With explicit origins configured, another origin does not receive it.
- An unknown path responds 404.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest` with the local database running.

- The quality gates pass for the whole module: `go build ./... && go vet ./... && go test ./...`.
- Start the server in the background with `go run .`. Then:
  - `curl -s -o /dev/null -w '%{http_code}' localhost:{{HTTP_PORT}}/livez` prints `200`.
  - `curl -s localhost:{{HTTP_PORT}}/readyz` prints the ok body with `"database":"ok"`.
  - `curl -s -o /dev/null -w '%{http_code}' localhost:{{HTTP_PORT}}/nope` prints `404`.
- Send SIGTERM to the server process. It exits within 15 seconds with the exit code 0, and the log shows the shutdown line.
- Start the server with `DATABASE_URI` pointing to a closed port. It exits with a non-zero code and a fatal log that does not contain the connection string.

## Out of scope

Feature routes, the Swagger route, and the CLI.
