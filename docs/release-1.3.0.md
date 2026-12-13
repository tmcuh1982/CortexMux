# CortexMux 1.3.0 — Central inference server and API contract v2

Share one SQLite admission queue across CLI and HTTP clients. The server
listens on loopback and uses bearer authentication. Remote clients can
connect through an SSH tunnel. Existing local commands remain available.

- Discover model selectors, profile revisions and fingerprints with
  `GET /v1/models`. Pin a binding before admission and check the model
  reported by the backend on each response.
- Use strict JSON Schema and explicit Think controls for structured oMLX
  calls. The Studio example supports Think on and off for Qwen and Inkling.
  Gemma accepts Think off or omission.
- Inspect admitted attempts, finish reasons and reasoning usage through
  authenticated receipts. Private capture is disabled by default.
- Submit vision, embedding and SystemOne requests. SystemOne requires
  a configured decision model and was tested with a simulated backend.
- Optionally detect external MLX activity and recover quarantined work
  after two fresh idle observations. This requires compatible telemetry.

## Install and verify

Download the wheel attached to this release. On the server run
`python -m pip install 'cortexmux-1.3.0-py3-none-any.whl[server]'`.
Configure the model aliases, SQLite coordinator and a private bearer token
before starting the service. Clients can install the wheel without extras.
Run `cortexmux remote status` and check for contract 2. HTTP paths remain
under /v1. Save receipts client-side for durable audit. The server retains
up to 1024 requests in memory until restart.

[Server setup and API](https://github.com/tmcuh1982/CortexMux/blob/v1.3.0/docs/server.md)
· [Queue policies](https://github.com/tmcuh1982/CortexMux/blob/v1.3.0/docs/inference-queue.md)
