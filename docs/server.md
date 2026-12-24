# Central inference server

The server runs one asynchronous CortexMux instance on the inference host.
Requests from the remote CLI and HTTP API share the provider's SQLite queue.
Calls made directly to an upstream server or through another database are
outside this queue. Existing local CLI commands keep their original behavior.

## Start the server

Install `cortexmux[server]==1.4.1` from the release wheel on the server.
Copy [the server example](../configs/server.example.toml) and edit the aliases,
provider endpoint and model IDs. Each target must be an enabled mlx, mlx_lm,
mlx_vlm or omlx provider with a coordinator. Use the same path and resource
group for all aliases on one physical device. A dedicated omlx provider
requires its structured behavior binding. Only use text operations supported
by the selected provider.

Create one random bearer token and distribute it privately to trusted clients.
Use a dedicated file with mode 0600 on both ends. The default macOS location
is `~/Library/Application Support/cortexmux/server.token`. The environment
variable CORTEXMUX_SERVER_TOKEN_FILE overrides the file path.
CORTEXMUX_SERVER_TOKEN takes precedence when present. Do not reuse the model
provider credential. Restart the service after rotating the token.

```sh
umask 077
export CORTEXMUX_SERVER_TOKEN_FILE="$HOME/.cortexmux-server-token"
( set -C; openssl rand -hex 32 > "$CORTEXMUX_SERVER_TOKEN_FILE" )
cortexmux serve --config server.toml
```

The service only listens on 127.0.0.1. On a client with SSH access to the
host, use a local forward and point the client at its private token file.
Replace studio with the SSH host configured for your machine.

```sh
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L 127.0.0.1:18787:127.0.0.1:18787 studio
```

## Client commands

Install the base package on the client. A running local forward is enough.
For a different local port use `cortexmux remote --port 18788 models`.

```sh
cortexmux remote status
cortexmux remote models
cortexmux remote chat --model qwen --prompt "Bonjour"
cortexmux remote generate --model inkling --prompt "Write a short title"
cortexmux remote structured --model gemma --schema count.json --prompt "Return count for 3 books"
```

The schema file can contain `{"type":"object","properties":{"count":{"type":"integer"}},"required":["count"]}`.
The CLI reads it locally. No client file path is sent to the server.

## HTTP API

All endpoints require an Authorization header with the Bearer token.
The chat and completion endpoints accept a non-streaming, text-only subset
of OpenAI requests. Extra fields, tool calls, attachments and unknown aliases
are rejected. Responses include bounded transport evidence. Do not automatically replay ambiguous network errors.

| Method | Path | Input or result |
|---|---|---|
| GET | /health | Gateway readiness and pending requests, without a model call |
| GET | /v1/models | Public model aliases |
| POST | /v1/chat/completions | model and messages with system, user or assistant roles |
| POST | /v1/completions | model, prompt and optional system |
| POST | /v1/structured | model, prompt, json_schema and optional system, think and strict_json_schema |

```python
import httpx
from cortexmux.server import server_token

with httpx.Client(
    base_url="http://127.0.0.1:18787/v1/",
    headers={"Authorization": f"Bearer {server_token()}"},
    timeout=630,
    trust_env=False,
) as client:
    response = client.post(
        "chat/completions",
        json={"model": "qwen", "messages": [{"role": "user", "content": "Bonjour"}]},
    )
    response.raise_for_status()
    print(response.json()["choices"][0]["message"]["content"])
```

Generation accepts temperature, top_p and max_tokens. Requests default to
1024 tokens or the configured ceiling if smaller. The example allows 4096
tokens, 64 concurrent requests including waiting clients and a 1 MiB JSON
body. Structured output returns parsed JSON after local validation. The HTTP
schema subset excludes external references, pattern, combinators and uniqueItems.
The server returns 429 on saturation, 503 on capacity failure and 504 on
timeout. Client disconnect during inference may quarantine the upstream
slot. See [inspection and recovery](inference-queue.md#inspection-and-recovery).

## Contract 2

Read the authenticated catalog before switching a consumer. Each entry contains
the alias, exact configured selector, transport provider, declared backend
version, operations, structured Think values, limits and optional structured
profile with revision, rules and fingerprint. Pin the returned `binding_id`
in the POST body to reject configuration drift before admission (409).
Use `behavior_profile` with the advertised `id@revision` on structured calls.
A binding digest identifies the public configuration. It cannot prove which
weights a backend loaded. CortexMux rejects a missing or different upstream
model field with `identity_mismatch`. The top-level model remains the alias.

The Studio example binds Qwen4, Inkling and Gemma to oMLX 0.8.5 for structured
output only. The profile qualification is offline syntax validation. Version
is declared unless the response also supplies an observed version.
Chat, generation and vision use the original mlx_vlm adapter. Explicit Think
on structured calls maps to chat template controls. Inkling with Think off
uses reasoning_effort none and thinking_budget zero and requires an explicit
zero reasoning count and no reasoning content. Gemma only accepts explicit
false or omission. Qwen and Inkling with Think on require positive evidence
of reasoning. An omitted Think leaves the backend default unchanged.

`strict_json_schema=true` sends the schema with strict enforcement, rejects a
backend downgrade warning and validates the original JSON locally without
fence removal. `normalization="strict"` controls local parsing alone. The
default profile mode permits a JSON fence for Inkling and Gemma. Standalone
local references of the form `{"$ref":"#/$defs/Row"}` are expanded before
transmission within depth 20, 8192 visited nodes and a 1 MiB serialized limit.
External references, cycles and sibling constraints are rejected.

```sh
cortexmux remote structured --model qwen --schema count.json --prompt "Return count for 3 books" --think --strict --audit
cortexmux remote submit embeddings inputs.json
```

All POST operations accept an optional client-generated `correlation_id`
(8–64 ASCII letters, digits, underscores or hyphens). Use an opaque random
value. GET /v1/requests/{correlation_id} returns the audit while retained.
A duplicate returns 409. This in-memory window holds up to 1024 requests and
resets on restart. A missing entry or disconnected_unknown leaves execution
uncertain. Never replay automatically. Save the receipt client-side for
durable audit. SQLite keeps its own queue events under its retention policy.

The audit includes admission IDs, per-attempt status when available, terminal
state, reported model, actual finish reason, usage and reasoning evidence
when supplied. Structured behavior includes requested and transmitted
controls, transformations and profile provenance. For trusted installations,
enable `capture_private = true` on a specific text alias and request
`capture_private: true` on a structured POST. The private response may
include original messages, assistant text and backend reasoning, including
on validation failure. All bearer holders share this permission. Disabled
by default. Keep private responses out of logs. They are excluded from
the history endpoint.

### Additional POST bodies

- /v1/vision takes an alias with the configured vision default, a prompt and
  image_base64 containing a single supported image without a data URL.
- /v1/embeddings takes `{"model":"embedding","input":["one","two"]}`.
  One string or 1–32 strings are accepted. Output rows have consecutive
  indices and equal dimensions with finite values.
- /v1/systemone requires an explicit alias with `kind = "systemone"` and an
  installed decision model. Example body
  `{"model":"decision","state":"test","questions":{"q":{"type":"noul","instructions":"Is this a test?"}}}`.
  Typed noul, choice and score answers are validated against the questions.
  The example deployment has no decision alias. There is no chat fallback.

## Optional local image processing

Version 1.4.0 adds [MFLUX generation and editing](mflux.md) under the
same bearer and SQLite queue. The edit endpoint accepts a larger 9 MiB body.
These routes are opt-in. The existing HTTP contract remains at version 2.

## macOS user services

The [platform study](server-design/README.md) tracks future deployment
and administration options. The instructions below apply to contract v2.

For the Studio deployment the launch agent local.cortexmux.server runs
`~/.local/share/cortexmux/gateway/venv/bin/cortexmux serve` with
`~/.local/share/cortexmux/gateway/server.toml`. From the Studio account,
inspect the central queue with the following command.

```sh
cd ~/.local/share/cortexmux/gateway
venv/bin/cortexmux queue --config server.toml status
```

On the Mini, install `tools/cortexmux_tunnel.py` as `relay.py` in the
private directory `~/.local/share/cortexmux/tunnel` (0700). Keep the existing
private `links.plist` and `mode` files. Use a root-owned LaunchDaemon
`local.cortexmux.tunnel` with UserName and HOME set to the client account,
absolute Python and script paths, -I -B, RunAtLoad and KeepAlive. Remove
the old GUI agent after checking both authenticated /health responses.
The Studio agent still needs its own session.

On macOS, check **Privacy & Security → Local Network** for the exact Python
executable running the daemon. A successful interactive SSH connection can
coexist with a policy denial for that executable. If SSH reports
`No route to host`, check the interface address and route, then look for
outbound SSH drops with reason `NECP` in the kernel log. Verify permission
again after replacing Python. A running job alone does not prove connectivity.
Compare the PID from `launchctl print system/local.cortexmux.tunnel` with
the listener from `lsof -nP -iTCP:18787 -sTCP:LISTEN`.

In auto mode only probes run concurrently. Ethernet waits up to 150 ms
for Thunderbolt after a successful probe. Each client stream stays pinned,
even on failure. Check `status` for the listener PID and active counts.
Per-link `*.state` files record Unix time and SSH startup, socket creation
or classified exit. Socket creation alone does not establish gateway health.
Before maintenance verify the listener PID, zero active clients and zero
pending gateway requests. Send SIGTERM to the relay PID to drain clients.
The supplied example leaves external activity monitoring off because the
inference listener may not expose admin statistics.

### Studio profiles on oMLX 0.8.7

With the mlx_vlm provider set to server_version = "0.8.7", add the following
table to opt in to text and structured requests. Existing Studio models also
support 0.8.7. Revalidate client binding IDs when changing the version.
This profile validates syntax offline. Verify behavior on the target server.

```toml
[server.models.nano]
provider = "mlx_vlm"
model = "NemoChonk-Nano-95B-A7B-Preview-oQ3e-mtp"
studio_profile = true
```

Nano accepts explicit think=false only. The Studio did not attest reasoning with think=true.

### Recovering a completed structured response

Available in the 1.4.2rc1 candidate. The published 1.4.1 wheel does not
include this feature or the Nano profile above. For an eligible structured
POST, generate a fresh 64-character secret with `secrets.token_hex(32)` and
send it as `X-CortexMux-Recovery`. Keep the original correlation ID.
If the response is lost, use the same header on an authenticated
`GET /v1/requests/{correlation_id}`. Never log the secret or include it in a URL.

Only completed, non-private structured results up to 256 KiB are eligible.
The cache holds at most 64 results for up to five minutes in the process.
Eviction of the audit record or a process restart can make recovery impossible.
An audit alone or an unknown request does not authorize another POST.
Disconnect before completion can leave the outcome uncertain.

See the [Studio qualification report](studio-qualification.md) for the exact
deployment baseline and limitations of oMLX memory monitoring.
