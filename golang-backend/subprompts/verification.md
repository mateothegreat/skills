# Sub-prompt: Verification

Prove that the finished build works end to end. Run every gate, start the real service against a real database, exercise every route as every role, and write the `README.md` from what you verified. This sub-prompt changes no application code.

## Options

| Option             | Source                                                                                                                            |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| Routes to exercise | The built-in routes of the selected features, and every entry under `endpoints`, `workflows`, and `attachments` in `{{APP_SPEC}}` |
| Roles to test      | `rbac.roles` in `{{APP_SPEC}}`                                                                                                    |
| Database           | `{{DATABASE_URI}}`; the checks use a separate database on the same server                                                         |
| Port               | `{{HTTP_PORT}}`                                                                                                                   |

## Needs

Every sub-prompt that ran.

## Read first

In `requirements.md`: "Scope", "Responses and status codes", "Feature reference" for each selected feature, "Quality gates". Read the application specification in full.

## Files you own

- `scripts/verify.sh`: the checks below as a repeatable script
- `README.md`

## Functionality

**Static gates**

Run in each of the three modules and record the output:

- `gofmt -l .` prints nothing.
- `go vet ./...` passes.
- `go build ./...` passes.
- `go test ./...` passes with `TEST_DATABASE_URI` set. Report the number of skipped tests; it must be zero when a database is available.

Then check the structure:

- No handler file calls `database.DB` or imports `gorm`. Database access is in application functions only.
- No application function takes `*echo.Context`.
- `PasetoParse` appears only in the session middleware. `PasetoSign` appears only in the `sessions` package.
- No file outside `rbac` contains a role name or a permission name as a string literal.
- No domain package imports another domain package.
- A search of the tracked files finds no key, password, or token value.

**Runtime setup**

1. Create a database named `{{PROJECT_NAME}}_verify` on the server of `{{DATABASE_URI}}`.
2. Start the service with `DATABASE_URI` set to that database and `STORAGE_DIR` set to a temporary directory. The environment variables override the configuration files.
3. Wait for `/readyz` to respond 200.
4. Create one user per role with the CLI, each with a random password. Create a second user for each role that an ownership rule concerns.
5. Log in as each user and keep the tokens in shell variables. Never print a token or a password.

**Runtime checks**

Write each check as: the request, the expected status, the expected body or body property. Derive the checks from the specification.

- **Probes**: `/livez`, `/readyz`, `/startupz` respond 200.
- **Authentication**: a protected route without a token, with a malformed token, and with a token signed by another key each respond 401 with `invalid or expired session`. A wrong password responds 401. `GET /users/me` returns the right email and roles for each user.
- **Permissions**: for every route that names a permission, a role without it receives 403 with the permission name, and a role with it does not.
- **Each endpoint entry**: the success case; each error case of its action (invalid body, failed validation, invalid enum value, missing record, missing parent); the ownership rule with the owner, a bypass role, and another user; for `search`, a match, no match (`[]`), and the size fallback.
- **Each workflow**: one full path of allowed transitions from the initial value to a final value; a transition to the current value; a transition that is not allowed (409 with the from and to values); an unknown value (400).
- **Audit log**, when selected: after the calls above, the subject's trail contains one entry per mutation, with the right kind, field, old value, new value, and actor, and no entry for a call that changed nothing.
- **Attachments**, when selected: upload a small file, list it, download it and compare the bytes, delete it, and download again (404). Upload without a file. Upload a file one byte above the maximum when the maximum is at most 64 MiB (413). Confirm that no response contains the storage path.
- **User administration**, when selected: search, get, replace roles, an unknown role (400), and the effect of a role change on a permission check with a new login.
- **Entra ID login**, when selected: without configuration, the initiate route responds 500. Report the real sign-in as not verified.
- **OpenAPI**, when selected: `/swagger/doc.json` lists every route that the checks exercised.
- **Shutdown**: SIGTERM stops the service within 15 seconds with the exit code 0.

**Cleanup**

Stop the service, drop the database `{{PROJECT_NAME}}_verify`, and remove the temporary storage directory. Run the cleanup also when a check fails.

**`scripts/verify.sh`**

- Runs the runtime setup, the runtime checks, and the cleanup without interaction.
- Prints one line per check with `PASS` or `FAIL`, and exits with a non-zero code when any check fails.
- Reads the database address from the environment and holds no secret.

**`README.md`**

Write it from the verified state. It covers, in this order:

1. What the service does, in two or three sentences, from the specification.
2. Requirements: Go, Docker, and the optional tools.
3. Quick start: start the database, create the configuration files from the examples, generate the keys, run the server, create the first user, log in.
4. Configuration: the keys and environment variables in use.
5. The route table: method, path, permission, and a one-line purpose.
6. Roles and permissions.
7. Development commands: the makefile targets, the tests, `scripts/verify.sh`.
8. Deployment, when selected.

Every command in the `README.md` is one that you ran successfully.

## Acceptance checks

- Every static gate passes.
- `scripts/verify.sh` exits with 0 and prints no `FAIL` line.
- After the run: no process listens on `{{HTTP_PORT}}`, and the database `{{PROJECT_NAME}}_verify` does not exist.

## Report

Add to the standard report: a table of every check with its result, the list of checks that were skipped and the reason, and every difference between the observed behavior and `requirements.md`. Do not fix a difference yourself. Name the sub-prompt that owns the code so that the orchestrator can run it again.

## Out of scope

Changes to application code, load tests, and security scans.
