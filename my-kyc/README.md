# MY-KYC Lab v0.1

Local-only experimental onboarding workflow. Use synthetic documents only. No real customer data. No bank approval or identity verification is performed.

## Run
Serve index.html over HTTPS or localhost; allow camera access. No dependencies. Images remain in browser memory; captured frames are discarded. Export contains check outcomes, timestamps and random session ID, not document number or images. The report is unsigned and client-editable, not an audit-grade record.

## Manual acceptance tests (not yet executed)
1. Consent unchecked: session cannot start.
2. Upload a synthetic image: preview decodes; invalid file rejected.
3. MyKad format: impossible dates rejected; plausible dates accepted as format only.
4. Deny camera permission: error shown, no capture.
5. Allow camera, enter challenge, capture: camera stops; result records response.
6. Generate report: identity, authenticity, face matching, liveness and AML never marked verified.
7. Clear session: camera stops and data clears.

## Next milestones
Local OCR with pinned and reviewed dependencies; consented biometric matching with independently evaluated models; presentation attack and injection resistance; server-bound expiring challenges and signed evidence; authorised JPN/MyDigital ID integration; AML screening; security, privacy and regulatory review. No real customer pilot until these controls and governance are validated.
