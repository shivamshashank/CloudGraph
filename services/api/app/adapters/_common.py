"""Shared helper utilities for adapter modules."""

import hashlib
import json


def get_arg(args, kwargs, index, name, default=None):
    """Retrieve an argument by position or keyword fallback."""
    if len(args) > index:
        return args[index]
    return kwargs.get(name, default)


def stable_id(*parts) -> str:
    """Build a deterministic key for retry-safe telemetry ingestion."""
    canonical = json.dumps(parts, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
