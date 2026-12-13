# MLX server provider

## CortexMux 1.2.0

MLX supports non-streaming generation, chat and locally validated structured
output. MLX-VLM supports vision for the model explicitly set in `providers.mlx_vlm.defaults.vision`. For multiple processes, see the
[shared queue](inference-queue.md).

When a server returns JSON inside a Markdown code block, add the following
line under the relevant provider table, for example `[providers.mlx_vlm]`.

```toml
json_fence_models = ["gemma-4-31b-it-4bit"]
```

This opt-in syntax rule applies only to structured output with matching
requested and reported model IDs. It removes one complete json-labelled
fence surrounding one object. Extra prose, duplicate keys and schema
violations fail. The response records `json_fence` in
`raw_metadata["transformations"]`. For models with an existing behavior or
compatibility profile, use its own rules instead. No server-side strict
decoding is implied.

See [compatibility requalification](compatibility-requalification.md) for the
combination identity, immutable rule revisions, evidence and promotion process.
The existing Magistral campaign below is the initial example; no additional
combination is declared qualified here.

The opt-in `mlx` provider connects directly to an MLX server on a Mac Studio
using non-streaming `/v1/chat/completions`. No Ollama process, MLX installation
on the client machine, or additional Python extra is required.

Save the following as `cortexmux.toml`, replacing the example IP, port, and
`your-served-model` with the Mac Studio's address and actual model identifier:

```toml
[core]
approved_hosts = ["192.168.1.50"]

[providers.mlx]
enabled = true
base_url = "http://192.168.1.50:8080/v1"
timeout_seconds = 120

[providers.mlx.defaults]
chat = "your-served-model"
text_generation = "your-served-model"
structured_output = "your-served-model"
```

```python
from cortexmux import CortexMux

with CortexMux.from_env(config_path="cortexmux.toml") as mux:
    response = mux.generate("Bonjour !", provider="mlx")
    print(response.content)
```

The server must listen on its LAN interface, rather than only on loopback,
and its port must be reachable from the client. HTTP is supported for an
explicitly approved LAN host; use HTTPS when the deployment provides it.
Approving the exact host avoids enabling remote access for all providers.
Redirects are never followed. URLs containing credentials, query strings,
fragments, invalid ports, and paths other than the origin or `/v1` are rejected.
Both URL forms target the same `/v1/chat/completions` endpoint.

## Tailscale DNS and HTTPS

`base_url` accepts DNS hostnames as well as IP addresses. For a Mac Studio
reachable through Tailscale, use the DNS hostname in both settings:

```toml
[core]
approved_hosts = ["mac-studio.example-tailnet.ts.net"]

[providers.mlx]
enabled = true
base_url = "https://mac-studio.example-tailnet.ts.net/v1"
```

Keep the task model defaults from the first example. HTTPS uses port 443 when
no port is specified; an explicit port can also be included. The machine running
CortexMux must be able to resolve and reach this Tailscale name. TLS certificate
verification stays enabled. A Tailscale HTTPS proxy can forward requests to an
MLX process listening on loopback on the Mac Studio.

To check the deployment separately from CortexMux:

```bash
curl -sS --max-time 15 https://mac-studio.example-tailnet.ts.net/v1/models
```

## Think and strict JSON Schema on oMLX

Declare `think` and `strict_json_schema` on a `structured_output` route.
The adapter requires an explicit oMLX behavior binding for the exact model and
server version before requesting strict decoding. To set Think, the binding
must enable the reasoning control with `BehaviorRules(reasoning="mlx")`.
Set `max_tokens` on the route or call as required by the behavior profile.

The three routes below are application settings. Set `OMLX_VERSION` to your
deployment's version and adjust the loopback port and token limits as needed.

```python
import os

from pydantic import BaseModel

from cortexmux import CortexMux
from cortexmux.behavior import BehaviorBinding, BehaviorProfile, BehaviorRules, ModelIdentity
from cortexmux.core.config import CortexMuxConfig, ModelProfile, RoutingConfig, TaskModelRoute


class Proposal(BaseModel):
    summary: str


server_version = os.environ["OMLX_VERSION"]
deployments = {
    "octave-qwen4": ("Qwen4-35B-A3B-oQ4e-mtp", True),
    "octave-gemma": ("gemma-4-31b-it-4bit", False),
    "octave-inkling": ("Inkling-2-Mini-oQ4e-mtp", False),
}
bindings = {}
profiles = {}
for profile_name, (model, think) in deployments.items():
    identity = ModelIdentity(server="omlx", server_version=server_version, model=model)
    behavior = BehaviorProfile(
        profile_id=profile_name,
        revision=1,
        provider="mlx",
        identity=identity,
        rules=BehaviorRules(reasoning="mlx"),
    )
    bindings[model] = BehaviorBinding(profile=behavior, identity=identity)
    profiles[profile_name] = ModelProfile(
        structured_output=TaskModelRoute(
            provider="mlx",
            model=model,
            think=think,
            strict_json_schema=True,
            options={"max_tokens": 4096},
        )
    )

config = CortexMuxConfig.model_validate(
    {
        "providers": {
            "mlx": {
                "enabled": True,
                "base_url": "http://127.0.0.1:8000/v1",
                "server_version": server_version,
                "behavior_profiles": bindings,
            }
        },
        "routing": RoutingConfig(profiles=profiles),
    }
)

prompt = "Propose a concise correction for the supplied documentation typo."
with CortexMux(config) as mux:
    result = mux.structured(
        prompt,
        json_schema=Proposal.model_json_schema(),
        model_profile="octave-qwen4",
    )
```

oMLX receives `chat_template_kwargs.enable_thinking` when Think is specified
and the caller's schema under `response_format.json_schema` with
`strict: true`. CortexMux validates the finished assistant content locally.
A server warning that strict enforcement was unavailable, an incomplete
response, invalid JSON, or a schema violation raises a typed exception with the
request ID. The adapter makes a single inference request. The server must
support constrained decoding for the deployed model and schema.
Local validation verifies the returned JSON. Verifying that the server used
its grammar requires deployment-level testing.
[oMLX Chat Completions models](https://github.com/jundot/omlx/blob/main/omlx/api/openai_models.py)
and [strict-enforcement warning](https://github.com/jundot/omlx/pull/1564).

For Gemma 4 with Think enabled, set `reasoning_parser = "gemma_4"` in the
**oMLX model profile** so the server can apply the JSON grammar after reasoning.
An isolated deployment test with that parser returned reasoning separately from
strict JSON. After checking your deployment, set `think=True` in the Gemma route
or pass it for one call. Think expresses a request to the server. Check
`result.raw_metadata["behavior"]["reasoning_present"]` for nonempty
`message.reasoning_content` in the actual response.

```python
with CortexMux(config) as mux:
    result = mux.structured(
        prompt,
        json_schema=Proposal.model_json_schema(),
        model_profile="octave-gemma",
        think=True,
    )
```

Existing applications can still construct an `MLXProvider` with
`strict_json_schema=True` and explicit oMLX bindings to enforce strict decoding
on every structured call through that instance. To migrate UniversRobot, put its
Think choices and `strict_json_schema=true` on the corresponding routes and
have the Goose launcher pass `model_profile` and the proposal schema. Once all
calls that require strict decoding select such a route, remove the
instance-wide strict setting. Keep the reasoning parser in the server profile.

## Authentication and supported tasks

Environment overrides are `CORTEXMUX_MLX_ENABLED` and `CORTEXMUX_MLX_BASE_URL`.
You can also select the configuration file using `CORTEXMUX_CONFIG`.
Authentication is optional. If the deployment requires a bearer token, set
`MLX_API_KEY`, or use the secret `providers.mlx.api_key` configuration field.
The `api_key_env` setting can select another environment variable.

Supported tasks are text generation, text-only chat, and locally validated JSON
output. Basic sampling options are `max_tokens`, `temperature`, and `top_p`.
JSON output is prompted with the supplied schema and validated locally. A
compatible behavior binding enables Think controls. Strict oMLX routes also
request server-side constrained decoding. Invalid JSON, schema violations,
truncated completions, and unexpected tool calls raise typed errors. This
adapter handles non-streaming requests. The separate `mlx_vlm` provider
handles image inputs as described in the delivery status above.

Model listing returns configured task defaults only. Explicit model identifiers
are accepted and checked by the server when a request is sent. Health status
reports configuration readiness; it does not probe network connectivity.
The default routing still uses Ollama; select `provider="mlx"` explicitly or
set the relevant provider under `routing.defaults`.

The transport targets the Chat Completions format implemented by
[mlx-lm's server](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/server.py).
Unit tests use mocked HTTP responses; they do not require a running Mac Studio.

## Separate MLX-LM and MLX-VLM servers

Enable `mlx_lm` and `mlx_vlm` independently to use different ports on the same
host. Both use Chat Completions. The `mlx_vlm` integration implements
`vision()` and `avision()`, sending the prompt and the original image bytes
as text and data URL parts in the user message. PNG, JPEG, GIF, and WebP
are recognized from their byte signatures. The generic `mlx` configuration
remains supported independently.

The ports below are examples; use the ports actually exposed by your deployment.

```toml
[core]
approved_hosts = ["mac-studio.example-tailnet.ts.net"]

[providers.mlx_lm]
enabled = true
base_url = "http://mac-studio.example-tailnet.ts.net:8080/v1"

[providers.mlx_lm.defaults]
chat = "your-lm-model"
text_generation = "your-lm-model"

[providers.mlx_vlm]
enabled = true
base_url = "http://mac-studio.example-tailnet.ts.net:8081/v1"

[providers.mlx_vlm.defaults]
chat = "your-vlm-model"
text_generation = "your-vlm-model"
```

Select `provider="mlx_lm"` or `provider="mlx_vlm"` in calls or routing profiles.
For a TLS proxy, use `https://` and the proxy's externally exposed port for each
server. An HTTPS hostname on port 443 does not imply that backend ports 8080
and 8081 also support HTTPS.

Each named provider has its own timeout, defaults, and optional `api_key` or
`api_key_env`. Environment overrides are `CORTEXMUX_MLX_LM_ENABLED`,
`CORTEXMUX_MLX_LM_BASE_URL`, `CORTEXMUX_MLX_VLM_ENABLED`, and
`CORTEXMUX_MLX_VLM_BASE_URL`.


## Prepared Magistral compatibility profile (not released)

The prepared rules revision `magistral-small-2509-mlx-8bit-r1` is scoped to provider `mlx_vlm`,
protocol `openai-chat-completions`, server family `mlx-vlm`, server version
`0.7.11`, and canonical model
[`lmstudio-community/Magistral-Small-2509-MLX-8bit`](https://huggingface.co/lmstudio-community/Magistral-Small-2509-MLX-8bit).
Bind that model to the exact deployment selector in your local TOML. Use the
canonical name for task defaults and calls.

```toml
[providers.mlx_vlm]
enabled = true
base_url = "http://127.0.0.1:8081"
server_version = "0.7.11"
check_openapi_version = true

[providers.mlx_vlm.defaults]
structured_output = "lmstudio-community/Magistral-Small-2509-MLX-8bit"
vision = "lmstudio-community/Magistral-Small-2509-MLX-8bit"

[providers.mlx_vlm.compatibility_profiles."lmstudio-community/Magistral-Small-2509-MLX-8bit"]
profile = "magistral-small-2509-mlx-8bit-r1"
selector = "lmstudio-community/Magistral-Small-2509-MLX-8bit"
```

The selector can be a Hugging Face ID or a snapshot path on the server. Keep
private paths in the binding, outside model defaults and request model names.
The server must report the canonical name, the deployment selector, or an exact
alias listed in the binding's optional `reported_selectors`. Model discovery
does not gate submission, so the server can load the requested model on demand.

The prepared adapter selects the profile by exact match on the configured
binding and server version. This runtime check does not attest the server
build, model revision, tokenizer or template; the qualification record must
pin those separately. Unknown combinations use the standard JSON parser. Pass
`compatibility_profile="magistral-small-2509-mlx-8bit-r1"` to require the
revision and get a typed error if it cannot be selected. The optional
`check_openapi_version` compares the version from same-origin `/openapi.json`
before POST. If that metadata endpoint is absent or inaccessible, the
configured version remains authoritative. Any version reported in the
completion body as `server_version` or by a proxy as `X-MLX-VLM-Version`
must also match.

Qualified requests require an explicit `max_tokens` and omit
`response_format`. A qualified structured response can contain a single
leading `[THINK]…[/THINK]` block and a single Markdown JSON fence. CortexMux
validates the resulting object against the caller's schema. It rejects
truncation, reported output usage above the budget, duplicate keys and
non-finite numbers. Missing output usage remains unknown.

```python
from pathlib import Path

from cortexmux import CortexMux
from cortexmux.schemas import StructuredVisionResponse

with CortexMux.from_env() as mux:
    result = mux.vision(
        Path("gallery.png"),
        prompt="Describe whether the image shows a robot.",
        provider="mlx_vlm",
        json_schema={
            "type": "object",
            "required": ["contains_robot"],
            "properties": {"contains_robot": {"type": "boolean"}},
        },
        max_tokens=512,
    )
    assert isinstance(result, StructuredVisionResponse)
    print(result.parsed)
```

For a qualified HTTP call, `response.private_audit` or
`exception.private_audit` contains the raw response body as bytes when
available, the requested model, deployment selector, reported model, profile
revision, usage, finish reason, elapsed time, and any typed error. This
in-memory record is excluded from public serialization and representations.
Applications must explicitly read it to retain it in a private store.

Prepared offline qualification fixtures replay the supplied Magistral text and
gallery cases and the one-token truncation probe. The Qwen3.8-27B 8-bit text
control uses the standard parser. These fixtures test the transport contract
without asserting latency or contacting a live model.

## Compatibility record: Magistral-Small-2509 MLX 8-bit

On 2026-11-13, the server's OpenAPI metadata reported **MLX-VLM 0.7.11**.
The campaign used non-streaming `POST /v1/chat/completions` and the CortexMux
evaluation profile `magistral-small-2509-mlx-8bit-r1`. This record describes
observed behavior with the evaluation adapter. The released package and prepared integration are distinguished in the
delivery status above. The evidence scope and missing public identity fields
are recorded in the [requalification guide](compatibility-requalification.md#initial-example-and-evidence).

The canonical checkpoint was
[`lmstudio-community/Magistral-Small-2509-MLX-8bit`](https://huggingface.co/lmstudio-community/Magistral-Small-2509-MLX-8bit).
The deployment selected it using an exact server-side snapshot selector. The
server loaded Magistral on demand even when it was absent from the model list
after switching back to Qwen. The text control used
`mlx-community/Qwen3.8-27B-8bit` with standard structured-output validation.

| Probe | Observed result | Output tokens | Elapsed |
| --- | --- | ---: | ---: |
| Magistral, same fictional robot at 12 kg and 12,000 g | `stop`, direct JSON validated as `same_fact` | 50 | 2.850 s |
| Magistral, original synthetic blue PNG without a robot and gallery context | `stop`, direct JSON validated as `rejected` | 29 | 1.681 s |
| Magistral, explicit `max_tokens: 1` | HTTP 200 with `length`, rejected as truncated before JSON parsing | 1 | 0.322 s |
| Qwen text control, same mass comparison | JSON validated as `same_fact` via the standard path, with no compatibility profile selected | 148 | 14.907 s |
| Magistral, mass comparison with an explicit synthetic format example | HTTP 200 with `stop`, leading `[THINK]…[/THINK]` block and JSON validated as `same_fact` | 63 | 3.215 s |

The first format probe returned HTTP 200 and `stop` but failed structured
validation. The second supplied a synthetic example of the response format and
produced the leading block. CortexMux removed that prefix from the parsing copy
and applied the caller's schema to the remaining object. Nine checks confirmed
that the block, its text, and the private selector were absent from normalized
content and data, public metadata, string representations, and JSON, YAML and
Markdown exports. The intact server body remained available through the private
audit interface.

The text and image probes sent an explicit `max_tokens` and omitted
`response_format`. The PNG was a synthetic original. These are single-run
observations, including the elapsed times. The format example reproduced the
envelope on the real server. The ordinary mass and gallery probes returned
direct JSON, so callers should expect either form with this combination.

See the [shared SQLite queue](inference-queue.md) for optional local coordination.
