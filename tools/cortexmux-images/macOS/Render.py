"""Submit one image job via the installed CortexMux environment."""

import base64
import hashlib
import json
import sys
import uuid

import httpx

from cortexmux.server import server_token


def main() -> None:
    """Verify a single PNG and write only the image to stdout."""
    body = json.load(sys.stdin)
    body.update(model="qwen-image-2.1", correlation_id=str(uuid.uuid4()))
    operation = "edits" if "image_base64" in body else "generations"
    with httpx.Client(timeout=630, trust_env=False, follow_redirects=False) as client:
        response = client.post(
            f"http://127.0.0.1:18787/v1/images/{operation}",
            headers={"Authorization": "Bearer " + server_token()},
            json=body,
        )
        if response.status_code != 200:
            sys.exit({400: 2, 401: 3, 503: 4, 429: 4}.get(response.status_code, 1))
        result = response.json()
        image = base64.b64decode(result["data"][0]["b64_json"], validate=True)
        if (
            image.startswith(b"\x89PNG\r\n\x1a\n")
            and len(image) <= 6291456
            and hashlib.sha256(image).hexdigest() == result["audit"]["output_sha256"]
        ):
            sys.stdout.buffer.write(image)
        else:
            sys.exit(1)


if __name__ == "__main__":
    main()
