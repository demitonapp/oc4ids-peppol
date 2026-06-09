# OC4IDS-over-Peppol Binding Specification

Status: **v0.1 discussion draft.** This is the *technical binding* - how an OC4IDS
project record is carried, transmitted, acknowledged and validated over Peppol.
It is the engineering companion to the [concept spec](concept-spec.md) (which
makes the adoption argument). Neither is an adopted standard. Identifiers in this
document are **placeholders** until registered through a Peppol Authority.

This draft makes **opinionated pilot decisions** where the concept spec left
questions open, and marks each as a *pilot decision* (reversible, scoped to the
bilateral pilot) versus a *formalisation question* (to be settled with OpenPeppol
later). A spec that decides nothing cannot be implemented; a spec that pretends
its decisions are final would be dishonest. This one does neither.

---

## 1. Conventions and scope

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used per RFC 2119,
scoped to **conformance with this draft binding** - not to any adopted standard.

**In scope:** the bilateral contractor-to-agency channel - a contractor sends a
machine-readable infrastructure-delivery record to the one agency that engaged
them, and receives a signed receipt. Single-prime delivery (one reporting party
per project) is the clean case and the only case this draft normatively covers.

**Out of scope:** public open publication (the agency's separate decision about
what to republish openly); multi-prime apportionment; the contractor-side
assembly of the record from systems of record (that is the sender's concern - see
section 9); any change to the Peppol AS4 protocol itself.

## 2. Roles and the four-corner model

| Corner | Party | Responsibility |
|---|---|---|
| C1 | **Contractor** (sender) | Assembles and signs off a bare OC4IDS project package (section 4); initiates transmission |
| C2 | **Sending access point** | Wraps the payload (section 5), signs the AS4 message, performs SMP/SML discovery (section 6), transmits |
| C3 | **Receiving access point** | Verifies sender PKI, returns the Transport Acknowledgement, routes to C4 |
| C4 | **Granting agency** (receiver) | Validates the payload (section 8), returns a Message Level Response as the machine-readable receipt (section 7) |

The binding adds **no new corner and no new endpoint.** Agencies that already
operate a Peppol access point for e-invoicing reuse it; the only new thing is a
document type their SMP advertises.

## 3. The binding at a glance

```
  C1 ──assemble──► [ bare OC4IDS project package, schema-valid ]
        │
  C2 ──wrap──────► [ SBDH header + payload part (application/json) ]
        │  AS4, signed, TLS between access points, four-corner
        ▼
  C3 ──ack───────► Transport Acknowledgement  ───────────────► C1
        │
  C4 ──validate──► libcoveoc4ids: schema + codelists + checks
        │
  C4 ──respond───► Message Level Response (AP accept | RE reject) ─► C1
```

## 4. The business payload: a bare OC4IDS project package

### 4.1 Document type and payload form

**Decision (Route 1): a standalone document type, not an invoice.** The delivery
disclosure is its **own** Peppol document type, sent independently of and
alongside the contractor's e-invoices over the same connection. It is NOT an
invoice, NOT a credit note, and NOT an attachment riding on an invoice. Peppol is
the transport network; the invoice is merely its most common document type; this
binding adds another document type to that network, the way Peppol Logistics added
despatch and transport messages. Conflating the disclosure with an invoice would
be a category error: an invoice is a payment request under the EN 16931 model with
its own recipient function (accounts payable); a delivery disclosure is a
project-level asset record under the OC4IDS model, for the agency's asset and
transparency function. See section 15 for how the two share the rail without
sharing a document.

> An *invoice-attachment* on-ramp (embedding the OC4IDS JSON as an
> `AdditionalDocumentReference` on a UBL invoice) is technically possible and
> needs no new document type, but it is explicitly **not** this binding: it
> couples disclosure to a payment event, routes to the wrong agency function, and
> leaves the payload opaque to Peppol validation. It is recorded only as a
> documented fallback for an agency that will accept an attachment but not
> register a document type.

The payload is a **bare OC4IDS project package JSON document** (OC4IDS v0.9.5),
conforming to `project-package-schema.json`, carried as a payload part with media
type `application/json`.

- **Pilot decision (Route A).** Carry OC4IDS JSON natively rather than transcoding
  to a UBL/XML profile. Rationale: it preserves OC4IDS fidelity, requires no
  lossy mapping, and a bilaterally-agreed document type does not need UBL-native
  Peppol tooling to validate it. This is the fast path to a demonstrable proof.
- **Formalisation question (Route B).** A UBL-profiled expression of the OC4IDS
  fields would be more "native" to mainstream Peppol validators and is the likely
  subject of OpenPeppol discussion if this is ever formalised as a BIS. This draft
  does not specify Route B; it only flags it. Route A and Route B can share the
  same document-type *semantics* and differ only in serialisation.

> **Honest note on JSON-in-AS4.** Peppol business documents are historically
> XML/UBL, and SBDH was designed around an XML business document. Carrying a JSON
> payload is a real wrinkle the bilateral agreement MUST pin down. This draft
> specifies the JSON document as a **separate MIME payload part** referenced from
> the SBDH `ManifestItem`, with `application/json`, rather than embedding JSON
> inside an XML element. An access point that can only route a single XML business
> document MAY instead accept the OC4IDS JSON **base64-encoded inside a minimal
> XML envelope element**; the bilateral SMP registration records which convention
> the pair uses. Pinning this down per-pilot is expected and acceptable for a
> bilateral doctype.

### 4.2 Required package shape

The package MUST satisfy `project-package-schema.json`. At top level that means
all of: `uri`, `publisher`, `publishedDate`, `projects`, `version`. The binding
adds these MUST/SHOULD constraints on top of the schema:

- `version` MUST be the OC4IDS schema version expressed as `major.minor`, i.e.
  `"0.9"` for this draft. (The `0.9.5` patch string identifies the vendored
  release and the Peppol doctype `TypeVersion`; the in-payload `version` field
  carries `"0.9"`. A `"0.9.5"` here fails schema validation.)
- `uri` MUST be a stable, sender-controlled identifier for *this package
  transmission* (it doubles as the package identity for supersession - section 10).
- `publishedDate` MUST be the assembly timestamp and MUST be monotonically
  increasing across successive snapshots of the same project (section 10).
- `projects` MUST contain **exactly one** project for the single-prime pilot case.
  Multi-project packages are out of scope for this draft.
- `publisher` MUST identify the contractor (the C1 reporting party), with an
  organisation identifier (e.g. an ABN under an `AU-ABN`/`0151` scheme) that
  matches the C1 Peppol participant identifier used for transmission (section 6). This
  binding of *payload publisher* to *transport sender* is what lets C4 trust that
  the named contractor is the actual sender.

### 4.3 Procurement linkage (the ocid)

The project MUST carry the agency's existing OCDS `ocid` so the delivery record
binds to the procurement record the agency already published. Concretely:

- The OCID MUST be carried in `projects[0].contractingProcesses[*].id` (OC4IDS's
  canonical home for the OCID) and SHOULD also be set in `summary.ocid`. At least
  one MUST be present and MUST equal an `ocid` the receiving agency recognises.
- Where multiple contracting processes rolled up into one delivered asset, all
  their `ocid`s SHOULD appear as separate `contractingProcesses` entries.

`ocid` is the join key the whole proposal turns on: it is how the back-half
delivery record reconnects to the front-half tender/award the agency published.

### 4.4 The completion object (the terminal disclosure)

When the project is delivered, the package is a **completion disclosure** and:

- `projects[0].status` MUST be `completion` (the OC4IDS projectStatus terminal
  code, NOT `"completed"`, which is not in the codelist), and
- `projects[0].completion` MUST be present, populated from the OC4IDS completion
  fields, all of which are strings except `finalValue` (a Value object):
  `endDate`, `endDateDetails`, `finalValue`, `finalValueDetails`, `finalScope`,
  `finalScopeDetails`.

> Note: OC4IDS has **no `completion.costOverrun` field**. Cost variance is
> expressed as the delta between the planned `budget`/`contractingProcesses`
> values and `completion.finalValue` (and, where used, `costMeasurements`), with
> the *reason* for variation narrated in `finalValueDetails`/`finalScopeDetails`.
> Senders MUST NOT invent non-schema fields to express overrun.

A package whose project is mid-delivery (`status` = `implementation`) and carries
no `completion` object is a **progress disclosure** (section 10), not a completion one.

### 4.5 Projection: bare OC4IDS vs an enriched superset

A sender's internal model may be richer than bare OC4IDS (Demiton's, for example,
wraps the OC4IDS core in a provenance envelope plus namespaced extensions). The
**transmitted payload MUST be projected down to a schema-valid bare OC4IDS
package.** Specifically:

- Fields that are OC4IDS-native (the package's `uri`/`publisher`/`publishedDate`/
  `version`/`license`, and every project field) are carried as-is.
- Sender-proprietary provenance and enrichment (data-source citations, section
  freshness, assembly-activity provenance, vendor extensions) MUST NOT appear as
  unknown top-level keys. They MAY be carried **only** under an OC4IDS extension
  mechanism the agency has agreed to accept; otherwise they MUST be stripped.
- Empty arrays MUST be removed before validation (OC4IDS uses `minItems: 1` on
  optional arrays, so `[]` fails validation - absent is correct, `[]` is not).

This projection rule is what keeps the wire payload a clean, citable OC4IDS
document rather than a vendor dialect.

## 5. Transport envelope (SBDH)

The payload part is accompanied by a Standard Business Document Header carrying
routing and document-type identification. Illustrative (placeholder identifiers):

```xml
<StandardBusinessDocumentHeader>
  <Sender>
    <Identifier Authority="iso6523-actorid-upis">0151::{contractor_abn}</Identifier>
  </Sender>
  <Receiver>
    <Identifier Authority="iso6523-actorid-upis">0151::{agency_id}</Identifier>
  </Receiver>
  <DocumentIdentification>
    <Standard>urn:oc4ids:infrastructure-delivery</Standard>
    <TypeVersion>0.9.5</TypeVersion>
    <Type>ProjectDeliveryDisclosure</Type>
  </DocumentIdentification>
  <BusinessScope>
    <Scope><Type>DOCUMENTID</Type>
      <InstanceIdentifier>urn:oc4ids:infrastructure-delivery:ProjectDeliveryDisclosure::0.9.5</InstanceIdentifier>
    </Scope>
    <Scope><Type>PROCESSID</Type>
      <InstanceIdentifier>urn:oc4ids:bilateral-disclosure:1.0</InstanceIdentifier>
    </Scope>
  </BusinessScope>
</StandardBusinessDocumentHeader>
```

- The C1 participant identifier in `Sender` MUST correspond to the contractor
  named in the payload `publisher` (section 4.2).
- `DOCUMENTID` and `PROCESSID` are **placeholders.** Real identifiers are issued
  through the Peppol Interoperability Framework (PIF) under a sponsoring Peppol
  Authority. For a bilateral pilot, the pair MAY use these provisional URNs
  provided both SMPs register them identically.

## 6. Discovery and capability

- The receiving agency MUST publish, in its SMP, that its participant identifier
  supports the `(DOCUMENTID, PROCESSID)` pair above.
- Before transmitting, C2 MUST resolve the receiver's SMP via the SML and confirm
  the doctype is supported. If it is not, the sender MUST NOT transmit and MUST
  surface a deterministic "receiver does not accept OC4IDS delivery disclosure"
  error (no silent fallback).
- For a bilateral pilot, doctype registration MAY exist only in the participating
  agency's SMP; network-wide registration is a formalisation step, not a pilot
  prerequisite.

## 7. Acknowledgement and receipt semantics

Two distinct signals, both required:

1. **Transport Acknowledgement** (AS4 layer). C3 returns it on intact receipt.
   This proves delivery, not acceptance.
2. **Message Level Response** (business layer). C4 returns it after validation
   (section 8). This is the contractor's machine-readable proof of *acceptance*.

The MLR result is mapped from validation outcome. The status codes are the
UN/CEFACT code list 4343 (UNCL4343) subset used by the Peppol BIS Message Level
Response (transaction T71):

| Validation outcome | MLR status | Meaning to C1 |
|---|---|---|
| Schema-valid, all binding MUSTs met | **AP** (Accept) | Received and accepted as a conformant delivery disclosure |
| Schema-invalid, or a binding MUST unmet | **RE** (Reject) | Not accepted; response carries the validation error list |
| Received and identified, validation deferred | **AB** (Acknowledge) | Received; not yet validated (agency review pending) |

"Accept" (AP) asserts exactly two things: **received** and **schema-valid +
binding-conformant.** It does **not** assert that the disclosure is complete,
truthful, or audit-passed. Note the codes are easy to transpose: **AP** is
*Accept* (validated), **AB** is *Acknowledge* (received but NOT yet validated).
Conflating schema-validity with assurance would be overclaiming; the MLR contract
MUST keep them distinct (see section 11).

## 8. Validation

- C4 MUST validate the payload against OC4IDS v0.9.5 using the standard's own
  tooling, **`libcoveoc4ids`** (the OCP/Open Data Services CoVE library), which
  layers additional checks (codelist membership, ref resolution, deprecation
  warnings) on top of raw JSON Schema validation.
- Validation MUST run against the **projected, empty-array-stripped** payload
  (section 4.5), not a raw internal dump.
- A conforming sender (C1) SHOULD run the identical validation **before**
  transmission, so that a `RE` from the agency indicates an integration defect,
  not a routine outcome.
- The same vendored schema and validator MUST be used on both sides to guarantee
  that "valid here" means "valid there." The schema is pinned (section 12).
- Codelist-coded fields (status, party roles, sector, classification scheme,
  currency, etc.) MUST use values from the OC4IDS v0.9.5 codelists; closed
  codelists are enforced, open codelists produce warnings not errors.

## 9. Trust and security

The binding's trust story is **layered**, and the layers MUST NOT be conflated:

- **Transport layer (Peppol-provided).** Registered, verified participants;
  signed, non-repudiable AS4 messages, transmitted over TLS between access points.
  (The four-corner model is not end-to-end encrypted: the two access points see
  the payload, so payload-level confidentiality for commercially sensitive
  delivery data is a separate consideration.) This proves *who sent it and that
  it arrived unaltered.*
- **Content layer (sender-provided, out of band of this binding).** On the
  Demiton reference sender, the package is identity-bound, audited, derived from
  systems of record, and emitted only under recorded consent through a disclosure
  gate. This is the *assurance-by-construction* claim and it is the differentiator
  - but it lives on the **sender side** and is **not** carried in the Peppol
  message. The agency trusts it via the sender's attestations and (optionally) a
  provenance extension, not because the wire format proves it.

This binding therefore makes a deliberately modest transport-level claim and
points to the content-layer assurance rather than asserting it in-band. A
conforming receiver MUST NOT treat an `AP` MLR as an assurance verdict (section 7, section 11).

## 10. Snapshot and transaction semantics

OC4IDS is a current-state snapshot model; Peppol documents are transactional.
The binding reconciles them as follows:

- **Each transmission is a full snapshot** of the project package, not a delta.
  This matches OC4IDS and keeps every message independently valid and complete.
- **Package identity is `uri`; project identity is `projects[0].id`.** A receiver
  correlates successive snapshots of the same project by `id`.
- **Supersession is by `publishedDate`.** A later snapshot of the same project
  supersedes earlier ones. `publishedDate` MUST be monotonically increasing per
  project; a receiver MAY reject (`RE`) a snapshot whose `publishedDate` is not
  greater than the latest it holds for that project.
- **Disclosure kind is derived from state, not a separate field:**
  - `status` ∈ {`identification`, `preparation`, `implementation`} with no
    `completion` object → **progress disclosure** (interim). (The OC4IDS
    `projectStatus` codelist also has `maintenance`, `decommissioning`,
    `decommissioned` and `cancelled`; this draft normatively covers only the
    identification-to-completion arc: `cancelled` terminates without a completion
    object, and `maintenance`/`decommissioning` snapshots are out of scope here.)
  - `status` = `completion` with a populated `completion` object -> **completion
    disclosure** (terminal). After a completion disclosure for a project,
    a sender SHOULD NOT send further snapshots except corrections (a new
    `publishedDate`, same `id`).
- **Idempotency.** Re-sending an identical snapshot (same `uri`) MUST be safe; the
  receiver treats it as a duplicate and MAY return the original MLR.

## 11. Conformance

A **conforming sender** MUST:
- transmit a bare, schema-valid OC4IDS v0.9.5 project package (section 4), projected and
  empty-array-stripped (section 4.5);
- carry a recognised `ocid` (section 4.3) and bind payload `publisher` to transport
  sender (section 4.2);
- resolve receiver capability via SMP before sending (section 6);
- self-validate with `libcoveoc4ids` before transmission (section 8).

A **conforming receiver** MUST:
- advertise the doctype in its SMP (section 6);
- return a Transport Acknowledgement on receipt and an MLR after validation (section 7);
- validate with `libcoveoc4ids` against the pinned schema (section 8);
- map validation outcome to MLR status per section 7, keeping schema-validity distinct
  from assurance (section 9).

Neither party may present an `AP` MLR as evidence that a disclosure is complete,
truthful, or assured. "Conformant" means schema-valid and binding-valid - nothing
more.

## 12. Versioning

- This draft pins **OC4IDS v0.9.5**. OC4IDS is pre-1.0; field names may change.
- The doctype `TypeVersion` MUST track the targeted OC4IDS version. A new OC4IDS
  version is a new doctype version and a new SMP registration; receivers MAY
  support multiple concurrently.
- The vendored schema and codelists (a fixed copy of the v0.9.5 source files) are
  the single source of truth for both sender and receiver in a given pilot, so
  that a mid-flight upstream change cannot desynchronise the two ends.

## 13. Privacy and the disclosure boundary

- This is **bilateral exchange, not public publication.** The transmission goes
  to one named agency. What that agency republishes openly is its own separate
  decision and its own separate OCDS/OC4IDS publication act.
- Personal data MUST be minimised. Quality/safety events and workforce data
  carried in a delivery record MUST be aggregated or de-identified (no worker
  names or identifiers) before transmission, consistent with the sender's
  disclosure controls.
- The one-way-valve principle holds: operational/tenant memory does not become
  public by being transmitted to an agency; it crosses only this consented,
  audited, bilateral boundary.

## 14. Worked example

See [`proof/examples/oc4ids-project-package.example.json`](../proof/examples/oc4ids-project-package.example.json)
for an illustrative bare package and
[`proof/examples/peppol-envelope.sketch.md`](../proof/examples/peppol-envelope.sketch.md)
for the SBDH wrapping. Note the example is a documentation fixture; the
[implementation plan](../IMPLEMENTATION-PLAN.md) Milestone 1 makes it
`libcoveoc4ids`-valid and uses it as the conformance fixture.

## 15. Relationship to e-invoicing (the shared rail)

The delivery disclosure and the contractor's e-invoices are **two document types
on one shared connection.** This is the binding's adoption lever and it has
concrete technical consequences:

- **Shared participant identity.** The contractor's Peppol participant identifier
  (their ABN under the 0151 scheme) is the same for invoices and for delivery
  disclosures. The section 4.2 rule, that the payload `publisher` binds to the
  transport sender, reuses the identity the contractor already proved when they
  onboarded for mandated e-invoicing. No new registration.
- **Shared access point.** The same C2 access point that transmits the
  contractor's EN 16931 / PINT A-NZ invoices transmits the disclosure. The only
  new capability the access point needs is the ability to route the new document
  type (section 4.1) and, on the agency side, to advertise it in the SMP
  (section 6).
- **Distinct document, distinct lifecycle.** They are not merged. An invoice is a
  payment request under EN 16931, sent per progress claim; a delivery disclosure
  is an OC4IDS project snapshot, sent at milestones and at completion
  (section 10). A receiver MUST route them by document type, not assume one
  implies the other. A contractor MAY send invoices without ever sending a
  disclosure, and vice versa.
- **The correlation key is still the `ocid`.** Invoices reference a contract or
  purchase order; the disclosure carries the `ocid` (section 4.3). An agency that
  wants to reconcile payment against delivery joins them through the procurement
  identifiers it already holds, not through any in-band link this binding invents.

A conforming implementation of the **sender side** therefore naturally has two
emitters over one transport: an EN 16931 invoice emitter and an OC4IDS disclosure
emitter, both delivering over the same AS4 connection. This binding specifies only
the disclosure document; the invoice side is the existing, mandated Peppol BIS /
PINT A-NZ profile and is out of scope here, referenced only because it is the rail
the disclosure rides in on.

## 16. Open questions (carried from the concept spec, sharpened here)

1. **JSON-in-SBDH convention** (section 4.1): separate MIME part vs base64-in-XML. Pin
   per pilot; standardise later.
2. **Route A vs Route B** payload form (section 4.1): the central OpenPeppol question.
3. **Real doctype/process identifiers** (section 5): issued via PIF under an Authority.
4. **MLR status vocabulary** (section 7): confirm the exact code set a given Authority's
   MLR/Business Message profile uses. This draft maps to UNCL4343 AP/AB/RE
   (Accept/Acknowledge/Reject); confirm the exact code set the Authority requires.
5. **Provenance extension** (section 4.5, section 9): whether agencies will accept a namespaced
   sender-provenance extension, or require strictly bare OC4IDS.
6. **Multi-prime** (section 1): apportioning one project across multiple reporting
   contractors is deferred; the clean fit remains single-prime.
