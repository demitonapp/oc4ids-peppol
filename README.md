# OC4IDS over Peppol

**A proposal to carry infrastructure project-delivery disclosure (OC4IDS) as a
Peppol document type - so a contractor who wins a public tender and delivers can
send the granting agency a machine-readable record of what was built, what it
cost, and how it performed, over the rails government already runs.**

> **Status: discussion draft (v0.1).** This is a *proposal and a pilot concept*,
> not an endorsed standard. It has not been adopted by OpenPeppol, the Open
> Contracting Partnership, CoST, or any Peppol Authority. "Compliant" here means
> schema-valid, not comprehensive. Nothing in this repository should be read as
> "we built the standard."

---

## The gap this fills

Government publishes the **front** of the contracting lifecycle as open data -
tender and award - through [OCDS](https://standard.open-contracting.org/). The
**back half** (what was actually delivered) comes back as PDFs nobody can query.

- [**OC4IDS**](https://standard.open-contracting.org/infrastructure/) is the
  standard built for that back half: project identification through completion.
- [**Peppol**](https://peppol.org/) is a four-corner transport government already
  operates for e-invoicing - verified senders, signed messages, delivery
  receipts, capability discovery.

Neither OC4IDS nor OCDS is a *transport*. They are file formats you expose at a
URL. There is no standardised, acknowledged, party-to-party **submission**
channel for infrastructure-delivery disclosure. That is the gap this proposes to
close - by binding OC4IDS as a payload to the Peppol rails.

## How it works (the on-ramp)

You do not need to change the Peppol standard to start. Peppol supports
**bilaterally-agreed document types**: a willing agency registers the OC4IDS
doctype in its SMP, a sending access point transmits it over AS4, and the
four-corner model returns a signed delivery/acceptance receipt (a Message Level
Response). That is a real, private pilot - contractor to the one granting agency
- with no OpenPeppol governance required up front.

## Why this is credible

- **OC4IDS** is co-developed by the Open Contracting Partnership, CoST and Open
  Data Services; it implements the CoST disclosure approach (G20-endorsed,
  World Bank-supported) and is already built into national systems (Ukraine's
  DREAM reconstruction platform, Indonesia, Ghana, Honduras).
- **Peppol** has ~1.4M connected organisations across 98 countries; AU and NZ run
  it as their e-invoicing framework (PINT A-NZ, Trans-Tasman, with the ATO and MBIE
  as Authorities).

## The trust answer

The obvious objection is *"why trust self-reported contractor data?"* The answer
is structural: on the sender side the data is identity-bound, audited, and traces
to systems of record; on the transport side Peppol adds verified-sender PKI and
non-repudiation. That is the provenance and integrity layer assurance regimes
rely on, delivered by construction rather than after-the-fact manual audit, and
complementary to substantive assurance rather than a replacement for it.

## Who owns what

No single body can grant this. It needs two standards owners plus an instigator:

| Role | Party |
|---|---|
| Content / semantics (the OC4IDS payload) | **OCP + CoST** - the co-authors and credibility anchors |
| Transport / governance (the binding + doctype registration) | **OpenPeppol + a Peppol Authority** |
| Instigator / reference implementation | **Demiton** - author the spec, build the proof, run the pilot, broker the coalition |

CoST cannot carry a document type through Peppol governance - it is not a Peppol
body. Being precise about this is part of the honest-coalition story.

## Repository contents

| Path | What it is |
|---|---|
| [`spec/concept-spec.md`](spec/concept-spec.md) | The concept spec and adoption proposal - the *why* (sections 1-9) |
| [`spec/binding-spec.md`](spec/binding-spec.md) | The technical binding - the *how* (payload, SBDH, AS4, MLR, validation, conformance) |
| [`concept-note.md`](concept-note.md) | The one-page concept note - the attachable summary |
| [`IMPLEMENTATION-PLAN.md`](IMPLEMENTATION-PLAN.md) | The milestone-by-milestone plan for building the reference proof |
| [`proof/`](proof/) | Reference-binding implementation: validate a bare OC4IDS package, wrap it for Peppol, transmit over AS4, capture the MLR receipt |
| [`samples/bridgeworks/`](samples/bridgeworks/) | Sample OC4IDS v0.9.5 packages emitted from a contractor's delivery data (the payload this binding carries), binding-valid against the proof validator |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How OCP, CoST, OpenPeppol, Peppol Authorities, and agencies can engage |

## Run the proof

The reference proof under [`proof/`](proof/) validates, wraps, and (mock-)transmits
a bare OC4IDS package end to end:

```bash
cd proof && uv sync
uv run oc4ids-peppol validate examples/oc4ids-project-package.example.json
```

See [`proof/README.md`](proof/README.md) for wrap/send and the full workflow.

## Engaging with this proposal

This is an open invitation to the standards' own stewards. If you work with OCP,
CoST, OpenPeppol, a Peppol Authority, or a transport/infrastructure agency, see
[`CONTRIBUTING.md`](CONTRIBUTING.md). The intent is co-authorship on the content
side and sponsorship on the transport side - not a unilateral standard.

## Licensing

- **Documentation** (`spec/`, `concept-note.md`, this README): [CC BY 4.0](LICENSE-docs)
  - quote and adapt freely with attribution, matching how OCDS and OC4IDS are licensed.
- **Code** (`proof/`): [Apache License 2.0](LICENSE).

---

Maintained by [Demiton](https://demiton.io) as the instigating implementer. A
companion to Demiton's broader work on identity-bound, audited delivery data.
