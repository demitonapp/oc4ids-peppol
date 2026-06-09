# Reference binding (proof)

This directory will hold the minimal reference implementation that demonstrates
feasibility ahead of any governance process: **emit a schema-valid OC4IDS project
package and transmit it over AS4 to a cooperating access point, receiving a
Message Level Response as the agency's receipt.**

The point of the proof is to make the proposal concrete before asking OCP/CoST to
co-author or a Peppol Authority to sponsor. A working transmission is worth more
than a spec.

## What it does (target)

1. **Emit.** Produce an OC4IDS project package from delivery data, validated
   against the OC4IDS v0.9.5 schema (so "valid" means valid, not "looks right").
   Carry the agency's existing OCDS `ocid` so the delivery record binds to the
   procurement record the agency already published.
2. **Wrap.** Place the OC4IDS JSON as the business payload inside a Peppol
   Standard Business Document Header (SBDH), under a new document-type identifier
   for infrastructure project-delivery disclosure (see open question 5.1 in the
   [spec](../spec/concept-spec.md) — JSON-payload route vs UBL-profiled route).
3. **Send.** Transmit over AS4 (four-corner: C1 → C2 → C3 → C4) to a cooperating
   access point that has registered the doctype in its SMP.
4. **Receive.** Capture the Transport Acknowledgement and the Message Level
   Response, mapping OC4IDS schema validity into an "accepted" MLR.

## Status

Scaffold only. The [`examples/`](examples/) directory holds an illustrative
OC4IDS project package and a sketch of the intended Peppol envelope, so the shape
of the binding is legible before any code lands.

The first code milestone is the **emit + validate** step (no network), because it
proves the payload half independently of access-point cooperation. The **send +
MLR** step depends on a cooperating access point and an agency willing to register
a bilateral doctype in its SMP.

## Caveats

- The payload form (raw OC4IDS JSON vs a UBL-profiled expression) is **not
  settled**. The examples here illustrate the JSON-payload route because it is the
  faster path to a demonstrable proof and preserves OC4IDS fidelity; it is not a
  decision.
- OC4IDS is pre-1.0 (v0.9.5). Field names can change; the binding is versioned to
  the OC4IDS version it targets.
- Licensed [Apache-2.0](../LICENSE).
