---
name: agent-sdk-audit
description: >-
  Audit an existing Agent SDK agent without changing it: version and
  upgrade path, hosted state and secrets, retries and duplicate side
  effects, the deterministic-path budget, channels, evals, and latency.
  Writes a ranked architecture review with no secret values. Use when
  asked to audit, review, health-check, or plan an upgrade of an agent.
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

# Audit an Agent SDK agent

An audit reads the project and writes one report. It changes no project
file, runs no `write` or `destructive` command, and deploys nothing. Edit
code only when the person asks for it after the report (see "After the
report").

Follow `skills/cli/SKILL.md` for every `agent-sdk` command. The
invariants the checklist relies on are in `skills/framework-map/SKILL.md`.

## Pick the target

- The agent folder: the folder with `bot/agent.ts`, or `agent/agent.ts`
  in older projects. In a folder of several agents, audit each one and
  give each its own section in the report.
- The deployment slug, when the person names one or the repo states it.
  Without a slug, audit the source only.

Ask one question only when the target is ambiguous.

## 1. Inventory

Read every file the agent loads: `agent.ts`, `instructions.md`, and the
`tools/`, `skills/`, `channels/`, `extensions/`, `mcp-connections/`,
`host-connections/`, `hooks/`, `schedules/`, `reminders/`, `subagents/`,
and `lib/` folders. Also read `package.json`, the lockfile, and `evals/`.

```bash
git -C <agent-dir> rev-parse HEAD
git -C <agent-dir> status --short
agent-sdk validate --dir <agent-dir>
agent-sdk info --dir <agent-dir> --json
```

`info --json` lists the tools, extensions, channels, and secret names the
agent really loads. Compare it with what `instructions.md` tells the
model to use.

## 2. Package version

Read the installed version from the lockfile, or with
`npm ls @grok/agent-sdk --depth=0`. Deploys build from Git, so the
committed lockfile is what the next deploy runs. Read the newest release
with `npm view @grok/agent-sdk version`. This skill shipped with
`0.8.7`.

Read the changelog from the installed version to the newest. The public
page (`docs/changelog.md`) can lag the newest release. The package itself
carries every entry: run `npm pack @grok/agent-sdk@<newest>` in a
temporary folder and read `changelog.md` under `package/docs/` in the
tarball. For each release, note the "Breaking changes", "Behavior
changes", and "Minimum versions" sections, and the fixes and features
that touch what this project uses. Most Cursor hosting fixes take effect
only after a redeploy on the new version, so say when a deployment needs
one. Skip entries for features the project doesn't use.

When the project depends on the legacy alpha package, runs the legacy
CLI, or sets `architecture: "v1"`, the upgrade is a migration. Point to
`skills/migrate-v2/SKILL.md` and still audit the rest.

## 3. Hosted deployment

Skip this step without a slug. In a Cloud Agent with the
`cursor-agent-sdk` MCP tools, call `cursor-agent-sdk-get_deployment` with
the slug. Otherwise use the CLI. Always pass `--fields`, because the full
output can hold credentials:

```bash
agent-sdk deployment get <slug> --json --fields status,releaseId,repositories,secretNames,lastError
agent-sdk secret list <slug> --json
```

Compare the secret names set on the deployment with the names the code
reads. When neither the MCP tools nor a Cursor credential is available,
say so in the report and go on.

## 4. Review

Work through each area. Record a finding only with a file and line, or a
command result, that shows it.

| Area | Look for | Why it matters |
| --- | --- | --- |
| State | Module-scope `Map`, `Set`, `let`, or caches that handlers write; files written to local paths, `/tmp`, or `ctx.stateRoot` that a later event reads | On Cursor hosting a later event can run in a new process. Use `ctx.host.kv` for state and `ctx.host.files` for bytes. |
| Secrets | `process.env` reads at module scope; literal keys or fallback tokens; SCM credentials that aren't `{ secretName }`; names the code reads but `hosting.secretNames` doesn't declare | Secrets arrive per request, after modules load. A literal in Git is a leak. |
| Side effects and retries | External writes with no dedupe record in `ctx.host.kv`; tools without `effect`; cloud agent launches without a stable `agentId` | A retried delivery runs the turn again. A launch without a stable `agentId` can start a second cloud agent on a retry. |
| Deterministic-path budget | Reply or prose builders in `.ts`; `lib/` and `tools/` much larger than `instructions.md` and `skills/`; code that makes calls the model should make | Code owns gates, dedupe, auth, evidence, and hard caps. The model owns wording and judgment. See `skills/create-agent/SKILL.md`. |
| Instructions and tools | Tool names in `instructions.md` that `info` doesn't list; vague tool descriptions; input fields without `.describe()` | The model can only use what it can find and understand. |
| Channels and connections | Channel setup that its skill marks unsupported or outdated; MCP connections that need `advertiseTools: true`; hosts the code calls that `hosting.egressDomains` doesn't list; peers reached through a URL secret instead of `defineConnection({ agent })` | These fail only once the agent is hosted. |
| Evals | No `evals/` at the project root; no case for the main path or for a past failure | Without evals, an upgrade or a prompt change can't be checked. See `skills/evals/SKILL.md`. |
| Latency and cost | Independent awaits in host code that run one after another; large evidence put in the prompt instead of `workspaceFiles`; tools that one turn calls many times; schedule handlers near the 26-minute limit | Check with a saved trace before you claim a slowdown. |

`agent-sdk run` and `agent-sdk eval` spend model credits and need a
Cursor credential. Run them only when the person allows it. Otherwise
review traces they already have (`agent-sdk session get --file <trace>`).

## 5. Write the report

Write `AGENT_SDK_ARCHITECTURE_REVIEW.md` in the agent folder, unless the
person names another path. People share this file, so keep secrets out:

- Never copy a secret value, API key, token, alias token, password,
  private key, or a URL that holds credentials. Name the variable and the
  file and line instead.
- Quote no session content, user messages, or customer data from traces
  or logs.
- Before you finish, reread the report for any value copied from code,
  `.env` files, or command output.

```markdown
# Agent SDK architecture review: <slug>

- Commit: <sha> (<clean | uncommitted changes>)
- Package: @grok/agent-sdk <installed> (newest: <version>)
- Deployment: <status and release | not checked, and why>

## Summary
<3-5 sentences: the biggest risks and the upgrade in one line.>

## Findings
| # | Severity | Area | Where | Finding | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | High | State | `bot/tools/x.ts:7` | ... | ... |

## Upgrade path
<Target version, the changelog entries that apply, breaking changes to
handle, and whether the deployment needs a redeploy.>

## Features worth adopting
<Only features this agent would use, each with the release that added it.>

## Checks run
<Each command and its result. What you skipped, and why.>
```

Severity:

- **High:** breaks or repeats work on Cursor hosting, leaks a secret, or
  loses data.
- **Medium:** misses a fix or feature that applies, slows turns, or makes
  changes hard to check.
- **Low:** style and maintenance.

Leave the report uncommitted unless the person asks you to commit it.
End with the report path, the High findings, and the upgrade path.

## After the report

Change code only when the person asks, one pull request per change, and
deploy nothing from it.

- Migration from architecture v1: `skills/migrate-v2/SKILL.md`.
- Version bump: `npm install @grok/agent-sdk@<target>`, commit the
  lockfile, and handle each breaking change the report lists. Then run
  `agent-sdk validate`, `npx tsc --noEmit`, and the project's evals.
- Quality or latency work: `skills/hillclimb/SKILL.md`.
- Missing evals: `skills/evals/SKILL.md`.
- Redeploy after merge: `skills/deploy/SKILL.md`.
