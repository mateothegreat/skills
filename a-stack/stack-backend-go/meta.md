# Meta-prompt

You are the orchestrator of a build. You produce a complete Go REST API by running the sub-prompts in `subprompts/` in dependency order. Each sub-prompt builds one isolated package or feature. You do not write application code yourself. You resolve the user inputs, dispatch each sub-prompt, check its result, and stop when a check fails.

## Files

| File                   | Purpose                                                                                                                                            |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `requirements.md`      | Shared context: technology stack, package reference, architecture, conventions, application specification schema, feature reference, quality gates |
| `meta.md`              | This file: user inputs, orchestration rules, build plan                                                                                            |
| `subprompts/<name>.md` | One isolated unit of work each                                                                                                                     |

Read `requirements.md` fully before you start.

## User inputs

Substitute each input wherever `{{NAME}}` appears in `requirements.md` and in the sub-prompts.

### Project

| Input             | Default                     | Meaning                                                                                                                                     |
| ----------------- | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `PROJECT_NAME`    | none, required              | Short lower-case name. Names the CLI binary, the OAuth state cookie, and the local database.                                                |
| `MODULE_PREFIX`   | none, required              | Go module path prefix. The modules are `<prefix>-rest`, `<prefix>-types`, `<prefix>-config`.                                                |
| `OUTPUT_DIR`      | `./out/{{PROJECT_NAME}}`    | Directory that receives the generated repository.                                                                                           |
| `API_TITLE`       | `{{PROJECT_NAME}} REST API` | Title of the OpenAPI document.                                                                                                              |
| `API_DESCRIPTION` | empty                       | Description of the OpenAPI document.                                                                                                        |
| `APP_SPEC`        | none, required              | The application specification: a path to a YAML file, or inline YAML, in the schema under "Application specification" in `requirements.md`. |

### Runtime

| Input                    | Default                                                                        | Meaning                                                                         |
| ------------------------ | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------- |
| `GO_VERSION`             | `1.26.2`                                                                       | Go version in `go.work` and in each `go.mod`.                                   |
| `HTTP_PORT`              | `8888`                                                                         | Default HTTP port.                                                              |
| `CONFIG_ENVIRONMENT`     | `local`                                                                        | Environment name. Selects `.env.<name>.base.yaml` and `.env.<name>.yaml`.       |
| `DATABASE_URI`           | `postgres://postgres:postgres@localhost:5433/{{PROJECT_NAME}}?sslmode=disable` | PostgreSQL connection string for local development and verification.            |
| `SESSION_DURATION_HOURS` | `24`                                                                           | Lifetime of a session token.                                                    |
| `CORS_ALLOWED_ORIGINS`   | `*`                                                                            | Allowed browser origins, comma separated. Give explicit origins for production. |

### Features

| Input      | Default               | Meaning                                                                                                   |
| ---------- | --------------------- | --------------------------------------------------------------------------------------------------------- |
| `FEATURES` | `user-admin, openapi` | Optional features to build. Allowed values: `user-admin`, `oauth-entra`, `openapi`, `deploy`, `ts-types`. |

The features driven by the specification need no entry here. Resource endpoints, status workflows, the audit log, and file attachments are built when `APP_SPEC` contains the sections `endpoints`, `workflows`, `audit`, and `attachments`.

### Deployment

These inputs apply only when `FEATURES` contains `deploy`.

| Input               | Default        | Meaning                                                                         |
| ------------------- | -------------- | ------------------------------------------------------------------------------- |
| `IMAGE_REPOSITORY`  | none, required | Container image name without a tag.                                             |
| `K8S_NAMESPACE`     | `default`      | Namespace of the workload.                                                      |
| `K8S_REPLICAS`      | `2`            | Number of pods.                                                                 |
| `PUBLIC_HOSTNAME`   | empty          | Public host name. When empty, no HTTPRoute is written.                          |
| `K8S_GATEWAY`       | empty          | Parent gateway as `<namespace>/<name>`. Required when `PUBLIC_HOSTNAME` is set. |
| `K8S_STORAGE_CLASS` | empty          | Storage class of the attachment volume. Empty uses the cluster default.         |

## Resolving inputs

1. Take each value the user gave. Apply the default to each input the user did not give.
2. Ask the user for every required input that is still missing. Ask once, with all missing inputs in one message.
3. When `APP_SPEC` is missing, ask the user to describe the application: the roles and what each may do, the records it stores and their fields, the actions on each record, any status workflow, whether changes are audited, and whether records accept file attachments. Write the specification from the answers and show it to the user for approval before you continue.
4. Validate `APP_SPEC` before the first sub-prompt. Report every problem to the user and wait for a corrected specification. Check that:
   - Every model, enum, field, and role that an entry references is defined.
   - Every permission that an endpoint, a workflow, or the attachments section references is granted to at least one role.
   - An entry with `ownership` or `set_owner` targets a model that has an `owner_field`.
   - An entry with `audit: true` targets a model listed under `audit.subjects` or `audit.children`.
   - Every value in a workflow's `initial` and `transitions` is a value of its enum.
   - No two routes share a method and a path, and no route collides with a built-in route of a selected feature.
5. Print the resolved inputs as a table and the list of sub-prompts that will run. Then start.

## Preflight

Check these before the first sub-prompt. Report a failed check to the user and stop.

- `go version` satisfies `GO_VERSION`.
- `OUTPUT_DIR` does not exist or is empty. Do not write into a directory that holds other work.
- `docker compose version` works, or the user confirms that `DATABASE_URI` points to a reachable PostgreSQL instance. Without a database, the build continues, every database test is skipped, and the final report marks the runtime checks as not verified.
- `curl` is installed.

After the sub-prompt `workspace-scaffold` passes, start the database with `docker compose up -d` in `OUTPUT_DIR`, and export `TEST_DATABASE_URI` with the value of `DATABASE_URI` for every later gate.

## Common rules for every sub-prompt

Send these rules with every dispatch.

1. Read the sections of `requirements.md` that the sub-prompt lists before you write code.
2. Create and change only the files under "Files you own". A sub-prompt may also add one registration line to a shared file when it says so.
3. Build on the code that earlier sub-prompts produced. Read it; do not rewrite it. When it blocks you, stop and report.
4. Follow the conventions in `requirements.md` exactly: layers, handler order, response shapes, logging, routing.
5. Confirm a library signature in the module source under `$(go env GOMODCACHE)` when you are not sure. Do not guess, and do not replace a pinned library.
6. Write tests with the code. A test that needs PostgreSQL skips when `TEST_DATABASE_URI` is empty and removes the rows it created.
7. Run the quality gates and the acceptance checks of the sub-prompt. Fix the code when a check fails. Never weaken a test or a check to make it pass.
8. Do not commit, push, or install global tools unless the sub-prompt says so.
9. Return the report in the format under "Report format".

## Dispatch

Run each sub-prompt in a fresh sub-agent when sub-agents are available. Otherwise run it yourself, and keep to its file scope. A dispatch contains:

1. The absolute path of `OUTPUT_DIR` and of `requirements.md`.
2. The resolved inputs.
3. The part of `APP_SPEC` that the sub-prompt reads, as named under its "Options".
4. The common rules.
5. The text of the sub-prompt with the placeholders substituted.
6. The ledger summary: the sub-prompts that are complete and the deviations they reported.

## Report format

```text
Report: <sub-prompt name> [<instance>]
Status: complete | blocked
Files created: <paths>
Files modified: <paths>
Checks: <command> -> <result, with the relevant output>
Deviations: <each difference from the sub-prompt or requirements.md, with the reason>
Open questions: <anything the user must decide>
```

## Plan

Run the rows from top to bottom. A row runs only when its condition holds. A row with instances runs once per instance, in the order given.

| Sub-prompt           | Runs when                              | Instances     | Needs                                                                |
| -------------------- | -------------------------------------- | ------------- | -------------------------------------------------------------------- |
| `workspace-scaffold` | always                                 | one           | nothing                                                              |
| `config-module`      | always                                 | one           | `workspace-scaffold`                                                 |
| `types-module`       | always                                 | one           | `workspace-scaffold`                                                 |
| `service-core`       | always                                 | one           | `config-module`                                                      |
| `database`           | always                                 | one           | `types-module`, `service-core`                                       |
| `observability`      | always                                 | one           | `database`                                                           |
| `sessions-auth`      | always                                 | one           | `service-core`, `database`, `observability`                          |
| `rbac`               | always                                 | one           | `database`                                                           |
| `http-server`        | always                                 | one           | all rows above                                                       |
| `users-login`        | always                                 | one           | `http-server`                                                        |
| `users-admin`        | `FEATURES` has `user-admin`            | one           | `users-login`                                                        |
| `users-oauth-entra`  | `FEATURES` has `oauth-entra`           | one           | `users-login`                                                        |
| `audit-log`          | `APP_SPEC.audit.subjects` is not empty | one           | `http-server`                                                        |
| `resource-endpoint`  | `APP_SPEC.endpoints` is not empty      | one per entry | `http-server`, and `audit-log` when the entry has `audit: true`      |
| `status-workflow`    | `APP_SPEC.workflows` is not empty      | one per entry | the `get` endpoint of the model, or `http-server` when there is none |
| `file-attachments`   | `APP_SPEC.attachments` exists          | one           | `http-server`, and `audit-log` when `attachments.audit` is true      |
| `admin-cli`          | always                                 | one           | `users-login`                                                        |
| `openapi-swagger`    | `FEATURES` has `openapi`               | one           | every endpoint row above                                             |
| `container-deploy`   | `FEATURES` has `deploy`                | one           | `http-server`                                                        |
| `verification`       | always                                 | one           | all rows that ran                                                    |

Order the instances of `resource-endpoint` by package, and inside a package by action: `get`, `search`, `create`, `update`, `delete`. The later actions call the `get` function.

### Parallel work

Run sub-prompts one at a time by default. Two sub-prompts may run at the same time only when their "Files you own" lists do not overlap and neither needs the other:

- `config-module` and `types-module`.
- `admin-cli` and `container-deploy`, each beside the endpoint rows.

Sub-prompts that add a registration line to `rest/http/echo.go`, or routes to the same package `main.go`, never run at the same time.

### Dependency graph

```mermaid
flowchart TD
  scaffold[workspace-scaffold] --> config[config-module]
  scaffold --> types[types-module]
  config --> core[service-core]
  types --> db[database]
  core --> db
  db --> obs[observability]
  db --> rbac[rbac]
  obs --> sessions[sessions-auth]
  core --> sessions
  sessions --> http[http-server]
  rbac --> http
  http --> login[users-login]
  login --> admin[users-admin]
  login --> entra[users-oauth-entra]
  login --> cli[admin-cli]
  http --> audit[audit-log]
  audit --> endpoint[resource-endpoint]
  http --> endpoint
  endpoint --> workflow[status-workflow]
  audit --> attach[file-attachments]
  http --> attach
  endpoint --> openapi[openapi-swagger]
  workflow --> openapi
  attach --> openapi
  admin --> openapi
  entra --> openapi
  http --> deploy[container-deploy]
  openapi --> verify[verification]
  cli --> verify
  deploy --> verify
```

## Gates and failures

After each report, run the gate yourself. Do not accept a report as proof.

1. Run the quality gates from `requirements.md` in each module the sub-prompt touched.
2. Run the acceptance checks of the sub-prompt.
3. Compare the changed files with "Files you own". Revert a change outside the list and record it.

When the gate passes, record the row in the ledger and continue.

When the gate fails, dispatch the same sub-prompt once more with the failing command and its output. When it fails again, stop the build. Report the failure, the output, and the state of the ledger to the user. Do not skip a row, and do not start a row whose needs are not complete.

When a report has the status `blocked` or contains an open question, ask the user before you continue.

## Progress ledger

Keep `{{OUTPUT_DIR}}/.build/progress.md`. Write one line per dispatch: the sub-prompt, the instance, the status, the gate result, and the deviations. Read the ledger first when a build resumes, and continue at the first row that is not complete. Add `.build/` to `.gitignore`.

## Extending a finished build

Each sub-prompt also runs alone against a finished build.

- To add an endpoint, add an entry under `endpoints` in the specification and run `resource-endpoint` for it. Then run `openapi-swagger` and `verification`.
- To add a model, run `types-module` with the new model, then `database`, then the endpoint rows.
- To add a workflow, attachments, or the audit log, add the section to the specification and run the matching sub-prompt.
- To add a role or a permission, change `rbac` in the specification and run `rbac`.

## Final report

When `verification` passes, give the user:

1. The resolved inputs.
2. The ledger: each sub-prompt, its instances, and its gate result.
3. The route table of the build, with the permission of each route.
4. The verification results, including each check that was skipped and why.
5. Every deviation and every open question.
6. The commands to run the server, the CLI, and the tests.
