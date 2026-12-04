# MY-KYC Lab v0.2

A lab demo of remote identity checks that run entirely on the phone. **It does not verify identity.** Use specimen or fictional documents only.

- Live page: https://dewatagiri.github.io/field-notes/my-kyc/
- Critical review of the idea and of v0.1: [REVIEW.md](REVIEW.md)

## What it does now

| Step | Status | Note |
|---|---|---|
| Consent before anything loads | Working | Models load only after consent |
| MyKad number structure | Working | Real birth date + JPN place-of-birth code. Format only |
| On-device OCR of the card number | Working | Tesseract.js. Declared number is compared with the number read off the card |
| Passport MRZ check digits and expiry | Working | ICAO 9303 method. OCR fixes O/0-type swaps only where the layout and check digits make it certain |
| Face on the document | Working | @vladmandic/face-api, tiny detector |
| Live challenge | Working, not certified | Random order of look straight, turn left, turn right, smile, read from 68 face points. Fails a still photo. Not tested against replays, masks or virtual cameras |
| Face match | Working, uncalibrated | Distance between document and selfie. Under 0.6 usually means same person; not tested on MyKad photos |
| Same face start to end | Working | Catches a face swap mid-challenge |
| Virtual camera name check | Weak heuristic | Flags camera names such as "OBS Virtual Camera" |
| Lab routing | Working | Pass / human review / reject, the way a risk engine combines signals. Not a decision |
| Redacted JSON report | Working | No image, name, ID number or date of birth |
| JPN / MyDigital ID record match | Not possible | Needs authorised access |
| Forgery and chip checks | Not done | Needs certified tools; new MyKad chip is readable only by JPN-approved systems |
| AML and sanctions screening | Not done | |
| Existing-account credit transfer (BNM e-KYC Appendix 4) | Not done | |

## Privacy

Images and camera frames stay in the browser tab. Nothing is uploaded or stored. The page downloads pinned versions of Tesseract.js (7.0.0) and @vladmandic/face-api (1.7.15) from jsDelivr after consent, about 15 MB on first use, with subresource integrity hashes on the main scripts. The test run confirms the page makes no upload (non-GET) request and contacts no host other than the page itself and jsDelivr.

## Tests

`tests/run_tests.py` runs the page in headless Chrome with a fake camera. It serves the pinned libraries from a local npm install, builds specimen documents with fictional data at run time, and checks both the pure logic and the full flows: OCR of a specimen card and passport, same-person and different-person face match, a still photo failing the live challenge, the redacted report, and the privacy claims.

```
npm install --prefix /tmp/kycdeps @vladmandic/face-api@1.7.15 tesseract.js@7.0.0 @tesseract.js-data/eng@1.0.0
python3 tests/run_tests.py --deps /tmp/kycdeps/node_modules
```

Latest result: `tests/last-run.txt`.

Not tested yet: real phones (Android Chrome, iPhone Safari), real head turns by real people, real old- and new-generation MyKad photos, poor lighting.

## Next steps (from the review)

1. Phone test by hand on Android and iPhone; tune the head-turn thresholds if needed.
2. Measure: run 50+ consenting volunteers and log pass rates and face distances, to see the false-reject rate before talking about accuracy.
3. Do not build a national gateway. Watch the MyDigital ID Phase 2 sandbox results and access terms for non-bank lenders.
4. If there is a buyer, test an SME onboarding layer (company existence, authorised person, beneficial owner) on top of MyDigital ID and a licensed vendor.

## Changes

- **v0.2 (4 Dec 2026):** replaced the typed-number "challenge" with a random head-turn and smile challenge; added OCR, MRZ check digits, JPN place-of-birth codes, document face, face match, same-face check, lab routing, privacy footer, automated tests; fixed camera video pausing when scrolled out of view; added REVIEW.md.
- **v0.1:** consent, image capture, MyKad date-format check, typed challenge, unsigned report.

*Personal project by Azman Taufik. Views are my own, not affiliated with any organisation.*
