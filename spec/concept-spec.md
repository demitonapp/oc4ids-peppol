# OC4IDS over Peppol: Concept Spec and Adoption Proposal

Status: v0.1 discussion draft. Author: Demiton (instigating implementer).

This is a **standards-proposal artifact, not a product feature spec**. The intent
is to be credible enough to (a) co-author with the Open Contracting Partnership
(OCP) and CoST, (b) take to a Peppol Authority for sponsorship into OpenPeppol
governance, and (c) anchor an open conversation with the agencies who would
consume the data.

It is a proposal and a pilot concept. It has not been adopted by any of the bodies
named in it.

---

## 1. The gap

Open contracting has a publication standard for the front of the lifecycle
(OCDS: tender, award, contract) and a project-level standard for the whole asset
(OC4IDS: identification through completion). Neither is a **transport**. They are
file formats you expose as JSON over a portal, a bulk download, or an API the
consumer pulls. There is no standardised, acknowledged, party-to-party
**submission** channel: nothing that lets a contractor send a delivery record to
the specific agency that hired them and get a signed receipt back.

For the bilateral contractor-to-agency case (a contractor reporting what they
built, to the client agency, not to the public) the "publish a file at a URL"
model is the wrong shape entirely. What that case needs is a four-corner
transport with delivery acknowledgement and capability discovery.

That transport already exists for commercial documents: **Peppol** (AS4, the
four-corner model, SMP/SML discovery, transport acknowledgements and message
level responses). It carries invoices, orders and, increasingly, logistics
messages. It does not yet carry infrastructure-delivery disclosure.

## 2. The proposal in one line

Define a **Peppol document type for infrastructure project-delivery disclosure**
whose business payload is an OC4IDS project record, exchanged over the existing
Peppol four-corner network, with message level responses serving as the agency's
machine-readable receipt.

## 3. Why Peppol is the right rail

- **Installed base.** ~1.4M connected organisations, 300+ access points, reach
  in 98 countries (65 actively exchanging), 46 OpenPeppol member countries, 20
  with a Peppol Authority, 6M+ documents/month (late 2025). Governments already
  run access points; we add a document type rather than asking anyone to stand
  up a new endpoint.
- **Four-corner = bilateral by design.** Contractor (C1) -> their access point
  (C2) -> agency access point (C3) -> agency (C4). Point-to-point and signed.
  This fits the commercial-sensitivity constraint better than public publication:
  it is a private transmission to a named agency rather than a file on a portal.
  (The four-corner model is not end-to-end encrypted - the two access points see
  the payload - so payload-level confidentiality, if needed, is a separate
  consideration.)
- **Acknowledgement is built in.** Transport Acknowledgement plus Message Level
  Response (accepted / rejected / delivered / failed) give the contractor a
  machine-readable receipt that the agency received and accepted the disclosure.
- **Discovery is solved.** SMP/SML lets a sender resolve "does this agency accept
  an OC4IDS-delivery document?" the same way it resolves invoice capability.
- **Identity and PKI feed assurance.** Peppol participants are registered and
  verified; messages are signed and non-repudiable. Stacked on a contractor-side
  emission that is identity-bound and derived from systems of record, this yields
  end-to-end provenance: verified sender, signed transmission, agency receipt.
  This covers the provenance and integrity layer that CoST assurance also relies
  on (verified identity, non-repudiation); CoST's substantive assurance
  (independent verification that the disclosed data is accurate and complete)
  remains complementary and out of band.
- **The contractor is already on the rail.** In AU/NZ, Peppol e-invoicing is well
  established (all Australian Commonwealth agencies must be able to receive it, and
  the NZ government likewise), so a contractor invoicing a government agency that
  requires Peppol already holds a participant identifier (their ABN) and already
  sends EN 16931 invoices through an access point. The delivery disclosure is one more document type on a connection they
  already operate, not a new network to join. That is the single biggest adoption
  lever this proposal has.

The shared rail cuts both ways and is worth stating plainly. A contractor
delivering on the platform can be brought onto Peppol first for the thing
government increasingly requires and the contractor already does, namely send
compliant e-invoices over Peppol. Once that connection exists, the OC4IDS delivery
disclosure rides the very same participant identity and the very same access
point: a second document type, sent at delivery milestones and completion,
alongside the invoices. "We already invoice this agency over Peppol; the delivery
record goes the same way" is a far easier ask than standing up anything new. The
e-invoicing capability is therefore both a product surface in its own right and
the on-ramp that makes the disclosure incremental.

## 4. Coalition and governance model (the honest path)

No single body can grant this. It needs two standards owners plus an instigator.

| Role | Party | Owns |
|---|---|---|
| Content / semantics | OCP + CoST | The OC4IDS payload (what a delivery record contains). Their endorsement legitimises the data |
| Transport / governance | OpenPeppol + a Peppol Authority | The binding (OC4IDS over AS4) and the document-type registration through the Peppol Interoperability Framework (PIF) |
| Instigator / reference implementation | Demiton | Authoring this spec, building the proof, running the pilot, brokering the coalition |

Key facts that shape the path:
- CoST and OCP **co-developed OC4IDS** (with Open Data Services). They are the
  natural content co-authors. CoST is UK-based.
- CoST is **not** an OpenPeppol member or Peppol Authority; it cannot itself
  carry a document type through Peppol governance.
- Peppol document types are developed inside OpenPeppol (General Assembly,
  Managing Committee, work groups), with Peppol Authorities able to sponsor
  specifications. Working materials are member-restricted.
- **Precedent exists** for Peppol expanding beyond invoicing: the logistics
  domain (despatch/transport messages on UBL) shows the network and
  governance can take on new document families.

## 5. Technical sketch (open design questions, not settled answers)

The binding is real design work. The principal open questions:

1. **Payload form.** Peppol is historically UBL/XML and EN 16931 centric. OC4IDS
   is JSON. Two routes: (a) carry the OC4IDS project package JSON as the business
   payload under a new Peppol document type identifier, or (b) define a
   UBL-profiled expression of the OC4IDS fields. Route (a) is faster and
   preserves OC4IDS fidelity; route (b) is more "native" to Peppol tooling. This
   is the central decision to settle with OpenPeppol.
2. **Document-type and process identifiers.** Register a customization/process ID
   for "infrastructure project-delivery disclosure" and version it to an OC4IDS
   version (currently 0.9.5, pre-1.0).
3. **Snapshot vs transaction semantics.** OC4IDS is a current-state snapshot;
   Peppol documents are transactional. The binding must define whether each
   transmission is a full snapshot (recommended, matches OC4IDS) and how the
   agency interprets successive snapshots (progress updates) versus a final one
   (completion). The completion object (finalValue, endDate, finalScope, variance
   narrative) is the terminal payload.
4. **Validation / receipt semantics.** Map OC4IDS schema validation (lib-cove-
   oc4ids and the project schema) into the Peppol MLR contract so an "accepted"
   response means schema-valid and received.
5. **Linkage.** Carry the agency's existing OCDS `ocid` so the delivery record
   binds to the procurement record the agency already published.

## 6. Pilot options

Two credible beachheads. AU/NZ is the cleanest; the UK is the CoST-home-turf
alternative.

- **AU/NZ (recommended first).** Mandated Peppol e-invoicing on the shared PINT
  A-NZ profile, a joint Trans-Tasman framework with mutual recognition, and the
  ATO and MBIE as the two Peppol Authorities. A single technical effort covers
  both countries. Pilot pairing: a contractor -> a transport/infrastructure
  agency, with the relevant Peppol Authority as sponsor. This is also the home
  market.
- **UK (strong second).** CoST is UK-based; NHS England already runs Peppol; the
  UK has legislated a Peppol-aligned B2B/B2G e-invoicing mandate from April 2029
  with co-design beginning Jan 2026. A UK pilot puts the content steward on home
  turf inside a government actively standing up Peppol governance.

## 7. Adoption sequence

1. **Draft this spec** (v0.1, here) and circulate.
2. **Build a minimal reference binding / proof**: emit a schema-valid OC4IDS
   project package and transmit it over AS4 to a cooperating access point, with
   an MLR receipt. Demonstrates feasibility without waiting for governance.
3. **Co-authorship**: take spec + proof to OCP and CoST. Ask them to co-author
   the content side and lend OC4IDS stewardship. Do not ask for "sponsorship" in
   the abstract; bring a working thing.
4. **Peppol sponsor**: with OCP/CoST endorsement, approach a Peppol Authority to
   sponsor the document-type work into OpenPeppol, and join the relevant work
   group / PIF process.
5. **Pilot** under the chosen Authority with one agency and one contractor.
6. **Formalise** as a Peppol BIS / document type once the pilot validates.

## 8. Honest caveats (do not overclaim)

- **Governance is a multi-year marathon**, not a hackathon. A working pilot is
  near-term; a formal Peppol BIS is long-term and depends on a sponsoring
  Authority and OpenPeppol consensus.
- **Peppol is bilateral exchange, not public publication.** This serves the
  contractor-to-agency channel. The public-transparency audience (OCP, CoST,
  integrity bodies) still needs the separate open-publication path; the agency
  decides what to publish openly from what it receives.
- **OC4IDS is pre-1.0 (v0.9.5).** Field names can change; version the binding.
- **Payload-shape mismatch is unresolved** (Section 5.1). Do not present the
  binding as decided.
- **CoST cannot sponsor the Peppol side.** Be precise about who owns what
  (Section 4) so the coalition story holds up in front of people who know these
  bodies.
- **Europe is a patchwork**, not monolithic Peppol (Italy SdI, Poland KSeF,
  France PPF/PDP layer national platforms; Peppol is the interoperability glue).
  AU/NZ and the UK are cleaner Peppol stories than "the EU".
- **OC4IDS completion is project-level**, so the cleanest fit is single-prime
  jobs. "Compliant" means schema-valid, not comprehensive.

## 9. Framing for public conversation

This is a larger flag than tidying published procurement data: not "we cleaned up
what government already publishes" but "we are proposing how delivery data flows
back to government over the rails government already runs." The audience is
broader than the transport agencies:

- **The Peppol / e-invoicing side of government**: Finance and the Peppol
  Authorities (the ATO in AU, MBIE in NZ). They own the rails. (Confirm which
  body owns a non-invoice Peppol doctype in each jurisdiction - it may be Finance,
  not only the tax authority.)
- **OCP and CoST**: the content co-authors and credibility anchors.
- **Transport / infrastructure agencies**: the consumers of the delivery data and
  the pilot partners.

Frame it as a gap, a rationale, and a pilot proposal, co-authored with the
standard's own stewards. Not "we built it."

---

## Sources

- Peppol global statistics (peppol.nu); OpenPeppol governance + PIF (peppol.org,
  openpeppol.atlassian.net); Peppol logistics release notes (docs.peppol.eu)
- AU/NZ PINT A-NZ + Trans-Tasman framework (peppol.org NZ profile, mbie.govt.nz)
- UK: NHS Peppol mandate; Autumn Budget 2025 e-invoicing mandate from April 2029;
  HMRC/DBT consultation 2025 favouring the four-corner model
- OC4IDS co-developed by OCP + CoST + Open Data Services
  (open-contracting.org, infrastructuretransparency.org)
- OC4IDS v0.9.5 schema + completion object (standard.open-contracting.org/infrastructure)
