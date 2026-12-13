# Compatibility profile requalification

## Scope and delivery status

This is a documentation process, not a new runtime compatibility registry or a
new qualification campaign. CortexMux 1.1.0 ships MLX text generation, text-only
chat and locally validated structured JSON. The Magistral profile, structured
vision, envelope handling, private audit interface and associated regression
and integration tests are work prepared for UniversRobot; local changes in a
checkout do not make them released package features. See [MLX delivery
status and the existing campaign](mlx.md). DSPy stays on the test bench; it
neither selects compatibility profiles nor validates their results.

The `models qualify` benchmark and its routing recommendations are separate
from this process. A good benchmark score is not compatibility evidence.

## Combination identity versus rules revision

A **qualified combination** identifies the exact artifacts exercised together:

- Provider, protocol, server family, exact server version **and build** (commit,
  artifact digest and relevant dependency/build configuration).
- Canonical model identity, immutable model revision and artifact hashes,
  exact deployment selector and any explicitly recorded reported aliases.
- Quantization, including bit width and the actual quantized artifact/config.
- Tokenizer revision and file hashes, and chat template (gabarit) content hash,
  including overrides and relevant serving options.

Also record the CortexMux version/commit and integration adapter revision used
in the campaign. A model name or OpenAPI version alone is insufficient to
reconstruct this identity. A mutable model ID must resolve to pinned artifacts;
private snapshot paths belong in private evidence, not public examples.

A **rules revision** identifies immutable normalization, rejection and
validation behavior, with its implementation reference and regression evidence.
For the initial example the identifier is
`magistral-small-2509-mlx-8bit-r1`. It is not a version range, a model alias or a
claim that every deployment with that model name is compatible.

Every change to the combination, including a rebuild at the same version,
model snapshot, quantization, tokenizer or template, requires requalification.
Record an adapter/rules implementation change and rerun the affected campaign
as well. Never use approximate names, prefixes, substring matches or inferred
aliases to inherit qualification. Never declare a compatible version range
without evidence for its claimed coverage.

After requalification:

1. If the existing rules behave identically under the full recipe, add a **new
   compatibility entry** for the new exact combination referencing the **same
   rules revision**. Attach new evidence; do not overwrite the old entry.
2. If behavior requires adaptation, create a **new rules revision**, replay the
   full recipe and associate it with a new compatibility entry only on success.
   Preserve the old rules, combination, results and evidence. A changed parser
   under the old revision identifier is not acceptable.
3. If a required check fails, record the combination as non compatible for that
   tested revision and scope. If evidence is missing or incomplete, keep it non
   qualified. Neither case authorizes silently widening matching rules.

## Status vocabulary

| Status | Meaning |
| --- | --- |
| Compatible (`compatible`) | The exact combination passed the required offline and integrated live checks for the named rules revision and declared task scope, with identity and evidence recorded. |
| Non compatible (`non_compatible`) | A required check demonstrated a failure for that combination, revision and scope; retain the failing evidence. |
| Non qualified (`non_qualified`) | The combination is untested, changed, insufficiently identified, or has an incomplete campaign. This is not a demonstrated incompatibility. |

An expected refusal is a successful negative check, not an incompatibility.
A standard-parser fallback, successful HTTP status, model-list entry or a
single valid JSON response does not establish compatible status. Record
per-probe outcomes as well as the overall status; a text pass does not qualify
vision or the token ceiling.

## Recipe: deterministic fixtures first

Replay versioned synthetic fixtures without a network or a running model,
using `httpx.MockTransport` for HTTP contracts. Store fixture, caller schema
and rules implementation hashes with the result. The prepared local tests in
`tests/unit/providers/mlx/test_compatibility.py` are integration work, not proof
that a released package or a live server passed them.

| Fixture | Required result |
| --- | --- |
| One direct JSON object | Parse and validate against the caller's schema. |
| One leading `[THINK]…[/THINK]` block followed by JSON | Remove the prefix from the parsing copy only; validate the object and keep the untouched body private. |
| One complete Markdown JSON fence, with or without the allowed prefix | Unwrap only the supported envelope and validate the object. |
| Ambiguous envelopes | Refuse nested, repeated or unclosed THINK blocks, multiple fences/objects, unmatched delimiters and surrounding prose; never guess which object is intended. |
| Duplicate keys, including nested keys | Refuse, even when duplicate values agree; do not use last-key-wins parsing. |
| Truncated response | Refuse `finish_reason=length` before JSON acceptance, even if the visible fragment happens to parse. |

Also check wrong model identity, invalid/missing finish metadata, usage over
the requested ceiling, non-finite numbers and caller-schema violations.
Literal THINK markers inside JSON string values must remain data. Confirm
normalized content, parsed data, metadata, representations and public exports
do not disclose stripped reasoning or private selectors. Retain raw bytes
unchanged in the private audit, including for failures when available.

## Recipe: integrated calls on the real server

After fixture success, use the integrated CortexMux facade/provider interfaces
of the prepared adapter: `structured()` / `astructured()` for text and
`vision()` / `avision()` with a caller schema for structured vision. A direct
HTTP experiment can diagnose the server but cannot replace these integrated
checks. Record the exact installed code, binding and artifact identity first.
The server must be explicitly enabled and its endpoint approved; these are
integration tests, never network-dependent unit tests.

For every request send `max_tokens` **explicitly**, set non-streaming behavior,
and **omit `response_format` entirely**. Preserve the actual request shape in
private evidence. Do not assume server-side constrained decoding.

| Probe | Synthetic input and expected result |
| --- | --- |
| Text | Compare 12 kg and 12,000 g for the same fictional robot; require `relation: same_fact` in the caller's schema. The reference calculation is 12 × 1,000 = 12,000 g. |
| Structured vision | Send the original synthetic PNG bytes showing no robot, together with gallery context. Require `decision: rejected`; gallery text must not invent a robot absent from the image. Pin the original image hash. |
| Qwen control | Replay the same mass comparison on the exactly identified Qwen control using the standard parser, with no Magistral rules selected; expect `same_fact`. This control does not qualify Qwen as another compatibility combination. |
| Token ceiling | Send `max_tokens=1`; require exactly one reported completion token, `finish_reason=length`, and refusal of the response as truncated. HTTP 200 alone is not a pass. |
| Envelope reproduction | Replay the synthetic format example that elicited a leading THINK block; verify the permitted normalization and public/private separation through the integrated interfaces. |

For each call verify the requested, selected and reported model identity using
only exact recorded bindings; record the finish reason, usage, schema and
semantic verdict. Require `stop` for accepted structured output. Validate the
caller's complete schema, not just JSON syntax. Compare reported completion
usage to the explicit budget. Missing usage is unknown, never zero or a proven
ceiling; the one-token probe cannot pass without its reported token count.
These checks certify reported usage, not an independent tokenizer measurement.
Record latency as an observation, not a performance guarantee.

## Evidence and review record

Keep one immutable record per tested combination and rules revision. Include:

- Campaign date/time and timezone, operator/run reference, CortexMux and adapter
  versions/commits, server version/build, model revision, quantization, tokenizer
  and template identities; explicit unknowns must remain unknown.
- Status and tested scope, fixture suite revision, prompts/options and schema
  hashes, original synthetic image hash, expected and observed per-probe results,
  model identity, finish reason, usage, typed errors and elapsed time.
- References to offline test reports and private integrated request/response
  audit artifacts, with integrity hashes and the access-controlled store's
  stable identifiers; record missing evidence and limitations explicitly.
- The referenced rules revision, predecessor compatibility entry (if any),
  review decision and reason for rule reuse or adaptation.

The raw server body belongs in the **private audit**, not normal logs, public
metadata, exported responses or the repository. In the prepared integration,
`response.private_audit` / `exception.private_audit` expose in-memory evidence;
the application must explicitly retain it in an access-controlled store.
Absence of a raw body on transport failure must be recorded. Never publish
credentials, private selectors, reasoning text, sensitive datasets or base64
images. Public examples and fixtures must be synthetic. Public evidence
references may identify private records without exposing their contents.

## Initial example and evidence

The existing [Magistral campaign record](mlx.md#compatibility-record-magistral-small-2509-mlx-8-bit)
is dated **2026-11-13** and reports MLX-VLM **0.7.11**, canonical model
`lmstudio-community/Magistral-Small-2509-MLX-8bit`, 8-bit quantization and rules
revision `magistral-small-2509-mlx-8bit-r1`. It describes the evaluation adapter
used in the UniversRobot preparation, not a package release or a new run here.

Its recorded observations are: mass comparison `same_fact` (50 output tokens),
original synthetic blue PNG with gallery context `rejected` (29), ceiling probe
one token with `length` and refusal, and a synthetic format-example probe with
THINK prefix then `same_fact` (63). The Qwen control
`mlx-community/Qwen3.8-27B-8bit` returned `same_fact` (148). An earlier format
probe failed structured validation despite HTTP 200 and `stop`; keep that
failure alongside the later success. The record also reports nine checks of
public/private separation. See that record for single-run elapsed times.

These are inherited observations, not independently rerun evidence. The public
record does not provide the server build digest, immutable model revision,
tokenizer/template hashes, full campaign code identity, or stable private audit
artifact references. Those must be recovered from the private campaign record
before reproducing or promoting a fully identified compatibility entry. Do not
invent their values or mistake this public summary for a complete certificate.
The observed deployment remains the initial example; another deployment
identified only by these names is **non qualified** until fully identified and
tested. No additional combination, version range or Qwen compatibility profile
is qualified by this document.

A future server/build or model change starts a new non-qualified entry. Run the
recipe, then reference `magistral-small-2509-mlx-8bit-r1` if its behavior remains
sufficient, or create a new immutable revision if adaptation is required. Keep
both the original evidence and the new campaign's evidence available for review.
