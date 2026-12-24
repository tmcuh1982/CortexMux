"""Generate bounded prompt alternatives through the authenticated Studio queue."""

import json
import sys
import uuid
from typing import Any

import httpx

from cortexmux.server import server_token


def request(client: httpx.Client, body: dict[str, Any]) -> list[Any]:
    """List structured targets or obtain one validated batch of suggestions."""
    catalog = client.get("models")
    catalog.raise_for_status()
    models = {
        row["id"]: row
        for row in catalog.json()["data"]
        if "structured" in row["operations"] and row["provider"] == "mlx_vlm"
    }
    if body.get("action") == "models":
        return [
            {key: item[key] for key in ("id", "physical_model", "binding_id")}
            for item in models.values()
        ]
    model = models.get(body["model"])
    if not model or model["binding_id"] != body["binding_id"]:
        sys.exit(6)
    count = body["count"]
    if type(count) is not int or not 1 <= count <= 5 or not 0 < len(body["prompt"]) <= 4000:
        sys.exit(2)
    task = (
        "Write editing instructions for an existing image. Preserve unrelated elements. "
        "You have only the user's instruction, no reference pixels."
        if body["edit"]
        else "Write self-contained text-to-image prompts with specific composition and light."
    )
    schema = {
        "type": "object",
        "properties": {
            "prompts": {
                "type": "array",
                "items": {"type": "string", "minLength": 1, "maxLength": 4000},
                "minItems": count,
                "maxItems": count,
            }
        },
        "required": ["prompts"],
        "additionalProperties": False,
    }
    payload = {
        "model": model["id"],
        "binding_id": model["binding_id"],
        "correlation_id": str(uuid.uuid4()),
        "system": (
            f"{task} Return exactly {count} distinct alternatives as a JSON object with "
            "a prompts array. Use the user's language. Keep each prompt under 65 words. "
            "Preserve the subject and explicit constraints, vary the artistic approach. "
            "No numbering, commentary, markdown or titles."
        ),
        "prompt": body["prompt"],
        "max_tokens": 3072,
        "temperature": 0.75,
        "json_schema": schema,
    }
    if model["strict_json_schema"]:
        payload.update(strict_json_schema=True, think=False)
    response = client.post("structured", json=payload)
    if response.status_code != 200:
        sys.exit({400: 2, 401: 3, 409: 6, 429: 4, 503: 4, 502: 5}.get(response.status_code, 1))
    result = response.json()
    audit = result["audit"]
    if audit["reported_model"] != model["physical_model"] or not audit["identity_verified"]:
        sys.exit(6)
    choices = [item.strip() for item in result["parsed"]["prompts"]]
    if len(set(choices)) != count or len(choices) != count or not all(choices):
        sys.exit(5)
    return choices


if __name__ == "__main__":
    with httpx.Client(
        base_url="http://127.0.0.1:18787/v1/",
        headers={"Authorization": "Bearer " + server_token()},
        timeout=630,
        trust_env=False,
    ) as session:
        print(json.dumps(request(session, json.load(sys.stdin))))
