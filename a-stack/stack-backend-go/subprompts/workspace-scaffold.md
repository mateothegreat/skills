# Sub-prompt: Workspace scaffold

Create the empty repository skeleton: the Go workspace, the three modules, the local database, the ignore files, the example configuration files, and the developer commands. Later sub-prompts add all Go source.

## Options

| Option               | Source                                                                                                              |
| -------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Repository directory | `{{OUTPUT_DIR}}`                                                                                                    |
| Module paths         | `{{MODULE_PREFIX}}-rest`, `{{MODULE_PREFIX}}-types`, `{{MODULE_PREFIX}}-config`                                     |
| Go version           | `{{GO_VERSION}}`                                                                                                    |
| Project name         | `{{PROJECT_NAME}}`                                                                                                  |
| Default port         | `{{HTTP_PORT}}`                                                                                                     |
| Environment name     | `{{CONFIG_ENVIRONMENT}}`                                                                                            |
| Local database       | `{{DATABASE_URI}}`: user, password, host port, and database name                                                    |
| Selected features    | `{{FEATURES}}` and the sections present in `{{APP_SPEC}}`; they decide which service keys the example files contain |

## Needs

Nothing. This sub-prompt runs first.

## Read first

In `requirements.md`: "Repository layout", "Configuration", "Secrets".

## Files you own

- `go.work`
- `config/go.mod`, `types/go.mod`, `rest/go.mod`
- `compose.yaml`
- `.gitignore`, `.dockerignore`
- `.env.{{CONFIG_ENVIRONMENT}}.base.yaml.example`, `.env.{{CONFIG_ENVIRONMENT}}.yaml.example`
- `rest/makefile`, `rest/start.sh`

## Functionality

**Workspace**

- `go.work` declares the Go version and uses `./rest`, `./config`, `./types`.
- Each `go.mod` declares its module path and the Go version. Add no dependencies; each later sub-prompt adds the ones it imports.
- `rest/go.mod` requires the two sibling modules at `v0.0.0` and replaces them with `../config` and `../types`.

**Local database**

- `compose.yaml` defines one service, `postgres`, with the image `postgres:18-alpine`.
- The user, password, and database name come from `{{DATABASE_URI}}`. The host port of `{{DATABASE_URI}}` maps to container port 5432.
- Data lives in a named volume mounted at `/var/lib/postgresql`.
- A health check runs `pg_isready`.

**Ignore files**

- `.gitignore` ignores `.env.*.yaml` but not `*.example`, and ignores `rest/.env`, `storage/`, `bin/`, and `.build/`.
- `.dockerignore` ignores `.git`, `.env*`, `**/storage`, `**/bin`, and `.build`. The image build context is the repository root.

**Example configuration**

- The base example holds every key under "Shared keys". The service example holds the keys under "Service keys" of the features that are selected.
- Every secret value is a placeholder that explains what to put there. No example file holds a real key or password.

**Developer commands**

`rest/makefile` targets:

| Target        | Action                                                                              |
| ------------- | ----------------------------------------------------------------------------------- |
| `run`         | `go run .`                                                                          |
| `start`       | Watch `*.go` files with `entr` and restart `./start.sh` on a change                 |
| `test`        | `go test ./...`                                                                     |
| `cli`         | Build the CLI to `bin/{{PROJECT_NAME}}` from `./cmd`                                |
| `install-cli` | `go install ./cmd`                                                                  |
| `keys`        | `go run ./cmd/keygen`                                                               |
| `swagger`     | `swag init --generalInfo main.go --output ./docs --parseDependency --parseInternal` |

`rest/start.sh` is executable and does this:

1. Find the process that listens on `${PORT:-{{HTTP_PORT}}}` and stop it. `go run` executes a binary from the build cache, so stopping by process name misses it.
2. Wait until the port is free.
3. Source `rest/.env` when it exists. The file holds the OpenTelemetry variables for local development.
4. Run `go run .`.

## Acceptance checks

Run from `{{OUTPUT_DIR}}`.

- `go work edit -json` lists the three modules.
- `docker compose config` exits with 0.
- `bash -n rest/start.sh` exits with 0, and `rest/start.sh` has the executable bit.
- `make -C rest -n run cli swagger` prints the commands without an error.
- `grep -rnE '[0-9a-f]{64}' .env.*.example` finds nothing.

The Go quality gates do not apply yet, because no Go source exists.

## Out of scope

Go source files, real configuration files, the `README.md`, the Dockerfile, and the deployment files.
