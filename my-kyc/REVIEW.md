# MY-KYC: critical review of the v0.1 thesis and prototype

Reviewed 4 December 2026. Every fact below is dated and sourced at the end. Calculations are mine and labelled.

## The answer

Malaysia already onboards people remotely at scale. The question "why can't Malaysia do KYC like Binance?" starts from a wrong premise.

The real gaps are three:

1. **Real people renting out accounts (mules).** A perfect face match does not stop this.
2. **The existing-account rule.** People with no bank account still get a weaker, ring-fenced path.
3. **No reusable, government-backed digital identity in banks yet.** This is being fixed now through MyDigital ID.

So the proposed "Malaysia Digital Trust Gateway" should not be built. MyDigital ID is that gateway, run by the government with BNM, and 18 banks are already in its sandbox. Any private play sits on top of it, most likely for SME onboarding.

## Scorecard of the v0.1 thesis

| Claim in v0.1 | Verdict | What the evidence says |
|---|---|---|
| Malaysia "has not been able to do" remote KYC | **Wrong** | BNM's e-KYC policy has allowed remote onboarding since 30 June 2020. Five digital banks (GXBank, AEON Bank, Boost Bank, KAF Digital Bank, Ryt Bank) onboard by app. |
| BNM does not block it; the 15 April 2024 policy allows it | **Holds** | Revised policy issued and effective 15 April 2024. Banks submit details and may proceed 14 working days after BNM receives a complete submission (paras 10.1–10.2). |
| BNM recognises video and telephone verification | **Partly** | Video calls: yes (para 8.26, Appendix 1, Appendix 4). Telephone: only as an extra measure for higher-risk products (Appendix 4, para 10(iii)). |
| BNM acknowledges MyDigital ID in e-KYC | **Partly** | The policy names only a "trusted National Digital Identity" (Appendix 4, para 7(ii)). MyDigital ID integration is driven by MOF and BNM through a sandbox. |
| The existing-bank-account paradox | **Holds, with a twist** | Appendix 4 asks for a credit transfer from another bank for current, savings and unrestricted investment accounts. Customers without one may still open a ring-fenced account (lower limits, no cross-border wires, at least 12 months). GXBank chooses to require another bank account. A trusted national digital ID can lift one of the restrictions, the ban on transfers to the customer's own accounts elsewhere. |
| Binance as the benchmark | **Weak** | Binance pleaded guilty in the US in November 2023 to anti-money-laundering and sanctions failures and agreed to pay about USD 4.3 billion. SC Malaysia took enforcement action in July 2021 for running an unregistered exchange. Its onboarding front end uses the same kind of vendor tools Malaysian banks buy. |
| Build a shared national verification gateway (MDTG) | **Already being built, by government** | MyDigital ID e-verification: Phase 1 sandbox with 15 banks ended June 2025; Phase 2 has 18 banks (January 2026). MoU with 15 banks and fintechs (February 2026). About 10 million users in February 2026, target 17 million by end-2026. Vendors such as Innov8tif added MyDigital ID e-KYC in October 2026. |
| Shared KYC utilities work | **History says no** | Singapore's industry KYC utility was halted in November 2018 after costs exceeded expectations and stakeholder needs diverged. Singapore's working answer became a government digital ID (Singpass/Myinfo). Malaysia is on the same path. |
| Deepfakes are the main threat | **Partly** | Malaysia's biggest pattern is authorised fraud through mule accounts held by real people: 173,224 mule accounts identified from 2022 to July 2025. About 95% of fraudulent online banking transactions involving mule accounts were authorised by the victims (February 2025). |
| Economics simulator (RM15 → RM5, 66.7% saving) | **Unsourced** | All three prices were invented. The 66.7% is arithmetic on assumptions. Keep it out of public material until there are vendor quotes. |
| MyKad recognition, face match and liveness in 0–3 months | **Demo yes, bank-grade no** | BNM expects false acceptance rate monitoring on at least 400 cases a month (or 95% confidence, ±3%), Board notification above 3%, and notice to BNM within 7 working days if above 5% in any two of four months. Certified presentation-attack testing (ISO/IEC 30107-3) is a separate cost. |

**A fact v0.1 missed.** The next-generation MyKad, issued from 17 September 2026, has a dual-interface (contact and NFC) chip and a new layout. In its first week it failed e-KYC at TNG eWallet, GXBank, AEON Bank and Ryt Bank. The chip can only be read by JPN-approved systems. Lesson: e-KYC built on a photo of the card is fragile. The long-term answer is a government-signed digital identity, not better OCR.

## The v0.1 prototype: what it really did

- **Good:** honest labels. The page said clearly it was not identity verification.
- **The "randomised challenge" proved nothing.** It showed a six-digit number on the screen and asked the user to type it back. Anyone, or any script, can do that.
- **No face match was possible.** The camera frame was captured and then thrown away.
- **The MyKad check was a date check only.** It accepted place-of-birth codes that JPN does not use (for example 00 or 17).
- **The acceptance tests were never run.** The README said so.
- **The status table overstated progress.** "Implemented" was used for steps that check nothing.

## What v0.2 changes

| Check | What it proves | What it does not prove |
|---|---|---|
| MyKad number structure (real date + JPN place-of-birth code) | The number is well formed | That the number exists or belongs to this person |
| Declared number vs number read by OCR | The applicant typed what is on the card | That the card is genuine |
| Passport MRZ check digits (ICAO 9303) and expiry | The machine-readable zone is internally consistent | That the passport is genuine (no chip or print checks) |
| Face found on the document | There is a usable photo | That the photo was not swapped |
| Random-order head-turn and smile challenge | A cooperating face moved on request | That it is not a replay, mask or virtual camera |
| Face match (document vs selfie) | Similarity score from an open model | Identity. Thresholds are untested on MyKad photos |
| Lab routing (pass / human review / reject) | How a risk engine combines signals | Any KYC decision |

Still not done, by design: JPN or MyDigital ID record match, forgery checks, AML screening, the existing-account credit transfer.

The regression run is in `tests/last-run.txt`. It includes a check that a still photo held to the camera fails the challenge, and that the page makes no upload request. A later battle test found and fixed a tilted-photo spoof and other faults in v0.2: see [BATTLE-TEST.md](BATTLE-TEST.md).

## The better question

Not "why can't Malaysia do remote KYC?" but: **"once MyDigital ID is live in banks, what is still unsolved, and who pays to solve it?"**

1. **Mules held by real people.** This is a behaviour and payment-network problem. The National Fraud Portal has been piloting mule detection on payment patterns since October 2025, with more than 1,600 high-risk accounts flagged.
2. **SME onboarding (KYB).** BNM allows e-KYC for legal persons (paras 8.12–8.18), but the bank must confirm the company exists, who the authorised person is and who the beneficial owners are. Face matching does not answer "can this person borrow RM500,000 for this company?". Sole proprietors are treated as individuals (footnote 5).
3. **People left out.** No existing bank account, no smartphone, a damaged or brand-new MyKad.

## Options, staged

| Option | What | Cost | Verdict |
|---|---|---|---|
| A | Keep MY-KYC as a public teaching lab for Field Notes | Already built | **Do** |
| B | SME onboarding pack on top of MyDigital ID and a licensed e-KYC vendor: company existence, authorised person, beneficial owner, mandate | Medium; needs data-access terms | **Test first** |
| C | Build a national verification gateway | High; needs JPN access and regulator backing | **Drop** |

Before spending on Option B, check three things:

1. Whether non-bank lenders, cooperatives and guarantee bodies can use MyDigital ID e-verification, and on what terms (after the Phase 2 sandbox results).
2. Three e-KYC vendor price quotes per verification, to replace the invented RM15/RM5 numbers.
3. SSM data access terms for company and director checks.

**The bear case, in its strongest form.** Option B may be squeezed from both sides. Established vendors already sell MyDigital ID e-KYC to banks and can add KYB. Large banks build in-house. Small lenders are price-sensitive and few. A one-person build would compete on trust and liability, where incumbents win. If the three checks above do not show a clear buyer who will pay, stop at Option A.

## Sources

- Bank Negara Malaysia, Policy Document on Electronic Know-Your-Customer (e-KYC), 15 April 2024: https://www.bnm.gov.my/-/pd-ekyc-en (PDF: https://www.bnm.gov.my/media/p2klcd44/pd_ekyc-apr2024.pdf)
- Skrine, "BNM issues revised policy document on e-KYC", April 2024: https://www.skrine.com/insights/alerts/april-2024/bank-negara-malaysia-issues-revised-policy-documen
- BNM press release, "Digital on-boarding policy to enable account opening anytime, anywhere", 30 June 2020: https://www.bnm.gov.my/-/digital-on-boarding-policy-to-enable-account-opening-anytime-anywhere
- GXBank Help Centre, documents required to open a GX Account (accessed 4 Dec 2026): https://help.gxbank.my/Personal%2F%2Fdeposits/Eligibility_and_Requirements/04_What_do_I_need_to_open_a_GX_Account
- Bloomberg Law, "Binance pleads guilty, loses CZ, pays fines", 21 November 2023: https://news.bloomberglaw.com/us-law-week/binance-ceo-zhao-to-plead-guilty-in-us-settlement-wsj
- Securities Commission Malaysia, enforcement actions on Binance, July 2021: https://www.sc.com.my/resources/media/media-release/sc-takes-enforcement-actions-on-binance-for-illegally-operating-in-malaysia
- The Edge, "MAS aborts shared know-your-customer project", 12 November 2018: https://www.theedgemarkets.com/article/mas-aborts-shared-know-your-customer-project
- Asian Private Banker, "MAS has not succeeded in building KYC utility", November 2018: https://asianprivatebanker.com/private-wealth/regulations/mas-not-succeeded-building-kyc-utility-ravi-menon/
- Bernama, "MyDigital ID Phase 2 sandbox involves 18 banks", 23 January 2026: https://bernama.com/tv/news.php?id=2515776
- Malay Mail, Phase 1 sandbox results, 23 January 2026: https://www.malaymail.com/news/malaysia/2026/01/23/finance-ministry-eighteen-banks-join-phase-2-sandbox-for-mydigital-id-rollout/206423
- Fintech News Malaysia, "MyDigital ID to roll out e-verification with 15 banks, fintechs", 16 February 2026: https://fintechnews.my/56649/regtech-fintech-regulation-malaysia/mydigital-id-bank/
- Malay Mail, "MyDigital ID surges to 10 million users, targets 17 million by end-2026", 12 February 2026: https://www.malaymail.com/amp/news/malaysia/2026/02/12/malaysias-mydigital-id-surges-to-10-million-users-targets-17-million-by-end2026-to-fight-online-scams/209013
- SoyaCincau, five digital banks and MyDigital ID, 26 January 2026: https://soyacincau.com/2026/01/26/mof-bnm-digital-bank-mydigital-id-integration-verification-process-for-unbanked/
- Fintech News Malaysia, headline "Innov8tif Now Supports MyDigital ID eKYC for Malaysian Businesses", 23 October 2026 (listed on https://fintechnews.my/46172/security/toppan-idgate-innov8tif-partnership/)
- Bernama, "Over 173,000 mule accounts identified as of July 2025", 26 August 2025: https://www.bernama.com/en/news.php?id=2460750
- The Star, "Majority of mule accounts authorised by victims", 18 February 2025: https://www.thestar.com.my/news/nation/2025/02/18/majority-of-mule-accounts-authorised-by-victims
- Business Today, "Malaysia's financial sector blocked RM1.9 billion in fraud attempts in 1H26", 6 October 2026: https://www.businesstoday.com.my/2026/10/06/malaysias-financial-sector-blocked-rm1-9-billion-in-fraud-attempts-in-1h26/
- SoyaCincau, "New MyKad faces eKYC verification issues", 19 September 2026: https://soyacincau.com/2026/09/19/new-mykad-nric-ekyc-online-verification-issues/
- Biometric Update, "Malaysia's MyKad ID card to get upgraded security", August 2025: https://www.biometricupdate.com/202508/malaysias-mykad-id-card-to-get-upgraded-security
- Wikipedia, "Malaysian identity card" (place-of-birth code table): https://en.wikipedia.org/wiki/Malaysian_identity_card
- ICAO Doc 9303, Machine Readable Travel Documents, Part 3 (check digit method and the specimen MRZ used in the tests)

*Personal project by Azman Taufik. Views are my own, not affiliated with any organisation. Not legal or compliance advice.*
