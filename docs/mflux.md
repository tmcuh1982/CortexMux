# Qwen Image 2.1 on the Studio

CortexMux 1.4.0 adds two opt-in operations to the authenticated
[central server](server.md). Both use the same Qwen Image 2.1 base
snapshot for generation and instruction-based editing. This profile
does not select the older Qwen-Image-Edit checkpoint.

## Local setup

Use a trusted directory on Apple Silicon with an isolated Python environment
under `env/` containing MFLUX 0.24.0 and Pillow. The Studio qualification
used MLX 0.32.5. Pre-stage the model in the Hugging Face cache at
`hf/hub/models--Qwen--Qwen-Image-2.1/` under that directory. The profile
requires refs/main at revision d26bb61231c349cf6b7896fa83353113880e1ba3
and the matching snapshot. CortexMux verifies the selected revision and
worker version. It does not hash individual weight files.

Uncomment the following setting inside the existing [server] section in
[the example](../configs/server.example.toml) and restart the service.

```toml
mflux_root = "~/Library/Application Support/QwenImage"
```

Keep at least one enabled mlx_vlm alias with its SQLite coordinator.
Image jobs use that exact client's queue, probes, deadlines and attempt
guard. No separate daemon or image API token is required. Direct calls to
other servers, including a standalone MFLUX listener, are outside this queue.
Direct clients must migrate to the gateway to share admission.

The worker launches once per job with offline model access, 8-bit
quantization, private temporary storage and a restricted environment.
macOS must report normal memory pressure before rendering. This check
cannot guarantee sufficient memory. There is no automatic image replay.
An interrupted job can quarantine the queue under the existing policy.
Check the receipt and [queue status](inference-queue.md) before intervening.

## CLI through the tunnel

```sh
cortexmux remote models
cortexmux remote image generate --prompt "Red teapot on a white table" --seed 412 --output red.png
cortexmux remote image edit --image red.png --prompt "Change the teapot to blue" --seed 412 --output blue.png
```

The client verifies the SHA-256 digest and refuses to overwrite an existing
PNG. It prints the output path and audit. Use --binding-id to pin the
catalog entry. Use the API for sensitive instructions to avoid shell history.

## HTTP contract

POST /v1/images/generations accepts a JSON body such as

```json
{"model":"qwen-image-2.1","prompt":"A red teapot","size":"512x512","steps":24,"seed":412}
```

POST /v1/images/edits requires the same fields plus image_base64 containing
one raw base64 PNG or JPEG. No server paths, URLs or data URI prefixes.
The JSON limit is 1 MiB for generation and 9 MiB for editing. References
are capped at 6 MiB, 2048 pixels per side and 1,572,864 pixels total.
The worker decodes to RGB and rejects animations.

Both routes require model and prompt (1–4000 characters). Size defaults
to 512x512, each side 256–1024 in multiples of 32. Steps default to 24
and range from 1 to 60. The seed is a random unsigned 32-bit integer if
omitted. Only n=1 and response_format=b64_json are supported. Optional
binding_id and correlation_id follow the server contract.

Read data[0].b64_json for the PNG. The response includes id, model, seed,
created and audit. The receipt includes configured snapshot, quantization,
seed, size, steps, render time, queue attempts and output_sha256. Save the
PNG locally. The receipt endpoint does not retain prompts or image bytes.

## Qualification on 2026-12-13

Mac Studio M5 Max, 64 GiB, 512x512, 24 steps, seed 412. A synthetic
product shot of a red teapot was edited to blue with framing and background
preserved on visual inspection. One run per operation, including model load.

| Operation | Direct worker | Peak footprint via macOS time -l | CLI through candidate API, worker duration |
|---|---:|---:|---:|
| Generate | 11.5 s | 26.2 GiB | 11.6 s |
| Edit | 18.6 s | 25.0 GiB | 15.6 s |

A concurrent Inkling request produced one active job and one waiter.
Both completed. Swap usage was 328.25 MiB before and after the trials.
These observations do not establish peak memory for larger resolutions
or latency under sustained load.
