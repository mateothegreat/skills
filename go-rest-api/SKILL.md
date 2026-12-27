---
name: go-restapi
description: Generate a complete Go REST API repository from an application specification. Use when the user asks to build, scaffold, or generate a new REST API, a backend service, or a Go API with PostgreSQL, sessions, RBAC, OpenAPI/Swagger, status workflows, an audit log, or Kubernetes deployment manifests. Also use when the user says "/api", mentions the meta-prompt build, or references an input file for a new service.
---

# Go REST API builder

This skill orchestrates a multi-package Go REST API build. It does not generate code inline; it runs the sub-prompts in dependency order and checks each result.

## Files

| File                   | Purpose                                                                  |
| ---------------------- | ------------------------------------------------------------------------ |
| `meta.md`              | Orchestration rules, user inputs, build plan. The entry point.           |
| `requirements.md`      | Stack, package reference, architecture, conventions, spec schema, gates. |
| `input.md`             | Worked example of a filled-in input file (the ChefAnna content API).     |
| `subprompts/<name>.md` | One isolated unit of work each.                                          |

## Input

The text that follows `/api` is the requirements for the build. It takes one of three forms:

- **Free-form requirements.** Prose that describes the application. Derive the inputs from it as step 2 describes.
- **An input file.** A path to a file in the format of `input.md`, or inline YAML for `APP_SPEC`. Read the inputs from it and use it in place of `input.md`.
- **Nothing.** Ask the user to describe the application, as "Resolving inputs" in `meta.md` says.

Treat `input.md` only as a format reference. Never build from its content unless the user names it.

## How to run

1. Read `meta.md` in this skill directory, then read `requirements.md` fully.
2. Resolve the inputs from the requirements:
   - Take every input that the requirements state, such as `PROJECT_NAME`, `MODULE_PREFIX`, a port, or a deployment target.
   - When the requirements are free-form, write `APP_SPEC` from them in the schema under "Application specification" in `requirements.md`: the roles and permissions, the models and their fields, the endpoints, and the `workflows`, `audit`, and `attachments` sections that the requirements call for.
   - Select the optional `FEATURES` that the requirements call for. Every input that the requirements do not set keeps the default listed in `meta.md`.
3. Ask the user for what is still missing, once, in one message: each required input without a value, and each decision that the specification needs and the requirements do not settle. Do not guess a module path. Do not add roles, records, or rules that the requirements do not state.
4. When you wrote `APP_SPEC` yourself, show it to the user together with the resolved inputs, and wait for approval before the first sub-prompt.
5. Follow the build plan in `meta.md`, dispatching each sub-prompt in dependency order and stopping when a check fails.
6. Write the generated repository to `OUTPUT_DIR`, which defaults to `./out/{{PROJECT_NAME}}` relative to the current workspace, not to this skill directory.

Paths inside `meta.md` and the sub-prompts are relative to this skill directory. Resolve them against the directory holding this file.
