# Field Notes Authoring System v0.1
Date: 2026-12-04
Companion: [Anti-Slop Writing Protocol](ANTI-SLOP.md)
Status: proposed workflow; not empirically validated.

## Purpose
Produce rigorous, readable research-driven nonfiction with a sustained argument and recognizable authorial voice. Optimize reader understanding, not AI detector scores.

## Authorial constitution (provisional)
Write with intellectual independence, concrete economics, institutional analysis and measured skepticism. Identify mechanisms, incentives, winners, losers and tradeoffs. Challenge official narratives through evidence rather than insinuation. Be willing to revise the thesis. Use accessible language without flattening complexity. Avoid performative contrarianism, manufactured certainty and rhetorical padding. Never invent first-person experiences. Treat author-approved samples and corrections as the authority on voice; this constitution is not yet a calibrated voice model.

## Manuscript architecture
Each book gets a separate workspace:
- BOOK-BRIEF.md: audience, promise, scope, target length, thesis, exclusions.
- ARGUMENT-MAP.md: claims, dependencies, counterclaims, falsification tests.
- CHAPTER-MAP.md: purpose, reader question, unique contribution, dependencies and word budget per chapter.
- VOICE-PROFILE.md: approved excerpts, stylistic preferences, prohibited habits, corrections.
- CLAIMS.md: claim ID, text, status (verified/estimated/assumed/disputed), source IDs, date, location, limitations.
- SOURCES.md: source ID, author, title, publisher, date, URL/DOI, page or table, access date, notes.
- CONTINUITY.md: definitions, terminology, timeline, recurring concepts, unresolved threads, cross-references.
- KILL-LOG.md: rejected claims, failed hypotheses and reasons.
- CHECKPOINT.md: current draft version, decisions, pending research, next action.
- chapters/: numbered chapter drafts.
- reviews/: chapter audits and manuscript-level review.
Do not put unpublished interviews, private manuscripts, personal data or restricted employer information into a public repository. Use a private workspace and publish only approved material.

## Chapter production
1. Define the question and new intellectual contribution. Check existing chapters for overlap.
2. Assemble evidence packet; record primary sources and competing interpretations. Do not cite a source not actually inspected.
3. Outline the causal argument. Select an appropriate narrative opening: documented scene, paradox, data, historical episode or direct proposition. No compulsory hook.
4. Draft with varied paragraph and sentence lengths. Explain unfamiliar terms at first use. Use figures/tables when they convey more than prose.
5. Apply anti-slop pass: cut generic transitions, repetitive contrast, empty conclusions, redundant signposting and unsupported intensifiers. Preserve deliberate rhetoric.
6. Audit all material claims against evidence. Preserve dates, denominators, uncertainty, quotations and citation anchors. Mark unresolved claims explicitly.
7. Run continuity audit against argument map and prior chapters. Track repeated examples and concepts. Resolve contradictions or explain legitimate differences.
8. Review voice against approved samples. Do not imitate a third-party writer verbatim; use general analytical traits.
9. Obtain author review; record accepted changes and update checkpoint. Do not label a draft final without approval.

## Whole-book editorial passes
Developmental: thesis coherence, missing perspectives, chapter order, counterarguments, narrative progression.
Evidence: verify material claims, citations, source provenance, rights and quotation accuracy; distinguish correlation from causation.
Continuity: terminology, chronology, recurring examples, internal references and numbers.
Line edit: cadence, clarity, precision, paragraph transitions and unnecessary repetition.
Copyedit: spelling, grammar, style sheet, references, captions, tables and numbering.
Proof: inspect final layout, navigation, front/back matter and export. Do not change substance silently during proofing.

## Book-specific overlays
Leadership case studies: distinguish documented decisions from inferred motives; avoid hero worship; retain counterexamples and contextual constraints.
US macroeconomics and AI: reconcile nominal/real values, stock/flow, distribution measures and time horizons; separate scenarios from forecasts.
Malaysian institutions and culture: test cultural hypotheses empirically; distinguish institutional incentives from ethnic stereotypes; include Malay, Chinese, Indian, indigenous Sabah/Sarawak, Orang Asli and other communities substantively. Avoid treating any group as homogeneous. Include contrary cases, historical context and practical policy alternatives.

## Quality gates
Hard fail: fabricated citation, invented scene presented as fact, material factual distortion, undisclosed uncertainty, unsupported generalization about a population, or accidental exposure of confidential material.
Proposed scoring (1–5 each): evidence 25%, argument 25%, originality of synthesis 15%, continuity 15%, voice 10%, readability 10%. Author approval required; score does not override hard failures.
Test on three representative chapter excerpts and one multi-chapter sequence. Blind compare baseline vs protocol. Track factual retention, repeated claims, reader comprehension, voice and preference. No results yet.

## Activation prompt
Activate Field Notes Book Authoring. Use BOOK-BRIEF, ARGUMENT-MAP, CHAPTER-MAP, VOICE-PROFILE, CLAIMS, SOURCES, CONTINUITY, KILL-LOG and CHECKPOINT when available. Identify missing dependencies rather than inventing them. Continue from the latest approved checkpoint. Draft only the requested scope. Preserve author-approved content unless revision is requested. Apply anti-slop and evidence gates, then return the manuscript text and a separate editorial report with unresolved claims, changes, continuity issues and next actions. Update project records only with authorization. Keep private manuscript material out of public repositories.
