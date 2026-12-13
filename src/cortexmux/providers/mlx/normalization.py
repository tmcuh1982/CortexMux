"""Backward-compatible imports for the shared syntax normalizer."""

from cortexmux.core.normalization import (
    normalize_json_object,
    parse_magistral,
    reject_constant,
)

__all__ = ["normalize_json_object", "parse_magistral", "reject_constant"]
