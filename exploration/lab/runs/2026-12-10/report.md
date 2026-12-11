# Analysis lab — 2026-12-10

Daily analysis lab, eighth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.

**Published page (private until shared):** https://claude.ai/artifact/QW8SDpY3P8Pa4vxQ3Edacj

## Reading taken (unattended run)

- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.
- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -09 runs (PR #67–#73) are not merged, so the shared files are carried forward from the 2026-12-09 branch (`a7a86ef`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).
- **Verdicts.** PR #67–#73 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.
- **Where to look (chosen today).** The leads the 2026-12-09 run named: PT23 from the Vision gate (Q13_1), PT24 from the accepting side (Q7_4), the valued side of Q11 beside Q8 (here through Q1 under a signalling lens, the route the rules allow), and Q13's divided teaching items against the written accounts. Two new vantages: the decision-maker who is also a vendor (who their company sells to), and the vendor's persona itself — how much a segment predicts (new method LM12) and whether any segment reverses what the whole sample holds.
- **Changes made after seeing results (stated, exploratory).** L20261210-01 was chosen to test PT23 and came back against its framing; the result is reported as a contrast and a new candidate (PT26), not as support. L20261210-03 and L20261210-09 gained two summary lines after the first run (by gate; a per-question count restricted to ordered pairs, which corrected an early count that had included unordered pairs). PT02 cells that read items already behind it are robustness, not support, under the strict same-answers rule.
- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.
- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.
- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.

## Analyses

| Output | Lane | Method | Operation | Line of demarcation | Result |
|---|---|---|---|---|---|
| L20261210-01 | analytical | DS03 Top-box and top-two-box share | inversion; mirror; rotation | the performance refused (conversation, not PowerPoint) vs substance; differentiator vs important; every non-overlapping dimension | All 319, share 'Important, and a differentiator': Q13_2 72%; Q13_3 63%; Q13_7 49%; Q13_5 48%; Q13_4 46%; Q13_6 46%; Q13_9 44%; Q13_8 39%; Q13_1 30%. Q13_1 'a conversation, not a PowerPoint presentation' is last of nine… |
| L20261210-02 | analytical | LM06 (candidate) Cochran–Armitage test for trend in proportions, with Armitage's partition | translation | role level (manager → C-level) and the other ordered lines, on accepting an appointment | Q7_4 'referral from a trusted colleague', by level (manager → C-level): manager 0.216; director 0.305; vice president 0.309; C-level 0.385; trend z 1.94; p 0.0525; p_BH 0.5770 (departure from trend chi2 0.53 on 2 df, p… |
| L20261210-03 | analytical | IN02 Divergence of a group from all respondents | inversion; rotation | decision-makers whose companies sell to businesses (vendors themselves) vs those selling to consumers; against every other line | 50 fields × 5 sells-to groups: 7 of 250 cells beyond the null 95th percentile (expected by chance ≈ 12.5 (5%)); 0 survive BH. By group: Exclusively consumers 0 of 50; Mostly consumers, but some businesses 0 of 50; Consu… |
| L20261210-04 | analytical | EC04 Signalling | mirror; inversion | what can be shown in the sale vs what shows only in the relationship (Baseline) beside what salespeople arrive prepared with (Agree) | Q1, all 319: Q1_3 50%; Q1_2 45%; Q1_6 37%; Q1_4 29%; Q1_7 28%; Q1_8 26%; Q1_5 25%; Q1_1 24%; Q1_10 14%; Q1_9 5% (classes, INFERRED: Q1_3 sale; Q1_2 relationship; Q1_6 sale; Q1_4 sale; Q1_7 sale; Q1_8 sale; Q1_5 relation… |
| L20261210-05 | analytical | QL02 Critical incident technique | mirror | best ↔ worst ↔ abstract (written): one behaviour, teaching, as effective vs ineffective incident | Bases (respondents with a codable answer): differentiator 289; best 160; worst 138. Any effective teaching incident: differentiator 18 (6.2%); best 22 (13.8%); worst 0 (0.0%); any ineffective: differentiator 1 (0.4%); b… |
| L20261210-06 | analytical | MK03 SERVQUAL dimensions | rotation; mirror | the vendor's sales team vs the person, best vs worst (written; SERVQUAL) | Bases: Q22 115; Q23 87; Q24 112; Q25 106. Team, best (Q22): Reliability 10%; Responsiveness 21%; Assurance 43%; Empathy 49%; Tangibles 3%. Team, worst (Q23): Reliability 14%; Responsiveness 16%; Assurance 22%; Empathy 5… |
| L20261210-07 | holistic | LM12 (new) Goodman–Kruskal tau (proportional reduction in error) with an independence null | inversion; translation | the vendor's segment (persona) vs the decision-maker's answer, every field × every non-overlapping dimension, gates Baseline → Case | 550 field × segment tables (50 answer fields × 11 non-overlapping dimensions). Median τ 1.0% (null median of medians 0.0086; tau range 0.0003–0.0787); maximum 7.9% (Q16 by Headquarters country). τ >= 5%: 7 cells; >= 2%:… |
| L20261210-08 | holistic | CM02 Cohort profile clustering | translation; rotation | types by what is valued: Baseline (Q1) → Agree (Q11), clustering vs noise | Q1 (strategic provider): best k 2 (mean silhouette 0.409; null p95 0.439 (median 0.329); beyond null: False); clusters cluster 1 38; cluster 2 1; the outlier: Germany (Headquarters country): Q1_6 7% vs median 38%, Q1_1… |
| L20261210-09 | holistic | DS07 Difference between two items of the same question | rotation; inversion | the whole sample's order vs each segment's order, every within-question item pair | 220 within-question item pairs (10 questions; within-question item pairs, substantive items only); 134 put in a clear order by all 319. Of 5226 looks, 3 reverse an order beyond the worst-case SE, on 3 pairs, all in one… |
| L20261210-10 | holistic | LM04 (candidate) Conceptually ordered meta-matrix across outputs (pattern update) | cross-run pattern search | all operations and lines used so far | 29 patterns: 10 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13; PT15; PT23), 18 candidate, 1 withdrawn. Status changes: PT26 new → candidate; PT27 new → candidate; PT28 new → candidate; PT29 new → candidate. E… |

### L20261210-01 — Top-box and top-two-box share

**Question.** Is a meeting that refuses the performance — 'structured as a conversation, not a PowerPoint presentation' — something that sets a vendor apart, or only something expected? Where does it rank among nine meeting qualities, for all 319 and in every kind of decision-maker?

- **Method and citation:** DS03 Top-box and top-two-box share. Dillman, D. A., Smyth, J. D., & Christian, L. M. (2014). Internet, Phone, Mail, and Mixed-Mode Surveys (4th ed.). Wiley
- **Combination and rule check:** `DS03:Q13_1; DS03:Q13_2; DS03:Q13_3; DS03:Q13_4; DS03:Q13_5; DS03:Q13_6; DS03:Q13_7; DS03:Q13_8; DS03:Q13_9` — valid (valid.csv); both cut-points reported; items of one question share stem, scale and base (R11), ranked within a group only, separated only beyond the worst-case SE; groups side by side, not tested
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L01_ds03_q13_conversation_not_deck.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-01_q13_by_group.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-01_q13_boxes.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-01_summary.csv`
- **Operation:** inversion; mirror; rotation · **Line of demarcation:** the performance refused (conversation, not PowerPoint) vs substance; differentiator vs important; every non-overlapping dimension · **Gate:** Vision
- **Scope:** All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' (VERBATIM): Q13_1 'Is structured as a conversation, not a PowerPoint presentation.' against Q13_2 'Is well structured and to the point.', Q13_3 'Addresses not only their product, but my business problems.' and the six other items
- **Vantage point:** The decision-maker deciding what would make a vendor's meeting stand out from the others
- **Scale:** Share 'Important, and a differentiator' (top box) and share important at all (top two); rank within the group
- **Stakes for the customer:** Whether dropping the deck is what makes a vendor different, or whether something else does
- **Vendor view (INFERRED):** Ditch the slides and have a conversation, and you will stand out (lexicon L12: pitch; demo; presentation)

**Result.** All 319, share 'Important, and a differentiator': Q13_2 72%; Q13_3 63%; Q13_7 49%; Q13_5 48%; Q13_4 46%; Q13_6 46%; Q13_9 44%; Q13_8 39%; Q13_1 30%. Q13_1 'a conversation, not a PowerPoint presentation' is last of nine as a differentiator (rank 9; 7 of 8 items above it separated beyond the worst-case SE; 0 of 0 below it separated) and rank 8 of nine as important at all (91%). By group (of 39): rank 6: 1; rank 7: 3; rank 8: 5; rank 9: 30; never among the top three; at least one item above it beyond the worst-case SE in 39. Most often a differentiator: Q13_2 36; Q13_3 3 groups. Q13_1 range 0.097–0.424 (min $750 million to $999.9 million (Company revenue); max Retail and Wholesale Trade (Industry — 7 groups)).

**Reading (INFERRED).** Dropping the deck does not set a vendor apart. Nine in ten decision-makers call a conversational meeting important, but it is the quality least often named as a differentiator, in almost every segment. What sets a vendor apart is substance: a meeting that is well structured and to the point, and that addresses the decision-maker's business problem. Read beside PT23 (the demo and the compelling conversation rank last), the form of the meeting — performed or refused — is not what decision-makers use to tell vendors apart.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-01_q13_boxes.svg`

**Limits.** Valued side only (what would matter in a meeting), not what meetings deliver; the cut-point is a choice (both shown); groups share people across dimensions

### L20261210-02 — Cochran–Armitage test for trend in proportions, with Armitage's partition

**Question.** Moving up the org chart, does the share of decision-makers who take an appointment because it came through a trusted colleague's referral rise, fall, or step at the top — and does the same referral matter differently along other ordered lines?

- **Method and citation:** LM06 (candidate) Cochran–Armitage test for trend in proportions, with Armitage's partition. Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300
- **Combination and rule check:** `IS03:Q7_1; IS03:Q7_2; IS03:Q7_3; IS03:Q7_4; IS03:Q7_5; IS03:Q7_6; IS03:Q7_7` — LM06 is a method candidate (no engine entry); each field passes IS03 in valid.csv (its prerequisite 1); one ordered, non-overlapping dimension at a time (R06); groups n >= 25 (R05); every expected count >= 5 (R15); 11 tests corrected together
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L02_lm06_q7_referral_trend.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-02_trend_tests.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-02_q7_by_level.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-02_q7_trend.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-02_summary.csv`
- **Operation:** translation · **Line of demarcation:** role level (manager → C-level) and the other ordered lines, on accepting an appointment · **Gate:** Access
- **Scope:** Level — combined (manager, director, vice president, C-level; all n >= 25); company employees, revenue (groups n >= 25), contact frequency, who the company sells to
- **Items compared:** Q7 'For what reasons do you to take an appointment?' (VERBATIM, several answers): Q7_4 'The appointment was made through a referral from a trusted colleague.' along each ordered line; Q7_1–Q7_7 along level
- **Vantage point:** The decision-maker at each level deciding whether to give a vendor an hour
- **Scale:** Share choosing the reason (Wilson 95%); trend z on 1 df; departure from trend on k−2 df; Benjamini–Hochberg-adjusted p
- **Stakes for the customer:** Whether a vendor should expect the referral to matter more, less, or differently as it climbs toward the top
- **Vendor view (INFERRED):** Get referred in at the top (lexicon L07: warm intro; referral)

**Result.** Q7_4 'referral from a trusted colleague', by level (manager → C-level): manager 0.216; director 0.305; vice president 0.309; C-level 0.385; trend z 1.94; p 0.0525; p_BH 0.5770 (departure from trend chi2 0.53 on 2 df, p 0.767; min expected 12.51). C-level vs manager 0.385 vs 0.216 (Wilson 95%: C-level 0.265–0.520; manager 0.138–0.323). 11 tests (11 with every expected count >= 5 (R15); corrected together (Benjamini–Hochberg)): 0 level trend and 0 departure survive BH (smallest p_BH 0.5770). Level trends z: Q7_1 z +0.69; Q7_2 z +0.68; Q7_3 z +0.71; Q7_4 z +1.94; Q7_5 z -0.50; Q7_6 z -0.09; Q7_7 z +0.43. Q7_4 along other lines: Company employees: z +1.20, p_BH 0.813; Company revenue: z +0.50, p_BH 0.813; Frequency of contact with salespeople: z +0.07, p_BH 0.948; Company's own customers (B2B/B2C): z -0.58, p_BH 0.813.

**Reading (INFERRED).** From the accepting side the referral climbs with seniority: the higher the decision-maker, the more often a trusted colleague's referral is a reason to take the meeting — a straight rise, not a step at the top. But the rise does not survive correction, so it is direction only. It neither confirms nor explains PT24's C-level exception, which rests on who the referral comes from (Q4), a question Q7 does not ask.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-02_q7_trend.svg`

**Limits.** Self-reported reasons in general, several answers; counts reconstructed from group shares; four levels only; a trend that does not survive correction is direction only; Q7 is a different question from Q4 (behind PT24) — set beside it, never differenced

### L20261210-03 — Divergence of a group from all respondents

**Question.** Do decision-makers whose own companies sell to businesses — vendors themselves — answer about vendors differently from those whose companies sell to consumers? On which questions, and is that line any stronger than the other lines a vendor segments by?

- **Method and citation:** IN02 Divergence of a group from all respondents. Kullback, S., & Leibler, R. A. (1951). On information and sufficiency. Annals of Mathematical Statistics 22, 79–86; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300
- **Combination and rule check:** `IN02:Q2 … IN02:Q20 (50 one-answer or grid fields; list in the data file)` — valid_with_condition (valid.csv): groups below n = 25 not used (R05); one non-overlapping dimension at a time (R06); fields shown side by side, never summed (R01); describes groups (R07)
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L03_in02_sellers_on_the_receiving_end.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-03_divergence.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-03_by_line.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-03_sellsto.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-03_summary.csv`
- **Operation:** inversion; rotation · **Line of demarcation:** decision-makers whose companies sell to businesses (vendors themselves) vs those selling to consumers; against every other line · **Gate:** Baseline → Case
- **Scope:** The five groups of 'Company's own customers (B2B/B2C)' (28–112); every other usable group for reference
- **Items compared:** Every one-answer or grid survey field (Q2–Q20) for each sells-to group, against all 319
- **Vantage point:** The decision-maker who is also, through their company, a vendor
- **Scale:** Kullback–Leibler divergence in bits; ratio to a null median; share of cells beyond the null 95th percentile; Benjamini–Hochberg
- **Stakes for the customer:** Whether a vendor that sells to other vendors can assume they see the sale the way it does
- **Vendor view (INFERRED):** Customers who sell for a living understand our side (no lexicon entry; INFERRED)

**Result.** 50 fields × 5 sells-to groups: 7 of 250 cells beyond the null 95th percentile (expected by chance ≈ 12.5 (5%)); 0 survive BH. By group: Exclusively consumers 0 of 50; Mostly consumers, but some businesses 0 of 50; Consumers and businesses roughly equally 1 of 50; Mostly businesses 1 of 50; Exclusively businesses 5 of 50. 'Exclusively businesses' items: Q3_4 ×5.0; Q3_5 ×3.2; Q12_5 ×3.8; Q12_7 ×3.1; Q17 ×2.4. The sells-to line ranks 9 of 11 lines (share of cells beyond null p95: 0.028; lines ranked by that share); all lines: Headquarters country 0.165; Headquarters region 0.110; Level — IT decision-makers 0.093; Level — combined 0.080; Frequency of contact with salespeople 0.073; Company revenue 0.065; Industry — 7 groups 0.033; Level — business decision-makers 0.033; Company's own customers (B2B/B2C) 0.028; Company employees 0.027; Function (IT vs business) 0.000. Every line, by gate: Baseline 2 of 39 (5.1%); Access 61 of 468 (13.0%); Agree 20 of 351 (5.7%); Vision 30 of 819 (3.7%); Case 11 of 273 (4.0%); geography alone: Baseline 0 of 6 (0.0%); Access 23 of 72 (31.9%); Agree 9 of 54 (16.7%); Vision 7 of 126 (5.6%); Case 5 of 42 (11.9%).

**Reading (INFERRED).** Decision-makers whose companies are themselves vendors to businesses describe vendors almost exactly as everyone else does: being on the selling side elsewhere does not change the view from the receiving end. Only the group that sells exclusively to businesses leans away, on a few channel and material items, and none survives correction. Across all lines the old shape holds: groups part mainly at Access, and mainly by where the company is headquartered.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-03_sellsto.svg`

**Limits.** The null treats each group as an independent draw though it is part of all respondents (approximate); 'sells to' describes the company, not the person's own role; many cells: read the share beyond the null, not single cells

### L20261210-04 — Signalling

**Question.** Of the qualities that make a vendor a strategic provider, which could a salesperson show during the sale and which show only once the relationship runs — and for the two most chosen, how often do salespeople arrive prepared in the matching way?

- **Method and citation:** EC04 Signalling. Spence, M. (1973). Job market signaling. Quarterly Journal of Economics 87(3), 355–374; Nelson, P. (1970). Information and consumer behavior. Journal of Political Economy 78(2), 311–329; Darby, M. R., & Karni, E. (1973). Free competition and the optimal amount of fraud. Journal of Law and Economics 16(1), 67–88
- **Combination and rule check:** `EC04:Q1_1; EC04:Q1_2; EC04:Q1_3; EC04:Q1_4; EC04:Q1_5; EC04:Q1_6; EC04:Q1_7; EC04:Q1_8; EC04:Q1_9; EC04:Q1_10; EC04:Q8_1; EC04:Q8_3; EC04:Q8_5` — valid (valid.csv); a lens states no quantity of its own (R12) and applies to Baseline and Agree (R13); reads Q1 and Q8 each within its own question; never subtracted or put on one axis (R01, R11); classes and links authored, INFERRED
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L04_ec04_strategic_signals.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-04_q1_signals.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-04_links.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-04_signals.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-04_summary.csv`
- **Operation:** mirror; inversion · **Line of demarcation:** what can be shown in the sale vs what shows only in the relationship (Baseline) beside what salespeople arrive prepared with (Agree) · **Gate:** Baseline; Agree
- **Scope:** All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q1 'What qualities make a vendor a strategic, value-added provider?' (VERBATIM, several answers): Q1_1–Q1_10; beside Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' (VERBATIM): Q8_3 'Knowledgeable about my specific business', Q8_5 'Understands my issues and where they can help', Q8_1 'Knowledgeable about their company and products'
- **Vantage point:** The decision-maker judging, before buying, whether a vendor could become strategic
- **Scale:** Q1 share choosing (several answers); Q8 share 'Frequently'; ranks within each question
- **Stakes for the customer:** Whether what a vendor puts on show in the sale is the evidence decision-makers use for the qualities they value
- **Vendor view (INFERRED):** Tell them we are strategic: show the capabilities (lexicon L03: value proposition; differentiation)

**Result.** Q1, all 319: Q1_3 50%; Q1_2 45%; Q1_6 37%; Q1_4 29%; Q1_7 28%; Q1_8 26%; Q1_5 25%; Q1_1 24%; Q1_10 14%; Q1_9 5% (classes, INFERRED: Q1_3 sale; Q1_2 relationship; Q1_6 sale; Q1_4 sale; Q1_7 sale; Q1_8 sale; Q1_5 relationship; Q1_1 relationship; Q1_10 relationship; Q1_9 sale). Q1_3 or Q1_2 leads in 36 of 39 groups (Q1_3 22; Q1_2 14; Q1_1 2; Q1_6 1); of the qualities ranked first or second by group, can be shown in the sale 45; shows only in the relationship 36. Beside it, Q8 'Frequently' (all 319): Q8_1 62%; Q8_3 24%; Q8_5 22%; Q8_1 is the most frequent of the three in 39 of 39 groups and above both customer items beyond the worst-case SE in 31.

**Reading (INFERRED).** The quality decision-makers most often say makes a vendor strategic — understanding their business, culture and how to help them execute — is one a salesperson could show in the very first meeting. It is also the preparation decision-makers least often see: salespeople arrive knowing their own products far more often than knowing the customer's business. Under the signalling lens, the vendor holds the one costly signal that matters and rarely sends it; the second quality, an end result realised, can only be promised in the sale and proved later.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-04_signals.svg`

**Limits.** Classes (sale vs relationship) and the concept links Q1_3 ↔ Q8_3, Q1_2 ↔ Q8_5 are authored judgements (INFERRED, for Scott); two different questions with different scales and bases are shown side by side only; several answers in Q1: shares do not add to 100%

### L20261210-05 — Critical incident technique

**Question.** When decision-makers recall their best and their worst vendors, does being taught appear as an effective incident (insight, new ideas) or as an ineffective one (condescension, not listening, disrespect)?

- **Method and citation:** QL02 Critical incident technique. Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin 51(4), 327–358
- **Combination and rule check:** `QL02:CODE:behaviour; QL02:CODE:lexicon` — valid (valid.csv); written answers only (R08); codes from Phase 5 (consistency-checked); family of codes authored, INFERRED; best and worst compared only beyond the worst-case SE; no role level or stakeholder type on any respondent
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L05_ql02_teaching_incidents.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-05_incidents.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-05_quotes.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-05_teaching.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-05_summary.csv`
- **Operation:** mirror · **Line of demarcation:** best ↔ worst ↔ abstract (written): one behaviour, teaching, as effective vs ineffective incident · **Gate:** Agree (cross-gate accounts)
- **Scope:** Respondents with a codable answer: Q21 (abstract), best (Q22 + Q24), worst (Q23 + Q25)
- **Items compared:** Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective and please share your thoughts on why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)
- **Vantage point:** The decision-maker remembering a vendor who taught them something — or tried to
- **Scale:** Share of respondents with an effective or ineffective teaching incident, by frame; shortest quotes per code (VERBATIM)
- **Stakes for the customer:** Whether 'teach the customer' is received as help or as being told one does not know one's own business
- **Vendor view (INFERRED):** Teach and challenge the customer (lexicon L13: insight selling; L28: educating the customer)

**Result.** Bases (respondents with a codable answer): differentiator 289; best 160; worst 138. Any effective teaching incident: differentiator 18 (6.2%); best 22 (13.8%); worst 0 (0.0%); any ineffective: differentiator 1 (0.4%); best 1 (0.6%); worst 31 (22.5%). Best vs worst, effective 0.138 vs 0.000 (worst-case SE 0.027; separated beyond 1.96 × SE: True); worst vs best, ineffective 0.225 vs 0.006 (worst-case SE 0.042; separated beyond 1.96 × SE: True). Best: Brings insight and ideas (+) 22; Being taught something 5; Brings insight and ideas (−) 1; Being condescended to 0; Treats me with respect (−) 0; Listens (−) 0. Worst: Brings insight and ideas (+) 0; Being taught something 0; Brings insight and ideas (−) 9; Being condescended to 8; Treats me with respect (−) 17; Listens (−) 10. 'Being condescended to' appears among the worst in Q23; Q25.

**Reading (INFERRED).** Teaching is remembered in two guises. Among the best vendors it is insight and new ideas; among the worst it never appears as help — it appears as arrogance, not listening and not respecting what the decision-maker knows. The same move a vendor calls 'teaching the customer' is, on the receiving end, either the best thing in the relationship or the worst, depending on whether it starts from the customer's problem or from the vendor's view of it.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-05_teaching.svg`

**Limits.** Small counts (0–31 respondents per cell): direction, not size; the ineffective side is wider than teaching (respect and listening codes carry most of it); codes are Claude's (INFERRED), checked at P5.S06; Q13 teaching items are colour, by concept only

### L20261210-06 — SERVQUAL dimensions

**Question.** When decision-makers write about the sales teams they find most and least effective and about the person who carries their best and worst relationships, which service dimensions do they write in — and does the profile change with the level, or only with best vs worst?

- **Method and citation:** MK03 SERVQUAL dimensions. Parasuraman, A., Zeithaml, V. A., & Berry, L. L. (1988). SERVQUAL: a multiple-item scale for measuring consumer perceptions of service quality. Journal of Retailing 64(1), 12–40
- **Combination and rule check:** `MK03:CODE:servqual` — valid (valid.csv); a lens on written codes, not the SERVQUAL scale; written answers only (R08); two shares compared only beyond the worst-case SE
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L06_mk03_servqual_team_vs_person.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-06_servqual.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-06_contrasts.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-06_servqual.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-06_summary.csv`
- **Operation:** rotation; mirror · **Line of demarcation:** the vendor's sales team vs the person, best vs worst (written; SERVQUAL) · **Gate:** Relationship (cross-gate)
- **Scope:** Respondents with a codable answer to Q22, Q23, Q24, Q25
- **Items compared:** Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective and please share your thoughts on why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)
- **Vantage point:** The decision-maker judging the vendor's organisation and, separately, its representative
- **Scale:** Share of respondents writing each SERVQUAL dimension; worst-case SE for each contrast
- **Stakes for the customer:** Whether a vendor that coaches its people on empathy is coaching what separates good from bad
- **Vendor view (INFERRED):** Customer success is about empathy (lexicon L25: account manager; customer success)

**Result.** Bases: Q22 115; Q23 87; Q24 112; Q25 106. Team, best (Q22): Reliability 10%; Responsiveness 21%; Assurance 43%; Empathy 49%; Tangibles 3%. Team, worst (Q23): Reliability 14%; Responsiveness 16%; Assurance 22%; Empathy 56%; Tangibles 6%. Person, best (Q24): Reliability 4%; Responsiveness 27%; Assurance 28%; Empathy 54%; Tangibles 0%. Person, worst (Q25): Reliability 2%; Responsiveness 17%; Assurance 23%; Empathy 60%; Tangibles 1%. Separated beyond the worst-case SE: 2 of 20 (worst: team vs person: Reliability 14% vs 2%; team: best vs worst: Assurance 43% vs 22%).

**Reading (INFERRED).** Empathy is the dimension decision-makers write in most, for the best and the worst, for the team and the person alike — it is the language of the relationship, not what divides good from bad. What does divide: assurance (competence, knowledge) marks the best sales teams, and reliability failures are pinned on teams more than on the one person. A vendor that coaches empathy coaches what every account already talks about.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-06_servqual.svg`

**Limits.** Rotation of L20261209-04 (same four questions, another method): robustness, not a new source; dimensions are Phase 5 codes (INFERRED, consistency-checked); Q22/Q23 name companies and Q24/Q25 a contact role, which steers what is written

### L20261210-07 — Goodman–Kruskal tau (proportional reduction in error) with an independence null

**Question.** If a vendor knows a decision-maker's segment — level, function, size, revenue, region, country, industry, contact frequency, who the company sells to — how much better can it predict what that decision-maker will answer, question by question and gate by gate?

- **Method and citation:** LM12 (new) Goodman–Kruskal tau (proportional reduction in error) with an independence null. Goodman, L. A., & Kruskal, W. H. (1954). Measures of association for cross classifications. Journal of the American Statistical Association 49(268), 732–764; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §2.4
- **Combination and rule check:** `LM12 has no engine entry (candidate); eligible fields = the 50 IN02:Q… combinations of valid.csv (one-answer or grid, partition)` — candidate prerequisites (method_candidates.csv): partition fields (R03), one non-overlapping dimension at a time (R06), groups n >= 25 (R05), fields never summed (R01), null band and BH; not ecological (a cross-classification of the same people)
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L07_lm12_persona_tau.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-07_tau.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-07_tau_by_gate.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-07_tau.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-07_summary.csv`
- **Operation:** inversion; translation · **Line of demarcation:** the vendor's segment (persona) vs the decision-maker's answer, every field × every non-overlapping dimension, gates Baseline → Case · **Gate:** Baseline → Case
- **Scope:** 50 answer fields × 11 non-overlapping dimensions (groups n >= 25)
- **Items compared:** Every one-answer or grid survey field (Q2–Q20), each against each segmentation line
- **Vantage point:** The decision-maker as the vendor's persona model would place them
- **Scale:** Goodman–Kruskal τ: share of guessing error removed by knowing the group (0–1); null band; BH
- **Stakes for the customer:** How much a vendor's persona-based playbook can know about the person in front of it
- **Vendor view (INFERRED):** Know the persona and you know the buyer (lexicon L01: ideal customer profile; persona)

**Result.** 550 field × segment tables (50 answer fields × 11 non-overlapping dimensions). Median τ 1.0% (null median of medians 0.0086; tau range 0.0003–0.0787); maximum 7.9% (Q16 by Headquarters country). τ >= 5%: 7 cells; >= 2%: 106. Beyond the null 95th percentile: 94 (expected by chance ≈ 28); after BH: 13 (Q16 by Headquarters country τ 0.079; Q3_5 by Company's own customers (B2B/B2C) τ 0.063; Q3_6 by Headquarters country τ 0.059; Q3_6 by Headquarters region τ 0.053; Q4_4 by Headquarters country τ 0.050; Q19_1 by Headquarters region τ 0.042; Q4_4 by Headquarters region τ 0.038; Q5 by Level — combined τ 0.037; Q5 by Headquarters country τ 0.036; Q6 by Frequency of contact with salespeople τ 0.029; Q3_1 by Company employees τ 0.028; Q6 by Headquarters country τ 0.028; Q2 by Frequency of contact with salespeople τ 0.023). By gate: Baseline median τ 0.0124, beyond p95 2 of 11; Access median τ 0.0121, beyond p95 37 of 132; Agree median τ 0.0117, beyond p95 20 of 99; Vision median τ 0.0077, beyond p95 22 of 231; Case median τ 0.0090, beyond p95 13 of 77. Median τ by line: Headquarters country 0.0158; Level — IT decision-makers 0.0148; Industry — 7 groups 0.0138; Company's own customers (B2B/B2C) 0.0128; Level — combined 0.0118; Level — business decision-makers 0.0096; Company revenue 0.0088; Frequency of contact with salespeople 0.0079; Company employees 0.0056; Headquarters region 0.0055; Function (IT vs business) 0.0027.

**Reading (INFERRED).** Knowing a decision-maker's segment tells a vendor almost nothing about how they will answer: typically about one percent of the guessing error goes away, never more than eight. The segments are not empty — more cells beat the null than chance would give, and the ones that survive correction sit mostly at Access and mostly along geography — but a persona built on level, function, size or industry predicts the decision-maker's experience about as well as no persona at all.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-07_tau.svg`

**Limits.** Counts reconstructed from group shares; groups below 25 dropped (the covered n is in the data file); τ is computed per field and per line, never pooled; null by independent redraws; 550 cells: read the pattern, not a single cell

### L20261210-08 — Cohort profile clustering

**Question.** Do decision-makers fall into types by what they value — what makes a vendor strategic, what makes a meeting valuable — beyond what sampling noise would make, and do the groups that define a strategic vendor alike also define a valuable meeting alike?

- **Method and citation:** CM02 Cohort profile clustering. Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley; Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2, 193–218
- **Combination and rule check:** `CM02:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11; CM02:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7` — valid_with_condition (valid.csv): groups n >= 25 (R05); describes published groups, not people (R07); partitions compared, never the shares across questions (R01); 'Other' left out of the profiles
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L08_cm02_valued_types.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-08_clusters.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-08_silhouettes.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-08_clusters.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-08_summary.csv`
- **Operation:** translation; rotation · **Line of demarcation:** types by what is valued: Baseline (Q1) → Agree (Q11), clustering vs noise · **Gate:** Baseline; Agree
- **Scope:** 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q1 'What qualities make a vendor a strategic, value-added provider?' (Q1_1–Q1_10) and Q11 'What would you consider a valuable meeting with a vendor sales person?' (Q11_1–Q11_6) (VERBATIM): each a profile per group
- **Vantage point:** The decision-maker as one of a 'type' a vendor might tailor to
- **Scale:** Average-linkage clusters; mean silhouette vs a null band; adjusted Rand index between the two partitions (permutation p)
- **Stakes for the customer:** Whether a vendor needs different value stories for different kinds of decision-maker
- **Vendor view (INFERRED):** Segment the message by persona (lexicon L02: messaging; personalization)

**Result.** Q1 (strategic provider): best k 2 (mean silhouette 0.409; null p95 0.439 (median 0.329); beyond null: False); clusters cluster 1 38; cluster 2 1; the outlier: Germany (Headquarters country): Q1_6 7% vs median 38%, Q1_1 46% vs median 24%. Q11 (valuable meeting): best k 2 (mean silhouette 0.406; null p95 0.476 (median 0.356); beyond null: False); clusters cluster 1 2; cluster 2 37; outliers: Vice president (Level — business decision-makers): Q11_2 13% vs median 40%, Q11_4 67% vs median 48%; Vice president (Level — combined): Q11_2 26% vs median 40%, Q11_3 76% vs median 63%. Agreement of the two partitions: k best: ARI -0.034 (p 1.000); k 2: ARI -0.034 (p 1.000); k 3: ARI -0.063 (p 1.000).

**Reading (INFERRED).** There are no types of decision-maker by what they value: on both questions the 39 groups form one body, and the apparent split is no larger than sampling noise would make. The only groups that sit apart are single cases — German-headquartered decision-makers on what makes a vendor strategic (alignment of sales goals over responsiveness), vice presidents on what makes a meeting valuable (understanding their business over painting a vision) — and the two questions do not split the same groups.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-08_clusters.svg`

**Limits.** Items drawn independently in the null (the within-person correlation is unknown, R04); groups share people across dimensions; same procedure as L20261204-09 (Q3, Q8, Q13) so the runs compare

### L20261210-09 — Difference between two items of the same question

**Question.** For every pair of items that the whole sample puts in a clear order, does any segment of decision-makers see it the other way round?

- **Method and citation:** DS07 Difference between two items of the same question. Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley
- **Combination and rule check:** `DS07 item pairs of Q1, Q3__topbox, Q4__topbox, Q7, Q8__topbox, Q11, Q12__top2, Q13__differentiator, Q15, Q19__top2 (220 combinations; each checked against valid.csv in the data file)` — valid (valid.csv); within one question and one group only (R01, R11); separated only beyond the worst-case SE; many looks — not corrected for their number (stated)
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L09_ds07_reversal_atlas.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-09_pairs.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-09_reversals.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-09_atlas.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-09_summary.csv`
- **Operation:** rotation; inversion · **Line of demarcation:** the whole sample's order vs each segment's order, every within-question item pair · **Gate:** Baseline → Case
- **Scope:** 220 within-question item pairs of 10 questions × 39 groups (n >= 25)
- **Items compared:** Every substantive item pair within Q1, Q3, Q4, Q7, Q8, Q11, Q12, Q13, Q15, Q19 (VERBATIM wording in the data file)
- **Vantage point:** The decision-maker in a segment whose answers the average might hide
- **Scale:** Difference in points within the group; worst-case SE; reversed = opposite sign beyond 1.96 × the bound
- **Stakes for the customer:** Whether a vendor's reading of 'the average customer' is wrong for any segment it sells to
- **Vendor view (INFERRED):** Our customers differ by segment, so the averages mislead (lexicon L01: persona; target account)

**Result.** 220 within-question item pairs (10 questions; within-question item pairs, substantive items only); 134 put in a clear order by all 319. Of 5226 looks, 3 reverse an order beyond the worst-case SE, on 3 pairs, all in one group: Germany (Headquarters country): Q1_1 above Q1_6 (46% vs 7%); Germany (Headquarters country): Q1_5 above Q1_6 (31% vs 7%); Germany (Headquarters country): Q1_8 above Q1_6 (28% vs 7%). The sign flips within the bound in 132 looks (56 pairs). By question: Q1 ordered 31 of 45, flipped in some group 15, reversed beyond the bound 3; Q3 ordered 13 of 15, flipped in some group 1, reversed beyond the bound 0; Q4 ordered 4 of 6, flipped in some group 0, reversed beyond the bound 0; Q7 ordered 17 of 21, flipped in some group 9, reversed beyond the bound 0; Q8 ordered 11 of 21, flipped in some group 2, reversed beyond the bound 0; Q11 ordered 11 of 15, flipped in some group 4, reversed beyond the bound 0; Q12 ordered 16 of 36, flipped in some group 11, reversed beyond the bound 0; Q13 ordered 19 of 36, flipped in some group 8, reversed beyond the bound 0; Q15 ordered 11 of 15, flipped in some group 6, reversed beyond the bound 0; Q19 ordered 1 of 10, flipped in some group 0, reversed beyond the bound 0.

**Reading (INFERRED).** The average does not hide a segment that sees things the other way round. Where all 319 decision-makers put two items in a clear order, every segment keeps that order — the one exception is German-headquartered decision-makers on what makes a vendor strategic, who rank responsiveness far lower. For a vendor, 'our customers differ by segment' is mostly a story the data do not tell; what differs is how far apart items are, not which comes first.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-09_atlas.svg`

**Limits.** Worst-case bound per look is conservative, but 5,226 looks are not corrected together: a robust reversal is a lead; unordered pairs are not searched; groups share people across dimensions

### L20261210-10 — Conceptually ordered meta-matrix across outputs (pattern update)

**Question.** After today's nine analyses, which readings now recur from another vantage point on other questions, which met a contrast, and which new readings are candidates?

- **Method and citation:** LM04 (candidate) Conceptually ordered meta-matrix across outputs (pattern update). Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8
- **Combination and rule check:** `— (cross-run; every cell reads a committed data file)` — method candidate, unchanged since 2026-12-04; status rule fixed in advance; written beside structured is colour and never counts; same-answers rule strict
- **Data:** script `exploration/lab/runs/2026-12-10/scripts/L10_lm04_pattern_update.py`; outputs `exploration/lab/runs/2026-12-10/outputs/L20261210-10_meta_matrix.csv`, `exploration/lab/runs/2026-12-10/outputs/L20261210-10_meta_matrix.svg`, `exploration/lab/runs/2026-12-10/outputs/L20261210-10_summary.csv`
- **Operation:** cross-run pattern search · **Line of demarcation:** all operations and lines used so far · **Gate:** all
- **Scope:** All outputs of 2026-12-03 to 2026-12-10, the P6.S10 first run and Phase 5 (cells carried unchanged from L20261209-10)
- **Items compared:** Every pattern × every output that bears on it
- **Vantage point:** Scott, reading the lab as a whole
- **Scale:** Role of each cell (supports, robustness, mirror, colour, contrasts); status by the fixed rule
- **Stakes for the customer:** Which readings of the decision-maker's side hold from more than one vantage — the ones a vendor could act on first
- **Vendor view (INFERRED):** —

**Result.** 29 patterns: 10 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13; PT15; PT23), 18 candidate, 1 withdrawn. Status changes: PT26 new → candidate; PT27 new → candidate; PT28 new → candidate; PT29 new → candidate. Emerging on direction only: PT12; PT15. Cells today: 26 (ROBUSTNESS 14; SUPPORTS 5; CONTRASTS 4; COLOUR 3); total 157 across 69 outputs. Patterns touched today: PT01; PT02; PT07; PT11; PT20; PT23; PT24; PT25; PT26; PT27; PT28; PT29.

**Reading (INFERRED).** No pattern changed status today. The strongest reading, PT02 (the experience is largely shared; groups part mainly at Access and by geography), gained four more vantages — prediction, divergence, clustering and order reversal — and every one of them agrees. PT23 met its sharpest limit: refusing the performance ranks last too, so the reading may be about form rather than performance (new candidate PT26). Four candidates are new and each needs a second vantage before it can emerge.

**Visual:** `exploration/lab/runs/2026-12-10/outputs/L20261210-10_meta_matrix.svg`

**Limits.** Statements are INFERRED; status counts outputs and questions, not effect sizes; assembly is the lab's own reading

## Patterns

Method LM04 (meta-matrix; `outputs/L20261210-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. Statements are INFERRED.

| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |
|---|---|---|---|---|---|---|---|
| PT01 | emerging (emerging) | yes | What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business | S10 DS07; S10 IN01 | L20261210-04 | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT02 | emerging (emerging) | yes | From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography | S10 IS04; V01 (12-03 review); L20261204-05; L20261204-08; L20261204-09; L20261205-01; L20261210-08 | L20261210-01; L20261210-03; L20261210-04; L20261210-07; L20261210-08; L20261210-09 | L20261204-01; L20261207-08; L20261209-03 | 7 supporting outputs, 7 vantages, 10 source questions |
| PT03 | emerging (emerging) | yes | Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves | L20261203-02; S10 EC03; L20261207-03 | — | L20261207-03 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT04 | emerging (emerging) | yes | A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are | L20261203-04; S10 EC03; L20261204-05 | — | P5 attribution | 3 supporting outputs, 3 vantages, 2 source questions |
| PT05 | candidate (candidate) | yes | Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established) | L20261203-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT06 | withdrawn (withdrawn) | direction only | Praise is plural, blame is singular (withdrawn: explained by answer length) | — | — | — | founding claim withdrawn at the 2026-12-03 review |
| PT07 | emerging (emerging) | yes | Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher | V01 (12-03 review); L20261204-01; L20261204-08; L20261207-08 | L20261210-03; L20261210-07; L20261210-08; L20261210-09 | L20261204-01; L20261207-08 | 4 supporting outputs, 4 vantages, 12 source questions |
| PT08 | candidate (candidate) | yes | Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct | L20261204-06; L20261204-07 | — | L20261208-04; L20261208-08 | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT09 | candidate (candidate) | direction only | The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write | L20261204-07; P5 lexicon pass 2 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT10 | emerging (emerging) | yes | C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff | L20261204-09; L20261204-08; L20261206-01 | — | L20261204-08; L20261206-01; L20261208-03 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT11 | candidate (candidate) | yes | Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart | L20261204-04 | L20261210-01 | L20261209-01; L20261209-06 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT12 | emerging (emerging) | direction only | Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it | L20261204-02; L20261204-03 | — | — | 2 supporting outputs, 2 vantages, 6 source questions |
| PT13 | emerging (emerging) | yes | Vice presidents are the least-seen level: their requests are screened out about as often as C-level decision-makers', but they accept the fewest appointments | L20261205-03; L20261206-01; L20261206-02 | — | L20261206-01 | 3 supporting outputs, 3 vantages, 4 source questions |
| PT14 | candidate (candidate) | yes | Decision-makers write their best relationships as something done together ('we', 'our') and their worst as something the vendor does ('they') | L20261205-06 | — | L20261205-06; L20261208-04 | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT15 | emerging (emerging) | direction only | Where what the vendor brings is about the customer — preparation on their business, material written for them, relevant and timely — fewer decision-makers build the business case alone; where it is about the vendor, more do (groups, not people; ecological) | L20261206-08; L20261208-06 | — | L20261206-08; L20261208-06 | 2 supporting outputs, 2 vantages, 3 source questions; statement restated 2026-12-08 (was: 'Where salespeople come prepared on their own products, more decision-makers build the business case alone; where they come prepared on the customer, fewer do (groups, not people; weak)') |
| PT16 | candidate (candidate) | direction only | Decision-makers keep back what a vendor qualifies on: about half have a purchase limit, and most of those will not say what it is | L20261206-03 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT17 | candidate (candidate) | yes | In remembered relationships, the shared vision and the vendor's assurance mark the best; price and the business case mark the worst | L20261206-05; L20261206-06 | — | L20261207-04 | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT18 | candidate (candidate) | yes | The more often decision-makers meet salespeople, the more their firms concentrate spending with strategic providers (groups, not people; direction unknown) | L20261206-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT19 | candidate (candidate) | direction only | What a vendor meets is not who decision-makers are: meetings over-represent those who take many (C-level, Europe-headquartered, weekly contact) and under-represent those who take few (vice presidents, directors, US-headquartered) (model: meetings drawn in proportion to appointments accepted) | L20261207-02 | — | L20261208-03 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT20 | candidate (candidate) | yes | The worst is not the mirror of the best: what wins (knowing the business, solving the problem, continuity) and what loses (putting the sale before the customer, disrespect) are mostly different behaviours | L20261207-04 | L20261210-05 | L20261210-06 | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT21 | candidate (candidate) | yes | Where a vision becomes a plan, decision-makers call every kind of help important but few call any of it very important; the help most often very important is a way to keep proving value (measurement and reporting), the help most often important at all is a model of how the pieces fit | L20261208-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT22 | candidate (candidate) | direction only | A vendor does not have one sales reputation: every vendor named by ten or more decision-makers is named among both the most and the least effective sales teams, and praise is more concentrated on a few names than blame | L20261208-09 | — | — | 1 supporting output(s), 1 vantage(s), 2 source question(s); every supporting output reads the same written answers |
| PT23 | emerging (emerging) | yes | What the salesperson performs ranks last with decision-makers: a compelling conversation is the least given reason for taking a meeting, and a compelling presentation or demo the least given reason for calling a meeting valuable — in nearly every group | L20261208-02; L20261209-01 | — | L20261210-01 | 2 supporting outputs, 2 vantages, 2 source questions; assembled across runs on 2026-12-09 (one cell re-reads L20261208-02) — for Scott's eye |
| PT24 | candidate (candidate) | yes | A referral moves a decision-maker according to where it comes from — a superior's more than a subordinate's, a colleague inside the company more than one outside — except at the top, where C-level decision-makers do not separate superior and subordinate | L20261209-02 | — | L20261209-03; L20261210-02 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT25 | candidate (candidate) | yes | Decision-makers judge the sales team and the person differently: the team by competence and cost (knowledge, expertise vs expensive, slow, pushy), the person by whether they understand the customer's issues or put the sale first | L20261209-04 | L20261210-06 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT26 | candidate (new) | yes | The form of the meeting does not set a vendor apart either way: neither the performance (a compelling demo or conversation) nor its refusal ('a conversation, not a PowerPoint presentation') — what sets a vendor apart is substance: well structured and to the point, about the business problem | L20261210-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT27 | candidate (new) | yes | Teaching cuts both ways: decision-makers recall it as insight and new ideas among their best vendors, and as condescension, not listening and disrespect among their worst | L20261210-05 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT28 | candidate (new) | yes | Decision-makers whose own companies sell to businesses — vendors themselves — answer about vendors almost exactly as everyone else does | L20261210-03 | — | L20261210-07 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT29 | candidate (new) | yes | What a salesperson could show in the sale is what decision-makers most want, and what salespeople least often arrive with: understanding of the business leads what makes a vendor strategic, while preparation on the customer's own business trails preparation on the vendor's own products (two questions, side by side, never compared) | L20261210-04 | — | — | 1 supporting output(s), 1 vantage(s), 2 source question(s) |

## Rule-change proposals (nothing changes until Scott merges a fix/ branch)

- **PT23 limit (for Scott).** L20261210-01 shows the anti-performance item (Q13_1) also ranks last as a differentiator. PT23 stays emerging by the rule; Scott may prefer the broader reading in PT26 (`accept PT26`) or keep PT23 as stated (`accept PT23`).
- **PT23 and PT15 (carried).** Still awaiting `accept` or `reject — <reason>`.
- **Engine gaps (carried).** IS05 (paired, written), CM01 on written codes and CM04 between Q4 and Q7 have no combinations, so P20261210-01 and P20261210-03 cannot run. Proposal: add these formats through a fix/ branch to `scripts/p6_build_inventory.py`.
- **New method candidate (for Scott).** LM12 (Goodman–Kruskal tau with an independence null) is added to `exploration/lab/method_candidates.csv` with testable prerequisites; it stays a candidate until accepted. LM06 was used again unchanged.
- **Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test, a null band or a worst-case bound. Today PT12 and PT15 are still emerging on direction alone.

## Where to look next

- PT26 (the form of the meeting does not differentiate either way) needs a second question: Q14's agenda options run from 'only want to tell me about their products' to 'genuinely interested in partnering' — whether the vendor-centred agenda is a form or a substance complaint could be read in the written accounts (Q23, Q25) by concept.
- PT29 (what can be shown in the sale is wanted and least received) needs a second vantage: Q13_3 'addresses not only their product, but my business problems' (Vision, differentiator) beside Q8_3 (Agree, received) under the same lens — side by side, never subtracted.
- PT27 (teaching cuts both ways) rests on written answers only; the survey's divided teaching items (Q13_4, Q13_5, Q13_8) could be read by level with LM11 consensus to see whether any segment is of one mind on being taught.
- LM12 could be turned on the written codes: does knowing which question a decision-maker answered (best vs worst; team vs person) reduce the error in guessing their SERVQUAL dimension? — within written answers only (R08).

## Proposal only

- **P20261210-01** — Correlation of two measures across groups (carried from P20261209-01) (CM04; Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357). Do the groups that more often act on a superior's referral (Q4_4) also more often take a meeting because of a trusted colleague's referral (Q7_4)? Why not run: not expressible: valid.csv holds CM04 combinations for Q4 against Q8, Q12, Q13, Q18 and Q19, none against Q7 (the engine's CM04 formats exclude several-answer Q7 as the second field). Today L20261210-02 reads Q7_4 along level on its own; the two questions still cannot be set against each other across groups without the engine entry
- **P20261210-02** — Mutual information between two questions (IN03; Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal 27, 379–423). Would knowing what a decision-maker calls strategic (Q1) tell a vendor what they will call a valuable meeting (Q11)? Why not run: rejected by R04: every IN03 cross-question combination in rejected.csv (e.g. IN03:Q11_1+Q14) is rejected because it needs each person's answers to both questions, and the structured source holds group tables only. L20261210-08 compares which groups fall together on the two questions instead — the group-level route the rules allow
- **P20261210-03** — McNemar test of two items (carried from P20261209-02) (IS05; McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12, 153–157). Do the same decision-makers name a different kind of contact for their best and their worst relationship? Why not run: not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); written fields are respondent-level but the engine has no IS05 text combination. Gap: an engine entry for paired tests on written codes (fix/ branch to scripts/p6_build_inventory.py); L20261210-06 reads the same questions by SERVQUAL dimension instead
- **P20261210-04** — Importance–performance analysis (carried from P20261209-03) (MK01; Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79). Would a quadrant of what makes a vendor strategic (Q1) against how often salespeople come prepared (Q8) show where vendors over- and under-deliver? Why not run: not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received. Today L20261210-04 sets Q1 beside Q8 by concept under a lens, without arithmetic — the route the rules allow
- **P20261210-05** — Monetary cost of lost or stalled decisions (carried from P20261209-04) (EC05; Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio). What does a stalled decision cost the decision-maker and the vendor? Why not run: needs_data (valid.csv): R09 — money figures need money data. Would need deal value or cost-of-delay data that this study never collected

## New method candidates (for Scott)

- **LM01** Kendall's W coefficient of concordance — Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill. Status: candidate — not in method_register.csv; for Scott.
- **LM02** Convergence coding across outputs (triangulation protocol) — Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394. Status: candidate — superseded for pattern synthesis by LM04 (2026-12-04): its scored thresholds were withdrawn at Scott's review of the 2026-12-03 run (brief, section 4); kept for the record.
- **LM03** Dictionary-based content analysis — Stone, P. J., Dunphy, D. C., Smith, M. S., & Ogilvie, D. M. (1966). The General Inquirer: A Computer Approach to Content Analysis. MIT Press; Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). The Development and Psychometric Properties of LIWC2015. University of Texas at Austin. Status: candidate — not in method_register.csv; for Scott.
- **LM04** Conceptually ordered meta-matrix across outputs (cross-case display) — Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8. Status: candidate — not in method_register.csv; for Scott; used again unchanged by L20261205-10 (2026-12-05) so pattern status stays comparable across runs; used again unchanged by L20261206-10 (2026-12-06), with a 'tested' column reported beside status, not used for it; used again unchanged by L20261207-09 (2026-12-07); used again unchanged by L20261208-10 (2026-12-08); used again unchanged by L20261209-10 (2026-12-09); used again unchanged by L20261210-10 (2026-12-10).
- **LM05** Pronoun and agency analysis (function-word analysis) — Pennebaker, J. W. (2011). The Secret Life of Pronouns. Bloomsbury; Tausczik, Y. R., & Pennebaker, J. W. (2010). The psychological meaning of words: LIWC and computerized text analysis methods. Journal of Language and Social Psychology 29(1), 24–54; Halliday, M. A. K., & Matthiessen, C. M. I. M. (2014). Halliday's Introduction to Functional Grammar (4th ed.). Routledge. Status: candidate — not in method_register.csv; for Scott.
- **LM06** Cochran–Armitage test for trend in proportions, with Armitage's partition — Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386. Status: candidate — not in method_register.csv; for Scott; used again unchanged by L20261210-02 (2026-12-10).
- **LM07** Size-biased (weighted) distribution — Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Cox, D. R. (1969). Some sampling problems in technology. In N. L. Johnson & H. Smith (Eds.), New Developments in Survey Sampling (pp. 506–527). Wiley; Feld, S. L. (1991). American Journal of Sociology 96(6), 1464–1477. Status: candidate — not in method_register.csv; for Scott.
- **LM08** Formal concept analysis — Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer. Status: candidate — not in method_register.csv; for Scott.
- **LM09** Two-mode (affiliation) network, signed by frame — Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Gini, C. (1912). Variabilità e mutabilità. Bologna. Status: candidate — not in method_register.csv; for Scott.
- **LM10** Weighted distribution with a banded weight and bound sensitivity — Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer. Status: candidate — not in method_register.csv; for Scott.
- **LM11** Ordinal consensus (Tastle–Wierman) with a segmentation null — Tastle, W. J., & Wierman, M. J. (2007). Consensus and dissention: A measure of ordinal dispersion. International Journal of Approximate Reasoning 45(3), 531–545; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall. Status: candidate — not in method_register.csv; for Scott.
- **LM12** Goodman–Kruskal tau (proportional reduction in error) with an independence null — Goodman, L. A., & Kruskal, W. H. (1954). Measures of association for cross classifications. Journal of the American Statistical Association 49(268), 732–764; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §2.4. Status: candidate — not in method_register.csv; for Scott.

## How to accept or reject

Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):

```
accept L20261210-01
reject L20261210-02 — <reason>
verdict L20261210-03: useful|misleading|wrong|duplicate — <reason>
```

Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id (`accept PT26`, `reject PT27 — <reason>`).
