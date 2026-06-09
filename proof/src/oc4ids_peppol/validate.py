"""Validate a bare OC4IDS project package (binding spec section 8).

Validation has two layers:

1. **Schema** - JSON Schema validation against the pinned vendored OC4IDS v0.9.5
   ``project-package-schema.json`` (which refs ``project-schema.json``, resolved
   offline from a local registry). Default engine. An optional ``cove`` engine
   delegates to ``libcoveoc4ids`` (the OCP/Open Data Services tool) when installed.
2. **Binding** - the MUST checks this binding layers on top of the schema
   (sections 4.2-4.4): exactly one project, ``version == "0.9"``, a present
   ``ocid``, a completion object iff status is ``completion``, no invented
   non-schema completion fields, and codelist membership for key coded fields.

``accepted`` on the wire means schema-valid AND binding-valid (section 7, 11).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from jsonschema import Draft7Validator

from . import OC4IDS_PACKAGE_VERSION
from . import schema_loader
from .project import normalise

# Completion sub-fields OC4IDS v0.9.5 actually defines (binding spec 4.4). Anything
# else under `completion` (e.g. a `costOverrun`) is a non-schema invention.
_COMPLETION_FIELDS = {
    "endDate",
    "endDateDetails",
    "finalValue",
    "finalValueDetails",
    "finalScope",
    "finalScopeDetails",
}


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    oc4ids_version: str = schema_loader.OC4IDS_RELEASE
    engine: str = "jsonschema"

    def as_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "errors": self.errors,
            "warnings": self.warnings,
            "oc4ids_version": self.oc4ids_version,
            "engine": self.engine,
        }


def _schema_errors(package: dict[str, Any]) -> list[str]:
    validator = Draft7Validator(
        schema_loader.package_schema(), registry=schema_loader.registry()
    )
    out: list[str] = []
    for e in sorted(validator.iter_errors(package), key=lambda e: list(e.path)):
        loc = "/".join(str(p) for p in e.path) or "(root)"
        out.append(f"{loc}: {e.message}")
    return out


def _cove_errors(package: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Delegate to libcoveoc4ids if available. Returns (errors, warnings)."""
    try:
        from libcoveoc4ids.api import oc4ids_json_output  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            "engine='cove' requires the optional 'libcoveoc4ids' dependency "
            "(pip install 'oc4ids-peppol[cove]')"
        ) from exc
    result = oc4ids_json_output(json_data=package)  # pragma: no cover
    val = result.get("validation_errors", [])
    errs = [str(v[0]) if isinstance(v, (list, tuple)) else str(v) for v in val]
    warns = [str(w) for w in result.get("additional_checks", [])]
    return errs, warns


def _binding_errors(package: dict[str, Any]) -> list[str]:
    errs: list[str] = []

    version = package.get("version")
    if version != OC4IDS_PACKAGE_VERSION:
        errs.append(
            f"version: must be '{OC4IDS_PACKAGE_VERSION}' (major.minor), got {version!r} "
            "(binding spec 4.2)"
        )

    projects = package.get("projects")
    if not isinstance(projects, list) or len(projects) != 1:
        n = len(projects) if isinstance(projects, list) else "missing"
        errs.append(
            f"projects: single-prime binding requires exactly one project, got {n} "
            "(binding spec 4.2)"
        )
        return errs  # remaining checks assume one project

    project = projects[0]

    # ocid linkage (binding spec 4.3)
    ocids = [
        cp.get("summary", {}).get("ocid")
        for cp in project.get("contractingProcesses", [])
        if isinstance(cp, dict)
    ]
    if not any(ocids):
        errs.append(
            "projects/0/contractingProcesses: at least one summary.ocid is required "
            "to link the delivery record to the published procurement (binding spec 4.3)"
        )

    # status codelist (schema also enforces, but give a binding-level message)
    status = project.get("status")
    status_codes = schema_loader.codelist("projectStatus")
    if status is not None and status not in status_codes:
        errs.append(
            f"projects/0/status: {status!r} is not an OC4IDS projectStatus code "
            f"(binding spec 4.4)"
        )

    # completion <-> status coupling (binding spec 4.4)
    completion = project.get("completion")
    if status == "completion" and not completion:
        errs.append(
            "projects/0: status 'completion' requires a populated completion object "
            "(binding spec 4.4)"
        )
    if isinstance(completion, dict):
        extra = set(completion) - _COMPLETION_FIELDS
        if extra:
            errs.append(
                "projects/0/completion: non-schema field(s) "
                f"{sorted(extra)} - OC4IDS completion has no such field; express "
                "variance via finalValue/finalValueDetails (binding spec 4.4)"
            )

    # contract nature codelist (a common authoring slip: 'works')
    for i, cp in enumerate(project.get("contractingProcesses", [])):
        if not isinstance(cp, dict):
            continue
        for nat in cp.get("summary", {}).get("nature", []) or []:
            if nat not in schema_loader.codelist("contractNature"):
                errs.append(
                    f"projects/0/contractingProcesses/{i}/summary/nature: {nat!r} is "
                    "not an OC4IDS contractNature code (design/construction/supervision)"
                )

    return errs


def validate_package(
    package: dict[str, Any], *, engine: str = "jsonschema", do_normalise: bool = True
) -> ValidationResult:
    """Validate a package. Set ``do_normalise=False`` if already normalised."""
    pkg = normalise(package) if do_normalise else package
    warnings: list[str] = []

    if engine == "cove":
        errors, warnings = _cove_errors(pkg)
    elif engine == "jsonschema":
        errors = _schema_errors(pkg)
    else:
        raise ValueError(f"unknown engine: {engine!r} (use 'jsonschema' or 'cove')")

    # Binding checks run regardless of engine - they are this binding's, not OC4IDS's.
    errors = errors + _binding_errors(pkg)

    return ValidationResult(
        valid=not errors, errors=errors, warnings=warnings, engine=engine
    )
