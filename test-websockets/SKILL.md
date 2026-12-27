---
name: test-websocket-cli
description: Use when the agent needs to verify a WebSocket endpoint or feature — after implementing/modifying WS handlers, subscriptions, real-time events, or reconnect logic — by connecting from the command line and inspecting messages, without a browser.
---

# Test WebSocket (CLI)

Verify WebSocket behavior directly from the terminal — connect, send/receive messages, and inspect framing/timing without spinning up a browser. Faster and more scriptable than driving a browser for anything that isn't UI-dependent.

## Prerequisites

Check for an available client before starting, in this preference order:

1. **`websocat`** — most capable (binary/text frames, ping/pong control, HTTP header injection, exec-on-message). Preferred.
2. **`wscat`** (`npm i -g wscat`) — simpler, widely available if Node is already in the project.
3. **`curl --http1.1 --include -N`** with an `Upgrade: websocket` header — for verifying the handshake only (headers, status code), not full duplex messaging.

```bash
command -v websocat || command -v wscat || echo "no ws client found — installing websocat"
```

If none are installed, install `websocat` (prefer this over `wscat` — no Node dependency, single static binary):

```bash
# check the project's package manager / OS first; examples:
brew install websocat        # macOS
cargo install websocat       # via Rust toolchain
```

## Config

| Setting | Value                                          | Override                                                                          |
| ------- | ---------------------------------------------- | --------------------------------------------------------------------------------- |
| WS URL  | `ws://localhost:5173/ws` (or `wss://` for TLS) | Use the project's actual endpoint — check server code/router for the real path    |
| Auth    | none by default                                | If the endpoint requires a token/cookie/header, obtain one first (see Auth below) |

## Instructions

1. **Confirm the server is up and the endpoint exists**
   - Don't assume — check the process is running and the route is registered before debugging "connection failed" as if it were a protocol bug.

2. **Test the raw handshake first** (fastest signal, isolates handshake-layer bugs from message-layer bugs)

   ```bash
   curl -i -N \
     -H "Connection: Upgrade" -H "Upgrade: websocket" \
     -H "Sec-WebSocket-Version: 13" \
     -H "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \
     http://localhost:5173/ws
   ```

   Expect `HTTP/1.1 101 Switching Protocols`. Anything else (404, 426, 500) means the issue is routing/middleware, not message logic — stop and fix that first.

3. **Authenticate, if required**
   - If the endpoint needs a token: fetch/mint one via the app's normal auth flow (e.g. `curl` the login/token endpoint) and pass it as a query param, `Authorization` header, or cookie depending on how the server reads it.

   ```bash
   websocat "ws://localhost:5173/ws?token=$TOKEN"
   # or
   websocat -H "Authorization: Bearer $TOKEN" ws://localhost:5173/ws
   ```

4. **Connect interactively and exercise the target behavior**

   ```bash
   websocat ws://localhost:5173/ws
   ```

   - Send the specific message(s) relevant to the change just made (e.g. subscribe/join payloads, commands) — type or pipe JSON, one per line.
   - Observe what comes back: correct event shape, expected ordering, no unexpected disconnects.

5. **Non-interactive / scripted verification** (preferred for repeatable checks — use this over interactive mode when validating specific inputs/outputs)

   ```bash
   echo '{"type":"subscribe","channel":"orders"}' | websocat -n1 ws://localhost:5173/ws
   ```

   - `-n1` sends one message and prints one response then exits — good for request/response-style WS APIs.
   - For streaming/event-driven endpoints, connect, send the trigger message, and capture output for a bounded window:

   ```bash
   timeout 5 websocat ws://localhost:5173/ws <<< '{"type":"subscribe","channel":"orders"}'
   ```

6. **Test edge cases relevant to the change**, not just the happy path:
   - Malformed/invalid message payload — server should reject cleanly, not crash or hang.
   - Missing/invalid auth token — should be rejected at handshake or on first message, per the app's contract.
   - Abrupt disconnect / reconnect — if the feature involves reconnect logic, kill the connection mid-session (`Ctrl+C` or `timeout`) and reconnect to confirm state resumes correctly.
   - Concurrent connections — open two clients if the change involves broadcast/multi-subscriber behavior, and confirm both receive expected messages.
   - Idle/ping-pong — if the server expects heartbeats, leave a connection open past the idle timeout and confirm it isn't dropped prematurely (or is, if that's the expected behavior).

7. **Check server-side logs/console in parallel** while testing — WS errors often surface server-side (stack traces on bad payloads) rather than as a clean client-side error.

8. **Report results**
   - State pass/fail per scenario tested (handshake, auth, each message type, each edge case) — not just an overall verdict.
   - Include the exact message sent and exact response received for anything that failed, verbatim.
   - Include relevant server-log lines for failures.
   - If something failed, give exact reproduction steps (command + payload) so it doesn't need re-discovery.

9. **Clean up**
   - Close all opened connections; kill any backgrounded `websocat`/`wscat` processes started for the test so they don't linger and skew connection-count metrics or hold ports.

## Notes

- Prefer scripted (`-n1` / `timeout` / piped input) over long interactive sessions — it's reproducible and diffable, and easier to include verbatim in the final report.
- If the app also has HTTP endpoints tied to the same feature (e.g. REST fallback, initial state fetch), check those aren't silently required as a prerequisite the WS test skipped.
- This skill covers protocol/data-layer verification. If the feature also has UI that consumes the WS messages (e.g. live-updating a page), pair this with the `test-in-browser` skill to confirm the UI actually reflects what the socket sends — passing WS messages with no visible UI update is a common gap this skill alone won't catch.
