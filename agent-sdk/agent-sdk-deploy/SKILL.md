---
name: agent-sdk-deploy
description: >-
  Deploy or redeploy an Agent SDK project to Cursor-managed hosting
  using the cursor-agent-sdk MCP tools in Cloud Agents, or the CLI
  with an attached service account in CI. Use when asked to deploy,
  redeploy, publish, or update a hosted Agent SDK agent.
paths:
  - "**/{bot,agent}/{agent,instructions,instrumentation,storage,otel,artifacts,result}.{ts,mts,js,mjs}"
  - "**/{bot,agent}/instructions.md"
  - "**/{bot,agent}/instructions/*.md"
  - "**/{bot,agent}/instructions/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/tools/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/skills/*.md"
  - "**/{bot,agent}/skills/*/SKILL.md"
  - "**/{bot,agent}/skills/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/extensions/**/*.md"
  - "**/{bot,agent}/extensions/**/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/mcp-connections/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/host-connections/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/subagents/*/**/*.md"
  - "**/{bot,agent}/subagents/*/**/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/channels/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/schedules/**/*.md"
  - "**/{bot,agent}/schedules/**/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/reminders/**/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/hooks/**/*.{ts,mts,js,mjs}"
  - "**/{bot,agent}/playground/tools/*.{ts,tsx}"
  - "**/evals/evals.config.{ts,js}"
  - "**/evals/**/*.eval.{ts,js}"
metadata:
  version: "0.8.7"
---

# Deploy an Agent SDK agent

Use this skill only after a person asks for a deployment. It deploys a
pushed Git ref to Cursor-managed hosting. Local files never upload.

Choose the deploy path for your environment:

- **Cloud Agent with `cursor-agent-sdk` MCP tools (preferred):** use
  `cursor-agent-sdk-deploy_agent` and `cursor-agent-sdk-get_deployment`.
  Cursor authenticates as the signed-in user, so no API key or service
  account enters the VM. Never ask the user to add
  `CURSOR_SERVICE_ACCOUNT_KEY` or any `CURSOR_*` secret to a Cloud Agent
  environment.
- **CI or environment with an attached service account:** use the pinned
  CLI flow under "Deploy with an attached service account (CI / CLI)"
  when `CURSOR_SERVICE_ACCOUNT_KEY` is present and the MCP tools are not
  available.

## Gather the target

Resolve these values from the request and checkout:

- Agent directory. Default to the current directory only when it contains
  one Agent SDK project.
- Deployment slug. Default to the normalized directory name.
- Git ref. Default to the exact pushed `HEAD` commit (or the pushed
  branch the person named).
- Team. Omit `teamId` in MCP calls to use the caller's active or personal
  team; in CLI deploys, use the service account's team unless the request
  names another.
- Cursor-event repositories (when an SCM-channel agent watches
  repositories other than its source repository, or watches multiple
  repositories).

Ask one focused question when the target or requested ref is ambiguous.
Do not ask for values the checkout or existing deployment supplies.

## Pin pushed source

Find the Git root and commit:

```bash
GIT_ROOT="$(git -C "$AGENT_DIR" rev-parse --show-toplevel)"
SOURCE_REF="$(git -C "$GIT_ROOT" rev-parse HEAD)"
git -C "$GIT_ROOT" status --short
git -C "$GIT_ROOT" branch -r --contains "$SOURCE_REF"
```

Use a ref from the request instead of `SOURCE_REF` when the person names
one. Confirm the selected commit exists on the remote. If intended
changes are uncommitted or unpushed, stop and explain they will not ship.
Do not commit or push unless the request includes that work.

## Deploy with `cursor-agent-sdk` MCP tools (Cloud Agents)

When `cursor-agent-sdk-deploy_agent` is available, prefer it over the
CLI.

Pass `repositories` when an SCM-channel agent watches a repository
other than its source repository, or more than one. Name each with its
host, for example `github.com/<owner>/<name>`. When `repositories` is
omitted, a deploy infers only the source repository from
`repositoryUrl`, and a channel for another host then watches nothing.
The team must be able to reach each named
repository: a GitHub repository needs Cursor's GitHub App installed on
it for the team. If the deploy fails on a named repository, report
`lastError` and ask the person to install the app on that repository or
name another one. Do not retry unchanged.

Each deploy replaces the deployment's watched repositories, and
`cursor-agent-sdk-get_deployment` does not return them. Before
redeploying an SCM-channel deployment, pass the full list again from
the project or the request. When neither names it, ask the person which
repositories the deployment watches before calling
`cursor-agent-sdk-deploy_agent`.

1. Validate the project before deploying:

   ```bash
   npx --yes "@grok/agent-sdk@0.8.7" validate --dir "$AGENT_DIR"
   ```

   Stop on validation errors. Review hosting warnings about secret names,
   egress domains, and channel configuration before continuing.

2. Resolve the credential-free normalized HTTPS `repositoryUrl` (strip
   any embedded userinfo or tokens and never print a remote URL that
   contains credentials) and the repo-relative `agentDir`.

3. Show the person the target (`slug`, `repositoryUrl`, `ref`,
   `agentDir`, and `repositories` and `teamId` if set), then call
   `cursor-agent-sdk-deploy_agent` with those arguments.

4. Check the returned `status`. Do not treat `pending`, `accepted`, or
   `deploying` as success. Poll `cursor-agent-sdk-get_deployment` with
   `slug` (and `teamId` if set) until `status` is `running`, `failed`, or
   `stopped`.

5. Finish only when `status` is `running`. Report the `slug`,
   `generation`, pinned `ref`, and the clickable `playgroundUrl` and
   `managementUrl` returned by `cursor-agent-sdk-deploy_agent` or
   `cursor-agent-sdk-get_deployment` verbatim (do not construct URLs by
   hand). The MCP response omits any one-time alias token so no secret
   enters the chat transcript; token rotation stays in the dashboard. On
   failure, report `status` and `lastError` without retrying a different
   ref.

## Deploy with an attached service account (CI / CLI)

Use this path only in CI or environments that explicitly attach
`CURSOR_SERVICE_ACCOUNT_KEY` (when `cursor-agent-sdk-deploy_agent` is
not available).

Use the package name and version embedded in the installed skill. Do not
use a floating npm tag or a workspace build of the CLI.

Follow the `agent-sdk-cli` skill for `--json`, exit codes, `--fields`, and
`--dry-run`.

### Use the attached service account

Continue only when `CURSOR_SERVICE_ACCOUNT_KEY` is present. Never print
the value. Do not run `agent-sdk login`.

On Linux and macOS, run every Agent SDK command through this wrapper:

```bash
BDK_VERSION="0.8.7"
BDK_PACKAGE="@grok/agent-sdk"
case "$BDK_VERSION" in
  __BDK_V*)
    echo "The Agent SDK deploy skill is not bound to a package version." >&2
    exit 1
    ;;
esac
case "$BDK_PACKAGE" in
  __BDK_P*)
    echo "The Agent SDK deploy skill is not bound to a package name." >&2
    exit 1
    ;;
esac

run_bdk() {
  env -u NODE_OPTIONS -u CURSOR_API_KEY \
    CURSOR_API_KEY_FILE=/dev/null \
    npx --yes "${BDK_PACKAGE}@${BDK_VERSION}" "$@"
}
```

The installed copy pins the release it came from. The wrapper isolates that
published CLI and the attached service account. The presence check prevents a
stored personal login from being used when the attachment is missing.

Verify the principal before any write:

```bash
test -n "${CURSOR_SERVICE_ACCOUNT_KEY:-}" || {
  echo "No attached Cursor service account." >&2
  exit 1
}
run_bdk whoami --json
```

Continue only when `credentialSource` is `service-account`. Record the
team and complete service-account ID for the final report. Stop on an
authentication, team-access, repository-scope, or hosting-entitlement
error.

The CLI infers the normalized HTTPS `origin`, agent path, and slug from
`--dir`. Pass `--repo`, `--path`, or `--slug` when the request overrides
the inferred value. Never print a remote URL that contains credentials.

### Preserve deployment inputs

A redeploy replaces its source and the repositories it watches. Preserve
the existing `repositories` unless the request or project changes them.
Reapply each value with:

```text
--cursor-events-repo <owner/repo>
```

Egress domains come from `hosting.egressDomains` in the agent config, not
from a flag.

Read only the watched repositories. The full JSON output can contain
credentials:

```bash
run_bdk deployment get "$SLUG" --json --fields repositories
```

For a new SCM-channel deployment, ask which repositories should wake the
agent when the project does not declare the answer. The source repository
is not always the event repository.

### Validate, deploy, and verify

Validate with the same published package and principal:

```bash
run_bdk validate --dir "$AGENT_DIR"
```

Stop on validation errors. Review hosting warnings about secret names,
egress domains, and channel configuration before continuing.

Preview the deploy of the pinned source. Add the preserved or requested
repeatable flags:

```bash
run_bdk deploy \
  --dir "$AGENT_DIR" \
  --ref "$SOURCE_REF" \
  --dry-run --json
```

The dry run sends no change. It prints the request it would send. Show
the slug, ref, and repositories from it to the person. Then run the same
command without `--dry-run --json`.

The command waits for a terminal deployment state. Do not treat
`pending`, `accepted`, or `deploying` as success. If the command is
interrupted, resume inspection with:

```bash
run_bdk deployment get "$SLUG" --json --fields status,lastError
```

Repeat until `status` is `running`, `failed`, or `stopped`.

A first deployment prints a one-time alias token. Never paste it into
chat or expose it in an agent-captured terminal. Before a first deploy,
ask for a secure destination or ask the person to run the final command
in a private terminal. When writing the token, use mode `0600` and print
only the path. Redeploys do not print the token. JSON deployment output
can also contain credentials, so filter it before display.

Finish only when the deployment reports `running`. Report the slug,
team, generation, pinned ref, and complete service-account ID. On
failure, report the deployment status and sanitized error without
retrying a different ref or principal.
