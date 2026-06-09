"""OC4IDS-over-Peppol reference proof.

A standalone, Demiton-independent reference implementation of the
[binding spec](../../spec/binding-spec.md): validate a bare OC4IDS project
package, wrap it for Peppol (SBDH), transmit it over a Transport, and capture the
agency's Message Level Response.

This package is NOT an emitter. It consumes a bare OC4IDS package as input; the
seam between a sender's systems of record and this proof is a package JSON file.
"""

__version__ = "0.1.0"

# The OC4IDS release this proof pins (the vendored schema + Peppol doctype version).
OC4IDS_RELEASE = "0.9.5"
# The value the in-payload package `version` field carries (major.minor). NOT the
# patch string - see binding spec section 4.2 and schema/.../SOURCE.md.
OC4IDS_PACKAGE_VERSION = "0.9"
