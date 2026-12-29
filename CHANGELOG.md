# Changelog

All notable changes follow Keep a Changelog conventions.

## [Unreleased]

- Discover live oMLX prompt windows and generation defaults for opted-in
  text aliases. Keep pinned catalog entries stable and allow explicit business
  caps. Make transport limits configurable and let Paseo inherit live defaults.

- Support separate queue and inference deadlines for queued structured calls.
  Report a terminal pre-dispatch queue expiry explicitly for safe re-admission.

- Return partial chat text on explicit request when output reaches the token
  limit. Paseo shows the warning and supports a manual Continue prompt.

- Wait through temporary dashboard outages during model loading before dispatch.
- Request 16384 tokens for Qwen in Paseo and allow a per-alias ceiling of 32768
  for Qwen in the example server configuration.
- Raise the default server output-token ceiling from 4096 to 16384.
  The 1024-token default for requests without an explicit `max_tokens` is
  unchanged. Because the ceiling
  is part of each model entry's `binding_id`, clients pinning a binding must
  re-read the authenticated catalog after deployment; expect a 409 binding
  mismatch until then. Reverting means restoring 4096 in the server config
  default and example.

- Fix the Paseo ACP bridge (`tools/paseo_acp.py`) to respect the session cwd
  and client capabilities: bounded, provenance-labelled startup reads of
  `AGENTS.md`, its relative document links and the bare `.md`/`.txt` names it
  quotes through the client's `fs.readTextFile` capability, exact capability
  and read-error reporting to the model, and recognition of a client-supplied
  conversation summary after a provider switch. The startup budget now favours
  whole files (24 files, 20,000 characters per file, 120,000 total, depth 3)
  to match the large local inference window, and the model can request up to
  4 further reads per turn with a `[[read: path]]` line, cwd-contained and
  bounded like the startup files. No shell or file writes are relayed and no
  project-specific path is hardcoded. `tools/install_paseo_bridge.py` deploys
  the bridge, backs up the previous copy, applies the
  `clientCapabilities.fs.readTextFile=true` provider option and reloads the
  Paseo daemon in one idempotent step.

- Support pinned Studio profiles on oMLX 0.8.7, including Nano 95B oQ3e. Preserve existing 0.8.5 selectors.

- Support opt-in retrieval of a completed structured response after a lost
  connection. The authenticated request history stays audit-only unless the
  caller supplies its original random X-CortexMux-Recovery header. No private
  captures. Memory only, five minutes, at most 64 responses of 256 KiB each.
  Never log the recovery header or reuse it across requests.

## [1.4.1] - 2026-12-17

### Changed
- Ask web extractors to check suggested values against the page and translation
  engines to revise only confirmed errors on retry.

### Added

- Add a standalone [macOS SSH relay](docs/server.md#macos-user-services)
  with bounded Thunderbolt preference, per-link diagnostics and no replay
  after forwarding. The relay ships in the source archive.
- Document the [server platform study](docs/server-design/README.md)
  in French. API contract v2 and the current authentication model remain unchanged.
- Include [CortexMux Images 1.2](tools/cortexmux-images/README.md) as a
  separate macOS tool in the repository with its own local build script.
  Both Python distributions exclude the desktop tool.

## [1.4.0] - 2026-12-13

### Added

- Run offline Qwen Image 2.1 generation and reference editing through
  MFLUX on Apple Silicon. The central server shares its mlx_vlm SQLite
  queue with both image operations and records attempts and PNG digests.
- Add authenticated image endpoints and the `remote image generate` and
  `remote image edit` commands. See the [Studio setup](docs/mflux.md).

## [1.3.0] - 2026-12-13

### Added

- Bind Studio structured calls to exact oMLX profiles, verify Think and strict
  JSON, and expose authenticated request receipts with physical attempts.
  Add central vision, embeddings and SystemOne contracts and CLI support.

- Serve text, chat and structured requests from a central loopback
  [inference server](docs/server.md) with a shared SQLite queue, model
  aliases, bearer authentication and a remote CLI over SSH forwarding.

- Detect external model loading and request activity before MLX admission.
  Optionally reconcile quarantined attempts using two fresh idle observations.
  See [activity policies](docs/inference-queue.md#external-activity-and-automatic-recovery).

## [1.2.0] - 2026-12-13

### Added

- Coordinate MLX, oMLX and native TypeSafe decisions through an optional
  [shared SQLite inference queue](docs/inference-queue.md). Group requests
  by model, defer memory refusals, guard each attempt and inspect queue
  state, history and timing from the CLI.
- Run automatic daily cleanup and conditional compaction on idle databases.
  Keep uncertain inference attempts quarantined for reconciliation.
- Support explicit MLX-VLM vision models, model-specific JSON fences,
  legacy Magistral compatibility and Studio decision transports.

### Fixed

- Preserve numeric Retry-After seconds on HTTP 429 and distinguish oMLX
  prefill rejections from interrupted attempts.

## [1.2.0rc5] - 2026-12-05

### Added

- Configure Think and required strict JSON Schema on named structured output
  routes. Bound oMLX models receive the caller's schema for constrained decoding
  and retain local validation and request diagnostics.
- Allow application-provided oMLX behavior profiles to opt into configurable
  Think. The bundled reasoning-disabled profiles retain their existing contract.

## [1.2.0rc4] - 2026-11-19

### Added

- Support Codex CLI 0.170.0 alongside 0.140.0. Keep exact catalog identifiers
  such as `gpt-6.2-sol` and reject missing model receipts, substitutions and
  turn reroutes to a different model.

### Fixed

- Check the thread receipt for disabled sandbox networking and exclude Codex
  partial-answer items from structured results.

## [1.2.0rc3] - 2026-11-18

### Added

- Introduce a generic validation harness with exact-copy and scalar quantity checks,
  one bounded retry and explicit review. The translation adapter supports cited
  arbitration and caller-declared references. See [Validation harness](docs/harness.md).

- Add opt-in exact scalar temperature and speed conversions and comparisons,
  versioned proof, decimal or rational display, and private measurement audit
  for explicitly enriched structured calls. See `docs/exact-measurements.md`.

- Add the opt-in oMLX structured route and bundled Qwen 3.8 27B 4-bit and
  Gemma 4 31B 4-bit behavior profiles for reasoning-disabled calls.
  See `docs/omlx.md`.

## [1.2.0rc2] - 2026-11-14

### Changed

- Synchronize the nine requested deliverables with the 14 public-facade live
  probes and seven logprobs diagnostics on MLX-VLM 0.7.11.
- Document Qwen reasoning-token measurement conventions, total output-cap scope,
  and remaining Magistral, DeepSeek, identity and TracedCortexMux qualification gaps.
- Package the updated review, migration/requalification guide and release records.
  Runtime behavior and profile manifests are unchanged from 1.2.0rc1.

## [1.2.0rc1] - 2026-11-14

### Added

- Prepare 1.2.0rc1 with versioned MLX/DeepSeek behavior profiles, exact deployment
  bindings, explicit offline qualification mode, live attestation gates, portable
  manifests and rules/fixture hashes. Keep existing structured facade interfaces.
- Add a shared strict JSON/envelope pipeline, typed public diagnostics, bounded
  opt-in private evidence, native reasoning controls and offline regression tests.
- Document initial-request traceability, migration and live requalification in
  `docs/behavior-review-1.2.0rc1.md` and `docs/behavior-profiles.md`.

### Fixed

- Bound completion and OpenAPI responses; retain partial HTTP evidence and avoid
  decoding compressed replies twice. Reject unsupported sampling controls,
  contradictory bindings, failed qualifications and reported budget overruns.


- Accept local UTF-8 Markdown files as CLI prompts, embedding inputs, and
  analysis instructions.
- Add `response.to_markdown()` and CLI `--format markdown` (alias `md`), using
  generated text, analysis reports, or fenced structured data as appropriate.

## [1.1.0] - 2026-11-05

### Added

- Support independent `mlx_lm` and `mlx_vlm` text endpoints with separate
  ports, model defaults, credentials, and routing identities.
- Add an opt-in `mlx` provider for direct Mac Studio connections using a
  configurable IP and port in `base_url`, explicit host approval, optional bearer
  authentication, and non-streaming text, chat, and locally validated JSON output.

## [1.0.0] - 2026-10-21

### Added

- Add optional `to_yaml()` exports on normalized responses and CLI
  `--format text|json|yaml` selection, preserving `--json` and existing defaults.
  YAML uses the existing `cortexmux[yaml]` extra and safe serialization of
  JSON-compatible Pydantic values.

### Changed

- Promote the release-candidate series to stable version 1.0.0 and update
  package maturity metadata and release documentation. Existing optional
  provider prerequisites and integration limitations still apply.

## [0.6.0rc10] - 2026-10-02

### Fixed

- Preserve DeepSeek's normalized token and cache usage in exception context
  when a response is incomplete or its structured output fails validation.

## [0.6.0rc9] - 2026-10-02

### Added

- Add an opt-in DeepSeek provider for text, chat, and locally verified JSON,
  preserving cacheable message prefixes and exposing normalized cache-hit and
  cache-miss token usage.
- Add an opt-in Qwen Cloud provider for text, chat, and locally verified JSON
  responses, with separate remote-host approval and model routing from Ollama.

## [0.6.0rc8] - 2026-09-28

### Fixed

- Combine nested asynchronous context managers in the Codex streaming path so
  Ruff's SIM117 check passes in CI without changing stream behavior.

## [0.6.0rc7] - 2026-09-28

### Added

- Add a synthetic TypeSafe live probe that records exact prompts and normalized
  responses in ignored local files for threshold review.
- Add a separate TypeSafe contract probe for live Noul, Choice and Score input/output
  verification and offline replay of saved prompt/response logs.

## [0.6.0rc6] - 2026-09-26

### Fixed

- Keep sensitive numeric aggregates out of model prompts, bound time-series
  resampling before allocation, and limit HTML table width and total cells.

### Added

- Opt-in TypeSafe Jev decision provider with typed Noul, Choice and Score
  requests and probability responses, explicit remote-host approval and
  network-free contract tests. Decision thresholds and follow-up actions remain
  with the application.
- Allow versioned Jev model IDs to reach TypeSafe even when model discovery
  lists only aliases, so applications can pin a calibrated version.
- Include the build backend in the development extra for offline, non-isolated builds.

## [0.6.0rc5] - 2026-09-21

### Added

- Opt-in Grok provider using the xAI Responses API for text, chat and locally
  validated JSON, with language model/alias discovery, typed sampling options,
  bounded retries, explicit host approval, disabled response storage, and
  offline transport/facade tests. No additional SDK is required.
- Opt-in Google AI Studio Gemini provider for text generation, chat, and locally
  validated JSON output, using the existing HTTP dependency. Includes paginated
  model discovery, typed sampling options, token usage, bounded retries,
  explicit remote-host approval, and offline transport/facade regression tests.

## [0.6.0rc4] - 2026-09-21

### Added

- Typed per-model temperature capabilities and instance-scoped
  `set_temperature()` defaults with provider/model range validation, explicit
  request precedence, introspection, and clearing.
- Opt-in asynchronous OpenAI Responses WebSocket sessions, initially for GPT-6
  Astra, with application-owned function calls, mid-turn steering, and
  cache-preserving reasoning updates.
- Private offline Codex lab: typed synthetic/imported cases, local validation
  reports, exact-output expectations and deterministic `codex-replay` provider.
- `codex-lab init/add/list/validate` commands with no live network or process use.
- Storage outside Git, restrictive file modes, bounded files, sanitized errors,
  and Git/package exclusions for private case data and validation reports.

## [0.6.0rc3] - 2026-09-10

### Fixed

- Codex startup isolation now accepts dedicated auth directories containing only
  Codex plugin-cache artifacts (`plugins/cache`, `plugins/.remote-plugin-install-staging`)
  while still rejecting unknown top-level plugin entries and non-empty personal
  configuration files.
- Plugin synchronization, loading, sharing, and dependency installation are
  explicitly disabled. Cache trees reject symbolic links and special files, and
  the auth directory is revalidated before every request.

## [0.6.0rc2] - 2026-09-10

### Fixed

- Codex model discovery now includes hidden entries on every catalog page, so
  reported models remain explicitly selectable regardless of picker visibility.
- Model metadata preserves Codex display names, visibility, default selection
  and default reasoning effort when supplied, without adding unreported models.

## [0.6.0rc1] - 2026-09-10

### Added

- Opt-in `codex` subscription provider using local App Server stdio, with
  managed ChatGPT/browser or device login, sanitized account state and limits.
- Version-pinned CLI 0.140.0 protocol, bounded process lifecycle, correlated
  notifications, cancellation, fresh contexts and explicit persistent threads.
- Codex text/chat/JSON Schema generation, local JSON validation, streaming and
  exact model/effort discovery without API-key fallback or inferred costs.
- Generic sync/async facade streams and structured completion correlation metadata.
- Offline fake-process regression coverage, opt-in live subscription test,
  isolation documentation and release-only UniversRobot example.

### Security

- Dedicated auth directory, filtered process environment, restrictive settings,
  no automatic approvals, no raw server diagnostics or token propagation.
- Strict no-tool guarantee explicitly unsupported: requests require it by default
  and fail closed unless the caller explicitly accepts sandbox limitations.

### Fixed

- Router streaming closes provider iterators when consumers stop early.

## [0.5.2] - 2026-09-07

### Added

- Typed, preflight-validated OpenAI `service_tier`, reasoning effort, verbosity,
  and output-token options, including explicit Standard/default processing.
- Bounded OpenAI transient-error retries with exponential full-jitter backoff,
  configurable limits, attempt metadata, provider request IDs, effective model
  and tier metadata, and total provider-call duration.
- Migration notes and precise documentation of the locally enforced JSON Schema
  subset.

### Changed

- GPT-6 Astra defaults to `reasoning.effort: low` and accepts only `low`,
  `medium`, `high`, `xhigh`, and `max`.
- Per-request timeouts override the configured OpenAI provider timeout for each
  attempt.

### Fixed

- Text and structured system instructions are sent through the Responses API
  `instructions` field instead of being omitted.
- JSON booleans no longer validate as `integer` or `number`, and unsupported
  JSON Schema validation keywords are no longer silently ignored.

## [0.5.1] - 2026-08-10

### Changed

- Structured model qualification now reports JSON syntax, schema conformance,
  and expected-value accuracy separately; the example suite uses three
  repetitions and an explicit deterministic trend definition.

## [0.5.0] - 2026-08-10

### Added

- Opt-in, provider-independent CapitalForge MCP stdio client with MCP 2025
  negotiation, bounded structured results, a five-tool read-only allowlist,
  child-process cleanup, and native Ollama `qwen3:4b` tool-loop support.
- Per-task model-profile options, with explicit request options taking
  precedence, plus a memory-bounded `qwen3.6:27b` quality-profile example.
- Provider-neutral model qualification with deterministic text/JSON cases,
  machine and memory metadata, fast/balanced/quality scoring, and atomic
  JSON or optional YAML recommendation manifests.
- Explicit opt-in OpenAI Responses API provider with authenticated model
  discovery and text, chat, and structured-output normalization.
- `cortexmux models qualify` command and a mixed Ollama/GPT-5.6 example suite.

### Changed

- Example fast and vision routes now use `qwen3:4b` and
  `ministral-3:8b`, removing the retired Llama 3.2 and Gemma 3 defaults.

### Fixed

- The `cortexmux chat` command now uses the facade's chat-message
  normalization instead of constructing an invalid raw chat request.

## [0.4.0] - 2026-08-01

### Added

- Typed synchronous and asynchronous structured-output streaming for Ollama,
  with draft-only chunks, schema-validated completion events, usage metadata,
  explicit interrupted-stream errors, and root-level `think` control.

## [0.3.0] - 2026-07-29

### Added

- Named project model profiles, selectable globally or per request, with exact
  provider/model routes by task.
- Pre-execution installed-model validation, enabled by default, raising
  `ModelNotFoundError` before a provider request is made.
- Optional typed `think` control for structured-output requests.

### Fixed

- Ollama structured requests now send `think` at the `/api/generate` payload
  root, allowing Qwen3 models to return schema-constrained JSON in `response`
  when reasoning is disabled.
- Example model profiles now use the exact installed
  `nomic-embed-text:latest` tag.

## [0.2.0] - 2026-07-27

### Added

- Opt-in bounded web-page retrieval with public-address and host-allowlist
  validation, redirect revalidation, visible-text/table parsing, and
  source-attributed structured extraction through a configured model.
- Deterministic synthetic CSV fixtures for revenue, population, weather, and
  stock-price regression scenarios, including independently verified SMA50 and
  SMA200 values.
- End-to-end local demo with generated CSV data, provider model discovery,
  Ollama `qwen2.5-coder` analysis, and a generic ComfyUI workflow.
- Reusable ComfyUI workflow catalogs discovered from versioned local manifests,
  with facade and CLI listing plus execution by workflow name.
- Typed synchronous/asynchronous ComfyUI progress callbacks covering queue,
  execution, node progress, downloads, completion, and errors.
- Independent mathematical verification for structured AI claims, using
  source-bound operands, whitelisted operations, Decimal arithmetic, configurable
  tolerances, and optional strict rejection.
- In-memory dictionary records for text and numeric data extracted by a website
  ingestion layer, without granting the analysis provider network access.

### Fixed

- Reuse one event loop across sequential synchronous facade calls so persistent
  HTTP clients remain valid for health checks, model listing, and execution.
- Fall back to the deterministic baseline when an LLM analysis plan references
  missing columns or otherwise fails safe execution validation.

## [0.1.0] - 2026-07-27

### Added

- Typed facade, schemas, registry, routing, configuration, and exception hierarchy.
- Direct Ollama and ComfyUI providers.
- Safe deterministic Pandas, optional Polars, and optional DuckDB analysis.
- CLI, documentation, tests, CI, and repository templates.
