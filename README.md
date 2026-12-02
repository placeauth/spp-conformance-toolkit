# SPP Conformance Toolkit

An offline, evaluator-independent interoperability test kit for the Spatial Policy Protocol (SPP) 0.1 working draft. The initial 0.1.0 toolkit contains 18 fictional library policy cases, a portable JSON input bundle, upstream schemas, and a machine-readable comparison report. It is a development aid, not a certification program or a claim of complete protocol conformance.

## Quick start

Install Python 3.11 or newer, open a terminal in the toolkit directory, and run:

```sh
python -m pip install -r requirements.txt
python toolkit.py export inputs.json
```

Implement an adapter in any language that reads `inputs.json` and produces `results.json`. Each case contains its ID, policy document, request and a separate list of synthetic preverified authorizations. Evaluate each case independently. Return a complete SPP decision JSON object keyed by case ID; for rejected inputs return `{"rejected":true}`. Do not treat this marker as an SPP wire-format response.

```json
{
  "inheritance": {
    "spp_version": "0.1", "request_id": "spp-fixture:inheritance",
    "decision_id": "example-unique-id", "policy_id": "urn:spp:fixture:library",
    "policy_version": 1, "decision": "permit", "matched_space": "library",
    "reason": "Applicable rule", "requires": [], "obligations": [],
    "expires_in": 60, "evaluated_at": "2026-01-01T00:00:00Z"
  },
  "unknown-space": {"rejected": true}
}
```

The abbreviated response above illustrates the interface; an actual results file must include all 18 cases. Run:

```sh
python toolkit.py check results.json --implementation "My evaluator 1.0" --report report.json
```

Exit code 0 means all included cases passed; 1 indicates at least one failure. Invalid input or unexpected case IDs are errors. See the per-case report for discrepancies. Date-time format, schema, policy/request binding and decision-ID uniqueness are checked; timestamps, generated IDs and prose reasons are not compared byte-for-byte.

## Optional reference baseline

The reference adapter is separate from the independent runner. It requires a checkout of the pinned upstream revision and PyYAML in addition to the toolkit requirements:

```sh
git clone https://github.com/PlaceAuth/spatial-policy-protocol.git spp-upstream
git -C spp-upstream checkout 4eb3aa9687211ba59921940d4a2ea097b6ff92b6
python -m pip install "PyYAML>=6,<7"
python adapters/reference.py spp-upstream inputs.json reference-results.json
python toolkit.py check reference-results.json --implementation "SPP reference baseline" --report reference-report.json
```

The core evaluator accepts already verified grants in its context. The adapter supplies only the synthetic preverified grants specified by the fixture. This does not test credential verification, identity, transport, enforcement, or actual robot operation.

## Scope and interpretation

- Covers inheritance, nearest scope, exact action vs wildcard, document order, actor and context selectors, default denial, conditional requirements, obligation preservation, and selected invalid inputs.
- The toolkit compares explicit expected fields, including the reference representation of matched scope, missing authorizations and obligations when specified. Some are optional on the wire; a disagreement may reveal a profile assumption rather than a normative violation. Report ambiguities before claiming nonconformance.
- Rejection cases use an adapter marker rather than imposing any particular HTTP status or exception format.
- SPP 0.3 experimental admission and Core Profile work are outside this suite. Enforcement points, security, physical safety, interoperability across transports and deployment assurance require independent evaluation.
- All examples are fictional and run without a robot, fleet, building controller or external service.

## Provenance and licensing

The vendored specification, schemas and Apache-2.0 license come from [the pinned upstream revision](https://github.com/PlaceAuth/spatial-policy-protocol/tree/4eb3aa9687211ba59921940d4a2ea097b6ff92b6). The new fixtures and runner are intended for release under the same license. Each report records the suite version, upstream commit and canonical fixture digest. The expected values are openly available in `fixtures/cases.json` for review, not a blind examination.

This toolkit is intended for PlaceAuth Foundation review. It does not include proprietary PlaceAuth Technologies software.
