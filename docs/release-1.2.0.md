# CortexMux 1.2.0

Version 1.2.0 builds on rc5 and retains its dedicated oMLX provider, strict
structured routes, behavior profiles and Codex CLI compatibility. It adds
local SQLite coordination, daily maintenance, optional telemetry, MLX-VLM
vision support and native TypeSafe decisions. See the [changelog](../CHANGELOG.md) for all changes since 1.1.0.

## Operating the shared queue

Start with the [configuration example](../configs/omlx-queue.example.toml)
and the [operations guide](inference-queue.md). Each participating client
must use this version, one local private directory, the same database and
the same physical resource group. Coordination is off by default. It runs
on POSIX systems with flock and requires no daemon or extra Python package.
Stop older clients before schema migration. To roll back, drain all jobs,
remove the coordinator configuration and restore the previous package and
configuration. Preserve the v3 database separately.

## Qualification

The first mixed Studio run included one memory refusal and a successful
retry. One Gemma answer failed local validation because it was enclosed in
Markdown. The opt-in [model-specific fence rule](mlx.md) corrected this.
The integrated build produced eight schema-valid, exact synthetic inventory
counts in 39.189 seconds, with five model switch requests and ten attempts.
Qwen4 returned five correct values, Inkling two and Gemma one. SQLite
recorded no overlapping attempts. These are small functional checks.
The deployed inference origin returned 404 for admin statistics. The
automatic projection adapter was exercised with simulated responses only.
No memory limit was changed and no administrative eviction was requested.

The following optional test uses the active provider and its default
structured model. The mixed run additionally requests Inkling-2-Mini-oQ4e-mtp
and gemma-4-31b-it-4bit. Its final request returns to the default model.

```sh
CORTEXMUX_LIVE_QUEUE_PROVIDER=mlx_vlm CORTEXMUX_LIVE_QUEUE_MIX=1 \
  .venv/bin/pytest -q -s tests/integration/test_mlx_queue_live.py
```
