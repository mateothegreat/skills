# Sub-prompt: Config module

Build the `config` module: a generic loader that layers YAML files and environment variables into a typed struct and reports, by property path, which required values are missing. The module knows nothing about the service that uses it.

## Options

| Option       | Source                             |
| ------------ | ---------------------------------- |
| Module path  | `{{MODULE_PREFIX}}-config`         |
| Default port | `{{HTTP_PORT}}`                    |
| Shared keys  | "Shared keys" in `requirements.md` |

## Needs

`workspace-scaffold`.

## Read first

In `requirements.md`: "cleanenv and yaml", "Configuration", "Configuration layering".

## Files you own

- `config/go.mod`, `config/go.sum`
- `config/config/config.go`: `BaseConfig`, `GetConfig`, file search, layering, merge
- `config/config/env.go`: the `Environment` type and its constants
- `config/config/validate.go`: `ValidationError`, `ParseError`, `MissingProperties`
- `config/config/config_test.go`, `config/config/validate_test.go`

## Functionality

The package is `config`, imported as `{{MODULE_PREFIX}}-config/config`.

**Public API**

```go
type Environment string // EnvironmentLocal "local", EnvironmentDev "dev", EnvironmentProd "prod"

type BaseConfig struct { /* the shared keys, with yaml, env, env-prefix, env-default, and required tags */ }

func GetConfig[T any](env string) (*T, error)
func MissingProperties(v any) ([]string, error)

type ValidationError struct {
    Environment string
    Sources     []string // every source that was read, weakest first, ending with "environment variables"
    Fields      []string // YAML property paths that are required and empty, in declaration order
}
type ParseError struct {
    Source string // file path, or "environment variables"
    Err    error
}
func (e *ParseError) Unwrap() error
```

**Behavior**

- Implement the five steps and every rule under "Configuration layering".
- `BaseConfig` marks every shared key except `environment.name` as `required:"false"`. The port has the default `{{HTTP_PORT}}`.
- A service type may embed `BaseConfig` with `yaml:",inline"`, embed it without a tag, or not embed it. The merge step fills the embedded fields in the first two cases. The base file is loaded and validated in all three.
- Pass a pointer to a struct to `cleanenv.ReadEnv`. A pointer to a pointer disables every `env` tag without an error.
- Decode files with `yaml.v3` directly so that the decoder error stays reachable through `errors.As`.
- `MissingProperties` accepts a struct or a pointer to a struct. It returns an error for nil and for any other kind.
- The walk descends through pointers, structs, slices, arrays, and maps. A struct with no exported fields, such as `time.Time`, is never reported.
- The package never prints and never exits. Every failure is a returned error.

**Tests**

Use temporary directories, `t.Chdir`, and `t.Setenv`. Cover:

- Precedence: base file, then service file, then environment variable, for the same key.
- A service file that sets one key of a section keeps the other keys of that section from the base file.
- A file found in the parent and in the grandparent directory.
- No files: values come from environment variables and defaults.
- An empty service file is valid.
- Malformed YAML returns a `ParseError` that names the file and unwraps to the decoder error.
- A missing required property returns a `ValidationError` with the exact property path.
- `required:"false"` on a field and on a subtree; `required:"true"` inside an optional subtree.
- Property path naming: tag with options, no tag, `yaml:"-"`, embedded struct, slice index, map key.
- A service type that does not embed `BaseConfig` still gets base validation.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/config`.

- `gofmt -l .` prints nothing.
- `go vet ./...` and `go test ./...` pass.
- `go doc ./config GetConfig` shows a doc comment that explains precedence.

## Out of scope

Service-specific keys, PASETO keys parsing, and logging. They belong to `service-core`.
