"""Isolated offline worker run by the configured MFLUX Python, never by a shell."""

import json
import sys
from importlib import import_module
from importlib.metadata import version
from pathlib import Path


def _main() -> int:
    if version("mflux") != "0.24.0":
        return 3
    image = import_module("PIL.Image")
    options = json.load(sys.stdin)
    edit = Path("reference.bin").exists()
    if edit:
        try:
            with image.open("reference.bin", formats=["PNG", "JPEG"]) as ref:
                if (
                    max(ref.size) > 2048
                    or ref.width * ref.height > 1572864
                    or getattr(ref, "is_animated", False)
                ):
                    return 2
                ref.convert("RGB").save("source.png")
        except Exception:
            return 2
    sys.argv = [
        "qwen-image-2.1",
        "--model",
        "qwen-image-2.1",
        "-q",
        "8",
        "--steps",
        str(options["steps"]),
        "--seed",
        str(options["seed"]),
        "--width",
        str(options["width"]),
        "--height",
        str(options["height"]),
        "--output",
        "generated.png",
        "--prompt=" + options["prompt"],
    ]
    if edit:
        sys.argv += ["--image-paths", "source.png"]
    module = "qwen21_edit_generate" if edit else "qwen21_generate"
    try:
        import_module("mflux.models.qwen21.cli." + module).main()
    except SystemExit as exc:
        if exc.code:
            return 3
    with image.open("generated.png", formats=["PNG"]) as output:
        if output.size != (options["width"], options["height"]):
            return 3
        # Drop embedded generation parameters and source metadata.
        image.frombytes("RGB", output.size, output.convert("RGB").tobytes()).save("result.png")
    return 0


if __name__ == "__main__":
    sys.exit(_main())
