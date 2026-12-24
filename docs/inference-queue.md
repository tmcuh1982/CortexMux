# Local MLX inference queue

Merge the [example](../configs/omlx-queue.example.toml) into each client's
TOML. Keep existing endpoint approvals, credentials and model bindings.
For a 64 GB Studio start with one slot and leave the server memory guard
enabled. No daemon or extra package is required. Omit the coordinator
section to disable it. Drain all callers before rollout, rollback or a change
of policy. For a changed policy use a fresh database after draining, keeping
the old one for audit. Never replace a live database or its lock file.

Use a dedicated private directory on local macOS or Linux storage, one
user and one database path across processes. Network shares are unsupported.
Separate client machines and clients bypassing CortexMux remain independent.
Use the same explicit resource_group across tunnels and mlx, mlx_lm or
mlx_vlm sections for one device. The default hashes the MLX family and
normalized endpoint. Native TypeSafe oMLX decisions inherit mlx settings.
Optional aliases map exact model names to scheduling identities only.
Keep revisions and quantizations distinct. Use identical policies including
alias ordering. Priority and deadlines can differ by client.

## Execution

Both facade modes reach the same non-streaming POST transport after route
resolution. Discovery and metadata GETs bypass admission. Each process
retains its own payload. SQLite schema v3 (automatic upgrade from v1 or v2) uses WAL, a private POSIX lock
around connection lifetime and short immediate transactions in worker
threads. Lock contention fails closed after a bounded wait. One unique
active token per group fences transitions. Polling adds 60–140 ms between
checks. The queue bound includes active and deferred jobs.

Interactive, normal and background start at ranks 0, 1 and 2. Each aging
interval subtracts one. Lowest rank wins. FIFO breaks ties by insertion.
Model affinity first prefers the last successful transport model among
ties, then favors a switch after the batch or session limit. This estimates
residency unless a fresh observation is available. No eviction is performed.
Administrative probes are disabled by default.

Only explicit load or prefill denials and InsufficientMemoryError in
bounded error envelopes trigger retries. Delays in seconds include random
jitter and block that model across processes. An empty delays array disables
replay. Tools, functions and enabled streaming suppress replay. The standard
MLX payload includes `stream=false` and remains eligible. The
[oMLX prefill handler](https://github.com/jundot/omlx/blob/v0.8.5/omlx/server.py#L1107-L1128)
reports prefill_memory_exceeded for a rejection. A prefill_memory_aborted
signal quarantines the attempt even when carried inside HTTP 200. Static failures,
generic 507, 429 and malformed answers are never retried here. Existing
schema and business validation follow the transport separately.

Queue timeout covers time from entry through the last admission, including
earlier attempts. Total timeout also covers the final inference. HTTP
timeouts remain per attempt. Local budgets use monotonic time. Persisted
timestamps use Unix seconds and assume synchronized stable system time.
A dead waiting owner can delay others until its waiting lease or deadline expires. Active leases
renew every third of the lease period. Timeout, disconnect, cancellation
during transport or an expired active lease can quarantine a group.

## Automatic maintenance

The first enqueue or end-of-request cleanup triggers a sweep for the
whole SQLite file. The next sweep runs on the first such operation after
24 hours. All processes share the timestamp and file lock. No timer runs
when clients are idle. Read-only CLI commands do not start a sweep.

The sweep removes expired waiting jobs, expired cooldowns, stale probes
and memory observations. It deletes events older than 30 days for jobs
that have left the queue. The 5000-event cap per group still applies.
Group policy records remain in place. An expired active lease is marked
as quarantined and its token is retained for reconciliation. A clock
change cannot revive a lease once the sweep has marked it expired.

SQLite reuses free pages normally. If at least 1 MiB and 25% of the file
are free, maintenance runs VACUUM outside the transaction under the file
lock. It waits for all groups to have no jobs, including quarantined jobs.
The next enqueue or cleanup checks again if compaction is pending.
Allow temporary disk space for the rewritten database. A failed VACUUM
is retried at the next daily sweep if the thresholds are still met.

The maintenance field of `cortexmux queue status` reports file-wide
statistics, or null before the first sweep. last_run and last_vacuum
are Unix timestamps. purged counts deleted rows and quarantined counts
unresolved reservations at the last sweep. compaction indicates skipped,
pending, completed, failed or incomplete. The top-level quarantined
count is the current count for the selected group.

## Separate oMLX activity listener (CM02)

For oMLX 0.8.7 with separate inference and administration ports, configure
the coordinator on the **inference host**. This optional example uses a
new private queue path. Drain existing callers before changing any shared
policy. Never run two independent queues against the same physical device.

```toml
[providers.mlx_vlm.coordinator]
path = "~/.local/share/cortexmux/cm02/inference.sqlite3"
resource_group = "studio"
activity_policy = "wait"

[providers.mlx_vlm.coordinator.dashboard]
port = 18443
ca_file = "/private/example/ca.crt"
cert_file = "/private/example/client.crt"
key_file = "/private/example/client.key"
token_env = "CORTEXMUX_DASHBOARD_TOKEN"
```

The example paths are placeholders. Provision the credential separately
on the host, with a private client key and a dedicated trusted CA. Use
least privilege. The native dashboard may require administrator rights.
Do not distribute those credentials to client applications. Never include
the token value in TOML. The monitor opens a separate HTTPS client to
127.0.0.1 only, verifies the server identity and presents a client
certificate. It issues only GET /admin/api/activity. No redirects,
proxy environment or fallback to the inference credential. A missing
credential or unreadable TLS configuration fails startup when enabled.
The dashboard section alone does not enable polling. Enable activity
monitoring or supply explicit memory budgets on the coordinator.

For split listeners the response must contain active_models. The legacy
stats reader accepts flat and wrapped responses. A model with zero idle
time can still be reserved between loading and prefill. Treat it as busy.
Missing idle time on a loaded model in a wrapped response cannot confirm
inactivity. The empty model list still requires a positive ceiling and
complete global counters. An idle sample never proves individual admission.
The optional integration check below also supports the split listener.

## External activity and automatic recovery

Set `activity_policy` inside the provider coordinator section. The default
`"off"` keeps existing policies and does not request activity statistics.
Changing the policy requires draining all producers and using a fresh
shared file as described above. All aliases must point to the same server.

- `"wait"` checks activity before granting a slot. If another client is
  loading a model, prefilling, generating or waiting, the group waits and
  polls again after one second. A healthy local lease is never preempted.
  Expired reservations still require manual recovery.
- `"recover"` also lets a waiting request reconcile an expired or uncertain
  reservation. The group needs two consecutive complete idle snapshots
  for the same expired token. Probe starts must be at least five seconds
  and less than twelve seconds apart. Activity, an incomplete result or a
  missed confirmation resets the sequence. Recovery removes only the old
  reservation. It never resends its payload. The requesting client retains
  its original deadline. With no waiting clients no background polling occurs.

By default both modes authorize the same-origin admin stats GET with the configured
credential, independently of memory budgets. They require a positive
model_memory_max, global and per-model active and waiting counters and
per-model loading, prefilling, generation, waiting and activity details.
An unavailable endpoint, stale response or missing field prevents admission
and raises ProviderCapacityError. Keep the policy off on deployments that
only expose inference endpoints. An idle sample is consumed on admission.
Quarantine checks are shared across clients and use five-second polling.

The CLI status reports the policy and the last unconsumed observation with
its timestamp. Metrics count external_inference_detected and
external_loading_detected observations. During reconciliation the source
of work is ambiguous, so events use server_inference and server_loading.
The first idle confirmation records idle_confirmation_pending and the
second records lease_recovered. No admin payload or external client ID is
retained. A polling snapshot cannot prevent an independent client from
starting work after a check, detect all short jobs or guarantee that a
server reports all work. Use automatic recovery only with trusted,
uncached counters for the exact inference server.

## Inspection and recovery

Use a synchronous maintenance process with the same configuration.

```python
from cortexmux.queue import QueueConfig, SQLiteQueue

queue = SQLiteQueue(QueueConfig(resource_group="mac-studio-main"), "mlx")
snapshot = queue.inspect()
print(snapshot["jobs"])
```

Stop the old owner and independently verify that the server has finished
its work. Only then call `queue.recover(token)` with the expired job's
token. Recovery never replays a request. Events retain the latest 5000
transitions per group with hashed model, priority, logical ID, attempt
number, token and timestamp. Start is recorded after the optional local guard.
Completion measures transport success only. Elapsed time includes queueing,
backoff and transport. Load, prefill and decode breakdowns are unavailable.

## Optional telemetry and admission checks

The [oMLX admin API](https://github.com/jundot/omlx/blob/main/docs/admin-api.md)
documents privileged statistics. Deployment versions and available fields
vary. The automatic reader targets the
[oMLX 0.8.5 stats handler](https://github.com/jundot/omlx/blob/v0.8.5/omlx/admin/routes.py#L7045-L7455).

Without a separate dashboard, a nonempty `stats_probe_budgets` table enables GET
`/admin/api/stats` on the configured MLX origin using its existing API
credential. Use only with permission to read administrative statistics.
The commented example in the TOML uses illustrative byte values. Replace
them with workload estimates and the canonical server model ID after alias
resolution. Use identical budgets across group members. Drain the group
and use a fresh database when changing its policy.

With activity monitoring off, a group elects one polling client at most once every five seconds
while requests are queued. SQLite locks are released before HTTP. The
probe has a maximum budget of 800 ms within admission time. The reader
rejects redirects and bodies over 256 KiB. It uses the enabled memory
guard's current_bytes and model_memory_max in bytes. Models marked
is_loading are not counted as fully resident. A denial, timeout, disabled
guard or incompatible response produces a probe_unavailable event.
Normal single-slot admission and explicit memory rejection handling remain
active. Metrics count probe_started, probe_completed and probe_unavailable.
The admin response and credentials are never written to SQLite.

To check the deployment without running inference, set
`CORTEXMUX_OMLX_STATS_CONFIG` to an approved TOML file with mlx enabled and
a probe budget or an activity policy. Set `CORTEXMUX_OMLX_STATS_PROVIDER=mlx_vlm` or `mlx_lm` to
select a different adapter. Run `.venv/bin/pytest -q tests/integration/test_omlx_stats_live.py`.
This optional test reads one snapshot without modifying the queue.

To use trusted observations from an existing monitor, call the
synchronous method below outside the event loop, with the same group policy.
This illustrative sample uses decimal GB converted to bytes.

```python
import time
from cortexmux.queue import MemoryObservation

gb = 1_000_000_000
queue.observe(
    "model-id",
    MemoryObservation(
        observed_at=time.time(),
        current=25 * gb,
        ceiling=42 * gb,
        weights=16 * gb,
        resident=False,
        additional_kv=gb,
        prefill=gb,
        margin=3 * gb,
    ),
)
```

Use the measurement timestamp. Current usage includes all resident weights
and existing cache. Supply only additional KV and temporary prefill bytes
for the expected workload. Use zero margin if already reserved in the
ceiling. Do not submit a forecast when inputs are unknown. The sample
projects 46 GB. SQLite saves only the hashed identity, timestamp, residency
and pressure flags. A newer signal supersedes the last one. Signals expire
after five seconds. Even continuous pressure estimates delay a request by
at most 15 seconds or half its admission budget, whichever is shorter.
The server retains final admission control.

On coordinated routes, pass an async callable as
`CortexMux(before_inference_attempt=guard)` or
`MLXClient(..., before_attempt=guard)`. It receives an
`InferenceAttempt` with queue_id, attempt_id, number, group_hash and
model_hash before each physical attempt. Raise to prevent dispatch.
Guard time counts toward admission. Uncoordinated routes skip this hook.

## CLI diagnostics

After the first coordinated call, run the following against the same
configuration. With exactly one coordinator configured, the CLI selects it
automatically. With multiple coordinators it keeps the mlx default when
available, otherwise it requires an explicit selection. Use `--provider mlx_lm` or `--provider mlx_vlm` before the
subcommand to select another adapter. The commands open SQLite read-only.

```sh
cortexmux queue status
cortexmux queue list
cortexmux queue inspect REQUEST_ID
cortexmux queue metrics
```

Metrics include event counts and nearest-rank percentiles across retained
events and by model hash (m) and priority (p, 0 to 2). Each timing reports
its own sample count. Missing start or end events exclude that pair.
Initial wait includes the guard, attempt time includes local finalization
overhead, and total successful transport time includes all waits and retries.
Do not add them together. Treat timestamps spanning clock adjustments
with caution.

## Live structured qualification

Run the following only on an approved deployment. The test uses the
configured structured model and shared resource group. It submits four
synthetic inventory requests concurrently and checks each parsed value.

```sh
CORTEXMUX_LIVE_QUEUE_PROVIDER=mlx_vlm .venv/bin/pytest -q -s tests/integration/test_mlx_queue_live.py
```

One Qwen4-35B-A3B-oQ4e-mtp run completed four requests in 1.448 seconds
with four attempts. All four passed local JSON Schema validation and
returned the expected count. SQLite recorded consecutive attempts without
overlap. This run used one model, no forced memory pressure and no
administrative telemetry. It does not establish server-side strict
decoding, GPU concurrency or performance during model changes.

## Loopback qualification

Run `PYTHONPATH=src .venv/bin/python examples/queue_benchmark.py > results.jsonl`.
Optional process counts follow the script name. Each JSON line records one
scenario, including raw samples (model, priority, seconds, outcome),
throughput, nearest-rank percentiles for successes and failures, calls,
first-attempt successes, peak concurrent server work and simulated loads.
The four mixes are Q only, Q/I 70/30 and 50/50, and Q/I/G 40/40/20.
Each mix repeats enough times to issue at least two calls per worker.
Modes A through D run in forward order from cold and reverse order with
Q initially resident. The server rejects the first I request in each run
and sleeps 15 ms for loads or 5 ms for warm work. Mode D uses 40 and 80 ms
backoffs. Synthetic short and long inputs exercise transport only. No
actual tokenization, cache, memory allocation or model quality is measured.
Arrival order varies with process scheduling.

### Synthetic results on macOS, Python 3.14

Each mode spans 32 scenarios and 640 logical requests. The direct baseline
was rerun separately with a larger listener backlog after connection failures
in the first run. Timings are descriptive. The simulated model has very cheap
loads, so serialized polling substantially reduces throughput.

| Mode | First try | Final | HTTP calls | Peak | Loads | Successful RPM | Median s | P95 s | P99 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A direct | 616 | 616 | 640 | 37 | 244 | 30547 | 0.018 | 0.03 | 0.034 |
| B FIFO | 616 | 616 | 640 | 1 | 245 | 721 | 0.878 | 2.964 | 3.405 |
| C affinity | 616 | 616 | 640 | 1 | 106 | 747 | 0.848 | 3.014 | 3.482 |
| D affinity + retry | 616 | 640 | 664 | 1 | 109 | 761 | 0.839 | 3.028 | 3.536 |

Percentiles pool usable responses only. RPM uses total scenario wall time.
Loads include the first cold start. A through C each failed 24 injected
refusals. D recovered all 24. This does not qualify real oMLX performance.
