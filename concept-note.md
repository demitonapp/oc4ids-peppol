# OC4IDS over Peppol - concept note

*A one-page proposal. Discussion draft, not an endorsed standard.*

**The idea, in one line.** Carry an OC4IDS infrastructure project-delivery record
as a Peppol document type, so any contractor who wins a public tender and delivers
can send the granting agency a machine-readable record of what was built, what it
cost, and how it performed - over the Peppol rails government already runs.

**The gap it fills.** Government publishes the front of the contracting lifecycle
as open data (tender and award, via OCDS). The back half comes back as PDFs nobody
can query. OC4IDS is the standard built for that back half; Peppol is a transport
government already operates for e-invoicing. Nobody has connected the two - there
is no transport standard for infrastructure-delivery disclosure. That is the gap.

**How it works (the on-ramp).** You don't need to change the Peppol standard to
start. Peppol supports bilaterally-agreed document types: a willing agency
registers the OC4IDS doctype in its SMP, a sending access point transmits it over
AS4, and the four-corner model returns a signed delivery/acceptance receipt.
That's a real pilot - bilateral and private, contractor to the one granting
agency - with no OpenPeppol governance required up front.

**Why it's credible.** OC4IDS is co-developed by the Open Contracting Partnership,
CoST and Open Data Services; it implements the CoST disclosure approach (which the
G20 endorsed and the World Bank supports) and aligns with the UN SDGs, and already built into national systems from Ukraine's reconstruction
platform (DREAM) to Indonesia, Ghana and Honduras. Peppol has ~1.4M connected
organisations across 98 countries, and AU/NZ run it as their e-invoicing framework
(PINT A-NZ, Trans-Tasman, with the ATO and MBIE as Authorities).

**The differentiator (the trust answer).** The obvious objection is "why trust
self-reported contractor data?" The answer is structural: the data is
identity-bound, audited, and traces to source systems on the sender side, and
Peppol adds verified-sender PKI and non-repudiation on the transport side. That is
the provenance and integrity layer assurance regimes rely on - delivered by
construction rather than manual audit, and complementary to substantive assurance
rather than a replacement for it.

**The coalition (who owns what).**
- **Content / semantics: OCP + CoST** - they co-created OC4IDS; the co-authors and
  credibility anchors.
- **Transport / governance: OpenPeppol + a Peppol Authority** - they carry the
  document-type into Peppol governance. CoST cannot do this; it isn't a Peppol body.
- **Instigator / implementer: Demiton** - writes the spec, builds the proof, runs
  the pilot, brokers the coalition.

**The sequence (pilot-first).** The bilateral pilot is the proof, first. Then take
the working proof to OCP/CoST for co-authorship and to a Peppol Authority to
sponsor formalisation into OpenPeppol. A live pilot is worth more than any spec,
and it is what earns sponsorship.

**Guardrails (so we never overclaim).** "Compliant" means schema-valid, not
comprehensive. OC4IDS completion is project-level, so the clean fit is
single-prime jobs. This is a proposal and a pilot, not "we built the standard."
And confirm who in each government actually owns a non-invoice Peppol doctype - it
may be a finance ministry, not only the tax authority.

---

Full proposal: [`spec/concept-spec.md`](spec/concept-spec.md) ·
Reference binding: [`proof/`](proof/)
