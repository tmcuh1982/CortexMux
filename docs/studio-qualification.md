# Studio qualification · 24 December 2026

## Source baseline

The service listening on the Studio uses the gateway virtual environment.
The server process started after both modified source files were written.
Commit `4d33b76058fa3a292e38fb1afc0ca2a6b9dad6d4` reproduces the installed
`src/cortexmux` package. All 124 source and resource files were compared
byte for byte. The Git tree for the package is
`cb537967ec7e2bf0fdc4135983e4c0091446f7c9`. Verify with
`git rev-parse 4d33b76:src/cortexmux`. This is a package snapshot, excluding
configuration, credentials, database, model files, other dependencies and oMLX.

The Studio reports 1.4.0 with contract v2. Relative to tag v1.4.0, only
server.py (optional recovery) and server_contracts.py (0.8.7 and Nano)
differ. The 1.4.2rc1 candidate combines these with the two v1.4.1 prompt
updates. It changes version metadata and formats server.py without changing
its Python syntax tree. The candidate has not been installed on the Studio.
The released 1.4.1 wheel alone would remove both deployed additions.

## Memory observations

Authenticated read-only GETs against oMLX 0.8.7, with one resident Nano
model and no active or waiting requests reported. No generation or model
management call was made. Four paired observations on the management
listener between 08:24:55 and 08:25:49 local time returned HTTP 200.
The first observation is reproduced below. GiB values use 2^30 bytes.

| Source | Field | Bytes | GiB |
|---|---|---:|---:|
| Model status | final_ceiling | 57297566526 | 53.363 |
| Model status | current_model_memory | 48973343815 | 45.610 |
| Nano | estimated_size | 52479536608 | 48.875 |
| Nano | resident_estimated_size | 48973343815 | 45.610 |
| Nano | actual_size | 46859223656 | 43.641 |
| Activity | model_memory_max | 57297550142 | 53.363 |
| Activity | memory_pressure.current_bytes | 49050406840 | 45.682 |
| Activity | memory_pressure.soft_bytes | 51567795127 | 48.026 |
| Activity | memory_pressure.hard_bytes | 54432672634 | 50.694 |

With the guard enabled, the remaining difference to the dynamic ceiling was
8,247,143,302 bytes (7.681 GiB). Adding Inkling's observed resident estimate
of 17,689,868,022 bytes would put that projection 8.794 GiB over the ceiling
before eviction or additional allocations. This arithmetic is an observation,
not a reservation. The ceiling changes between reads. Resident accounting,
per-model measurements and process footprint overlap and must not be summed.
The installed engine also considers active MLX memory and adjusted process
footprint alongside committed model memory, and can evict an idle model.
A missing or zero ceiling must not be taken as available capacity.

## Integration verdict

- The inference listener serves authenticated GET /v1/models/status. Loaded,
  loading, pinned and model size fields are present. Unloaded models may
  have a null actual size. This endpoint alone cannot establish inactivity.
- The inference listener returned 404 for /admin/api/stats. The split
  management listener requires mutual TLS and separate authorization.
  Both /admin/api/stats and /admin/api/activity returned the counters under
  active_models. The activity response was smaller and contained the same
  required fields. The paired reads were sequential, not atomic.
- The installed read_snapshot uses the inference origin and expects
  top-level counters. It returned unknown with no memory observations even
  when explicitly tested on the management listener. Both existing schema
  validators accepted the nested object in isolation. Keep monitoring off
  until transport and schema support are qualified together.
- The default Python 3.14 TLS context rejected the certificate chain for
  missing Authority Key Identifier. The diagnostic used a TLS client context
  with the deployment CA, required peer and host verification, a client
  certificate and a separate exact server certificate check. Reissue a
  strict-compatible chain before rollout. Keep administrative credentials
  out of the inference client. Prefer a local read-only metrics interface
  exposing only approved counters.
- Qualification is limited to the observed idle state. Validate load,
  prefill, KV growth, concurrent clients, stale samples, 401/404 and
  interruptions separately under authorized controlled workload. Require
  two fresh idle samples before maintenance. Aggregate counters and a
  request ID alone do not prove admission for a specific call.

## Deployment boundary

Before a separate authorized deployment, back up the running environment,
configuration and a consistent SQLite snapshot. Drain callers, compare
model bindings and validate an isolated candidate with the same dependencies.
On regression, drain and restore the previous environment and routes,
reconcile uncertain receipts and never replay an ambiguous request.

## CM02 · separate activity monitor, 24 December 2026

The [optional dashboard monitor](inference-queue.md#separate-omlx-activity-listener-cm02)
was exercised from an isolated temporary source tree on the Studio. The
running gateway, configuration, model policies and SQLite schema were left
unchanged. This qualifies the candidate reader, not a production rollout.

The observer used the local HTTPS listener with mutual TLS, private CA,
hostname verification and the existing dashboard authorization. No
credential or raw response was exported. The initial passive run sampled
360 times at roughly one-second intervals. It detected loading and
inference but missed short generations. The controlled measurements sampled
every 200 ms plus request latency during each synthetic request.

Before each request, check the queue, pending HTTP work, loaded models,
loading state and available headroom twice at least five seconds apart.
Defer if another model is resident. Submit one short structured request
through the existing gateway and verify its original receipt and result.
No direct inference to oMLX, forced model eviction or retry by the test.

| Local time | Observation |
|---|---|
| 08:35:41 | Cold Inkling load, then generation. The original counter-only reader reported idle between loading and visible generation for about seven seconds. |
| 08:36:09 | Warm generation observed. |
| 08:36:53 and 08:37:09 | After guarding against zero idle time, both warm generations were detected and followed by two idle observations five seconds apart. |
| 08:38:53 | A private queue obtained the real dashboard activity and four budget observations. Its simulated inference transport received exactly one call. |
| 08:52:30–08:52:47 | A cold test was deferred before submission because Nano was resident. |

The first four synthetic responses were HTTP 200 with correct structured
values, verified model identity and exactly one recorded attempt each.
During the two warm checks after the correction, reported process usage
rose from 19,235,732,528 to 19,526,630,644 bytes and from 19,119,291,440
to 19,412,827,876 bytes. These differences are process-wide samples.
They do not measure per-request KV costs. Zero additional KV, prefill and
margin were used for diagnostics only, never as production sizing guidance.

The installed oMLX code sets idle_seconds to zero while an engine is in
use, including periods when the aggregate request counters can be zero.
A loaded model with missing idle time in the nested format cannot confirm
inactivity. These signals do not establish which request has started.
Keep Q94 open. No automatic release of a production lease was tested.

### Final cold check

At 08:57, after natural eviction and two fresh idle checks, the final
candidate observed one initial idle sample, ten loading samples and three
busy samples during a fifth Inkling call. No idle sample intervened between
loading and inference. The initial seven-second gap did not recur at the
same duration. A separate offline regression covers the zero-counter case.

A second caller used the candidate queue with activity_policy set to wait,
a temporary SQLite file, real dashboard readings and a mock POST transport.
The queue recorded three external loading observations, then external
inference, and only then admitted its one simulated request. The real
gateway returned HTTP 200, correct structured values, verified identity
and one physical attempt. The monitor reported idle at 08:57:05 and
08:57:10. All five synthetic calls used Inkling. No multi-model stress,
pressure-induced retry or recovery of an uncertain production job was run.
