"""Map a validation outcome to a Peppol Message Level Response (binding spec 7).

The status codes are the UN/CEFACT code list 4343 (UNCL4343) subset used by the
Peppol BIS Message Level Response (transaction T71):

* ``AP`` Accept       - received and passed validation (schema-valid + binding-conformant).
* ``AB`` Acknowledge  - received and identified, but validation NOT yet performed (deferred).
* ``RE`` Reject       - received but failed validation.

``AP`` (Accept) asserts exactly two things: received AND schema-valid +
binding-conformant. It does NOT assert that the disclosure is complete, truthful,
or assured (binding spec 7, 9, 11). This mapping keeps those strictly separate.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .validate import ValidationResult

ACCEPTED = "AP"      # Accept: received and schema-valid + binding-conformant
REJECTED = "RE"      # Reject: received but failed OC4IDS / binding validation
ACKNOWLEDGED = "AB"  # Acknowledge: received, validation deferred (not yet validated)


@dataclass
class Mlr:
    status: str
    reason: str = ""
    errors: list[str] = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        return self.status == ACCEPTED

    def as_dict(self) -> dict:
        return {"status": self.status, "reason": self.reason, "errors": self.errors}


def mlr_for(result: ValidationResult) -> Mlr:
    if result.valid:
        return Mlr(status=ACCEPTED, reason="received; schema-valid and binding-conformant")
    return Mlr(
        status=REJECTED,
        reason="not accepted; payload failed OC4IDS / binding validation",
        errors=list(result.errors),
    )
