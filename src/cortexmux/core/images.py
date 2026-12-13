"""Shared bounded local image loading."""

import base64
import binascii
import errno
from pathlib import Path

from cortexmux.core.exceptions import InvalidRequestError


def load_image(value: Path | bytes | str, max_size_mb: int) -> bytes:
    """Read original image bytes from a path, bytes or base64."""
    limit = max_size_mb * 1024 * 1024
    if isinstance(value, bytes):
        data = value
    else:
        path = Path(value).expanduser()
        try:
            exists = path.exists()
        except OSError as exc:
            if not isinstance(value, str) or exc.errno != errno.ENAMETOOLONG:
                raise
            exists = False
        if exists:
            if not path.is_file():
                raise InvalidRequestError("Vision image path is not a file.", path=str(path))
            if path.stat().st_size > limit:
                raise InvalidRequestError("Vision image exceeds the configured size limit.")
            with path.open("rb") as handle:
                data = handle.read(limit + 1)
        elif isinstance(value, Path):
            raise InvalidRequestError("Vision image file does not exist.", path=str(path))
        else:
            if len(value) > ((limit + 2) // 3) * 4:
                raise InvalidRequestError("Vision image exceeds the configured size limit.")
            try:
                data = base64.b64decode(value, validate=True)
            except (binascii.Error, ValueError) as exc:
                raise InvalidRequestError(
                    "Vision image string must be an existing path or valid base64."
                ) from exc
    if len(data) > limit:
        raise InvalidRequestError("Vision image exceeds the configured size limit.")
    return data


def encode_image(value: Path | bytes | str, max_size_mb: int) -> str:
    """Return validated image bytes in base64."""
    return base64.b64encode(load_image(value, max_size_mb)).decode("ascii")
