"""Load and normalise a bare OC4IDS project package for validation/transport.

Two normalisations matter (binding spec section 4.5):

* ``_comment`` keys are stripped. The repo's documentation fixtures carry inline
  ``_comment`` notes; they are not OC4IDS and must never reach validation or the
  wire.
* Empty arrays / objects / nulls are stripped. OC4IDS uses ``minItems: 1`` on
  optional arrays, so an empty ``[]`` fails validation - an unpopulated section
  must be *absent*, not empty.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def strip_comments(node: Any) -> Any:
    """Recursively remove ``_comment`` keys (documentation-only, not OC4IDS)."""
    if isinstance(node, dict):
        return {k: strip_comments(v) for k, v in node.items() if k != "_comment"}
    if isinstance(node, list):
        return [strip_comments(v) for v in node]
    return node


def strip_empty(node: Any) -> Any:
    """Recursively drop ``None``, ``[]`` and ``{}`` so ``minItems: 1`` holds."""
    if isinstance(node, dict):
        cleaned: dict[str, Any] = {}
        for k, v in node.items():
            sv = strip_empty(v)
            if sv in (None, [], {}):
                continue
            cleaned[k] = sv
        return cleaned
    if isinstance(node, list):
        items = [strip_empty(v) for v in node]
        return [v for v in items if v not in (None, [], {})]
    return node


def normalise(package: dict[str, Any]) -> dict[str, Any]:
    """Apply both normalisations, in order, returning a wire-ready package."""
    return strip_empty(strip_comments(package))


def load_package(path: str | Path) -> dict[str, Any]:
    """Load a package JSON file. Raises ``ValueError`` on malformed JSON / shape."""
    p = Path(path)
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{p}: not valid JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError(f"{p}: top level must be a JSON object (an OC4IDS package)")
    return raw
