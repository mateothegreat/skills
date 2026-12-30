# Sub-prompt: Service core

Build the lowest layer of the `rest` module: the service configuration, the error response helper, the shared validator, and the key generator. Then create the real local configuration files so that later sub-prompts can start the service.

## Options

| Option                   | Source                                                  |
| ------------------------ | ------------------------------------------------------- |
| Environment name         | `{{CONFIG_ENVIRONMENT}}`                                |
| Session lifetime default | `{{SESSION_DURATION_HOURS}}`                            |
| CORS origins default     | `{{CORS_ALLOWED_ORIGINS}}`                              |
| Storage section          | Present when `{{APP_SPEC}}` has `attachments`           |
| OAuth section            | Present when `{{FEATURES}}` contains `oauth-entra`      |
| Local values             | `{{HTTP_PORT}}`, `{{DATABASE_URI}}`, `{{PROJECT_NAME}}` |

## Needs

`config-module`.

## Read first

In `requirements.md`: "PASETO tokens", "multilog", "validator", "Configuration", "Responses and status codes", "Logging", "Secrets".

## Files you own

- `rest/go.mod`, `rest/go.sum` (dependencies of these files only)
- `rest/conf/config.go`
- `rest/util/rest.go`, `rest/util/validation.go`
- `rest/cmd/keygen/main.go`
- `rest/conf/*_test.go`, `rest/util/*_test.go`
- `.env.{{CONFIG_ENVIRONMENT}}.base.yaml` and `.env.{{CONFIG_ENVIRONMENT}}.yaml` in `{{OUTPUT_DIR}}` (ignored by git)

## Functionality

**Package `conf`**

```go
var Config *Conf                      // nil until Init succeeds
var PasetoKeys *paseto.PasetoKeys     // nil until Init succeeds
type Conf struct { /* embeds config.BaseConfig with yaml:",inline", then the service keys */ }
func Init()
```

- `Conf` holds the sections under "Service keys" for the selected features. Each section has `required:"false"`, a `yaml` key, and an `env-prefix`. Each field has an `env` name and, where the table gives one, an `env-default`.
- The environment variable names resolve exactly as listed under "Service keys". Prefixes concatenate, so a field inside `session` with the prefix `SESSION_` uses `env:"DURATION"`.
- `Init` does nothing when `Config` is already set. Tests rely on this to supply their own configuration.
- `Init` loads the configuration with `config.GetConfig[Conf]("{{CONFIG_ENVIRONMENT}}")`, then parses the keys with `paseto.InitializeKeys(Config.Sessions.PrivateKey, Config.Sessions.PublicKey)`. The secret key is the first argument.
- A failure in either step is `multilog.Fatal` with the group `conf`. The fields contain the error text and never a key.
- After success, write one `Debug` log with the environment name and the port.

**Package `util`**

```go
type ResponseError struct { Message string `json:"message"` }
func HandleException(c *echo.Context, code int, message string, err error) error
func GetValidator() *validator.Validate
```

- `HandleException` writes an `Error` log with the group `util`, the message `error handling request`, and the fields `code`, `message`, and `error` (only when `err` is not nil). It responds with `ResponseError`.
- `GetValidator` returns one shared instance. Create it with `sync.Once`; handlers call it from many goroutines.

**Key generator**

- `rest/cmd/keygen` creates a key pair with `NewV4AsymmetricSecretKey` and prints two lines: `sessions.privateKey: <128 hex characters>` and `sessions.publicKey: <64 hex characters>`.
- It reads no configuration and opens no connection.

**Local configuration files**

- Copy the two example files to their real names.
- Fill in `port`, `environment.name`, `database.uri`, and the key pair from one run of the key generator.
- Leave the OAuth values empty.
- Confirm that git ignores both files. Do not print the keys in your report.

**Tests**

- `HandleException` responds with the given status and the body `{"message":"<message>"}`, with and without an error.
- `GetValidator` returns the same pointer on every call, including concurrent calls.
- A `Conf` loaded from a temporary directory resolves each service key from the file, and each environment variable name under "Service keys" overrides it.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./conf/...`, `./util/...`, and `./cmd/keygen/...`.
- `go run ./cmd/keygen | awk '{print length($2)}'` prints `128` and `64`.
- Two runs of the key generator print different keys.
- `git -C .. check-ignore .env.{{CONFIG_ENVIRONMENT}}.yaml .env.{{CONFIG_ENVIRONMENT}}.base.yaml` lists both files (when the directory is a git repository).

## Out of scope

Database access, sessions, middleware, and the server entrypoint.
