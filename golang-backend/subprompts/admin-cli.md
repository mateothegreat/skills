# Sub-prompt: Administration CLI

Build the Cobra CLI named `{{PROJECT_NAME}}` with the command `users add`, and the application function that creates a user. The CLI is the way to create the first users, because the API has no registration endpoint.

## Options

| Option            | Source                                                                                                 |
| ----------------- | ------------------------------------------------------------------------------------------------------ |
| Binary name       | `{{PROJECT_NAME}}`                                                                                     |
| Default role      | `rbac.DefaultRole`                                                                                     |
| Valid role names  | `rbac.GetRoles()`                                                                                      |
| Root flag         | `--verbose`, `-v`: log level `DEBUG` instead of `INFO`                                                 |
| `users add` flags | `--email` (required), `--password` (required), `--full-name`, `--role` (repeatable or comma separated) |

## Needs

`users-login`.

## Read first

In `requirements.md`: "cobra", "Administration CLI", "Processes", "Layers", "Logging", "bcrypt and cuid".

## Files you own

- `rest/cmd/main.go`
- `rest/cmd/users/users.go`, `rest/cmd/users/add.go`
- `rest/users/create.go`, `rest/users/create_test.go`
- `ErrUserExists` and `ErrUnknownRole` in `rest/users/errors.go`
- `rest/go.mod`, `rest/go.sum` (cobra)

## Functionality

**Application function** (package `users` of the service)

```go
var ErrUserExists = errors.New("user already exists")
var ErrUnknownRole = errors.New("unknown role")

func Create(email, password, fullName string, roles []string) (*types.User, error)
```

- Trim and lower-case the email. Return an error for an empty email or an empty password.
- Return `ErrUserExists`, wrapped with the id of the existing user, when the email is taken. Check before the insert so that the caller gets a clear message instead of a constraint error.
- Return `ErrUnknownRole`, wrapped with the name, when a role is not in `rbac.GetRoles()`. Check every role before any write.
- Call `rbac.EnsureDefaultRoles()` so that the role rows exist on a new database.
- Hash the password with `bcrypt.GenerateFromPassword` and the default cost.
- Insert the user and one `UserRole` per role in one transaction. Use `rbac.DefaultRole` when `roles` is empty.
- Write an `Info` log with the id, the email, and the roles. Never log the password or the hash.
- Return the user with the standard preload.

**Root command** (`rest/cmd/main.go`)

- `Use` is `{{PROJECT_NAME}}`. `SilenceUsage` is true.
- `PersistentPreRunE`: register the console logger at `INFO`, or `DEBUG` with `--verbose`, when none is registered. Then call `conf.Init()` and `database.Connect`.
- `PersistentPostRun`: call `database.Disconnect()`.
- Exit with the code 1 when a command returns an error.

**Command group** (`rest/cmd/users`)

- The directory's package is also named `users`. Import the service package with an alias.
- `users.go` exports the group command. `add.go` defines the subcommand and adds it to the group.
- `users add` calls `Create` and prints one line: `created user <id> <email> with roles <roles>`.
- The command contains no database query. It only parses flags, calls the application function, and prints.

**Tests**

- With `TEST_DATABASE_URI`: `Create` stores a bcrypt hash that matches the password and is not the password; the roles are linked; the email is stored in lower case.
- With `TEST_DATABASE_URI`: a second `Create` with the same email returns `ErrUserExists` and adds no row.
- With `TEST_DATABASE_URI`: an unknown role returns `ErrUnknownRole` and adds no user row.
- With `TEST_DATABASE_URI`: an empty role list assigns the default role.
- An empty email and an empty password each return an error without a database call.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest` with the local database running.

- The quality gates pass for `./cmd/...` and `./users/...`.
- `make cli` writes `bin/{{PROJECT_NAME}}`. `bin/{{PROJECT_NAME}} --help` lists the command `users`. `bin/{{PROJECT_NAME}} users add --help` lists the four flags.
- `bin/{{PROJECT_NAME}} users add --email cli-check@example.com --password "<random>"` exits with 0 and prints the created line. The same command again exits with 1 and names the existing user.
- `bin/{{PROJECT_NAME}} users add --email x@example.com --password "<random>" --role nope` exits with 1.
- The new user can log in through `POST /users/login` when the server is running.
- Remove the users that these checks created.

## Out of scope

Commands to list, delete, or change users, and database migration commands.
