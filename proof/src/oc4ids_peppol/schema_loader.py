"""Locate and load the vendored OC4IDS v0.9.5 schema + codelists.

The vendored copy is authoritative (binding spec section 12). We resolve it from
three candidate locations so the package works both from a source checkout and
from an installed wheel, with no network access (the cross-file ``$ref`` is
resolved from a local ``referencing`` registry).
"""

from __future__ import annotations

import csv
import functools
import json
import os
from pathlib import Path
from typing import Any

from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

OC4IDS_RELEASE = "0.9.5"

# The absolute URL the package schema uses to $ref the project schema. We register
# the local project-schema.json contents under this URI so resolution is offline.
_PROJECT_SCHEMA_REF = (
    "https://standard.open-contracting.org/infrastructure/schema/"
    "0__9__5/project-schema.json"
)


def _candidate_roots() -> list[Path]:
    here = Path(__file__).resolve()
    roots: list[Path] = []
    env = os.environ.get("OC4IDS_SCHEMA_DIR")
    if env:
        roots.append(Path(env))
    # Installed wheel: schema force-included under the package as oc4ids_peppol/schema
    roots.append(here.parent / "schema" / "oc4ids" / OC4IDS_RELEASE)
    # Source checkout: proof/schema/oc4ids/0.9.5 (src/oc4ids_peppol -> proof)
    roots.append(here.parents[2] / "schema" / "oc4ids" / OC4IDS_RELEASE)
    return roots


def schema_root() -> Path:
    for root in _candidate_roots():
        if (root / "project-package-schema.json").is_file():
            return root
    searched = "\n  ".join(str(r) for r in _candidate_roots())
    raise FileNotFoundError(
        "Could not locate the vendored OC4IDS schema. Searched:\n  " + searched
    )


@functools.lru_cache(maxsize=1)
def package_schema() -> dict[str, Any]:
    return json.loads((schema_root() / "project-package-schema.json").read_text())


@functools.lru_cache(maxsize=1)
def project_schema() -> dict[str, Any]:
    return json.loads((schema_root() / "project-schema.json").read_text())


@functools.lru_cache(maxsize=1)
def registry() -> Registry:
    """A referencing Registry resolving the project-schema $ref offline."""
    project = Resource.from_contents(project_schema(), default_specification=DRAFT7)
    return Registry().with_resources([(_PROJECT_SCHEMA_REF, project)])


@functools.lru_cache(maxsize=1)
def codelist(name: str) -> set[str]:
    """Return the set of codes in a vendored OC4IDS codelist CSV (the 'Code' column)."""
    path = schema_root() / "codelists" / f"{name}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Unknown codelist: {name} ({path})")
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        col = "Code" if reader.fieldnames and "Code" in reader.fieldnames else (
            reader.fieldnames[0] if reader.fieldnames else "Code"
        )
        return {row[col].strip() for row in reader if row.get(col, "").strip()}
