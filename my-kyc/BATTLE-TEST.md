# MY-KYC Lab: battle test

Run on 4 December 2026 against v0.2, then again after the fixes in v0.3. Scripts: `tests/battle/` (run `run_battle.sh`). Regression suite: `tests/run_tests.py`.

## The answer

v0.2 broke on sideways or upside-down photos, misread most passport MRZs, and **could be fooled by tilting a printed photo sideways**. v0.3 fixes all three. Every attack and failure case below now ends in a clear reject or a clear message.

It is still a lab demo. A replayed video of the real person, or a set of photos of them, would still pass the live challenge.

## Scorecard

| Area | v0.2 | v0.3 |
|---|---|---|
| MyKad number read from 18 messy photos | 14 / 18 | **18 / 18** |
| Face found on those 18 photos | 16 / 18 | **18 / 18** |
| Passport MRZ read correctly from 7 messy photos | 1 / 7 | **7 / 7** |
| Printed photo tilted side to side: frames read as a head turn | **15 of 25** (spoofable) | **0 of 30** |
| Leaving the page while the camera starts | **Page hangs** | Message after 8 s |
| Spoof and abuse scenarios (section 2) | not run on v0.2 | **7 / 7 blocked** |
| Failure paths (section 3) | not run on v0.2 | **17 / 17 handled** |
| Regression suite | 54 / 54 | **55 / 55** |

## 1. Messy photos

Specimen documents with fictional data, photographed "badly" on a table.

| Photo problem | v0.2 | v0.3 |
|---|---|---|
| Normal, blur (2 levels), noise, low light, heavy JPEG, glare, keystone (2 levels), tilted 3° and 7°, phone EXIF rotation | Read | Read |
| Tilted 15° | Failed | Read |
| Upside down, sideways (90° and 270°) | Failed | Read |
| Small card in a 12-megapixel photo | Number read, **no face found** | Both found |
| Passport: normal, low light, heavy JPEG, keystone | **Misread** (O read for 0, D and Q for 0, fillers read as L) | Read |
| Passport: upside down, tilted 3° | Failed | Read |

**What changed:** OCR now tries other angles (upside down, sideways, ±3° to ±12°) until the result passes its own check, within a 25-second limit. The face search retries at full resolution and sideways. MRZ repair fixes only what the layout makes certain.

**A finding worth knowing:** passport check digits **cannot always catch an O/0 mix-up**. In the test, "A00O00O0O" and "A00000000" both passed every check digit. v0.3 prefers the all-digits reading only when both check digits still pass, and shows the result for the user to confirm.

## 2. Attacks on the live challenge

The fake camera played each attack as a video.

| Attack | Result in v0.3 |
|---|---|
| Still photo held to the camera | Blocked: passes "look straight", times out on the first turn |
| Printed photo tilted side to side (±28°) | Blocked. **With the v0.2 formula the same video produced 9 "left" and 6 "right" readings out of 25 frames** |
| Flat photo turned left and right (squeezed) | Blocked: never reads as a turn |
| Dark screen, no face | Blocked: "Show your face", then times out |
| Face swapped to another person halfway | Blocked: face checked at every move, mismatch rejects |
| Two faces in view | Blocked: "Only one face, please" |
| Tampered face library from the CDN | Blocked by the integrity hash; the page refuses to run it |

**Direction check on real faces.** Head-pose readings on 11 faces in the face-api sample photos were mirror-consistent (left + mirrored ≈ 1.00, range 0.99 to 1.03). Two strongly turned faces were checked by eye: "left" means the person turned to their own left.

**Why the tilt spoof existed.** v0.2 measured the nose against the screen's horizontal axis. Tilting the head or a photo moves the nose sideways on screen, which looked like a turn. v0.3 measures along the line between the eyes, so tilting changes nothing (readings 0.52 to 0.57 at ±15° to ±25°, where a turn needs above 0.64 or below 0.36).

## 3. Failure paths

All 17 handled:

- Camera permission refused, or no camera: plain message, button usable again.
- CDN down: clear message for face check and OCR; choosing the photo again recovers once the network is back.
- Not an image, a PDF, a file over 15 MB: rejected with a message.
- HTML typed into the number and MRZ boxes: not executed.
- 320-pixel-wide screen: no sideways scrolling.
- Double tap on the camera button: one run only.
- Leaving the page mid-challenge: camera switched off. **v0.2 could hang forever here** if the user left while the camera was starting. v0.3 gives up after 8 seconds with a message.
- New photo chosen while OCR runs: the old result is thrown away.
- Consent unticked: session wiped.
- Five challenges in a row: no memory growth (213 tensors each time).

## 4. Live site and slow phones

- **Live GitHub Pages site, real jsDelivr CDN** (checked in the desktop app's built-in browser): face library loaded with its integrity hash, all four face models loaded, faces detected; OCR worker, engine and language data loaded and read "900101-14-5678" correctly. Actual download is about 10 MB on first use.
- Mobile emulation (375 px, Android user agent): no sideways scrolling.
- Test server with software graphics, the worst case: first face check about 5 s; OCR about 2 s; hardest photo stops at about 30 s; live challenge about 2 frames a second, so each move takes about 3 s. Phones with a graphics chip should be faster. Slowing the processor 4× and 6× in testing changed little, because the heavy work runs in the graphics engine and a background worker.

## Not tested, and why

| Gap | Why | What would close it |
|---|---|---|
| iPhone Safari | No Safari engine in the test environment | Azman's own phone test |
| Real head turns by real people | Test camera plays recorded video only | Phone test; 50+ volunteers for false-reject rate |
| Real MyKad, old and new design | Public repo; real ID cards must not be used | Private test with consenting staff and a licensed vendor |
| Real passports (OCR-B font) | Same | Same |
| Replay of a real person's video or photo set | Needs a certified liveness tool | ISO/IEC 30107-3 tested vendor |
| Virtual camera or deepfake injection | A browser cannot see below the camera name | Native app with device attestation |

*Personal project by Azman Taufik. Views are my own, not affiliated with any organisation.*
