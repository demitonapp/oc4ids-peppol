"""Wrap a bare OC4IDS package into a Peppol Standard Business Document (SBDH).

Route 1 (binding spec section 4.1): the OC4IDS package is its OWN document type,
carried as a JSON payload. For a self-contained, round-trippable on-disk artifact
this module uses the *base64-in-XML* convention - the OC4IDS JSON is base64-encoded
inside a ``<Payload>`` element of an SBDH-headed Standard Business Document. (The
alternative separate-MIME-part convention is documented in the binding spec; the
choice is recorded per pilot in the SMP registration.)

Enforces the section 4.2 invariant: the payload ``publisher`` organisation id must
match the declared transport sender. Refuses to wrap on mismatch (deterministic
failure, no silent send).
"""

from __future__ import annotations

import base64
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Any

from . import doctype
from .project import normalise

SBDH_NS = "http://www.unece.org/cefact/namespaces/StandardBusinessDocumentHeader"
_PAYLOAD_MIME = "application/json"


def _q(tag: str) -> str:
    """Namespace-qualified tag in ElementTree ``{ns}local`` form."""
    return f"{{{SBDH_NS}}}{tag}"


class PublisherSenderMismatch(ValueError):
    """Payload publisher does not match the declared transport sender (section 4.2)."""


@dataclass
class SbdHeader:
    sender: str
    receiver: str
    standard: str
    type: str
    type_version: str
    document_id: str
    process_id: str


def _publisher_abn(package: dict[str, Any]) -> str | None:
    pub = package.get("publisher") or {}
    uid = pub.get("uid")
    return str(uid) if uid else None


def wrap(package: dict[str, Any], *, sender_abn: str, receiver_abn: str) -> bytes:
    """Wrap a package into an SBD. Raises ``PublisherSenderMismatch`` per section 4.2."""
    pkg = normalise(package)

    pub_abn = _publisher_abn(pkg)
    if pub_abn is not None and pub_abn != sender_abn:
        raise PublisherSenderMismatch(
            f"payload publisher.uid {pub_abn!r} != declared sender {sender_abn!r} "
            "(binding spec 4.2: payload publisher must bind to transport sender)"
        )

    ET.register_namespace("", SBDH_NS)
    root = ET.Element(_q("StandardBusinessDocument"))
    header = ET.SubElement(root, _q("StandardBusinessDocumentHeader"))

    sender_el = ET.SubElement(header, _q("Sender"))
    ET.SubElement(
        sender_el, _q("Identifier"), Authority=doctype.PARTICIPANT_AUTHORITY
    ).text = doctype.participant_id(sender_abn)

    receiver_el = ET.SubElement(header, _q("Receiver"))
    ET.SubElement(
        receiver_el, _q("Identifier"), Authority=doctype.PARTICIPANT_AUTHORITY
    ).text = doctype.participant_id(receiver_abn)

    docid = ET.SubElement(header, _q("DocumentIdentification"))
    ET.SubElement(docid, _q("Standard")).text = doctype.STANDARD
    ET.SubElement(docid, _q("TypeVersion")).text = doctype.TYPE_VERSION
    ET.SubElement(docid, _q("Type")).text = doctype.TYPE

    scope_block = ET.SubElement(header, _q("BusinessScope"))
    for stype, value in (("DOCUMENTID", doctype.DOCUMENT_ID), ("PROCESSID", doctype.PROCESS_ID)):
        scope = ET.SubElement(scope_block, _q("Scope"))
        ET.SubElement(scope, _q("Type")).text = stype
        ET.SubElement(scope, _q("InstanceIdentifier")).text = value

    payload = ET.SubElement(
        root, _q("Payload"), contentType=_PAYLOAD_MIME, encoding="base64"
    )
    payload.text = base64.b64encode(
        json.dumps(pkg, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _text(parent: ET.Element, path: str) -> str:
    el = parent.find(path)
    if el is None or el.text is None:
        return ""
    return el.text


def unwrap(sbd_xml: bytes) -> tuple[SbdHeader, dict[str, Any]]:
    """Parse an SBD back into (header, package)."""
    root = ET.fromstring(sbd_xml)

    scopes: dict[str, str] = {}
    for scope in root.findall(f".//{_q('BusinessScope')}/{_q('Scope')}"):
        stype = _text(scope, _q("Type"))
        if stype:
            scopes[stype] = _text(scope, _q("InstanceIdentifier"))

    header = SbdHeader(
        sender=_text(root, f".//{_q('Sender')}/{_q('Identifier')}"),
        receiver=_text(root, f".//{_q('Receiver')}/{_q('Identifier')}"),
        standard=_text(root, f".//{_q('Standard')}"),
        type=_text(root, f".//{_q('Type')}"),
        type_version=_text(root, f".//{_q('TypeVersion')}"),
        document_id=scopes.get("DOCUMENTID", ""),
        process_id=scopes.get("PROCESSID", ""),
    )

    payload_el = root.find(_q("Payload"))
    if payload_el is None or not payload_el.text:
        raise ValueError("SBD has no payload")
    package: dict[str, Any] = json.loads(base64.b64decode(payload_el.text).decode("utf-8"))
    return header, package
