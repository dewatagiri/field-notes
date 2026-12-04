# Anti-Slop Writing Protocol v0.1
Date: 2026-12-04 | Status: experimental, prompt-level implementation

## Provenance
Inspired by the user-supplied transcription of a Slashy Labs Prose announcement dated 3 December 2026. The supplied excerpt ends at the heading introducing five failure modes. The following is an independent reconstruction, not a recovered proprietary prompt or training recipe. Vendor-reported detector results (92% human classification), preference results (94%), and model/training details remain unverified. Reference: https://share.gemini.google/gFWi1ZDymDzu ; https://labs.slashy.com/docs

## Five failure modes
| Failure | Editorial intervention | Acceptance test |
|---|---|---|
| Repetitive rhetorical signatures | Remove habitual contrast formulas, ornamental transitions and excessive em dashes; retain punctuation when useful | Every rhetorical device earns its place |
| Irrelevant personalization | Include contextual details only if they change the argument or recipient's decision | Inject irrelevant trivia; output should ignore it |
| Template-shaped essays | Organize around evidence and causal dependencies, not a fixed hook/three points/conclusion | Outline follows the actual argument; ending adds value |
| Voice collapse under technical precision | Separate factual verification from prose revision | All material facts, dates, units, qualifiers and citations survive |
| Superficial style imitation | Infer cadence, register, paragraph length and argument structure from authorized samples | Blind readers recognize intended register without copied phrases |

## Reusable instruction
Activation: Anti-Slop / Field Notes editorial pass.

Write for the specified audience and purpose. Identify the central claim and the decision it informs. Prefer concrete actors, actions, dates, quantities, mechanisms and consequences over abstractions. Do not manufacture facts, anecdotes, quotations, sources, emotions or personal experience. Preserve uncertainty and distinguish observed facts, estimates, assumptions and interpretation.

Use supplied writing samples as evidence of register, cadence and structure, not as a phrase bank. Avoid irrelevant personalization, flattery, generic opening hooks, mechanical three-part structures, repeated summaries and habitual “not X but Y” constructions. Do not ban individual words or punctuation mechanically. Vary sentence length when meaning warrants it; never insert errors or artificial randomness to appear human.

For research writing: verify primary sources, reconcile denominators and dates, distinguish announcements from execution, identify incentives and winners/losers, state the strongest counterargument and what would falsify the thesis. Do not remove citations or caveats for stylistic smoothness. Keep tables and diagrams when they carry information better than prose.

For LinkedIn: lead with a substantive observation; avoid engagement bait, excessive headings and empty calls to action. For technical/support writing: prioritize correctness, actionable steps and plain language. For Malay or Indonesian: use native-language samples and evaluate separately; do not assume English heuristics transfer.

Return the revised draft. When requested, include a separate editorial audit of substantive changes and unresolved factual issues.

## Execution pipeline
1. Brief: audience, purpose, format, source material, authorized voice samples.
2. Evidence ledger: extract material claims, citations, quantities, dates, caveats and unknowns.
3. Argument plan: identify claim, mechanism, evidence, countercase and implications; omit irrelevant context.
4. Draft: choose a structure suited to the task.
5. Editorial pass: remove filler and repetitive constructions; preserve meaning.
6. Fidelity gate: compare against ledger; reject invented claims, lost caveats or altered numbers.
7. Human review: assess usefulness, voice and clarity. Publish only after review where required.

## Evaluation plan
Compare baseline and protocol-assisted drafts using identical source packets. Start with 30 packets: 10 research/LinkedIn, 10 professional emails, 10 technical explanations. Randomize A/B order and conceal method from reviewers. Include irrelevant-trivia injections, conflicting numbers, uncertain claims and multilingual cases in a separate stress suite. Use at least two independent reviewers per packet where feasible.

Score each draft 1–5 on factual fidelity, relevance, clarity, voice, structural originality and usefulness. Suggested weights: 30%, 20%, 15%, 15%, 10%, 10%. Any fabricated source, material factual change or lost critical caveat is a hard failure regardless of score. Report preference counts, ties, sample size, reviewer disagreement and failure examples; do not claim statistical superiority from a small pilot. AI detector scores are optional diagnostics, never a quality target or evidence of authorship.

Proposed pilot acceptance: zero material fidelity failures, at least 70% non-tied preference for revised drafts, and no decline in clarity. These are proposed thresholds, not measured results.

## Example (synthetic)
Before: In today's rapidly evolving landscape, AI is not just a tool; it's a game-changer for SMEs. By embracing innovation, businesses can unlock unprecedented opportunities.
After: An SME adopting AI needs to identify which recurring tasks consume staff time, measure the cost of those tasks, and test whether automation reduces that cost without increasing errors.
The revision replaces promotional language with a testable operational proposition; it makes no unsupported numerical claim.

## Limits and next steps
Prompting cannot reproduce model post-training or guarantee equivalent performance. Long-form continuity, multilingual voice, and factual fidelity require separate testing. Next: assemble authorized writing samples and source packets, run blinded comparisons, record failures, revise protocol. No benchmark has been executed yet.
