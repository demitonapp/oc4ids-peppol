"""Map a validation outcome to a Peppol Message Level Response (binding spec 7).

``accepted`` (AB) asserts exactly two things: received AND schema-valid +
binding-conformant. It does NOT assert that the disclosure is complete, truthful,
or assured (binding spec 7, 9, 11). This mapping keeps those strictly separate.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .validate import ValidationResult

# Peppol Message Level Response business status codes used by this binding.
ACCEPTED = "AB"  # received and schema-valid + binding-conformant
REJECTED = "RE"  # not accepted; carries the validation errors
PENDING = "AP"  # received and valid, business sign-off deferred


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
