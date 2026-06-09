# Vendored OC4IDS v0.9.5 schema - source and provenance

These files are a **pinned, immutable copy** of the Open Contracting for
Infrastructure Data Standard (OC4IDS) release **0.9.5**:

- `project-package-schema.json`
- `project-schema.json`
- `codelists/*.csv` (19 codelists)

## Upstream

- Standard: https://standard.open-contracting.org/infrastructure/0.9.5/
- Maintained by the Open Contracting Partnership (OCP) and CoST, with Open Data
  Services. Source repository: https://github.com/open-contracting/infrastructure
- Licence: the OC4IDS schema and documentation are published under
  **Creative Commons Attribution (CC BY)**. This vendored copy is included under
  that licence; attribution is to OCP / CoST / Open Data Services.

## Why vendored (and pinned)

Per the [binding spec](../../../../spec/binding-spec.md) section 12, the sender and
receiver in a pilot MUST validate against the **same** fixed schema, so that
"valid here" means "valid there." OC4IDS is pre-1.0 and field names can change; an
upstream change must never silently desynchronise the two ends. Therefore this
copy is never auto-bumped. Moving to a new OC4IDS version is a deliberate, reviewed
change that also bumps the Peppol document-type version.

## Note on identifiers

The package-schema `version` property is the OC4IDS schema version expressed as
**`major.minor`** - i.e. `"0.9"`, *not* the `0.9.5` patch string. The `0.9.5`
patch identifies this vendored release (and the Peppol doctype `TypeVersion`); the
in-payload `version` field carries `"0.9"`. See binding spec section 4.2.
