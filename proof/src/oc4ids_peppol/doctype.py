"""Peppol document-type and participant identifiers for the OC4IDS disclosure.

All identifiers here are PLACEHOLDERS (binding spec section 5). Real document-type
and process identifiers are issued through the Peppol Interoperability Framework
under a sponsoring Peppol Authority. For a bilateral pilot the pair MAY use these
provisional URNs provided both SMPs register them identically.
"""

from __future__ import annotations

# OC4IDS release this doctype version tracks (the vendored schema patch).
OC4IDS_RELEASE = "0.9.5"

# Placeholder Peppol document identification (SBDH DocumentIdentification).
STANDARD = "urn:oc4ids:infrastructure-delivery"
TYPE = "ProjectDeliveryDisclosure"
TYPE_VERSION = OC4IDS_RELEASE

# Placeholder business-scope identifiers resolved via SMP.
DOCUMENT_ID = f"{STANDARD}:{TYPE}::{TYPE_VERSION}"
PROCESS_ID = "urn:oc4ids:bilateral-disclosure:1.0"

# Peppol participant identifier scheme. 0151 is the ICD for the Australian Business
# Number (ABN) in the Peppol participant identifier scheme list.
PARTICIPANT_AUTHORITY = "iso6523-actorid-upis"
ABN_SCHEME = "0151"


def participant_id(abn: str, scheme: str = ABN_SCHEME) -> str:
    """Format a Peppol participant identifier, e.g. ``0151::00000000000``."""
    return f"{scheme}::{abn}"
