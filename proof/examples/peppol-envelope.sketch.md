# Peppol envelope - sketch

A non-normative sketch of how an OC4IDS project-delivery package would ride the
Peppol four-corner network. This illustrates intent; it is **not** a registered
document type and the identifiers below are placeholders.

## Four-corner path

```
C1  Contractor (sender)
      |  produces OC4IDS project package, validated against OC4IDS v0.9.5
      v
C2  Sending access point
      |  wraps payload in SBDH, signs, transmits over AS4
      v
C3  Agency access point
      |  verifies sender PKI, returns Transport Acknowledgement
      v
C4  Granting agency
         validates payload, returns Message Level Response (accepted/rejected)
```

## Standard Business Document Header (illustrative)

The OC4IDS JSON sits as the business payload. The header carries the routing and
the (placeholder) document-type and process identifiers that an SMP lookup would
resolve.

```xml
<StandardBusinessDocument>
  <StandardBusinessDocumentHeader>
    <Sender>
      <!-- Contractor participant id, e.g. 0151 (AU:ABN) scheme -->
      <Identifier Authority="iso6523-actorid-upis">0151::00000000000</Identifier>
    </Sender>
    <Receiver>
      <!-- Agency participant id -->
      <Identifier Authority="iso6523-actorid-upis">0151::11111111111</Identifier>
    </Receiver>
    <DocumentIdentification>
      <!-- PLACEHOLDER doctype for infrastructure project-delivery disclosure.
           Open question 5.1: raw OC4IDS JSON payload vs UBL-profiled expression. -->
      <Standard>urn:oc4ids:infrastructure-delivery</Standard>
      <TypeVersion>0.9.5</TypeVersion>
      <Type>ProjectDeliveryDisclosure</Type>
    </DocumentIdentification>
    <BusinessScope>
      <Scope>
        <Type>DOCUMENTID</Type>
        <!-- PLACEHOLDER document-type identifier -->
        <InstanceIdentifier>urn:oc4ids:infrastructure-delivery:ProjectDeliveryDisclosure::0.9.5</InstanceIdentifier>
      </Scope>
      <Scope>
        <Type>PROCESSID</Type>
        <!-- PLACEHOLDER process identifier -->
        <InstanceIdentifier>urn:oc4ids:bilateral-disclosure:1.0</InstanceIdentifier>
      </Scope>
    </BusinessScope>
  </StandardBusinessDocumentHeader>

  <!-- Business payload: the OC4IDS project package.
       See oc4ids-project-package.example.json -->
  <oc4ids:ProjectPackage>...</oc4ids:ProjectPackage>
</StandardBusinessDocument>
```

## Receipt semantics

- **Transport Acknowledgement** (AS4 layer): the agency's access point received
  the message intact.
- **Message Level Response** (business layer): map OC4IDS schema validity into the
  MLR result so `accepted` means *schema-valid and received*, and `rejected`
  carries the validation errors. This is open question 5.4 in the
  [spec](../../spec/concept-spec.md).

## What is deliberately unsettled

- The `Standard` / document-type / process identifiers are placeholders. Real ones
  are registered through OpenPeppol's process under a sponsoring Peppol Authority.
- The payload-form decision (raw JSON vs UBL profile) is open - see spec 5.1.
- A bilateral pilot can use a bilaterally-agreed doctype registered only in the
  participating agency's SMP, without OpenPeppol governance up front.
