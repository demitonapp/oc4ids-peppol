# Reference binding (proof)

A standalone, Demiton-independent reference implementation of the
[binding spec](../spec/binding-spec.md): **validate** a bare OC4IDS project
package, **wrap** it for Peppol (Route 1, a standalone document type), **transmit**
it over a transport, and capture the agency's **Message Level Response**.

It is NOT an emitter. It consumes a bare OC4IDS package as input; the seam between
a sender's systems of record and this proof is a package JSON file.

## Install / run

```bash
cd proof
uv sync --extra dev          # or: pip install -e .

# 1. Validate a bare OC4IDS package (Milestone 1)
uv run oc4ids-peppol validate examples/oc4ids-project-package.example.json

# 2. Wrap it into a Peppol Standard Business Document (Milestone 2)
uv run oc4ids-peppol wrap examples/oc4ids-project-package.example.json \
    --sender 00000000000 --receiver 11111111111 -o /tmp/example.sbd.xml

# 3. Transmit over a (mock) access point and read the MLR (Milestone 3)
uv run oc4ids-peppol send examples/oc4ids-project-package.example.json \
    --sender 00000000000 --receiver 11111111111
```

`send` returns the Transport Acknowledgement and the MLR (`AP` accept / `RE`
rejected). Add `--unsupported` to simulate an agency that has not advertised the
document type in its SMP (a deterministic pre-send refusal, binding spec 6).

## What is implemented

| Milestone | Status | Surface |
|---|---|---|
| **M1 - validate** | done | `validate.py` (jsonschema engine + binding MUST checks; optional `cove`), vendored OC4IDS v0.9.5 schema, valid + crafted-invalid fixtures |
| **M2 - wrap** | done | `envelope.py` (SBDH, Route 1 base64-in-XML), `doctype.py` (placeholder identifiers), publisher/sender binding refusal |
| **M3 - transmit** | done (mock) | `transport.py` (`MockTransport` simulating C3/C4: SMP check, ack, receiver validation, MLR), `mlr.py` (validity to MLR mapping), supersession + idempotency |
| **M4 - pilot** | pending | needs a cooperating real access point; `MockTransport` stands in until then |

The validator runs the standard's own checks against the **pinned vendored
schema** (`schema/oc4ids/0.9.5/`, see its `SOURCE.md`). `accepted` (`AP`) asserts
*received and schema-valid + binding-conformant* only - never assurance
(binding spec 7, 9, 11).

## Layout

```
proof/
  pyproject.toml
  schema/oc4ids/0.9.5/        pinned OC4IDS schema + codelists (+ SOURCE.md)
  src/oc4ids_peppol/
    project.py     load + normalise (strip _comment, strip empty arrays)
    validate.py    M1: validation engines + binding checks -> ValidationResult
    doctype.py     M2: placeholder Peppol document-type / participant identifiers
    envelope.py    M2: SBDH wrap / unwrap (Route 1)
    mlr.py         M3: ValidationResult -> Message Level Response
    transport.py   M3: Transport interface + MockTransport (C3/C4 simulator)
    cli.py         validate / wrap / unwrap / send
  examples/
    oc4ids-project-package.example.json   completion disclosure (CI-valid)
    oc4ids-progress.example.json          interim progress disclosure (CI-valid)
    invalid/                              crafted-invalid suite (each fails one rule)
    peppol-envelope.sketch.md
  tests/                                  unittest suite (also runs under pytest)
```

## Tests

```bash
cd proof
uv run python -m unittest discover -s tests -v
```

The same fixtures are validated in CI on every push, so a fixture can never
silently drift out of OC4IDS conformance.

## Caveats

- The payload-form decision is Route A (carry OC4IDS JSON natively); the document
  is a standalone Peppol document type, not an invoice (binding spec 4.1).
- The wire artifact uses the **base64-in-XML** JSON-in-SBDH convention, chosen here
  as the simplest self-contained single-file path. The binding spec's default is a
  separate MIME payload part (binding spec 4.1); that is deferred for the proof.
- All Peppol document-type / process identifiers are **placeholders** until issued
  through a Peppol Authority (binding spec 5).
- `MockTransport` is a simulator. A real `AccessPointTransport` implements the same
  interface and is intentionally absent until a cooperating access point exists.
- OC4IDS is pre-1.0 (v0.9.5); the vendored schema is pinned (binding spec 12).
- Licensed [Apache-2.0](../LICENSE).
