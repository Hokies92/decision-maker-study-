# Analysis lab — 2026-12-09

Daily analysis lab, seventh run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.

**Published page (private until shared):** https://claude.ai/artifact/JpNSxfqBknZ83TaasoT7Lw

## Reading taken (unattended run)

- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.
- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -08 runs (PR #67–#72) are not merged, so the shared files are carried forward from the 2026-12-08 branch (`e46b10c`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).
- **Verdicts.** PR #67–#72 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.
- **Where to look (chosen today).** Questions the lab had read least as a whole — Q11 (the valuable meeting), Q4 (referrals), Q2 (the strategic reward), the Case gate as a map, Q19 beside the written accounts — and two vantages not used before: agreement among decision-makers and inside segments (new method LM11), and the instrument's own clusters (NS02, the one register method the lab had never run).
- **Changes made after seeing results (stated, exploratory).** L20261209-03 was chosen after L20261209-02 showed the level pattern; all 16 tests are corrected together and the result is called exploratory. L20261209-04 first classed words on the key tier only; one word qualified, so the classes are drawn on key-or-indicative words. PT23 is assembled across runs: one supporting cell re-reads the 2026-12-08 output L20261208-02 (its summary is snapshotted in `inputs/`).
- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.
- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; scales from `response_scales.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; the thread graph from `04_analytics_library/outputs/T06/`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.
- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.

## Analyses

| Output | Lane | Method | Operation | Line of demarcation | Result |
|---|---|---|---|---|---|
| L20261209-01 | analytical | DS06 Rank items within one question | inversion; rotation | vendor's measure (the demo) vs decision-maker's problem, in every non-overlapping dimension | All 319: Q11_3 61%; Q11_1 54%; Q11_4 49%; Q11_2 40%; Q11_5 34%; Q11_6 16%. The compelling presentation or demo (Q11_6) is last of six for all 319 and in 39 of 39 groups; at least two of the three problem items are above… |
| L20261209-02 | analytical | DS07 Difference between two items of the same question | mirror; rotation | up vs down the org chart; inside vs outside the company — at every level and in every group | 'Frequently' initiate a meeting, all 319: Q4_4 0.467 vs Q4_3 0.198 (difference +27.0 pts, worst-case SE 5.0 pts); Q4_1 0.282 vs Q4_2 0.138 (difference +14.4 pts, worst-case SE 4.5 pts). Groups: superior above subordinat… |
| L20261209-03 | analytical | IS03 Two-proportion test between groups | translation; rotation | role level (C-level → manager); function (IT vs business) | 0 of 16 between-group differences survive Benjamini–Hochberg (smallest p_BH 0.1082; every expected count >= 5 in 16). 'Frequently' after a subordinate's referral: C-level 0.308; Vice president 0.214; Director 0.179; Man… |
| L20261209-04 | analytical | QL03 Keyness of best vs worst accounts | mirror; rotation | best ↔ worst at two levels of the vendor: the sales team vs the person | Word tokens Q22 799; Q23 533; Q24 638; Q25 538 (Q22 224 answers; Q23 166 answers; Q24 251 answers; Q25 209 answers). Key words (G2 >= 15.13): team 1 (G2 >= 15.13: best 1, worst 0), person 0. Marked words (key or indicat… |
| L20261209-05 | analytical | BY03 Partial pooling across groups | identity; rotation | the vendor's promise taken at its word, along every non-overlapping dimension | All 319: 'Yes, significantly more' 27%; 'Yes' at all 79%. 'Significantly more' — spread beyond sampling in 5 of 9 dimensions, largest along Frequency of contact with salespeople τ 0.132: pooled 0.201–0.461; none along L… |
| L20261209-06 | holistic | LM11 (new) Ordinal consensus (Tastle–Wierman) with a segmentation null | translation; rotation | gates Baseline → Case; the whole vs its usual segments (every non-overlapping dimension) | 47 ordinal items; consensus 0.4843–0.7618. Median by gate: Baseline 0.650 (1 items); Access 0.595 (10 items); Agree 0.720 (9 items); Vision 0.646 (21 items); Case 0.668 (6 items). Lowest: Q13_8 0.484; Q13_5 0.486; Q13_4… |
| L20261209-07 | holistic | CM01 Correspondence analysis | rotation | every non-overlapping dimension at once (correspondence / topology) at Case | Q17 total inertia 0.03847 (null band 0.0390–0.0608, median 0.0496; ratio 0.775); axis 1 (33%): very easy; no capability, need external help; extremely challenging, done before ↔ always challenging; sometimes challenging… |
| L20261209-08 | holistic | NS02 Community detection on threads | translation; inversion | gate sequence vs the instrument's own clusters; the lab's attention vs the design | 37 threads (27 connected, 10 isolated (no instrument link)). Greedy communities equal Phase 4 T06: True. Modularity of the instrument's communities 0.324 (Louvain over 200 seeds: 0.3222 to 0.3240) vs 0.053 for the gate… |
| L20261209-09 | holistic | QL04 Joint display of survey and written results | mirror | structured vs written, concept by concept, at the Case gate | Survey (all 319): Q19_1 secondary; Q19_2 secondary; Q19_3 secondary; Q19_5 secondary; Q19_6 split; very important Q19_1 33%, Q19_2 37%, Q19_3 28%, Q19_5 32%, Q19_6 39%. Written: Q19_1 both sides; Q19_2 no linked code; Q… |
| L20261209-10 | holistic | LM04 Conceptually ordered meta-matrix across outputs (pattern update) | cross-run pattern search | all operations and lines used so far | 25 patterns: 10 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13; PT15; PT23), 14 candidate, 1 withdrawn. Status changes: PT23 new → emerging; PT24 new → candidate; PT25 new → candidate. Emerging on direction on… |

### L20261209-01 — Rank items within one question

**Question.** What makes a meeting valuable to the decision-maker — and where does the vendor's own measure of a good meeting, the compelling presentation or demo, rank in every kind of decision-maker?

- **Method and citation:** DS06 Rank items within one question. Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley
- **Combination and rule check:** `DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7` — valid (valid.csv); items of one question share stem, scale and base (R11), compared within a group only beyond the worst-case SE; groups described side by side, not tested against each other; Q11_7 'Other' listed, not ranked
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L01_ds06_q11_valuable_meeting.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-01_q11_by_group.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-01_q11_ranks.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-01_summary.csv`
- **Operation:** inversion; rotation · **Line of demarcation:** vendor's measure (the demo) vs decision-maker's problem, in every non-overlapping dimension · **Gate:** Agree
- **Scope:** All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM, several answers): Q11_6 'The presentation or demo was compelling.' vs Q11_1 'The meeting helps me think about how to solve a business problem.', Q11_3 'The sales person clearly shows they understand my business issues and can clearly articulate to me how to solve them.', Q11_5 'It's clear that the sales person understands my role and my problems.'
- **Vantage point:** The decision-maker judging whether an hour with a salesperson was worth it
- **Scale:** Share choosing each item; rank within the group; problem items above the demo beyond the worst-case SE
- **Stakes for the customer:** Whether what a vendor rehearses for the meeting is what the decision-maker counts as value
- **Vendor view (INFERRED):** A great demo makes a great meeting (lexicon L12: pitch; demo; presentation)

**Result.** All 319: Q11_3 61%; Q11_1 54%; Q11_4 49%; Q11_2 40%; Q11_5 34%; Q11_6 16%. The compelling presentation or demo (Q11_6) is last of six for all 319 and in 39 of 39 groups; at least two of the three problem items are above it beyond the worst-case SE in 34 groups, all three in 15; the demo is above a problem item in 0. Most chosen item by group: Q11_3 31; Q11_1 7; Q11_4 1. Demo range 0.0741–0.3182 (highest: Manager (Level — IT decision-makers) 0.318). PT11 check: 1 of 2 (Q11_1 0.542 vs Q11_4 0.492 (worst-case SE 0.056) not separated; Q11_3 0.614 vs Q11_4 0.492 (worst-case SE 0.055) separated).

**Reading (INFERRED).** The meeting a vendor rehearses — the compelling demo — is the thing decision-makers least often say makes a meeting valuable, and that holds wherever one stands: every level, function, size, region, industry and contact frequency puts it last. What leads is the salesperson showing they understand the decision-maker's business issues and can say how to solve them. Read from the vendor's side, a good demo is a good meeting; read from the other side, it is the least of it.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-01_q11_ranks.svg`

**Limits.** Valued side only (what would make a meeting valuable), not what meetings deliver; several answers: shares do not add to 100%; groups share people across dimensions

### L20261209-02 — Difference between two items of the same question

**Question.** Which referral makes a decision-maker start a meeting themselves — one from above or one from below, one from inside the company or one from outside — and does that hold from the top of the org chart to the bottom?

- **Method and citation:** DS07 Difference between two items of the same question. Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley
- **Combination and rule check:** `DS07:Q4_3__topbox+Q4_4__topbox; DS07:Q4_3__top2+Q4_4__top2; DS07:Q4_1__topbox+Q4_2__topbox; DS07:Q4_1__top2+Q4_2__top2` — valid (valid.csv); both items of one question share stem, scale and base (R11); difference computed within one group only and called separated only beyond the worst-case SE; groups described side by side, not tested
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L02_ds07_q4_referral_mirror.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-02_q4_mirror.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-02_q4_mirror.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-02_summary.csv`
- **Operation:** mirror; rotation · **Line of demarcation:** up vs down the org chart; inside vs outside the company — at every level and in every group · **Gate:** Access
- **Scope:** All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM): Q4_4 'Referral from a superior' vs Q4_3 'Referral from a subordinate'; Q4_1 'Referral from a colleague in the company' vs Q4_2 'Referral from a colleague outside of the company'
- **Vantage point:** The decision-maker deciding whose word is enough to open their calendar
- **Scale:** Share 'Frequently' and share 'Occasionally or frequently'; difference in points beyond the worst-case SE
- **Stakes for the customer:** Whether the referral a vendor works for is the kind that moves the person it wants to meet
- **Vendor view (INFERRED):** A referral is a referral; get a warm intro (lexicon L07: warm intro; referral)

**Result.** 'Frequently' initiate a meeting, all 319: Q4_4 0.467 vs Q4_3 0.198 (difference +27.0 pts, worst-case SE 5.0 pts); Q4_1 0.282 vs Q4_2 0.138 (difference +14.4 pts, worst-case SE 4.5 pts). Groups: superior above subordinate in 27, never the reverse; inside above outside in 12, never the reverse (of 39). By level (superior vs subordinate): C-level 0.404 vs 0.308 (not separated); Vice president 0.524 vs 0.214 (separated); Director 0.510 vs 0.179 (separated); Manager 0.392 vs 0.149 (separated).

**Reading (INFERRED).** A vendor's 'warm intro' is one word; the decision-maker hears where it came from. A referral that comes down the org chart opens a meeting far more often than one that comes up, and one from inside the company more than one from outside. The exception is the top: C-level decision-makers act on a subordinate's referral about as often as on a superior's — the people below them are their filter, not their audience.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-02_q4_mirror.svg`

**Limits.** Self-reported frequency in general, not of one referral; 'superior' and 'subordinate' change meaning with the decision-maker's level (C-level has few superiors); groups share people

### L20261209-03 — Two-proportion test between groups

**Question.** Turned between groups, does the referral that moves a decision-maker change with their level (C-level vs vice president, director, manager) or with their function (IT vs business)?

- **Method and citation:** IS03 Two-proportion test between groups. Newcombe, R. G. (1998). Interval estimation for the difference between independent proportions. Statistics in Medicine 17, 873–890; Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. JRSS B 57(1), 289–300
- **Combination and rule check:** `IS03:Q4_1; IS03:Q4_2; IS03:Q4_3; IS03:Q4_4` — valid_with_condition (valid.csv): non-overlapping groups only (R06), both n >= 25 (R05); every expected count >= 5 (R15); 16 tests corrected together; chosen after L20261209-02 — exploratory, not confirmatory
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L03_is03_q4_referrals_by_level.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-03_tests.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-03_shares.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-03_q4_by_level.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-03_summary.csv`
- **Operation:** translation; rotation · **Line of demarcation:** role level (C-level → manager); function (IT vs business) · **Gate:** Access
- **Scope:** Level — combined (4 groups) and function (2 groups); all n >= 25
- **Items compared:** Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM): share 'Frequently' for each of the four referral sources
- **Vantage point:** The decision-maker at a given level of the org chart
- **Scale:** Share 'Frequently' (Wilson 95%); difference with Newcombe 95% interval; Benjamini–Hochberg-adjusted p
- **Stakes for the customer:** Whether a vendor should expect a different referral to work for a C-level decision-maker than for a manager
- **Vendor view (INFERRED):** Top-down: get referred from the top and the rest follows (lexicon L07)

**Result.** 0 of 16 between-group differences survive Benjamini–Hochberg (smallest p_BH 0.1082; every expected count >= 5 in 16). 'Frequently' after a subordinate's referral: C-level 0.308; Vice president 0.214; Director 0.179; Manager 0.149; C-level vs manager +15.9 pts (Newcombe 95% +1.3 to +30.8; p_BH 0.1717). After a superior's: C-level 0.404; Vice president 0.524; Director 0.510; Manager 0.392. IT minus business: Q4_1 -7.7 pts (p_BH 0.249); Q4_2 -5.1 pts (p_BH 0.272); Q4_3 -3.3 pts (p_BH 0.531); Q4_4 -8.4 pts (p_BH 0.249).

**Reading (INFERRED).** Turned between groups, the same answers hold no difference that survives correction. What is solid is the order inside every group (L20261209-02); the C-level exception is visible in the shares and its 95% interval excludes zero before correction, but it is not established. An exploratory follow-up, chosen after seeing L20261209-02, and reported as such.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-03_q4_by_level.svg`

**Limits.** Exploratory follow-up chosen after seeing L20261209-02; counts reconstructed from group shares; four levels and two functions only; a null result is not proof of no difference

### L20261209-04 — Keyness of best vs worst accounts

**Question.** Which words mark the best and the worst at the level of the vendor's sales team, which at the level of the one person who carries the relationship — and which hold at both?

- **Method and citation:** QL03 Keyness of best vs worst accounts. Dunning, T. (1993). Accurate methods for the statistics of surprise and coincidence. Computational Linguistics 19(1), 61–74; Hardie, A. (2014). Log ratio: an informal introduction. CASS; Rayson, P., Berridge, D., & Francis, B. (2004). Extending the Cochran rule for the comparison of word frequencies between corpora. JADT
- **Combination and rule check:** `QL03:Q22; QL03:Q23; QL03:Q24; QL03:Q25` — valid (valid.csv); written answers only (R08); vendor names and the questions' own words removed; no role level or stakeholder type on any respondent
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L04_ql03_keyness_team_vs_person.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-04_keyness.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-04_classes.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-04_keyness.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-04_summary.csv`
- **Operation:** mirror; rotation · **Line of demarcation:** best ↔ worst at two levels of the vendor: the sales team vs the person · **Gate:** Relationship (cross-gate)
- **Scope:** Non-empty, codable answers to Q22, Q23, Q24, Q25 (word tokens)
- **Items compared:** Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective and please share your thoughts on why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)
- **Vantage point:** The decision-maker judging the vendor's organisation and, separately, its representative
- **Scale:** Dunning G2 (key >= 15.13, indicative >= 6.63) and log ratio per word, best vs worst, at each level
- **Stakes for the customer:** Whether a vendor that manages its sales team and its account managers by one scorecard is measuring what decision-makers use to tell good from bad at each level
- **Vendor view (INFERRED):** One reputation, one scorecard (lexicon L26: win/loss analysis; L25: account manager)

**Result.** Word tokens Q22 799; Q23 533; Q24 638; Q25 538 (Q22 224 answers; Q23 166 answers; Q24 251 answers; Q25 209 answers). Key words (G2 >= 15.13): team 1 (G2 >= 15.13: best 1, worst 0), person 0. Marked words (key or indicative): team only — expertise (best); good (best); knowledge (best); expensive (worst); hard (worst); poor (worst); pushy (worst); slow (worst); person only — issues (best); understands (best); sale (worst); at both levels — responsive (best); flips 0.

**Reading (INFERRED).** At the level of the sales team, decision-makers separate best from worst by competence and by cost and friction (knowledge, expertise vs expensive, slow, hard, pushy). At the level of the person, by whether they understand the decision-maker's issues or put the sale first. Responsiveness marks the best at both levels. A vendor that runs its team and its account managers on one scorecard measures neither as the decision-maker does. Exploratory: each corpus is small and only one word reaches the key tier.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-04_keyness.svg`

**Limits.** Small corpora (530–800 word tokens per question): only one word reaches the key tier, so classes are drawn on key-or-indicative words — a change made after the first count, stated in the report (exploratory); Q22/Q23 name companies, Q24/Q25 a contact role, which steers the words

### L20261209-05 — Partial pooling across groups

**Question.** Does being a strategic provider earn more of the customer's spending — and once sampling noise is removed, for which kinds of decision-maker does it earn more?

- **Method and citation:** BY03 Partial pooling across groups. Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 5; DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7, 177–188
- **Combination and rule check:** `BY03:Q2` — valid_with_condition (valid.csv): describes groups, not individuals (R07); groups below n = 25 not used (R05)
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L05_by03_q2_strategic_wallet.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-05_q2_pooling.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-05_q2_pooling.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-05_summary.csv`
- **Operation:** identity; rotation · **Line of demarcation:** the vendor's promise taken at its word, along every non-overlapping dimension · **Gate:** Baseline
- **Scope:** 9 non-overlapping dimensions with >= 3 groups of n >= 25
- **Items compared:** Q2 'Does your firm generally spend more money with strategic providers than with other vendors?' (VERBATIM): 'Yes, significantly more' and 'Yes' at all (significantly, moderately or somewhat more)
- **Vantage point:** The decision-maker's firm deciding where its spending goes
- **Scale:** Raw and partially pooled share per group; between-group spread τ (DerSimonian–Laird)
- **Stakes for the customer:** Whether 'become strategic and the wallet follows' is a promise for every customer or for some
- **Vendor view (INFERRED):** Become strategic and you win share of wallet (lexicon L04: share of wallet; account expansion)

**Result.** All 319: 'Yes, significantly more' 27%; 'Yes' at all 79%. 'Significantly more' — spread beyond sampling in 5 of 9 dimensions, largest along Frequency of contact with salespeople τ 0.132: pooled 0.201–0.461; none along Level — IT decision-makers; Level — business decision-makers; Level — combined; Industry — 7 groups. Contact frequency: Between once a month and once a week raw 0.243 → 0.245; Between once a quarter or once a month raw 0.196 → 0.201; Once a week or more often raw 0.500 → 0.461. Pooled range 0.2009–0.4609.

**Reading (INFERRED).** Most decision-makers say their firms spend more with strategic providers, but only about a quarter say 'significantly more' — the vendor's promise holds in direction, not in size. Seniority does not change it at all. The one line where the reward differs is how often the decision-maker meets salespeople: the weekly-contact group says 'significantly more' about twice as often. Groups, not people; which way it runs is not known.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-05_q2_pooling.svg`

**Limits.** Stated tendency of the firm, not measured spending; τ on the share scale with few groups per dimension is rough; groups share people across dimensions

### L20261209-06 — Ordinal consensus (Tastle–Wierman) with a segmentation null

**Question.** Along the gates, on which answers do decision-makers agree with one another — and does splitting them into the usual groups make each group more of one mind?

- **Method and citation:** LM11 (new) Ordinal consensus (Tastle–Wierman) with a segmentation null. Tastle, W. J., & Wierman, M. J. (2007). Consensus and dissention: A measure of ordinal dispersion. International Journal of Approximate Reasoning 45(3), 531–545; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall
- **Combination and rule check:** `LM11 on every ordinal one-answer and grid item asked of all 319 (method candidate; the items' DS01/IN01 combinations are in valid.csv)` — method candidate (not in the engine), prerequisites checked: ordered scale, non-substantive options dropped; consensus compared within one item only, never differenced across items (R01); groups one non-overlapping dimension at a time (R06), n >= 25 (R05); group-level (R07)
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L06_lm11_ordinal_consensus.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-06_consensus_by_item.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-06_segmentation_gain.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-06_consensus.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-06_summary.csv`
- **Operation:** translation; rotation · **Line of demarcation:** gates Baseline → Case; the whole vs its usual segments (every non-overlapping dimension) · **Gate:** Baseline → Case
- **Scope:** 47 ordinal items × all 319; 517 item × dimension pairs (groups n >= 25)
- **Items compared:** Every ordinal item asked of all 319: Q2, Q3_1–6, Q4_1–4, Q8_1–7, Q9, Q10, Q12_1–9, Q13_1–9, Q14, Q16, Q17, Q18, Q19_1–3, Q19_5–6
- **Vantage point:** The vendor planning for 'the customer' as one persona
- **Scale:** Consensus 0–1 with a 95% bootstrap interval; segmentation gain against a null band
- **Stakes for the customer:** Whether one message, one persona or one segment can speak to decision-makers who do not agree with one another
- **Vendor view (INFERRED):** Know your persona; segment and target (lexicon L01: ideal customer profile; persona)

**Result.** 47 ordinal items; consensus 0.4843–0.7618. Median by gate: Baseline 0.650 (1 items); Access 0.595 (10 items); Agree 0.720 (9 items); Vision 0.646 (21 items); Case 0.668 (6 items). Lowest: Q13_8 0.484; Q13_5 0.486; Q13_4 0.491; Q3_6 0.513; Q13_9 0.518. Highest: Q8_5 0.762; Q10 0.755; Q9 0.745; Q16 0.726; Q8_4 0.724. Splitting by the usual lines makes groups more of one mind than sampling alone in 5 of 517 item × line pairs (≈12.9 by chance); median gain +0.0025. Pairs: .

**Reading (INFERRED).** Decision-makers agree most about what meetings are like (preparation, follow-on, value — mostly 'occasionally') and least about whether being taught or given new insight matters: the Q13 teaching items are the most divided answers in the instrument. And splitting them by level, function, size, revenue, region, industry, contact or B2B/B2C does not make any group more of one mind than a random group of the same size — fewer such pairs than chance would give. The disagreement sits inside every segment, not between segments; a persona drawn on those lines speaks to the average of a divided group.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-06_consensus.svg`

**Limits.** Consensus treats category ranks as equally spaced; it reads agreement in answers, not agreement in reasons; the null redraws groups independently although the dimensions share people (approximate)

### L20261209-07 — Correspondence analysis

**Question.** Seen as a map, along which axis do the published groups separate when they describe building the business case — and is there more spread than sampling alone would draw?

- **Method and citation:** CM01 Correspondence analysis. Greenacre, M. (2007). Correspondence Analysis in Practice (2nd ed.). Chapman & Hall/CRC
- **Combination and rule check:** `CM01:Q17; CM01:Q18` — valid_with_condition (valid.csv): describes groups, not individuals (R07); groups below n = 25 not used (R05); one question per map, never one table across questions (R01)
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L07_cm01_case_maps.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-07_rows.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-07_columns.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-07_inertia.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-07_case_maps.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-07_summary.csv`
- **Operation:** rotation · **Line of demarcation:** every non-overlapping dimension at once (correspondence / topology) at Case · **Gate:** Case
- **Scope:** 39 usable groups (n >= 25) of 11 non-overlapping dimensions × substantive options
- **Items compared:** Q17 'Which of the following best describes the process of developing a business case to justify investment for you/your organization?'; Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials helps you develop convincing reasons to invest?' (VERBATIM)
- **Vantage point:** The decision-maker building the case to invest
- **Scale:** Symmetric CA map; inertia per axis; total inertia against a null band (groups redrawn from all 319)
- **Stakes for the customer:** Whether the business-case experience is shaped by who the decision-maker is, or is shared
- **Vendor view (INFERRED):** Tailor the ROI story to the persona (lexicon L20: business case; ROI calculator; value engineering)

**Result.** Q17 total inertia 0.03847 (null band 0.0390–0.0608, median 0.0496; ratio 0.775); axis 1 (33%): very easy; no capability, need external help; extremely challenging, done before ↔ always challenging; sometimes challenging. Q18 total inertia 0.05574 (null band 0.0389–0.0613, median 0.0489; ratio 1.14); axis 1 (44%): simple task; identify, not quantify — mostly ourselves ↔ quantify, significant customisation; quantify, limited customisation; limited materials — all ourselves; groups at the first pole: C-level (Level — combined); C-level (Level — IT decision-makers); Exclusively consumers (Company's own customers (B2B/B2C)).

**Reading (INFERRED).** At the Case gate the published groups spread no more than sampling would draw — on the process (Q17) even less. The maps have shape (the extremes of difficulty against the middle; 'simple task' against the quantify options, with the C-level groups nearest 'simple task'), but the shape is within noise. Building the case is a shared experience, whoever the decision-maker is.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-07_case_maps.svg`

**Limits.** Groups of different dimensions share respondents (the null band is approximate); counts reconstructed from shares; Don't know and Other dropped

### L20261209-08 — Community detection on threads

**Question.** Which questions belong together by the instrument's own links, how far is that from the gate sequence, how stable is it — and which of those clusters has the lab looked at least?

- **Method and citation:** NS02 Community detection on threads. Newman, M. E. J. (2018). Networks (2nd ed.). Oxford University Press; Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast unfolding of communities in large networks. J. Stat. Mech. P10008; Danon, L., Díaz-Guilera, A., Duch, J., & Arenas, A. (2005). Comparing community structure identification. J. Stat. Mech. P09008
- **Combination and rule check:** `NS02:THREAD-GRAPH` — valid (valid.csv); links defined by the instrument; no survey numbers
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L08_ns02_thread_communities.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-08_threads.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-08_cores.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-08_communities.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-08_summary.csv`
- **Operation:** translation; inversion · **Line of demarcation:** gate sequence vs the instrument's own clusters; the lab's attention vs the design · **Gate:** All gates
- **Scope:** 37 threads (25 questions + 12 screener threads) of the questions-only thread graph; every lab catalogue 2026-12-03 to today
- **Items compared:** 04_analytics_library/outputs/T06/thread_network_questions.graphml (instrument links); each run's analyses.csv (lab coverage)
- **Vantage point:** The instrument's designer, and the lab looking at its own attention
- **Scale:** Communities and stable cores; modularity; NMI with the gates; focused lab outputs per core
- **Stakes for the customer:** Whether reading the decision-maker's path gate by gate splits apart what the instrument asks together
- **Vendor view (INFERRED):** The funnel is a sequence of stages, worked one at a time (lexicon L23: stalled; no decision; closed-lost)

**Result.** 37 threads (27 connected, 10 isolated (no instrument link)). Greedy communities equal Phase 4 T06: True. Modularity of the instrument's communities 0.324 (Louvain over 200 seeds: 0.3222 to 0.3240) vs 0.053 for the gate sequence; NMI with the gates 0.5499 (stable cores). Stable cores: core 1: Q01; Q07; Q12; Q13; Q14; Q15; Q17; Q18; Q19; Q20; Q21; Q22; Q23; Q24; Q25 | core 2: Q03; Q04; Q08; Q09; Q10; Q11; Q16 | core 3: S01; S02; S03; S06. Lab attention: core 1 (15 threads) 73 focused; core 2 (7 threads) 15 focused; least examined core 2 (Q03; Q04; Q08; Q09; Q10; Q11; Q16: 2.14 focused outputs per question).

**Reading (INFERRED).** The instrument ties its questions together in two large clusters that both cut across the gates: how a vendor gets in and what the meeting is worth (contact, referrals, preparation, meeting value, choosing the vision vendor — Access to Vision), and what the vendor brings and how the case is made (what makes a vendor strategic, material, the agenda, stalls, the case, the plan, and the written accounts — Baseline to Case). Walking the gates one at a time splits both. The lab has looked at the second cluster more than twice as often per question; today's first three analyses sit in the first.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-08_communities.svg`

**Limits.** Links are those the instrument defines (routing, shared concepts), not statistical association; coverage counting is a stated rule (INFERRED); greedy communities are Phase 4 T06 recomputed

### L20261209-09 — Joint display of survey and written results

**Question.** Does the plan-stage help decision-makers call important (Q19) appear in the relationships they remember — and on which side, best or worst?

- **Method and citation:** QL04 Joint display of survey and written results. Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Achieving integration in mixed methods designs. Health Services Research 48(6pt2), 2134–2156; Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394
- **Combination and rule check:** `QL04:CODE:behaviour+Q19_1__top2; +Q19_2__top2; +Q19_3__top2; +Q19_5__top2; +Q19_6__top2` — valid_with_condition (valid.csv): R12 interpretation only — states no quantity of its own; joined by concept only, never by respondent (R04); two panels, never one axis (R08, R01)
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L09_ql04_joint_display_q19.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-09_joint_display.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-09_joint_display.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-09_summary.csv`
- **Operation:** mirror · **Line of demarcation:** structured vs written, concept by concept, at the Case gate · **Gate:** Case
- **Scope:** All 319 (survey); decision-makers with a codable written answer (best, worst; Q21 as colour)
- **Items compared:** Q19 'How important are the following attributes for shaping a vision into a clear program plan?' items 1, 2, 3, 5, 6 ↔ Phase 5 behaviour codes linked by concept (INFERRED)
- **Vantage point:** The decision-maker turning a vision into a plan, and later remembering the relationship
- **Scale:** Survey: very vs somewhat important beyond the worst-case SE; written: satisfier / dissatisfier / both / rare; convergence agree / expand / disagree / silent
- **Stakes for the customer:** Whether the plan-stage deliverables a vendor offers are what decision-makers remember a relationship by
- **Vendor view (INFERRED):** Hand over a framework, a process map, a skills plan and a schematic (lexicon L15: vision selling; L19: implementation handoff)

**Result.** Survey (all 319): Q19_1 secondary; Q19_2 secondary; Q19_3 secondary; Q19_5 secondary; Q19_6 split; very important Q19_1 33%, Q19_2 37%, Q19_3 28%, Q19_5 32%, Q19_6 39%. Written: Q19_1 both sides; Q19_2 no linked code; Q19_3 satisfier; Q19_5 satisfier; Q19_6 both sides (best / worst: Q19_1 14% / 7%, Q19_3 12% / 4%, Q19_5 17% / 5%, Q19_6 12% / 10%). Convergence: expand 3; disagree 1; no counterpart 1. Bases: best 160; worst 138; Q21 289.

**Reading (INFERRED).** The survey calls the plan-stage help 'somewhat' important, yet it shows up in the relationships decision-makers remember: product and technical expertise and the vendor bringing the right people are named in the best accounts more than in the worst, and the big picture on both sides. The survey's 'somewhat' understates what is remembered when it is present. Proving value (measurement, keeping promises) sits on both sides — named when it happened and when it did not. Concept links are loose and INFERRED.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-09_joint_display.svg`

**Limits.** Concept links are a judgement (INFERRED) and loose for Q19_1, Q19_3 and Q19_5; Q19_2 has no code; one coder; written frames pool two questions each

### L20261209-10 — Conceptually ordered meta-matrix across outputs (pattern update)

**Question.** Which readings now recur from another vantage point, on other questions — and which met a contrast today?

- **Method and citation:** LM04 Conceptually ordered meta-matrix across outputs (pattern update). Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8
- **Combination and rule check:** `LM04 over all committed lab outputs (method candidate)` — method candidate, unchanged since 2026-12-04; states no quantity of its own (R12); status rule fixed in advance; same-answer cells count as robustness only; written beside structured is colour and never counts
- **Data:** script `exploration/lab/runs/2026-12-09/scripts/L10_lm04_pattern_update.py`; outputs `exploration/lab/runs/2026-12-09/outputs/L20261209-10_meta_matrix.csv`, `exploration/lab/runs/2026-12-09/outputs/L20261209-10_meta_matrix.svg`, `exploration/lab/runs/2026-12-09/outputs/L20261209-10_summary.csv`
- **Operation:** cross-run pattern search · **Line of demarcation:** all operations and lines used so far · **Gate:** All gates
- **Scope:** Every pattern × every lab output so far (seven runs) and the earlier step outputs
- **Items compared:** Every evidence cell, earlier and new (outputs/L20261209-10_meta_matrix.csv)
- **Vantage point:** The lab looking at its own readings
- **Scale:** Roles per cell; status emerging / candidate / withdrawn
- **Stakes for the customer:** Whether a reading that looks true from one side holds from another
- **Vendor view (INFERRED):** One study, one conclusion

**Result.** 25 patterns: 10 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13; PT15; PT23), 14 candidate, 1 withdrawn. Status changes: PT23 new → emerging; PT24 new → candidate; PT25 new → candidate. Emerging on direction only: PT12; PT15. Today's cells: 16 (ROBUSTNESS 6; CONTRASTS 4; SUPPORTS 4; MIRROR 1; COLOUR 1) on 11 patterns; all cells: 131 (ROBUSTNESS 48; SUPPORTS 47; CONTRASTS 22; COLOUR 8; MIRROR 5; WITHDRAWN 1).

**Reading (INFERRED).** One new pattern emerges at once because it was found from two questions: what the salesperson performs — the compelling conversation (Q7, 2026-12-08) and the compelling demo (Q11, today) — ranks last with decision-makers, in nearly every group. It is assembled across runs and needs Scott's eye. Two new candidates: referral direction (PT24) and team-vs-person judgement (PT25). PT02 (a shared experience beyond Access) gains two robustness views and one limit (no group difference at Access on referrals); PT11 meets two contrasts — the teaching items it calls table stakes are the most divided answers in the study.

**Visual:** `exploration/lab/runs/2026-12-09/outputs/L20261209-10_meta_matrix.svg`

**Limits.** Role assignment is a judgement written next to each cell (INFERRED)

## Patterns

Method LM04 (meta-matrix; `outputs/L20261209-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. Statements are INFERRED.

| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |
|---|---|---|---|---|---|---|---|
| PT01 | emerging (emerging) | yes | What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business | S10 DS07; S10 IN01 | — | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT02 | emerging (emerging) | yes | From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography | S10 IS04; V01 (12-03 review); L20261204-05; L20261204-08; L20261204-09; L20261205-01 | L20261209-06; L20261209-07 | L20261204-01; L20261207-08; L20261209-03 | 6 supporting outputs, 6 vantages, 9 source questions |
| PT03 | emerging (emerging) | yes | Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves | L20261203-02; S10 EC03; L20261207-03 | — | L20261207-03 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT04 | emerging (emerging) | yes | A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are | L20261203-04; S10 EC03; L20261204-05 | — | P5 attribution | 3 supporting outputs, 3 vantages, 2 source questions |
| PT05 | candidate (candidate) | yes | Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established) | L20261203-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT06 | withdrawn (withdrawn) | direction only | Praise is plural, blame is singular (withdrawn: explained by answer length) | — | — | — | founding claim withdrawn at the 2026-12-03 review |
| PT07 | emerging (emerging) | yes | Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher | V01 (12-03 review); L20261204-01; L20261204-08; L20261207-08 | — | L20261204-01; L20261207-08 | 4 supporting outputs, 4 vantages, 12 source questions |
| PT08 | candidate (candidate) | yes | Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct | L20261204-06; L20261204-07 | — | L20261208-04; L20261208-08 | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT09 | candidate (candidate) | direction only | The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write | L20261204-07; P5 lexicon pass 2 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT10 | emerging (emerging) | yes | C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff | L20261204-09; L20261204-08; L20261206-01 | — | L20261204-08; L20261206-01; L20261208-03 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT11 | candidate (candidate) | yes | Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart | L20261204-04 | — | L20261209-01; L20261209-06 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT12 | emerging (emerging) | direction only | Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it | L20261204-02; L20261204-03 | L20261209-06 | — | 2 supporting outputs, 2 vantages, 6 source questions |
| PT13 | emerging (emerging) | yes | Vice presidents are the least-seen level: their requests are screened out about as often as C-level decision-makers', but they accept the fewest appointments | L20261205-03; L20261206-01; L20261206-02 | — | L20261206-01 | 3 supporting outputs, 3 vantages, 4 source questions |
| PT14 | candidate (candidate) | yes | Decision-makers write their best relationships as something done together ('we', 'our') and their worst as something the vendor does ('they') | L20261205-06 | — | L20261205-06; L20261208-04 | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT15 | emerging (emerging) | direction only | Where what the vendor brings is about the customer — preparation on their business, material written for them, relevant and timely — fewer decision-makers build the business case alone; where it is about the vendor, more do (groups, not people; ecological) | L20261206-08; L20261208-06 | — | L20261206-08; L20261208-06 | 2 supporting outputs, 2 vantages, 3 source questions; statement restated 2026-12-08 (was: 'Where salespeople come prepared on their own products, more decision-makers build the business case alone; where they come prepared on the customer, fewer do (groups, not people; weak)') |
| PT16 | candidate (candidate) | direction only | Decision-makers keep back what a vendor qualifies on: about half have a purchase limit, and most of those will not say what it is | L20261206-03 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT17 | candidate (candidate) | yes | In remembered relationships, the shared vision and the vendor's assurance mark the best; price and the business case mark the worst | L20261206-05; L20261206-06 | L20261209-04 | L20261207-04 | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT18 | candidate (candidate) | yes | The more often decision-makers meet salespeople, the more their firms concentrate spending with strategic providers (groups, not people; direction unknown) | L20261206-04 | L20261209-05 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT19 | candidate (candidate) | direction only | What a vendor meets is not who decision-makers are: meetings over-represent those who take many (C-level, Europe-headquartered, weekly contact) and under-represent those who take few (vice presidents, directors, US-headquartered) (model: meetings drawn in proportion to appointments accepted) | L20261207-02 | — | L20261208-03 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT20 | candidate (candidate) | yes | The worst is not the mirror of the best: what wins (knowing the business, solving the problem, continuity) and what loses (putting the sale before the customer, disrespect) are mostly different behaviours | L20261207-04 | L20261209-04 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT21 | candidate (candidate) | yes | Where a vision becomes a plan, decision-makers call every kind of help important but few call any of it very important; the help most often very important is a way to keep proving value (measurement and reporting), the help most often important at all is a model of how the pieces fit | L20261208-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT22 | candidate (candidate) | direction only | A vendor does not have one sales reputation: every vendor named by ten or more decision-makers is named among both the most and the least effective sales teams, and praise is more concentrated on a few names than blame | L20261208-09 | — | — | 1 supporting output(s), 1 vantage(s), 2 source question(s); every supporting output reads the same written answers |
| PT23 | emerging (new) | yes | What the salesperson performs ranks last with decision-makers: a compelling conversation is the least given reason for taking a meeting, and a compelling presentation or demo the least given reason for calling a meeting valuable — in nearly every group | L20261208-02; L20261209-01 | — | — | 2 supporting outputs, 2 vantages, 2 source questions; assembled across runs today (one cell re-reads L20261208-02) — for Scott's eye |
| PT24 | candidate (new) | yes | A referral moves a decision-maker according to where it comes from — a superior's more than a subordinate's, a colleague inside the company more than one outside — except at the top, where C-level decision-makers do not separate superior and subordinate | L20261209-02 | — | L20261209-03 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT25 | candidate (new) | direction only | Decision-makers judge the sales team and the person differently: the team by competence and cost (knowledge, expertise vs expensive, slow, pushy), the person by whether they understand the customer's issues or put the sale first | L20261209-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |

## Rule-change proposals (nothing changes until Scott merges a fix/ branch)

- **PT23 (for Scott).** Emerging today from two questions, one read on 2026-12-08 and one today. `accept PT23` keeps it; `reject PT23 — <reason>` returns it to candidate at the next run.
- **PT15 restated (carried from 2026-12-08).** Still awaiting `accept PT15` or `reject PT15 — <reason>`.
- **Engine gaps (carried and new).** IS05 (paired), CM01 on written codes and CM04 between Q4 and Q7 have no combinations, so P20261209-01 and P20261209-02 cannot run. Proposal: add these formats through a fix/ branch to `scripts/p6_build_inventory.py`.
- **New method candidate (for Scott).** LM11 (ordinal consensus with a segmentation null) is added to `exploration/lab/method_candidates.csv` with testable prerequisites; it stays a candidate until accepted.
- **Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test or a worst-case bound. Today PT12 and PT15 are emerging on direction alone.

## Where to look next

- The design cluster the lab has read least (Q3, Q4, Q8–Q11, Q16; L20261209-08): a joint display of Q11 (what makes a meeting valuable) beside Q8 (how salespeople come prepared) by concept, never subtracted, would set valued and received side by side at Agree.
- PT23: a third question where the salesperson's performance sits beside the decision-maker's need — Q13_1 'Is structured as a conversation, not a PowerPoint presentation' (table stakes vs differentiator) — would test it from the Vision gate.
- PT24: the C-level exception needs a vantage that does not rest on Q4 alone — Q7_4 (a meeting made through a referral from a trusted colleague) by level (P20261209-01 asks for the engine entry).
- LM11: the most divided answers (Q13 teaching items) could be read against the written accounts that name 'being taught' as condescension (lexicon L28) — by concept only.

## Proposal only

- **P20261209-01** — Correlation of two measures across groups (CM04; Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357). Do the groups that more often act on a superior's referral (Q4_4) also more often say a meeting came through a referral from a trusted colleague (Q7_4)? Why not run: not expressible: valid.csv holds CM04 combinations for Q4 against Q8, Q12, Q13, Q18 and Q19, none against Q7 (the engine's CM04 formats exclude several-answer Q7 as the second field). Would read Q4 (initiating) beside Q7 (accepting) across groups — the referral seen from two questions
- **P20261209-02** — McNemar test of two items (carried from P20261208-01) (IS05; McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12, 153–157). Do the same decision-makers name a different kind of contact for their best and their worst relationship? Why not run: not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); written fields are respondent-level but the engine has no IS05 text combination. Gap: an engine entry for paired tests on written codes (fix/ branch to scripts/p6_build_inventory.py); L20261209-04 reads the same two questions by words instead
- **P20261209-03** — Importance–performance analysis (carried from P20261208-03) (MK01; Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79). Would a quadrant of plan-stage help called important (Q19) against how well vendor material serves the case (Q18) show where vendors over- and under-deliver at Case? Why not run: not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received. Today L20261209-09 sets Q19 (valued) beside written accounts by concept instead — the route the rules allow
- **P20261209-04** — Monetary cost of lost or stalled decisions (carried from P20261208-04) (EC05; Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio). What does a stalled decision cost the decision-maker and the vendor? Why not run: needs_data (valid.csv): R09 — money figures need money data. Would need deal value or cost-of-delay data that this study never collected

## New method candidates (for Scott)

- **LM01** Kendall's W coefficient of concordance — Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill. Status: candidate — not in method_register.csv; for Scott.
- **LM02** Convergence coding across outputs (triangulation protocol) — Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394. Status: candidate — superseded for pattern synthesis by LM04 (2026-12-04): its scored thresholds were withdrawn at Scott's review of the 2026-12-03 run (brief, section 4); kept for the record.
- **LM03** Dictionary-based content analysis — Stone, P. J., Dunphy, D. C., Smith, M. S., & Ogilvie, D. M. (1966). The General Inquirer: A Computer Approach to Content Analysis. MIT Press; Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). The Development and Psychometric Properties of LIWC2015. University of Texas at Austin. Status: candidate — not in method_register.csv; for Scott.
- **LM04** Conceptually ordered meta-matrix across outputs (cross-case display) — Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8. Status: candidate — not in method_register.csv; for Scott; used again unchanged by L20261205-10 (2026-12-05) so pattern status stays comparable across runs; used again unchanged by L20261206-10 (2026-12-06), with a 'tested' column reported beside status, not used for it; used again unchanged by L20261207-09 (2026-12-07); used again unchanged by L20261208-10 (2026-12-08); used again unchanged by L20261209-10 (2026-12-09).
- **LM05** Pronoun and agency analysis (function-word analysis) — Pennebaker, J. W. (2011). The Secret Life of Pronouns. Bloomsbury; Tausczik, Y. R., & Pennebaker, J. W. (2010). The psychological meaning of words: LIWC and computerized text analysis methods. Journal of Language and Social Psychology 29(1), 24–54; Halliday, M. A. K., & Matthiessen, C. M. I. M. (2014). Halliday's Introduction to Functional Grammar (4th ed.). Routledge. Status: candidate — not in method_register.csv; for Scott.
- **LM06** Cochran–Armitage test for trend in proportions, with Armitage's partition — Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386. Status: candidate — not in method_register.csv; for Scott.
- **LM07** Size-biased (weighted) distribution — Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Cox, D. R. (1969). Some sampling problems in technology. In N. L. Johnson & H. Smith (Eds.), New Developments in Survey Sampling (pp. 506–527). Wiley; Feld, S. L. (1991). American Journal of Sociology 96(6), 1464–1477. Status: candidate — not in method_register.csv; for Scott.
- **LM08** Formal concept analysis — Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer. Status: candidate — not in method_register.csv; for Scott.
- **LM09** Two-mode (affiliation) network, signed by frame — Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Gini, C. (1912). Variabilità e mutabilità. Bologna. Status: candidate — not in method_register.csv; for Scott.
- **LM10** Weighted distribution with a banded weight and bound sensitivity — Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer. Status: candidate — not in method_register.csv; for Scott.
- **LM11** Ordinal consensus (Tastle–Wierman) with a segmentation null — Tastle, W. J., & Wierman, M. J. (2007). Consensus and dissention: A measure of ordinal dispersion. International Journal of Approximate Reasoning 45(3), 531–545; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall. Status: candidate — not in method_register.csv; for Scott.

## How to accept or reject

Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):

```
accept L20261209-01
reject L20261209-02 — <reason>
verdict L20261209-03: useful|misleading|wrong|duplicate — <reason>
```

Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id (`accept PT23`, `reject PT24 — <reason>`).
