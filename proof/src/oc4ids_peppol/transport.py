"""Transport over the Peppol four-corner network (binding spec 6, 7, 10).

The ``Transport`` interface lets the sender application logic be exercised without
a live access point. ``MockTransport`` is an in-process C3/C4 simulator: it does
SMP capability discovery, returns a Transport Acknowledgement, runs the receiver
reference validator, and returns a Message Level Response - the same contract a
real access point + agency would. A real ``AccessPointTransport`` (against a
cooperating AP) implements the same interface; it is intentionally absent until a
cooperating access point exists.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from . import doctype as dt
from .envelope import unwrap
from .mlr import REJECTED, Mlr, mlr_for
from .validate import validate_package


def _parse_dt(value: Any) -> datetime | None:
    """Parse an ISO-8601 timestamp (accepting a trailing Z) into an aware datetime."""
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _payload_hash(package: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(package, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


class DoctypeNotSupported(RuntimeError):
    """Receiver does not advertise the OC4IDS disclosure doctype (binding spec 6)."""


@dataclass
class TransportReceipt:
    transport_ack: bool
    mlr: Mlr
    duplicate: bool = False


class Transport(Protocol):
    def supports(self, document_id: str) -> bool: ...
    def send(self, sbd_xml: bytes) -> TransportReceipt: ...


class MockTransport:
    """In-process simulator of corners C3 (access point) and C4 (agency).

    Models the receiver-side contract the binding requires:
      * SMP capability: the agency advertises the doctype, or transmission is refused.
      * Transport Acknowledgement on receipt.
      * Receiver reference validation -> MLR (accepted = received + schema-valid).
      * Supersession by publishedDate; idempotency by package uri (binding spec 10).
    """

    def __init__(self, supported_doctypes: set[str] | None = None) -> None:
        # Default: the agency advertises exactly this binding's doctype. An empty
        # set is honoured (an agency that advertises nothing), not replaced.
        self._supported = {dt.DOCUMENT_ID} if supported_doctypes is None else supported_doctypes
        # (uri, payload-hash) -> Mlr for idempotency: a duplicate is the SAME uri AND
        # the SAME content, so a corrected resend on the same uri is not blocked.
        self._seen: dict[tuple[str, str], Mlr] = {}
        # project id -> latest accepted publishedDate (supersession).
        self._latest_published: dict[str, datetime] = {}

    def supports(self, document_id: str) -> bool:
        return document_id in self._supported

    def send(self, sbd_xml: bytes) -> TransportReceipt:
        header, package = unwrap(sbd_xml)

        # SMP capability pre-check (binding spec 6): deterministic refusal, no fallback.
        if not self.supports(header.document_id):
            raise DoctypeNotSupported(
                f"receiver does not accept document type {header.document_id!r} "
                "(binding spec 6)"
            )

        # Corner C3: message received intact.
        transport_ack = True

        # Idempotency: re-sending an identical package (same uri AND content) returns
        # the original MLR (binding spec 10).
        key = (package.get("uri", ""), _payload_hash(package))
        if key in self._seen:
            return TransportReceipt(
                transport_ack=transport_ack, mlr=self._seen[key], duplicate=True
            )

        # Corner C4: receiver reference validation FIRST (binding spec 7, 8).
        result = validate_package(package)
        mlr = mlr_for(result)

        # Supersession applies only to an accepted single-project snapshot, and
        # compares parsed timestamps, not raw strings (binding spec 10).
        projects = package.get("projects") or []
        if mlr.accepted and len(projects) == 1:
            pid = projects[0].get("id", "")
            published = _parse_dt(package.get("publishedDate"))
            prior = self._latest_published.get(pid)
            if published is not None and prior is not None and published <= prior:
                mlr = Mlr(
                    status=REJECTED,
                    reason=(
                        f"publishedDate not greater than the latest held value for "
                        f"project {pid!r} (binding spec 10)"
                    ),
                )
            elif published is not None:
                self._latest_published[pid] = published

        self._seen[key] = mlr
        return TransportReceipt(transport_ack=transport_ack, mlr=mlr)
