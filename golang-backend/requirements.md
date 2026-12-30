---
name: svelte-library
description: Generate a complete Svelte library repository from an application specification. Use when the user asks to build, scaffold, or generate a new Svelte library.
---

# Requirements

## Scope

The build produces a Go REST API with these capabilities. The core is always built. A feature is built when the user selects it in `{{FEATURES}}` or when its section exists in the application specification.

| Capability                | Built when                  | Summary                                                                        |
| ------------------------- | --------------------------- | ------------------------------------------------------------------------------ |
| Workspace                 | always                      | One `go.work` workspace with three modules: `config`, `types`, `rest`          |
| Configuration             | always                      | Layered YAML files with environment overrides and required-property validation |
| Models                    | always                      | GORM models with string identifiers, enums, and hooks                          |
| Database                  | always                      | One PostgreSQL handle, schema migration at startup, liveness ping              |
| Observability             | always                      | OpenTelemetry tracing and health probes                                        |
| Sessions                  | always                      | Database sessions named by signed PASETO tokens                                |
| Role-based access control | always                      | Static roles and permissions, seeding, route checks                            |
| HTTP server               | always                      | Echo router, CORS, graceful shutdown                                           |
| Password login            | always                      | Email and password sign-in, current-user endpoint                              |
| Administration CLI        | always                      | Creates users; reuses the application functions                                |
| User administration       | feature `user-admin`        | List users, read a user, replace a user's roles                                |
| Entra ID login            | feature `oauth-entra`       | OAuth 2.0 authorization code with PKCE                                         |
| OpenAPI document          | feature `openapi`           | Generated specification and Swagger UI                                         |
| Container and deployment  | feature `deploy`            | Image, Kubernetes manifests, build workflow                                    |
| TypeScript types          | feature `ts-types`          | Types generated from the models                                                |
| Resource endpoints        | specification `endpoints`   | Create, get, search, update, and delete endpoints for any model                |
| Status workflow           | specification `workflows`   | A state machine on a model field with a transition endpoint                    |
| Audit log                 | specification `audit`       | Append-only change history for selected models                                 |
| File attachments          | specification `attachments` | Multipart upload, local storage, download, delete                              |

## Technology stack

Pin these versions. If `go mod download` cannot fetch a module, stop and report it. Do not substitute a different library.

| Concern               | Package or tool                                                                             | Version                            |
| --------------------- | ------------------------------------------------------------------------------------------- | ---------------------------------- |
| Language              | Go                                                                                          | `{{GO_VERSION}}`                   |
| HTTP router and CORS  | `github.com/labstack/echo/v5`                                                               | v5.3.1                             |
| ORM                   | `gorm.io/gorm`                                                                              | v1.31.2                            |
| Database driver       | `gorm.io/driver/postgres`                                                                   | v1.6.3                             |
| Database              | PostgreSQL                                                                                  | 18                                 |
| Identifiers           | `github.com/lucsky/cuid`                                                                    | v1.2.1                             |
| Session tokens        | `github.com/mateothegreat/go-jwt-paseto`                                                    | v0.0.0-20260503175317-6d4f4aa2507d |
| Password hashing      | `golang.org/x/crypto/bcrypt`                                                                | v0.57.0                            |
| Validation            | `github.com/go-playground/validator/v10`                                                    | v10.30.5                           |
| Logging               | `github.com/mateothegreat/multilog`                                                         | v0.0.0-20260904202426-da8cec72a243 |
| Environment overrides | `github.com/ilyakaznacheev/cleanenv`                                                        | v1.5.0                             |
| YAML                  | `gopkg.in/yaml.v3`                                                                          | v3.0.1                             |
| Tracing               | `go.opentelemetry.io/otel` with `sdk`, `trace`, `exporters/otlp/otlptrace/otlptracehttp`    | v1.46.0                            |
| CLI                   | `github.com/spf13/cobra`                                                                    | v1.10.2                            |
| OpenAPI generator     | `github.com/swaggo/swag`                                                                    | v1.16.6                            |
| Swagger UI            | `github.com/swaggo/http-swagger/v2`                                                         | v2.0.2                             |
| Tests                 | Go `testing`, `net/http/httptest`, `github.com/stretchr/testify`                            | v1.11.1                            |
| Container             | `golang:1.26-alpine` build stage, `gcr.io/distroless/static-debian12:nonroot` runtime stage |                                    |
| Development reload    | `entr`                                                                                      |                                    |
| TypeScript types      | `github.com/gzuidhof/tygo`                                                                  | latest                             |

## Package reference

Each entry lists the functionality the build uses and the options the package offers. Confirm a signature in the module source under `$(go env GOMODCACHE)` when in doubt. Do not guess.

### Echo

**Functionality**

- Router with groups: `e.Group(prefix, middleware...)`, `g.GET|POST|PUT|PATCH|DELETE(path, handler, middleware...)`. Route middleware follows the handler.
- Handlers have the signature `func(c *echo.Context) error`. The context is a pointer to a struct. This differs from version 4.
- Input: `c.Param`, `c.QueryParam`, `c.Bind` (JSON, form, query), `c.FormValue`, `c.FormFile`, `c.Cookie`, `c.RealIP`, `c.Request`.
- Output: `c.JSON`, `c.NoContent`, `c.File`, `c.FileFS`, `c.Inline`, `c.Attachment`, `c.Redirect`, `c.SetCookie`, `c.Response().Header()`.
- `c.File(path)`, `c.Inline`, and `c.Attachment` open the file through `e.Filesystem`, which is rooted at the working directory. A path outside that directory responds 404. `c.FileFS(name, os.DirFS(dir))` serves a file from any directory and keeps a `Content-Type` header that the handler set before.
- `e.Router().Routes()` lists the registered routes as `[]echo.RouteInfo` with the fields `Method` and `Path`.
- Request state: `c.Set(key, value)`, `c.Get(key)`, `c.Path()` (the route pattern), `c.SetRequest`.
- `echo.NewHTTPError(code, message)` is rendered by the default error handler as `{"message": "<message>"}`.
- `echo.WrapHandler(h http.Handler)` adapts a standard handler.

**Options**

- `echo.StartConfig{Address, GracefulTimeout, ...}.Start(ctx, e)` serves until `ctx` is canceled, then drains requests. `GracefulTimeout` defaults to 10 seconds.
- `middleware.CORSWithConfig(middleware.CORSConfig{AllowOrigins, AllowMethods, AllowHeaders, AllowCredentials, UnsafeAllowOriginFunc, ...})`. Do not combine `AllowCredentials` with the origin `*`.

### GORM and the PostgreSQL driver

**Functionality**

- `gorm.Open(postgres.Open(uri), &gorm.Config{})`, `db.AutoMigrate(models...)`, `db.DB()` for the underlying pool (`PingContext`, `Close`).
- Queries: `Where`, `Order`, `Limit`, `Select`, `Preload`, and the finishers `First`, `Find`, `Count`, `Create`, `Updates`, `Update`, `Delete`. A query runs only at a finisher.
- `FirstOrCreate`, `Association(name).Replace(values)`, `Transaction(func(tx *gorm.DB) error)`, `Exec`, `Raw(...).Scan`.
- Row locks: `Clauses(clause.Locking{Strength: "UPDATE"})`.
- Hooks: `BeforeCreate(tx *gorm.DB) error`. `gorm.ErrRecordNotFound` marks a missing row.

**Options**

- Field tags: `primaryKey`, `column:<name>`, `type:<sql type>`, `uniqueIndex`, `index`, `not null`, `default:<value>`, `autoCreateTime`, `autoUpdateTime`.
- Relation tags: `foreignKey:<Field>`, `references:<Field>`, `constraint:OnUpdate:CASCADE,OnDelete:CASCADE`, `constraint:-` (no database constraint), `many2many:<join table>`, `polymorphic:<Prefix>` (adds `<Prefix>ID` and `<Prefix>Type`; the type value is the owner's table name).
- Pool settings on `*sql.DB`: `SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`, `SetConnMaxIdleTime`. The build leaves the driver defaults.

### PASETO tokens

**Functionality**

```go
// import paseto "github.com/mateothegreat/go-jwt-paseto"
// Key types come from aidanwoods.dev/go-paseto (PASETO v4.public, Ed25519).
type PasetoKeys struct {
    PrivateKey V4AsymmetricSecretKey
    PublicKey  V4AsymmetricPublicKey
}
func InitializeKeys(privateHex string, publicHex string) (*PasetoKeys, error)
// Sets iat and nbf to now, stores data under the claim "data", sets exp.
func PasetoSign(secretKey V4AsymmetricSecretKey, data any, exp time.Time) string
// Verifies the signature with secretKey.Public(), rejects an expired token,
// and decodes the claim "data" into T.
func PasetoParse[T any](secretKey V4AsymmetricSecretKey, token string) (T, error)
```

**Options**

- The expiry time is the only option of `PasetoSign`.
- Key generation, from `aidanwoods.dev/go-paseto`: `NewV4AsymmetricSecretKey()`, `secret.ExportHex()` (128 hex characters), `secret.Public().ExportHex()` (64 hex characters).

### multilog

**Functionality**

```go
// import "github.com/mateothegreat/multilog"
func Trace|Debug|Info|Warn|Error|Fatal(group string, message string, fields map[string]interface{})
var Loggers map[LogMethod]*CustomLogger
func RegisterLogger(t LogMethod, logger *CustomLogger, with ...Scope) error
func NewConsoleLogger(args *NewConsoleLoggerArgs) *CustomLogger
```

`Fatal` logs and then exits the process. Do not mutate a `fields` map after the call; the logger shares it across goroutines.

**Options**

- `NewConsoleLoggerArgs{Level, Format, FilterDropPatterns}`.
- Levels: `TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`, `FATAL`.
- Formats: `FormatText`, `FormatJSON`.

### validator

**Functionality**

- `validate.Struct(v)` checks the `validate` struct tags and returns an error that lists the failed fields.
- One `*validator.Validate` instance is safe for concurrent use and caches struct metadata. The build shares one instance.

**Options**

- Tags used by the features: `required`, `email`, `max=<n>`, `min=<n>`, `oneof=<a b c>`, `omitempty`, `dive`.
- `required` on a slice fails for a nil slice and passes for an empty slice.

### cleanenv and yaml

**Functionality**

- `yaml.NewDecoder(file).Decode(target)` fills only the keys present in the document. An empty file returns `io.EOF`. Unknown keys are ignored.
- `cleanenv.ReadEnv(target)` applies environment variables to a pointer to a struct.

**Options**

- Struct tags: `yaml:"<key>"`, `env:"<NAME>"`, `env-prefix:"<PREFIX_>"` on a nested struct (prefixes concatenate), `env-default:"<value>"`, `env-separator:","` for slices.
- The `required:"true|false"` tag is read by the `config` module, not by `cleanenv`.

### OpenTelemetry

**Functionality**

- `otel.Tracer(name)`, `tracer.Start(ctx, spanName, opts...)`, `span.End`, `span.SetStatus`, `span.SetAttributes`, `span.AddEvent`, `span.RecordError`.
- `otlptracehttp.New(ctx, opts...)` creates the exporter. `sdktrace.NewTracerProvider` with a batch span processor sends spans. `tracerProvider.Shutdown(ctx)` flushes them.
- `otel.SetTracerProvider`, `otel.SetTextMapPropagator(propagation.TraceContext{})`, `propagator.Extract(ctx, propagation.HeaderCarrier(headers))`.

**Options**

- Exporter: `WithEndpoint(host[:port])`, `WithURLPath(path)`, `WithHeaders(map)`, `WithInsecure()`.
- Provider: `WithSampler`, `WithResource`, `WithSpanProcessor`.
- Resource: `resource.WithAttributes(semconv.ServiceName(...), semconv.HostName(...))`, `resource.WithFromEnv()` (reads `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES`).
- Span: `trace.WithSpanKind(trace.SpanKindServer)`, `trace.WithAttributes(...)`.

### cobra

**Functionality**

- Commands and command groups: `cobra.Command{Use, Short, Long, RunE}`, `AddCommand`, `Execute`.
- Flags: `Flags().StringVar`, `StringSliceVar`, `BoolP`, `PersistentFlags()`, `MarkFlagRequired`.

**Options**

- `PersistentPreRunE` and `PersistentPostRun` wrap every subcommand. The CLI uses them to open and close shared resources.
- `SilenceUsage: true` prints only the error when a command fails.

### swag and http-swagger

**Functionality**

- `swag init` reads comment annotations and writes `docs/docs.go`, `docs/swagger.json`, and `docs/swagger.yaml`.
- `httpSwagger.Handler(httpSwagger.URL("/swagger/doc.json"))` serves the UI. A blank import of the `docs` package registers the document.

**Options**

- `swag init --generalInfo <file> --output <dir> --parseDependency --parseInternal`.
- General annotations: `@title`, `@version`, `@description`, `@host`, `@BasePath`, `@securityDefinitions.apikey`.
- Handler annotations: `@Summary`, `@Description`, `@Tags`, `@Accept`, `@Produce`, `@Security`, `@Param`, `@Success`, `@Failure`, `@Router`.

### bcrypt and cuid

- `bcrypt.GenerateFromPassword(password, cost)` and `bcrypt.CompareHashAndPassword(hash, password)`. Costs: `bcrypt.MinCost` to `bcrypt.MaxCost`; the build uses `bcrypt.DefaultCost`.
- `cuid.New()` returns a collision-resistant string identifier.

### tygo

- `tygo generate` reads `tygo.yaml` and writes TypeScript types for a Go package.
- Options: `packages[].path`, `output_path`, `type_mappings` (for example `time.Time` to `string`).

## Repository layout

```text
{{OUTPUT_DIR}}/
  go.work                       # use ./rest ./config ./types
  compose.yaml                  # local PostgreSQL
  .gitignore                    # ignores .env.*.yaml, storage/, bin/
  .dockerignore                 # the image build context is this directory
  .env.<env>.base.yaml.example  # shared keys, placeholders only
  .env.<env>.yaml.example       # service keys, placeholders only
  README.md
  config/                       # module {{MODULE_PREFIX}}-config
    config/                     # package config: loader and validation
  types/                        # module {{MODULE_PREFIX}}-types
    *.go                        # package types: models and enums
  rest/                         # module {{MODULE_PREFIX}}-rest
    main.go                     # HTTP entrypoint
    makefile, start.sh, Dockerfile
    cmd/                        # Cobra CLI and one-off tools
      users/                    # "users" command group
      keygen/                   # PASETO key pair generator
    conf/                       # service configuration and PASETO keys
    http/                       # package http: Echo builder
    server/                     # Start and StartContext
    middleware/                 # SessionMiddleware
    rbac/                       # roles, permissions, seeding, checks
    sessions/                   # session rows and token issue
    database/                   # GORM handle, AutoMigrate, Ping
    monitoring/                 # tracing and health probes
    util/                       # error responses, shared validator
    audit/                      # audit log writer (feature)
    attachments/                # file attachments (feature)
    users/                      # login, OAuth, user administration
    <package>/                  # one domain package per resource group
    docs/                       # generated by swag, do not edit
    .deploy/                    # Kubernetes manifests (feature)
  .github/workflows/            # build workflow (feature)
```

`rest/go.mod` contains `replace` directives that point `{{MODULE_PREFIX}}-config` to `../config` and `{{MODULE_PREFIX}}-types` to `../types`.

## Architecture

### Processes

Two binaries share one codebase.

- `rest/main.go` starts the HTTP server with `server.Start(0)`. Port `0` means "use the configured port".
- `rest/cmd/main.go` is the Cobra CLI named `{{PROJECT_NAME}}`. It calls the same application functions that the HTTP handlers call.

### Startup sequence

`server.StartContext(ctx, port)` runs these steps in order. A failure in steps 2 to 6 is fatal.

1. Register the `multilog` console logger when none is registered.
2. `conf.Init()`: load and validate the configuration, then parse the PASETO keys.
3. Resolve the port. A non-zero `port` argument overrides the configured port.
4. `database.Connect(uri)`: open PostgreSQL and run `AutoMigrate` for every model.
5. Create the attachment storage directory when the attachments feature is selected.
6. `rbac.EnsureDefaultRoles()`: insert or repair the roles and permissions.
7. `monitoring.InitTracer()`: a failure is a warning; the server continues without an exporter.
8. Build the router with `http.NewEcho()` and serve until `ctx` is canceled. Then stop accepting requests, flush the tracer, and close the database pool.

Do not perform I/O in `init()` functions. Open database connections only in `database.Connect`.

### Request pipeline

Every request passes through this chain. Do not reorder it.

1. `monitoring.OtelMiddleware` (global): one server span per request.
2. CORS (global): origins from the configuration.
3. `middleware.SessionMiddleware()` (per group): verifies the token and loads the session. Public routes skip it.
4. `rbac.RequirePermission(...)` (per route): rejects a session that lacks a permission.
5. The handler.

Authentication fails before the body is read. An unauthenticated caller with a malformed body receives 401.

### Layers

Each endpoint is a pair of functions in one file.

The **handler** (`<Action>Handler(c *echo.Context) error`):

- Reads the session from the context.
- Checks ownership rules that need the stored record.
- Binds and validates the input.
- Calls the application function with plain values or domain types.
- Maps errors to status codes and writes the response.
- Does not query the database and does not touch the filesystem.

The **application function** (plain name, for example `Create`):

- Takes plain values or domain types. It never takes `*echo.Context`.
- Owns database access, workflow rules, audit entries, and file storage.
- Returns wrapped errors: `fmt.Errorf("create <model>: %w", err)`.
- Returns a package sentinel error for each expected outcome, for example `Err<Model>NotFound`. Handlers test with `errors.Is` and do not import `gorm`.
- Does not check permissions. The caller does. This keeps the function usable from the CLI.

### Package dependencies

Imports inside `rest` point in one direction so that packages stay isolated.

- `conf` and `util` import nothing from `rest`.
- `database` imports `types`.
- `monitoring` imports `database`.
- `sessions` imports `conf`, `database`, `types`.
- `middleware` imports `conf`, `monitoring`, `sessions`, `types`.
- `rbac` and `audit` import `database`, `types`.
- Domain packages (`users`, `attachments`, and each `<package>`) import the packages above. A domain package does not import another domain package. Shared code moves to a lower package.
- `http` imports the domain packages and `monitoring`. `server` imports `http`, `conf`, `database`, `rbac`, `monitoring`.

## Conventions

### Handler order

Inside a handler, keep this order: session, ownership rule, bind, validate, enum checks, application call, response. Skip a step that does not apply. A rule that needs the stored record loads it through an application function first.

### Responses and status codes

Success bodies are the domain type, an array of the domain type, or no body with 204. A list with no rows is an empty JSON array, not `null`.

Error bodies have two shapes.

- **Message object**, written by `util.HandleException(c, code, message, err)`. It logs the error and responds `{"message": "<message>"}`. Use it for bind failures, validator failures, and unexpected errors.
- **Plain JSON string**, written by `c.JSON(code, "<text>")`. Use it for expected domain outcomes.

| Situation                            | Status | Body                                                                |
| ------------------------------------ | ------ | ------------------------------------------------------------------- |
| Body cannot be bound                 | 400    | Message object `"invalid body"`                                     |
| Validator tag fails                  | 400    | Message object `"validation failed"`                                |
| Enum value not allowed               | 400    | Plain string `"invalid <field> value"`                              |
| No token, bad token, unknown session | 401    | `{"message":"invalid or expired session"}` from `echo.NewHTTPError` |
| Wrong credentials                    | 401    | Plain string                                                        |
| Missing permission                   | 403    | Plain string `"<permissions> permissions required"`                 |
| Ownership rule fails                 | 403    | Plain string that names the rule                                    |
| Record not found                     | 404    | Plain string `"<model> not found"`                                  |
| Workflow conflict                    | 409    | Plain string                                                        |
| Upload too large                     | 413    | Plain string                                                        |
| Unexpected error                     | 500    | Message object with a short stable message                          |
| Dependency down (readiness)          | 503    | Health body                                                         |

Never send a Go error string, a SQL fragment, or a stack trace to the client.

### Logging

- Use `multilog` only. Do not use `fmt.Println` or the standard `log` package. The CLI may print its final result line with `fmt.Printf`.
- The group is the package name. A sub-area may add a dotted suffix.
- The message is a short phrase. Details go in the fields map.
- `Error`: a handled failure. `Warn`: a recoverable anomaly. `Info`: an infrequent lifecycle event. `Debug`: a record created, a permission denied, a state transition. `Trace`: verbose output.
- Never log a token, a password, a client secret, a key, a request body, or a response body from an identity provider. A user id and an email address are allowed.

### Tracing

- `monitoring.Tracer` is the only tracer. `OtelMiddleware` names the request span with the route pattern and stores the span context in the request context.
- A function that adds a span starts it from the request context and ends it with `defer span.End()`.
- Span attributes hold identifiers only. Never attach a token, a password, or a body.

### Routing

- Each domain package exposes `Router(e *echo.Echo)` in `main.go`. `http.NewEcho` calls each router once.
- Register static segments before parameter segments of the same depth, for example `/users/me` before `/users/:id`. Otherwise the parameter route captures the static path.
- A route path in the application specification is used exactly as written.

### Queries

- List nested preloads explicitly. Do not use `clause.Associations`.
- Check that a parent exists with `Select("id").First(&T{}, "id = ?", id)`.
- Update selected columns with `Model(&T{}).Where("id = ?", id).Updates(map[string]interface{}{...})`.
- Always bind values. Never build SQL from input.
- Deletes are hard deletes. No model uses `gorm.DeletedAt`.

### Code style

- Every package has a package comment. Every exported identifier has a doc comment. An application function comment states what it returns on each expected failure path.
- Request and response structs live beside the handler that uses them. Persisted models live in the `types` module.
- Page sizes, file size limits, and timeouts are named constants with a comment.
- Files are formatted with `gofmt`. `go vet ./...` reports nothing.

### OpenAPI annotations

Every handler carries a swag comment block: `@Summary`, `@Tags`, `@Accept` when it reads a body, `@Produce`, `@Security BearerAuth` when it needs a session, one `@Param` per input, `@Success`, one `@Failure` per status code it can return, and `@Router`. The annotations describe the real behavior.

### Secrets

- Real configuration files (`.env.*.yaml`) are ignored by git. Only `*.example` files with placeholders are committed.
- The container image contains no configuration file.
- Code reads configuration through `conf.Config`. The only direct environment reads are the standard OpenTelemetry variables in `monitoring`.

## Configuration

### Files and precedence

The `config` module loads configuration for an environment name. The service uses the environment `{{CONFIG_ENVIRONMENT}}`.

Sources, weakest first:

1. `.env.<environment>.base.yaml`: values shared by all services. Decoded into `BaseConfig`.
2. `.env.<environment>.yaml`: values of this service. Decoded into the service type, and also over `BaseConfig`.
3. Environment variables, matched through `env` and `env-prefix` struct tags.

Each file is searched in the current directory, then the parent, then the grandparent. The service runs from `{{OUTPUT_DIR}}/rest` and finds the files in `{{OUTPUT_DIR}}`.

### Shared keys

`BaseConfig` in the `config` module. Only `environment.name` is required by validation.

| YAML key                    | Environment variable        | Default         | Purpose                               |
| --------------------------- | --------------------------- | --------------- | ------------------------------------- |
| `port`                      | `PORT`                      | `{{HTTP_PORT}}` | HTTP port                             |
| `environment.name`          | `ENVIRONMENT_NAME`          | none, required  | Label for the environment             |
| `environment.containerized` | `ENVIRONMENT_CONTAINERIZED` | `false`         |                                       |
| `api.baseUrl`               | `API_BASE_URL`              | empty           | Public URL of the API                 |
| `database.uri`              | `DATABASE_URI`              | empty           | PostgreSQL connection string          |
| `sessions.privateKey`       | `SESSIONS_PRIVATE_KEY`      | empty           | PASETO secret key, 128 hex characters |
| `sessions.publicKey`        | `SESSIONS_PUBLIC_KEY`       | empty           | PASETO public key, 64 hex characters  |

### Service keys

`conf.Conf` in the `rest` module. It embeds `BaseConfig`. Each section is optional (`required:"false"`) and exists only when its feature is selected.

| YAML key                   | Environment variable                     | Default                      | Feature                                  |
| -------------------------- | ---------------------------------------- | ---------------------------- | ---------------------------------------- |
| `session.duration`         | `SESSION_DURATION`                       | `{{SESSION_DURATION_HOURS}}` | Sessions: token lifetime in hours        |
| `cors.allowedOrigins`      | `CORS_ALLOWED_ORIGINS` (comma separated) | `{{CORS_ALLOWED_ORIGINS}}`   | HTTP server                              |
| `storage.dir`              | `STORAGE_DIR`                            | `./storage`                  | File attachments                         |
| `oauth.entra.tenantId`     | `OAUTH_ENTRA_TENANT_ID`                  | empty                        | Entra ID login                           |
| `oauth.entra.clientId`     | `OAUTH_ENTRA_CLIENT_ID`                  | empty                        | Entra ID login                           |
| `oauth.entra.clientSecret` | `OAUTH_ENTRA_CLIENT_SECRET`              | empty                        | Entra ID login; omit for a public client |
| `oauth.entra.redirectUrl`  | `OAUTH_ENTRA_REDIRECT_URL`               | empty                        | Entra ID login                           |
| `oauth.entra.appLoginUrl`  | `OAUTH_ENTRA_APP_LOGIN_URL`              | empty                        | Entra ID login                           |

The server refuses to start when `database.uri` is empty or when the PASETO keys do not parse.

### OpenTelemetry variables

`monitoring.InitTracer` reads the standard variables directly, because the OpenTelemetry SDK defines them.

- `OTEL_EXPORTER_OTLP_ENDPOINT`: collector URL. When it is empty, tracing is disabled and no exporter is created.
- `OTEL_EXPORTER_OTLP_HEADERS`: comma-separated `key=value` pairs sent with each export.
- `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES`: resource attributes. The service name defaults to `{{PROJECT_NAME}}-rest`.

## Built-in models

These models exist in every build. They live in the `types` module with the models from the application specification. Every model has an explicit `TableName()`, explicit `gorm` column tags, `json` tags in snake case, a `varchar(255)` string primary key, and a `BeforeCreate` hook that assigns `cuid.New()` when the id is empty.

| Model        | Table         | Fields                                                                                                                                                                                           |
| ------------ | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `User`       | `users`       | `ID`; `Email` (unique index); `FirstName`; `LastName`; `FullName`; `Password` (bcrypt hash, hidden from JSON, empty for an SSO-only account); `Created`; `Updated`; `Roles []UserRole` (cascade) |
| `Role`       | `roles`       | `ID`; `Name` (unique index); `Permissions []Permission` through the join table `role_permissions`                                                                                                |
| `Permission` | `permissions` | `ID`; `Name` (unique index)                                                                                                                                                                      |
| `UserRole`   | `user_roles`  | Composite primary key `UserID`, `RoleID`; `Role Role` (cascade). No `BeforeCreate` hook.                                                                                                         |
| `Session`    | `sessions`    | `ID`; `Created`; `Updated`; `UserID`; `User User` (cascade)                                                                                                                                      |
| `Log`        | `logs`        | Audit log feature. See "Audit log".                                                                                                                                                              |
| `Attachment` | `attachments` | File attachments feature. See "File attachments".                                                                                                                                                |

`User` has the methods `HasRole(name string) bool` and `HasPermission(name string) bool`. Both read the preloaded `Roles.Role.Permissions`. Every query that returns a user preloads `Roles.Role.Permissions`.

## Application specification

The user input `{{APP_SPEC}}` is one YAML document in this schema. Every key is optional except `rbac`. A feature reads only its own section.

```yaml
rbac:
  roles:
    - name: <role> # lower case
      permissions: [<permission>] # strings in the form <resource>.<action>
  default_role: <role> # granted to a user created without explicit roles
  super_role: <role> # optional; always passes permission checks
  user_admin_permission: <permission> # guards the user administration endpoints

models:
  - name: <Model> # Go type name, singular
    table: <table> # snake case, plural
    package: <package> # domain package under rest/ that owns its endpoints
    fields:
      - name: <Field>
        type: <go type> # string, int64, bool, time.Time, *string, or an enum name
        db: <sql type> # for example varchar(255), text, timestamptz
        json: <name> | hidden # default: snake case of the field name
        constraints: [unique, index, not_null]
        default: <sql default>
    enums:
      - name: <Enum>
        values: [<VALUE>]
    relations:
      - name: <Field>
        kind: belongs_to | has_many
        model: <Model>
        foreign_key: <Field>
        constraint: cascade | none
    owner_field: <Field> # optional; holds the id of the user who owns the record
    sequence_field: <Field> # optional; human-friendly number from a database sequence
    preloads: [<relation path>] # relations loaded whenever the full record is returned

endpoints:
  - id: <identifier>
    model: <Model>
    action: create | get | search | update | delete
    route: { method: <METHOD>, path: <path>, permission: <permission> | none }
    public: false # true skips SessionMiddleware
    parent: { model: <Model>, foreign_key: <Field> } # child record under /<parents>/:id/...
    input:
      - {
          name: <Field>,
          type: <go type>,
          json: <name>,
          validate: "<validator tags>",
        }
    set_owner: false # create: owner_field takes the session user id
    ownership: { bypass_roles: [<role>] } # update, delete: owner or one of these roles
    search:
      {
        columns: [<column>],
        sort_column: <column>,
        default_sort: asc | desc,
        default_size: <n>,
        max_size: <n>,
      }
    audit: false # write audit entries for this action

workflows:
  - model: <Model>
    field: <Field>
    enum: <Enum>
    initial: <VALUE>
    transitions: { <FROM>: [<TO>] }
    route: { method: POST, path: <path>, permission: <permission> }
    audit: false

audit:
  subjects: [<Model>] # models that own an audit trail
  children: { <ChildModel>: <SubjectModel> } # child changes are written to the subject's trail

attachments:
  parents:
    - { model: <Model>, route_prefix: <path prefix> }
  max_bytes: <n>
  allow_notes: false # accept an upload that has a description and no file
  flags: [<flag>] # boolean classification fields, snake case
  permissions: { upload: <permission>, delete: <permission> }
  disposition: inline | attachment
  audit: false
```

## Feature reference

Each entry lists what the feature does and the options that shape it. A sub-prompt in `subprompts/` builds each feature.

### Configuration layering

**Functionality**

`GetConfig[T](env string) (*T, error)`:

1. Locate `.env.<env>.base.yaml` and `.env.<env>.yaml`. For each name, check `.`, `..`, and `../..` in that order and take the first that exists. A missing file is not an error.
2. Build `base` (`BaseConfig`): decode the base file, then decode the service file over it, then apply environment variables. A later document overwrites only the keys it contains.
3. Build `cfg` (`T`): decode the service file, then apply environment variables.
4. Merge: walk the exported fields of `base` recursively. Where `cfg` has a field with the same name and type, recurse into structs; otherwise copy the value when the `cfg` field is empty and the `base` field is not.
5. Validate `base`, then `cfg`. Collect the YAML path of every required property that is empty.

Errors are returned, never printed and never dropped. `ParseError{Source, Err}` wraps a decode failure and supports `errors.Is` and `errors.As` through `Unwrap`. `ValidationError{Environment, Sources, Fields}` lists the sources that were read and the missing property paths. `MissingProperties(v any) ([]string, error)` exposes the validation walk.

**Options**

- Environment name: selects the file pair. Constants `local`, `dev`, `prod`.
- `required:"false"` makes a property, or a whole struct subtree, optional. `required:"true"` makes a property required again inside an optional subtree. A property without the tag is required.
- Empty means: zero number, `false`, empty string, empty slice or map, nil pointer, zero-valued array or struct. A meaningful `false` or `0` needs `required:"false"`.
- Property paths use the `yaml` tag name without options. A field without a tag uses the lower-case field name. `yaml:"-"` is skipped. An embedded struct without a tag adds no path segment. Slice elements add `[i]`. Map values add the key.

### Models

**Functionality**

- One file per model in the `types` module. Each model follows the rules under "Built-in models".
- An enum is a named string type with constants and a `Valid() bool` method.
- `Created` and `Updated` timestamps use `autoCreateTime` and `autoUpdateTime`.
- `BeforeCreate` assigns the id, the initial workflow value when the field is empty, and the sequence number when the field is zero.

**Options** (`models` in the application specification)

- `fields`: type, column type, JSON name or `hidden`, `unique`, `index`, `not_null`, database default.
- `relations`: `belongs_to` or `has_many`, with a cascade constraint or no database constraint.
- `owner_field`: the field that ownership rules compare with the session user id.
- `sequence_field`: a unique `int64` column filled from a PostgreSQL sequence. The hook runs `CREATE SEQUENCE IF NOT EXISTS <table>_<column>_seq START 1 OWNED BY <table>.<column>` and then `SELECT nextval('<table>_<column>_seq')` on the transaction handle it receives. The sequence is created on demand.
- `preloads`: the relation paths loaded whenever the full record is returned.
- TypeScript output with `tygo` when the feature `ts-types` is selected.

### Sessions and tokens

**Functionality**

- **Issue** (`sessions.Issue(userID)`): insert a `Session` row. Sign a token whose data is `types.Session{ID: session.ID}`. Return the token string. No other user data goes into the token.
- Tokens are issued only after a successful password login and at the end of the OAuth callback.
- **Verify** (`middleware.SessionMiddleware`):
  1. Take the token from the `Authorization` header, removing the prefix `Bearer `. When the header is absent, take the `token` query parameter. When both are absent, respond 401.
  2. Parse with `paseto.PasetoParse[types.Session]`. This is the only place that parses a token.
  3. Load the session by id with `Preload("User")` and `Preload("User.Roles.Role.Permissions")`.
  4. Store the `*types.Session` in the Echo context under the key `session`.
- Every failure in steps 1 to 3 responds 401 with the same message, `invalid or expired session`. The response does not reveal which step failed.
- The token lifetime is fixed at issue. A request does not extend it.

**Options**

- `session.duration`: token lifetime in hours.
- `sessions.privateKey` and `sessions.publicKey`: the Ed25519 pair. `rest/cmd/keygen` prints a new pair.
- Token sources: `Authorization` header, then `token` query parameter.

### Role-based access control

**Functionality**

- Role names and permission names are constants in `rbac/main.go`, generated from `rbac.roles`. `GetRoles()` returns the role names in specification order. `GetPermissions(role)` returns the permissions of a role.
- `EnsureDefaultRoles()` is idempotent. For each role: find or create each permission by name; create the role with its permissions when it does not exist; otherwise replace the role's permission association with the exact set.
- `UserMissingPermissions(user, permissions...)` returns the requested permissions that none of the user's roles grant.
- `HasPermission(c, permissions...)` applies `UserMissingPermissions` to the session user. Without a session, every permission is missing.
- `HasAnyRole(c, roles...)` reports whether the session user holds one of the roles.
- `RequirePermission(permissions...)` is route middleware that runs after `SessionMiddleware`. When a permission is missing, it writes a `Debug` log and responds 403 with the plain string `"<missing names joined by ', '> permissions required"`.
- To add a permission: add it to the specification, regenerate the constants, restart the server so that seeding applies it.

**Options** (`rbac` in the application specification)

- `roles`: each role and its permissions.
- `default_role`: granted to a user created without explicit roles.
- `super_role`: a user with this role always passes `RequirePermission`. Leave it out to check every role the same way.
- `user_admin_permission`: guards the user administration endpoints.

### Password login

**Functionality**

- `POST /users/login` (public). Body: `email` (required, well formed), `password` (required).
  1. Bind and validate.
  2. Load the user by email.
  3. Respond 401 with the plain string `invalid email address or password` in three cases: no such email, the stored hash is empty (SSO-only account), the password does not match.
  4. Issue a session token and respond 200 with `{"token": "<token>"}`.
- `GET /users/me` (session) responds 200 with the session user, roles and permissions included.
- An unexpected failure responds 500 with the message object `could not log in`.

**Options**

- None beyond the session options. Users are created by the administration CLI or by OAuth provisioning.

### User administration

**Functionality**

All routes need a session and the permission `rbac.user_admin_permission`.

- `GET /users`: search users (see "Search") over `email`, `first_name`, `last_name`, `full_name`, ordered by `email`.
- `GET /users/:id`: one user, or 404 `user not found`.
- `PUT /users/:id/roles`: body `{"roles": ["<role>"]}`. Replaces the user's role set in one transaction and returns the reloaded user. A missing `roles` key fails validation. An empty array revokes every role. An unknown role name responds 400 with the message object `unknown role: <name>`.

**Options**

- Page size: default 100, maximum 500.

### Entra ID login

**Functionality**

- **Initiate** (`GET /users/oauth/entra`, public):
  1. Respond 500 with `entra oauth not configured` when `tenantId`, `clientId`, or `redirectUrl` is empty.
  2. Generate `state` (32 random bytes) and a PKCE `code_verifier` (48 random bytes), both base64url without padding, from `crypto/rand`.
  3. Compute `code_challenge = base64url(sha256(code_verifier))`.
  4. Store `{state, code_verifier, return}` as base64url JSON in the cookie `{{PROJECT_NAME}}_entra_state`: path `/`, `HttpOnly`, `SameSite=Lax`, `Secure` when the request used TLS, lifetime 10 minutes. `return` is the optional `return` query parameter.
  5. Redirect (302) to `https://login.microsoftonline.com/<tenantId>/oauth2/v2.0/authorize` with `client_id`, `response_type=code`, `redirect_uri`, `response_mode=query`, `scope`, `state`, `code_challenge`, `code_challenge_method=S256`.
- **Callback** (`GET /users/oauth/entra/callback`, public):
  1. When the provider sent `error`, fail with that value.
  2. Read and decode the state cookie. Fail when it is missing or malformed, or when the `state` query parameter does not equal the stored state.
  3. Exchange the `code` at `https://login.microsoftonline.com/<tenantId>/oauth2/v2.0/token` (form post, 15 second timeout) with `grant_type=authorization_code`, `client_id`, `code`, `redirect_uri`, `code_verifier`, `scope`, and `client_secret` when configured.
  4. Decode the payload segment of the returned `id_token` and read `email`, `preferred_username`, `name`, `given_name`, `family_name`. The signature is not verified, because the token arrives directly from the token endpoint over TLS in exchange for the code and the verifier.
  5. The email is `email`, or `preferred_username` when `email` is empty, trimmed and lower-cased. Fail when it is empty.
  6. Upsert the user by email, issue a session token, and delete the state cookie.
  7. Redirect (302) to `<appLoginUrl>?token=<token>` and append `&return=<return>` when the cookie held a value.
- **Failure** at any callback step deletes the state cookie and redirects to `<appLoginUrl>?error=<reason>`.
- **Upsert by email.** When the user exists, update `first_name`, `last_name`, and `full_name` only where the provider sent a non-empty value that differs. When the user does not exist, create it with an empty password and grant `rbac.default_role`. When the provider sends only `name`, the first word becomes the first name and the rest the last name.
- The response body of the token endpoint is never logged and never placed in an error.

**Options**

- `oauth.entra.tenantId`, `clientId`, `redirectUrl`: required to enable the flow.
- `oauth.entra.clientSecret`: set for a confidential client, empty for a public client.
- `oauth.entra.appLoginUrl`: the front-end URL that receives the token. When it is empty, success responds 200 with `{"token": "<token>"}` and failure responds 401 with the reason as a plain string.
- Scopes: `openid profile email`. They need no administrator consent. The service never calls Microsoft Graph and never refreshes tokens.

### Resource endpoints

**Functionality**

One endpoint is one entry under `endpoints`. Each action has a fixed behavior.

| Action   | Behavior                                                                                                             | Success                      |
| -------- | -------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| `create` | Bind, validate, check enums, insert the record. With `parent`: check that the parent exists and set the foreign key. | 201 with the record          |
| `get`    | Load the record by id with the model's preloads.                                                                     | 200 with the record          |
| `search` | See "Search".                                                                                                        | 200 with an array            |
| `update` | Load the record, apply the ownership rule, bind, validate, then apply "Partial update".                              | 200 with the reloaded record |
| `delete` | Load the record (the audit entry needs its data), apply the ownership rule, delete the row.                          | 204                          |

- The handler and the application function follow "Layers", "Handler order", and "Responses and status codes".
- The package declares one sentinel error per model, `Err<Model>NotFound`, in `errors.go`.
- Naming: when the model is the primary model of its package, the file is `<action>.go` and the functions are `<Action>Handler` and `<Action>`. Otherwise the file is `<models>.go` and the functions are `<Action><Model>Handler` and `<Action><Model>`.
- A `Debug` log records each successful mutation with the record id.

**Options** (per entry)

- `route`: method, exact path, and the permission enforced by `RequirePermission`, or `none`.
- `public`: skip `SessionMiddleware`.
- `parent`: the record is a child of another model. A missing parent responds 404 `<parent> not found`.
- `input`: the fields of the request struct with their `validate` tags. `create` uses value fields. `update` uses pointer fields with `omitempty`.
- `set_owner`: on `create`, the model's `owner_field` takes the session user id.
- `ownership`: on `update` and `delete`, the caller must own the record or hold one of `bypass_roles`. Otherwise 403 `only the <model> owner or a <role> can <action>`.
- `search`: columns, sort column, default sort direction, default and maximum page size.
- `audit`: write audit entries for the action (see "Audit log").

### Search

**Functionality**

- Inputs are the query parameters `terms`, `sort`, and `size`. Trim `terms`. Trim and lower-case `sort`. Ignore a `size` that is not an integer.
- Page size: use `size` when it is between 1 and the maximum, otherwise the default.
- When `terms` is not empty, filter with `LOWER(column) LIKE ?` joined by `OR` over the configured columns. The bound value is `%` + lower-cased terms + `%`.
- The result is the first page in the chosen order, with the model's preloads. There is no offset or cursor.
- A `Debug` log records `terms`, `size`, and the number of hits.

**Options**

- `columns`: the text columns to match.
- `sort_column` and `default_sort`: `sort=asc` or `sort=desc` overrides the default direction.
- `default_size` and `max_size`.

### Partial update

**Functionality**

- The request struct uses pointer fields. A nil pointer means "leave unchanged".
- Compare each supplied value with the stored value. Compare times with `Equal`. Collect the changed columns in a map.
- When nothing changed, return the stored record and do not write.
- Otherwise update the changed columns, write one audit entry per changed field when `audit` is set, and return the reloaded record.

**Options**

- The set of updatable fields is the `input` list of the endpoint entry.

### Status workflow

**Functionality**

- The `types` module holds the enum, a transition map `map[<Enum>][]<Enum>`, and the method `CanTransition(to <Enum>) bool`. A value with no entry in the map is final.
- The endpoint body is `{"status": "<VALUE>", "description": "<optional text, at most 255 characters>"}`.
- Handler: bind, validate, check `Valid()` (400 `invalid status value`), read the session, call the application function.
- `ChangeStatus(id, to, description, actor)`:
  1. Open a transaction and load the record with a row lock.
  2. When the current value equals `to`, return the record unchanged and write no audit entry.
  3. When the transition is not allowed, return `ErrInvalidTransition` wrapped with the text `<from> -> <to>`.
  4. Update the column. With `audit`, write a `STATUS_CHANGED` entry in the same transaction.
  5. Commit and return the record with the new value.
- Responses: 200 with the record; 404 `<model> not found`; 409 with the plain string `invalid status transition: <from> -> <to>`; 500 message object `could not change status`.

**Options** (per entry under `workflows`)

- `model`, `field`, `enum`: where the state lives.
- `initial`: assigned in `BeforeCreate` when the field is empty.
- `transitions`: the allowed next values for each value.
- `route`: method, path, and permission.
- `audit`: record each transition.

### Audit log

**Functionality**

- The `Log` model is an append-only entry: `ID`; `Created`; `Kind` (indexed); `Field`; `OldValue` (text); `NewValue` (text); `ActorID` (column `actor`, indexed, hidden from JSON); `Actor *User` (no database constraint); `Description` (`varchar(255)`); `SubjectID` and `SubjectType` (indexed).
- A subject model declares `Logs []Log` with the tag `polymorphic:Subject`. `SubjectType` holds the subject's table name. The subject's preloads include `Logs` and `Logs.Actor`.
- The `audit` package writes entries. Each function takes the transaction handle (or nil for the shared handle), the subject, and the actor.
- An update writes one entry per field that actually changed.
- An empty actor is stored as `system`.
- A write is best effort. When the insert fails, log an `Error` with the group `audit` and continue. The mutation that triggered it has already succeeded and must not fail.
- The description is truncated to 255 characters before the insert.

| Event                 | Kind              | Field             | Old value | New value | Description                                      |
| --------------------- | ----------------- | ----------------- | --------- | --------- | ------------------------------------------------ |
| Subject created       | `CREATED`         |                   |           |           | `<model> created`                                |
| Subject field changed | `UPDATED`         | field name        | old       | new       | `<field> changed`                                |
| Subject deleted       | `DELETED`         |                   |           |           | `<model> deleted`                                |
| Status changed        | `STATUS_CHANGED`  | field name        | from      | to        | Caller text, or `status changed: <from> -> <to>` |
| Child created         | `<CHILD>_CREATED` | `<child>.id`      |           | child id  | `<child> created: <label>`                       |
| Child field changed   | `<CHILD>_UPDATED` | `<child>.<field>` |           | new       | `<child> <field> changed`                        |
| Child deleted         | `<CHILD>_DELETED` | `<child>.id`      | child id  |           | `<child> deleted: <label>`                       |

**Options** (`audit` in the application specification)

- `subjects`: the models that own a trail.
- `children`: a child model writes its events to the trail of its subject. `<CHILD>` is the upper-case child model name. The label is the child's title or name field.
- Each endpoint, workflow, and the attachments feature turns its entries on with `audit: true`.

### File attachments

**Functionality**

- The `Attachment` model: `ID`; `Created`; `Name` (original file name); `Description`; one boolean field per flag; `Path` (`varchar(500)`, relative to the storage root, hidden from JSON); `ContentType`; `Size` (bytes); `ParentID` and `ParentType`; `ActorID` (column `actor`, hidden from JSON); `Actor *User` (no database constraint).
- A parent model declares `Attachments []Attachment` with the tag `polymorphic:Parent`.
- Routes, for each parent with the prefix `<prefix>`:
  - `POST <prefix>/:id/attachments`: multipart form with the parts `file`, `description`, and one part per flag. A flag is true for the values `true`, `1`, `on`, `yes`. Responds 201 with the attachment.
  - `GET <prefix>/:id/attachments`: the parent's attachments, newest first, with `Actor`.
  - `GET /attachments/:id`: streams the file.
  - `DELETE /attachments/:id`: responds 204.
- Storage: a file is written to `<storage.dir>/attachments/<attachment id><extension>`. The extension comes from the base name of the uploaded file. The stored name never contains a client-supplied directory component.
- Create order: check that the parent exists; insert the row to obtain the id; create the directory; write the file; update the `path` column; write the audit entry. When a step after the insert fails, delete the row, remove any partial file, and return the error.
- Download sets `Content-Type` to the stored type, or `application/octet-stream` when none is stored, and `Content-Disposition` to `<disposition>; filename="<name>"`. It serves the file with `c.FileFS` from the attachments directory, because the storage root can be outside the working directory.
- Delete removes the row first, then the file. A missing file is not an error. Any other removal failure is a `Warn` log.
- Responses: 404 `<parent> not found`, `attachment not found`, or `attachment binary missing`; 413 `attachment too large`; 400 message object `file required` (or `file or description required` with notes).

**Options** (`attachments` in the application specification, and configuration)

- `parents`: the models that accept attachments and their route prefixes.
- `max_bytes`: the largest file accepted.
- `allow_notes`: accept an upload with a description and no file. The record gets the name `note` and no path.
- `flags`: boolean classification fields.
- `permissions.upload` and `permissions.delete`.
- `disposition`: `inline` or `attachment`.
- `audit`: write `ATTACHMENT_CREATED` and `ATTACHMENT_DELETED` entries to the parent's trail.
- `storage.dir`: the storage root. With more than one server instance, it must be a shared volume.

### Health probes

**Functionality**

- `GET /livez` always responds 200 with `{"status":"ok"}`. It proves only that the process serves HTTP.
- `GET /readyz` and `GET /startupz` ping the database. Success responds 200 with `{"status":"ok","checks":{"database":"ok"}}`. Failure responds 503 with `{"status":"unavailable","checks":{"database":"unavailable"}}` and writes a `Warn` log.
- The probes are public and are served on the application port.

**Options**

- Probe timeout: a named constant, 2 seconds.

### OpenAPI document

**Functionality**

- `make swagger` runs `swag init` and writes `rest/docs/`.
- `GET /swagger/*` serves the Swagger UI, which loads `/swagger/doc.json`.
- The document lists every route of the build with its real parameters, bodies, and status codes.

**Options**

- `{{API_TITLE}}`, `{{API_DESCRIPTION}}`, and the host `localhost:{{HTTP_PORT}}` in the general annotations of `rest/main.go`.
- The security definition `BearerAuth`: an API key in the `Authorization` header.

### Administration CLI

**Functionality**

- The root command `{{PROJECT_NAME}}` registers the console logger, loads the configuration, and connects the database before any subcommand. It disconnects afterward.
- `users add` creates a user with a bcrypt-hashed password and assigns roles. It calls the application function `users.Create`. A duplicate email is an error that names the existing user id.
- `rest/cmd/keygen` prints a new PASETO key pair.

**Options**

- Root: `--verbose`, `-v` raises the log level from `INFO` to `DEBUG`.
- `users add`: `--email` (required), `--password` (required), `--full-name`, `--role` (repeatable or comma separated, default `rbac.default_role`).

### Container and deployment

**Functionality**

- Multi-stage `rest/Dockerfile`, built with the repository root as context. The build stage downloads modules in a cached layer, then compiles a static binary. The runtime stage is distroless, runs as a non-root user, and contains no configuration file.
- Kubernetes manifests with Kustomize: a Deployment with startup, readiness, and liveness probes on the application port; a Service; a PodDisruptionBudget; an HTTPRoute when a host name is given; a PersistentVolumeClaim for the storage root when the attachments feature is selected. Configuration files are mounted from a Secret.
- A GitHub Actions workflow builds and pushes the image on a tag, then applies the manifests with the new image tag.

**Options**

- `{{IMAGE_REPOSITORY}}`, `{{K8S_NAMESPACE}}`, `{{K8S_REPLICAS}}`, `{{PUBLIC_HOSTNAME}}`, `{{K8S_GATEWAY}}`, `{{K8S_STORAGE_CLASS}}`.

## Quality gates

A sub-prompt is complete only when all of these hold for the files it owns:

1. `gofmt -l .` prints nothing and `go vet ./...` passes in each module the sub-prompt touched.
2. `go build ./...` passes in each module the sub-prompt touched.
3. `go test ./...` passes. A test that needs PostgreSQL calls `t.Skip` when `TEST_DATABASE_URI` is empty, creates its own rows, and removes them with `t.Cleanup`.
4. The acceptance checks in the sub-prompt pass. The report contains each command and its real output.
5. No secret value appears in a committed file, a log line, a span attribute, or an error message.
6. No file outside the sub-prompt's "Files you own" list changed, except for a registration line that the sub-prompt names.
