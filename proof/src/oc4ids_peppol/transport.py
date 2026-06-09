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

from dataclasses import dataclass
from typing import Protocol

from . import doctype as dt
from .envelope import unwrap
from .mlr import Mlr, mlr_for
from .validate import validate_package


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
        # uri -> Mlr (idempotency); project id -> latest publishedDate (supersession).
        self._seen_uri: dict[str, Mlr] = {}
        self._latest_published: dict[str, str] = {}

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

        uri = package.get("uri", "")
        # Idempotency: a re-sent identical package returns the original MLR.
        if uri in self._seen_uri:
            return TransportReceipt(
                transport_ack=transport_ack, mlr=self._seen_uri[uri], duplicate=True
            )

        # Supersession: publishedDate must be strictly increasing per project.
        projects = package.get("projects") or []
        published = package.get("publishedDate", "")
        if len(projects) == 1:
            pid = projects[0].get("id", "")
            prior = self._latest_published.get(pid)
            if prior is not None and published <= prior:
                mlr = Mlr(
                    status="RE",
                    reason=(
                        f"publishedDate {published!r} not greater than the latest held "
                        f"{prior!r} for project {pid!r} (binding spec 10)"
                    ),
                )
                self._seen_uri[uri] = mlr
                return TransportReceipt(transport_ack=transport_ack, mlr=mlr)

        # Corner C4: receiver reference validation -> MLR.
        result = validate_package(package)
        mlr = mlr_for(result)

        self._seen_uri[uri] = mlr
        if mlr.accepted and len(projects) == 1:
            self._latest_published[projects[0].get("id", "")] = published

        return TransportReceipt(transport_ack=transport_ack, mlr=mlr)
