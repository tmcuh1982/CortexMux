# Client API for Tailscale Serve

Run tools/client_gateway.py with the server environment and service account.
It listens on 127.0.0.1:18788 and sends authenticated chat and embedding requests to the
existing CortexMux instance on 127.0.0.1:18787. Publish only the client
listener via `tailscale serve --bg --https=18787 http://127.0.0.1:18788`.
Restrict tailnet grants to authorized clients. Never enable Funnel.
On macOS a separate local.cortexmux.clients LaunchAgent needs a logged-in
service account. Serve persists independently. Reboot recovery was not tested.

Each client has a unique random 48-byte secret encoded as unpadded base64url
in ~/Library/Application Support/cortexmux/clients/<name>.token (0600,
directory 0700, owner service user). Use lowercase letters, digits and hyphens.
Provision via a secret manager. Rotate atomically under the same name or
rename outside the .token suffix to revoke new calls. Never reuse names across
clients. Master rotation invalidates receipt mappings. The master cannot be
used at the external listener.

Send Authorization Bearer on GET /health, GET /v1/models, POST
/v1/chat/completions and GET /v1/requests/{correlation_id}. Use JSON,
stream false, a fresh UUID per logical call, an advertised alias and binding_id.
One external POST at a time across clients. Busy requests receive 429.
Do not replay after timeout, disconnect or missing receipt. Receipts are
bounded in-memory server metadata, not result recovery or durable deduplication.
The response audit includes client_id and attempts[].queue_id.
On a multi-interface host test curl --interface with the client's Tailscale IP
if default routing times out. Keep TLS verification enabled.

Rollback after draining external calls on the server

    tailscale serve --https=18787 off
    launchctl bootout gui/$(id -u)/local.cortexmux.clients
    mv ~/Library/LaunchAgents/local.cortexmux.clients.plist ~/.local/share/cortexmux/gateway/clients-api/disabled.plist

Keep the original server and other Serve routes running. Back up the Serve configuration privately before changing routes.

## Embeddings

POST /v1/embeddings shares the admission limit and receipt lookup with chat.
Send only model (embedding), binding_id from GET /v1/models, correlation_id
and input (one nonblank string or 1–32 nonblank strings). No stream,
encoding_format or dimensions. Read data[].embedding by index. Check model,
preprocessing, normalization and vector dimensions against the existing index
before migrating. Never mix incompatible vectors or silently reindex.

## CM09 attribution

The gateway sets X-CortexMux-Client from the authenticated credential name.
A client may provide X-CortexMux-Agent with a non-sensitive technical role
such as search-indexer. Use an ASCII letter followed by at most 47 letters,
digits, dots, underscores or hyphens. This is a declared label, never a
permission. Without it CM09 identifies the client only. Do not send user IDs,
credentials, session IDs, prompts or other private values. Local clients
on the trusted loopback service may also declare X-CortexMux-App.
