# Implementation Plan - OC4IDS-over-Peppol reference proof

Status: v0.1. This plan builds the **reference implementation** that makes the
[binding spec](spec/binding-spec.md) concrete: take a bare OC4IDS project package,
validate it, wrap it for Peppol, transmit it over AS4, and capture the agency's
Message Level Response. The point is a *working proof to bring to OCP/CoST and a
Peppol Authority* - feasibility demonstrated before governance, per the concept
spec's adoption sequence.

## 0. Goal, non-goals, guiding principles

**Goal.** A standalone, public, CI-green reference that proves OC4IDS can ride
Peppol end-to-end for the bilateral contractor-to-agency case.

**Non-goals.**
- **Not** an emitter. Assembling an OC4IDS package from systems of record is the
  sender's concern (Demiton does this privately). This repo *consumes* a bare
  OC4IDS package as input. The seam is a package JSON file (binding spec section 4).
- **Not** dependent on the Demiton monorepo. This repo is public and
  self-contained; it must build and test with zero Demiton imports.
- **Not** a production access point. AS4 transport in the pilot rides a
  *cooperating* access point; we build the sender/receiver *application* logic and
  a local harness, not a hardened AP.

> **Relationship to the Demiton platform (private, separate).** On the real
> sender side, the same Peppol participant identity and access point that carry a
> contractor's mandated EN 16931 / PINT A-NZ e-invoices also carry the OC4IDS
> disclosure (binding spec section 15). That shared transport, the e-invoicing
> emitter, and the OC4IDS emitter are a Demiton product capability, built in the
> private monorepo, not here. This public proof's `MockTransport` (Milestone 3)
> stands in for that shared access point so the binding can be proven end to end
> without it. Nothing about the e-invoicing implementation belongs in this repo.

**Guiding principles.**
- *Validation first.* The half that proves the payload (M1) is fully local and has
  no external dependency. Build it first; it de-risks everything after.
- *The standard's own tools.* Validate with `libcoveoc4ids`, not a hand-rolled
  checker - credibility in front of OCP/CoST depends on it.
- *Deterministic failure.* Every failure path (unsupported doctype, invalid
  payload, transport error) is explicit and surfaced, never a silent fallback.
- *Honest fixtures.* Every example in the repo must actually validate in CI, so
  nothing illustrative is mistaken for conformant.

## 1. Repository and package layout (target)

```
oc4ids-peppol/
├── README.md
├── IMPLEMENTATION-PLAN.md            ← this file
├── LICENSE  /  LICENSE-docs
├── CONTRIBUTING.md
├── spec/
│   ├── concept-spec.md               (adoption argument)
│   ├── binding-spec.md               (the technical binding)
│   └── projection.md                 (M1: bare-OC4IDS projection rules, extracted long-form)
├── proof/
│   ├── README.md
│   ├── pyproject.toml                (uv project; console entry points)
│   ├── schema/oc4ids/0.9.5/          (M1: vendored project-package-schema.json,
│   │                                  project-schema.json, codelists/*.csv + SOURCE.md)
│   ├── src/oc4ids_peppol/
│   │   ├── __init__.py
│   │   ├── validate.py               (M1: libcoveoc4ids wrapper + result model)
│   │   ├── project.py                (M1: project-package load/normalise/strip-empty)
│   │   ├── envelope.py               (M2: SBDH build/parse)
│   │   ├── doctype.py                (M2: doctype/process identifier constants)
│   │   ├── transport.py             (M3: AS4 send + ack/MLR capture, behind an interface)
│   │   ├── mlr.py                    (M3: validation-outcome → MLR status mapping)
│   │   └── cli.py                    (Typer CLI: validate / wrap / send / verify)
│   ├── examples/
│   │   ├── oc4ids-project-package.example.json   (completion disclosure; CI-valid)
│   │   ├── oc4ids-progress.example.json          (M1: interim/progress disclosure)
│   │   └── peppol-envelope.sketch.md
│   └── tests/
│       ├── test_validate.py
│       ├── test_project.py
│       ├── test_envelope.py          (M2)
│       └── test_transport_harness.py (M3)
└── .github/workflows/ci.yml          (M1: lint + typecheck + validate fixtures + tests)
```

## 2. Toolchain and dependencies

- **Language / runtime:** Python ≥ 3.11.
- **Project / env:** `uv` (matches the Demiton house toolchain; fast, lockable).
- **CLI:** `typer` (ergonomic subcommands, good `--help`).
- **Validation:** `libcoveoc4ids` (PyPI; OCP/Open Data Services CoVE for OC4IDS).
  Fallback path: `jsonschema` ≥ 4.x against the vendored schema with a local
  `$ref` resolver, used only if a libcove dependency proves impractical in CI.
- **SBDH (M2):** start with a hand-built minimal SBDH via `lxml`; evaluate an
  existing Peppol SBDH helper before adding one.
- **AS4 (M3):** **do not build AS4.** Integrate against a cooperating access point
  / gateway (e.g. an AP vendor's API or a local conformance gateway such as a
  test Phase4/Oxalis instance) behind a `Transport` interface so the app logic is
  testable without a live network.
- **Dev:** `ruff` (lint+format), `mypy` (typecheck), `pytest` (+`pytest-cov`).

All dependencies are pinned in `proof/pyproject.toml` + `uv.lock`.

## 3. Milestone 1 - Emit-check + validate (local, no network)

**Outcome:** `oc4ids-peppol validate <package.json>` proves a package is genuinely
schema-valid OC4IDS v0.9.5, and the repo's example fixtures pass it in CI. This is
the half that needs no cooperating party, and it is the validation step the
binding spec (section 8) and the Demiton emission path both require.

### Tasks

1. **Scaffold the package.** `proof/pyproject.toml` (uv), `src/oc4ids_peppol/`
   skeleton, `ruff`/`mypy`/`pytest` config, console entry point `oc4ids-peppol`.
2. **Vendor the schema.** Copy OC4IDS v0.9.5 `project-package-schema.json`,
   `project-schema.json`, and the 19 codelist CSVs into
   `proof/schema/oc4ids/0.9.5/`. Add `SOURCE.md` recording the exact upstream
   commit/URL and the CC-BY licence of the source files. Pin and never auto-bump.
3. **`project.py` - load + normalise.** Load a package JSON; apply the
   empty-array strip (drop `[]`/`{}`/`null`, binding section 4.5) so `minItems: 1`
   optional arrays validate; expose a typed result. (Port the `_strip_empty`
   behaviour proven in the Demiton serialiser; reimplement cleanly, no import.)
4. **`validate.py` - the validator.** Wrap `libcoveoc4ids` (`oc4ids_json_output`
   or equivalent) against the vendored schema; return a structured `ValidationResult`
   (`valid: bool`, `errors: [...]`, `warnings: [...]`, `oc4ids_version`). Add
   binding-level MUST checks on top of schema validation:
   - exactly one project (single-prime, section 4.2);
   - `version == "0.9"` (major.minor; `"0.9.5"` is the doctype TypeVersion, not the in-payload version);
   - a present `contractingProcesses[*].summary.ocid` (section 4.3);
   - if `status == "completion"`, a populated `completion` object (section 4.4);
   - reject non-schema fields such as a `completion.costOverrun` (a real footgun -
     OC4IDS has no such field; section 4.4).
5. **CLI `validate` subcommand.** `oc4ids-peppol validate path.json [--json]`,
   exit 0 on valid / non-zero on invalid, human table or `--json` machine output.
6. **Fix the example fixture.** Run the committed
   `oc4ids-project-package.example.json` through the validator and correct it until
   genuinely valid - in particular remove the invalid `completion.costOverrun` and
   express variance via `finalValue` + `finalValueDetails`. Add a second fixture,
   `oc4ids-progress.example.json` (status `implementation`, no `completion`), to
   exercise the progress-disclosure path (section 10).
7. **Tests.** `test_project.py` (strip-empty, load errors), `test_validate.py`
   (valid fixtures pass; a battery of crafted-invalid fixtures each fail with the
   expected error - missing ocid, wrong version, two projects, costOverrun,
   completed-without-completion).
8. **CI.** `.github/workflows/ci.yml`: `uv sync`, `ruff check`, `mypy`,
   `pytest`, and an explicit "validate every `examples/*.json`" step so a fixture
   can never silently drift out of conformance.
9. **`spec/projection.md`.** Extract the section 4.5 projection rules into a standalone,
   long-form note with worked before/after JSON (superset → bare OC4IDS), since
   this is the part senders most need to get right.

### Definition of done (M1)
- `oc4ids-peppol validate examples/oc4ids-project-package.example.json` → exit 0.
- The crafted-invalid suite all fail with specific, asserted errors.
- CI green on a clean checkout with no Demiton dependency.
- README + proof/README updated to show the validator usage.

## 4. Milestone 2 - Wrap for Peppol (SBDH + doctype), still local

**Outcome:** `oc4ids-peppol wrap <package.json> --to <agency-id>` produces a
ready-to-send Standard Business Document (SBDH header + JSON payload part) and
`oc4ids-peppol unwrap` round-trips it, with the doctype/process identifiers from
the binding spec section 5.

### Tasks
1. `doctype.py` - the placeholder `(DOCUMENTID, PROCESSID)` URNs and version
   constants, in one place, clearly marked provisional.
2. `envelope.py` - build the SBDH (sender/receiver participant IDs, document
   identification, business scope) and the payload-part packaging per the chosen
   JSON-in-SBDH convention (binding section 4.1: separate MIME part by default; a
   base64-in-XML variant behind a flag).
3. Enforce the section 4.2 invariant: refuse to wrap unless payload `publisher` org id
   matches the `--to`/sender participant binding (deterministic error).
4. CLI `wrap` / `unwrap`; `test_envelope.py` round-trip + the publisher-binding
   refusal case.

### Definition of done (M2)
- A wrapped SBD round-trips byte-stably through unwrap.
- Wrapping a package whose publisher ≠ declared sender fails deterministically.
- The wrapped artifact validates structurally as an SBDH.

## 5. Milestone 3 - Transmit over AS4 + capture the MLR

**Outcome:** send a wrapped document to a cooperating access point over AS4 and
capture both the Transport Acknowledgement and the Message Level Response, with
validation-outcome→MLR mapping. **This milestone has an external dependency: a
cooperating access point and an agency (or a test gateway) that registers the
bilateral doctype in an SMP.** Build the app logic and a local harness first so
the only thing the live network adds is the wire.

### Tasks
1. `transport.py` - a `Transport` interface (`send(sbd) -> TransportReceipt`) with
   two implementations: a `MockTransport` (in-process C3/C4 simulator that
   ack→validates→returns an MLR) and a real `AccessPointTransport` against the
   chosen AP/gateway API. App code depends only on the interface.
2. `mlr.py` - map a `ValidationResult` (M1) to an MLR status (AB / RE / AP) per
   binding section 7, including the rejected-with-errors payload.
3. **Receiver-side reference** - a small validate-and-respond function (reusing
   M1's validator) that the `MockTransport` and any local test C4 run, so the
   "accepted = received + schema-valid" contract (section 7, section 11) is demonstrated, not
   asserted.
4. SMP capability pre-check (section 6): resolve receiver doctype support before send;
   deterministic "receiver does not accept OC4IDS delivery disclosure" on miss.
5. CLI `send` (real or `--mock`) and `verify` (inspect a captured MLR). Snapshot/
   supersession semantics (section 10): monotonic `publishedDate`, duplicate-`uri`
   idempotency, completed-then-correction handling.
6. `test_transport_harness.py` - full loop over `MockTransport`: valid package →
   AB; invalid package → RE + errors; unsupported doctype → pre-send failure;
   duplicate → original MLR.

### Definition of done (M3)
- End-to-end loop green over `MockTransport` in CI (no network).
- A documented, reproducible run over a real cooperating AP (out of CI), with the
  captured Ack + MLR committed as evidence under `proof/examples/runs/`.

## 6. Milestone 4 - Bilateral pilot harness and evidence pack

**Outcome:** the artifacts that turn the proof into something OCP/CoST and a
Peppol Authority can act on.

### Tasks
1. A reproducible `pilot/` runbook: how a contractor and one agency stand up the
   bilateral doctype in an SMP, exchange one completion disclosure, and read the
   MLR. No proprietary detail; pure how-to.
2. An **evidence pack**: a captured valid transmission (request SBD + Transport
   Ack + MLR), the validator output, and a one-page "this happened, here is the
   proof" summary - the thing you put in front of co-authors.
3. A conformance test vector set (valid + invalid OC4IDS packages with expected
   MLR outcomes) others can run against their own implementations.
4. Feed learnings back into `spec/binding-spec.md` (resolve section 16 open questions
   that the pilot settles; mark the rest still-open).

### Definition of done (M4)
- A third party can follow `pilot/` and reproduce a bilateral exchange.
- The evidence pack is self-contained and citable.

## 7. Cross-cutting concerns

- **Testing strategy.** Fixture-driven: a `valid/` and `invalid/` corpus, each
  invalid case annotated with the rule it violates and the expected error/MLR.
  The corpus *is* the conformance suite (M4 ships it).
- **CI gates.** lint (ruff) → typecheck (mypy) → unit tests → validate-all-fixtures
  → (M3) mock end-to-end. A fixture drifting out of conformance fails CI.
- **Schema pinning.** The vendored 0.9.5 copy is authoritative and immutable per
  pilot; bumping OC4IDS is a deliberate, reviewed change with a new doctype
  version (binding section 12).
- **Determinism / no fallback.** Every external-dependency miss (no SMP entry,
  invalid payload, transport failure) raises a specific error; nothing degrades
  silently.
- **Provenance/assurance boundary.** Keep section 9 honest in code too: the receiver
  reference never derives an assurance verdict from an `AB`; the MLR mapping only
  ever asserts received + schema-valid.

## 8. Sequencing and dependencies

```
M1 validate ──► M2 wrap ──► M3 transmit ──► M4 pilot pack
  (local)        (local)     (needs AP)      (needs agency)
   no blockers    no blockers  EXTERNAL DEP    EXTERNAL DEP
```

- **M1 and M2 are fully self-contained** - buildable now, no external party.
- **M3 unblocks only when a cooperating access point exists.** Its mock harness is
  buildable now, so the live network is the *last* thing added, not a blocker to
  progress.
- **M4 needs a willing agency** to register a bilateral doctype. That is the
  coalition/relationship work tracked privately, not a code dependency.

## 9. Risk register

| Risk | Likelihood | Mitigation |
|---|---|---|
| `libcoveoc4ids` packaging/CI friction | Med | `jsonschema` fallback validator path kept working in parallel |
| OC4IDS 0.9.5 pre-1.0 field churn | Med | Pinned vendored schema; version-locked doctype; bump is deliberate |
| JSON-in-SBDH convention rejected by an AP | Med | Two conventions supported (MIME part / base64-in-XML), chosen per pilot SMP |
| No cooperating access point materialises | Med | M1/M2 + mock-harness M3 still deliver a credible proof without live AS4 |
| Example fixture mistaken for a real project | Low | Fictional values, explicit "documentation fixture" banners, CI-validated only |
| Scope creep into building an emitter | Low | Non-goal stated; input is always a bare package file |

## 10. What to build first (the next PR)

Milestone 1, as a single PR into `oc4ids-peppol`:
the `uv` package scaffold, the vendored 0.9.5 schema, the `libcoveoc4ids`-based
`validate` command with the binding-level MUST checks, the corrected example
fixture plus a crafted-invalid suite, tests, and the CI workflow. It is fully
self-contained, needs no external party, and produces the validator that both this
proof and the Demiton emission path depend on.
