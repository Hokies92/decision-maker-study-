# Analysis lab — 2026-12-06

Daily analysis lab, fourth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.

**Published page (private until shared):** https://claude.ai/artifact/21iF73gbAWY4CA834LAEFE

## Reading taken (unattended run)

- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.
- **Base.** Cut from `main` (`184f203`). The 2026-12-03, -04 and -05 runs (PR #67, #68, #69) are not merged, so the shared files are carried forward from the 2026-12-05 branch (`89747ef`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`). One column of `patterns.csv` is renamed: `status_2026_12_04` (which held the previous run's status) is now `status_previous`; a new column `tested_INFERRED` is added.
- **Verdicts.** PR #67, #68 and #69 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.
- **Where to look (from L20261205-09).** Today starts where the lab had not looked: Q16 (choosing a vendor), Q10 (follow-on meetings), Q2 (spend with strategic providers), Q20 (purchase authority); and it seeks second sources for PT13 and a test behind it.
- **Standards carried from Scott's review of 2026-12-03** (brief, section 4): differences between two items of one question, or between two frames written by the same people, count only beyond the worst-case standard error; no comparison of 'valued' with 'received' across different questions (so MK01 and the CM04 valued-vs-received pairs are proposal only); written-answer rates normalised; pattern status by the rule fixed in advance, unchanged.
- **Methods.** Ten methods, all different from each other; nine are new to the lab (eight from `method_register.csv`, one new candidate, LM06). LM04 (pattern meta-matrix) is used again, unchanged, so status stays comparable.
- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers' codes from `05_open_ended/codes.csv`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.
- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.

## Analyses

| Output | Lane | Method | Operation | Line of demarcation | Result |
|---|---|---|---|---|---|
| L20261206-01 | analytical | DS01 Distribution of answer shares | translation; rotation | first meeting → follow-on (inside Agree); role level; function | Q10, all respondents: 'Frequently' 12% (Wilson 0.0853–0.1558), 'Occasionally' 65%, 'Never' or 'Rarely' 24%. Beside it, Q9 (meetings valuable): 'Frequently' 16%, 'Occasionally' 61%. By level, 'Frequently': C-level 19%, V… |
| L20261206-02 | analytical | BY01 Posterior for a share (beta-binomial) | identity; rotation | the vendor's 'vision selling' taken at its word; every non-overlapping dimension | 'Frequently' choose the vendor who turned the vision into a path to value: posterior 26% (95% CrI 0.2093–0.3045); 'Occasionally' 59%; 'Never' or 'Rarely' 16%. P('Frequently' >= 50%) = 0 (no draw of 200,000); P('Frequent… |
| L20261206-03 | analytical | EC01 Information asymmetry | inversion | what the vendor qualifies on vs what the decision-maker discloses; rotation by level and function | No purchase limit 45%; a limit and willing to share it 7%; a limit and not willing to share it 43%; don't know 4%. Of those with a limit, 86% will not say what it is. By level — no limit: C-level 63%, Vice president 55%… |
| L20261206-04 | analytical | EC04 Signalling | inversion | share of wallet read from the decision-maker's side; what a vendor can say about itself vs what only the customer can confirm; rotation by contact frequency | Q2: 79% spend more with strategic providers (57% significantly or moderately more, Wilson 0.5158–0.6238 (IS01)); about the same 17%; less 4%. Significantly or moderately more, by contact frequency: Between once a quarte… |
| L20261206-05 | analytical | QL02 Critical incident technique | translation; mirror | gates of remembered incidents; best vs worst; abstract (Q21) vs remembered (Q22–Q25) | Share of coded answers by gate — relationship: Q21 13%, best 56%, worst 54%; Agree: 25%, 16%, 21%; Vision: 17%, 9%, 1%; Case: 16%, 2%, 8% (differentiator 289; best 227; worst 193 coded answers). Best vs worst separated:… |
| L20261206-06 | analytical | MK03 SERVQUAL dimensions | inversion; mirror | vendor tangibles vs the service dimensions decision-makers write about; best vs worst; abstract vs remembered | Share of coded answers carrying each dimension (Q21 / best / worst): empathy 46% / 51% / 59%; assurance 32% / 36% / 22%; responsiveness 10% / 24% / 17%; tangibles 3% / 1% / 3%. Best vs worst separated: Assurance +13.4 p… |
| L20261206-07 | holistic | LM06 (new) Cochran–Armitage test for trend along ordered lines | translation | ordered cohort lines (level, employees, revenue, contact frequency, own customers B2C → B2B) across every gate | 378 of 495 cells reported (R15). Steady trend after BH: 7; departure from a straight line: 2. By line: Level (manager → C-level): 2 trend, 2 depart of 77; Employees (small → large): 1 trend, 0 depart of 88; Revenue (low… |
| L20261206-08 | holistic | CM04 Correlation of two measures across groups | translation | Agree → Case across groups (ecological) | Spearman across 39 groups (Q8 'Frequently' × built most or all of the case themselves, range 0.2037 to 0.4643): Q8_1 +0.59; Q8_2 -0.27; Q8_3 -0.17; Q8_4 -0.22; Q8_5 -0.08; Q8_6 -0.38; Q8_7 -0.03. Own products (Q8_1): 0.… |
| L20261206-09 | holistic | IN01 Entropy of the answer distribution | translation; identity | typical answer along the gates Baseline → Case | 50 questions. A majority answer exists on 26; on the Never–Frequently scale the most common answer is 'Occasionally' on 14 of 20 (otherwise: Q3_1 Frequently 0.39; Q3_3 Frequently 0.53; Q3_4 Never 0.36; Q3_5 Never 0.60;… |
| L20261206-10 | holistic | LM04 Conceptually ordered meta-matrix across outputs | cross-run pattern search | all lines used so far | 18 patterns: 8 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13), 9 candidate (PT05; PT08; PT09; PT11; PT14; PT15; PT16; PT17; PT18), 1 withdrawn. Status changes: PT13 candidate → emerging; PT15 new → candidate;… |

### L20261206-01 — Distribution of answer shares

**Question.** After the first meeting, how often do decision-makers accept the next one — and does the level the lab found least seen (vice presidents, PT13) also give the fewest follow-on meetings?

- **Method and citation:** DS01 Distribution of answer shares. Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley
- **Combination and rule check:** `DS01:Q10; DS01:Q9; IS01:Q10` — valid (valid.csv); one Wilson interval for all respondents (IS01); level (combined) and function lines do not overlap within themselves (R06); every group n >= 42 (R05); Q9 beside Q10, never subtracted (R01); no test here — the 2026-12-04 corrected tests are read from the snapshot
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L01_ds01_q10_follow_on.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-01_q10_distribution.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-01_q10_follow_on.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-01_summary.csv`
- **Operation:** translation; rotation · **Line of demarcation:** first meeting → follow-on (inside Agree); role level; function · **Gate:** Agree
- **Scope:** All 319; level (combined): C-level 52, vice president 42, director 151, manager 74; function: IT 160, business 159
- **Items compared:** Q10 'Only thinking about your initial meeting with a vendor sales person, in general how often do you accept follow-on meetings?'; beside it Q9 'How often would you say that your meetings with sales people are valuable and live up to your expectations of the meeting?' (VERBATIM)
- **Vantage point:** The decision-maker deciding whether there is a second meeting
- **Scale:** Share answering each option (Never, Rarely, Occasionally, Frequently)
- **Stakes for the customer:** Whether the vendor's 'next step' is something the decision-maker grants routinely or rarely
- **Vendor view (INFERRED):** A good discovery call earns the next meeting (lexicon L10: discovery call; first call)

**Result.** Q10, all respondents: 'Frequently' 12% (Wilson 0.0853–0.1558), 'Occasionally' 65%, 'Never' or 'Rarely' 24%. Beside it, Q9 (meetings valuable): 'Frequently' 16%, 'Occasionally' 61%. By level, 'Frequently': C-level 19%, Vice president 5%, Director 9%, Manager 16%; vice presidents are also highest on 'Never or Rarely' (29%). Function, 'Frequently': ITDM 12%, BDM 11%. The 2026-12-04 corrected tests: level no difference found (p_bh 0.839651); 0 of 11 lines differ.

**Reading (INFERRED).** A second meeting is something decision-makers grant 'occasionally'. The vendor's funnel treats the first meeting as the start of a sequence; for most decision-makers it is a meeting that sometimes continues. Q9 beside it has the same shape — consistent with the follow-on being earned by the first meeting's value, which the data cannot show (two questions, R01). Vice presidents point the same way as PT13 — the fewest frequent follow-ons — but the corrected test finds no level difference on Q10, so this is direction only.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-01_q10_follow_on.svg`

**Limits.** Group-level shares; Q10 asks about the initial meeting 'in general', across vendors; level shares are described, not tested here (L20261204-08 found no level difference after correction); no respondent is given a level

### L20261206-02 — Posterior for a share (beta-binomial)

**Question.** Q16 is the most central question the lab had never focused on. How often do decision-makers choose the vendor that worked with them to turn a vision into a clear path to value, and what range of the true share is credible in every group?

- **Method and citation:** BY01 Posterior for a share (beta-binomial). Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press
- **Combination and rule check:** `BY01:Q16` — valid (valid.csv); prior stated, Beta(1,1); groups below n = 25 left out (R05); groups shown side by side, not compared (comparison read from L20261204-08)
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L02_by01_q16_choose_vision_vendor.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-02_q16_posteriors.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-02_q16_posteriors.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-02_summary.csv`
- **Operation:** identity; rotation · **Line of demarcation:** the vendor's 'vision selling' taken at its word; every non-overlapping dimension · **Gate:** Vision
- **Scope:** All 319 and 39 usable groups of 11 non-overlapping dimensions
- **Items compared:** Q16 'How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?' — 'Frequently' and 'Never' or 'Rarely' (VERBATIM)
- **Vantage point:** The decision-maker choosing a vendor
- **Scale:** Posterior share, 95% credible interval; P(share >= 50%) from the Dirichlet posterior
- **Stakes for the customer:** Whether shaping the customer's vision is, in the customer's experience, how a vendor gets chosen
- **Vendor view (INFERRED):** The vendor who shapes the vision wins the deal (lexicon L15: solution; value proposition; vision selling)

**Result.** 'Frequently' choose the vendor who turned the vision into a path to value: posterior 26% (95% CrI 0.2093–0.3045); 'Occasionally' 59%; 'Never' or 'Rarely' 16%. P('Frequently' >= 50%) = 0 (no draw of 200,000); P('Frequently' > 'Never or Rarely') = 0.9941. In 36 of 39 groups the credible share stays below half. Highest France (Headquarters country) 61%; lowest United Kingdom (Headquarters country) 11%; vice presidents 14%, lowest of the four levels. Lines differing after correction (L20261204-08): Headquarters country (V 0.275, p_bh 3e-06).

**Reading (INFERRED).** Q16 is the outcome the gates lead to. About one decision-maker in four frequently chooses the vendor that did the vision work; most do so occasionally. 'Vision selling' assumes this work wins; decision-makers say it sometimes does. What moves the answer is geography, not seniority or function — French decision-makers say 'frequently' six times as often as British ones (PT07). Vice presidents again sit lowest, direction only.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-02_q16_posteriors.svg`

**Limits.** Q16 asks how often decision-makers choose such a vendor, not how often a vendor did this work; counts reconstructed as round(share × n); groups described, not compared

### L20261206-03 — Information asymmetry

**Question.** A vendor qualifies a deal by finding the economic buyer and their signing authority. How much purchase authority do decision-makers hold, and how much of it do they let a vendor know?

- **Method and citation:** EC01 Information asymmetry. Akerlof, G. A. (1970). The market for 'lemons': quality uncertainty and the market mechanism. Quarterly Journal of Economics 84(3), 488–500
- **Combination and rule check:** `EC01:Q20_PurchaseLimit; DS01:Q20_PurchaseLimit` — valid_with_condition (valid.csv): R12 lens states no quantity of its own — numbers are DS01 shares; no interval (IS01:Q20_PurchaseLimit rejected, R02); Q20_2 amounts below n = 25 shown, not analysed (DS01:Q20_2 rejected, R05)
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L03_ec01_q20_authority.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-03_q20_authority.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-03_q20_amounts.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-03_q20_authority.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-03_summary.csv`
- **Operation:** inversion · **Line of demarcation:** what the vendor qualifies on vs what the decision-maker discloses; rotation by level and function · **Gate:** Case
- **Scope:** All 319; level (combined) and function groups; 23 written-in limits
- **Items compared:** Q20 'Do you have a purchase limit? If so, what is it?' — 'No purchase limit'; 'Yes, purchase  limit and Im willing to share'; 'Yes, purchase  limit and Im not willing to share'; 'Dont know/Not applicable' (VERBATIM, source spelling); Q20_2 amounts as written
- **Vantage point:** The decision-maker deciding what to disclose
- **Scale:** Share answering each option; within Q20, the share of those with a limit who will not share it
- **Stakes for the customer:** Whether a vendor's qualification rests on information decision-makers choose to keep
- **Vendor view (INFERRED):** We qualify on budget and authority early; the economic buyer will tell us (lexicon L22: economic buyer; signing authority)

**Result.** No purchase limit 45%; a limit and willing to share it 7%; a limit and not willing to share it 43%; don't know 4%. Of those with a limit, 86% will not say what it is. By level — no limit: C-level 63%, Vice president 55%, Director 40%, Manager 39%; withhold, of those with a limit: C-level 76%, Vice president 100%, Director 82%, Manager 93%. Level test (L20261204-08): p<0.05 before correction only. The 23 amounts written in run from 30000 to 10000000 (currency not stated; shown only).

**Reading (INFERRED).** Half of decision-makers have a purchase limit, and most of them will not tell a vendor what it is — among vice presidents, none who have one will. The vendor's qualification step asks for exactly what the decision-maker keeps private. Read through Akerlof, the asymmetry vendors worry about (the customer cannot judge the offer) has a mirror they rarely name: the vendor cannot see the customer's authority, and the customer prefers it that way. C-level decision-makers most often have no limit, so 'find the economic buyer' points up the ladder — but at every level, those with a limit mostly keep it.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-03_q20_authority.svg`

**Limits.** Nominal field: no interval allowed (R02); the 23 amounts carry no currency (MISSING) and no statistic (R05); level shares described, not tested here (L20261204-08: p < 0.05 before correction only)

### L20261206-04 — Signalling

**Question.** What does a vendor earn by being 'strategic', and which qualities could credibly signal that it deserves it — the ones only the customer can confirm, or the ones any vendor can claim?

- **Method and citation:** EC04 Signalling. Spence, M. (1973). Job market signaling. Quarterly Journal of Economics 87(3), 355–374
- **Combination and rule check:** `EC04:Q2; DS01:Q2; IS01:Q2; EC04:Q1_1 … EC04:Q1_10; DS02:Q1_1 … DS02:Q1_10` — valid_with_condition (valid.csv): R12 lens, no quantity of its own; Q1 and Q2 on separate panels, never combined (R01); the contact-frequency line is the one that differs after BH in L20261204-08
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L04_ec04_q2_strategic_reward.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-04_q2_reward.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-04_q1_signals.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-04_strategic_reward.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-04_summary.csv`
- **Operation:** inversion · **Line of demarcation:** share of wallet read from the decision-maker's side; what a vendor can say about itself vs what only the customer can confirm; rotation by contact frequency · **Gate:** Baseline
- **Scope:** All 319; contact frequency groups (148, 115, 56)
- **Items compared:** Q2 'Does your firm generally spend more money with strategic providers than with other vendors?'; Q1 'What qualities make a vendor a strategic, value-added provider?' options 1–10 (VERBATIM)
- **Vantage point:** The decision-maker allocating spend across vendors
- **Scale:** Share per option of Q2 (Wilson for the top two); share choosing each Q1 quality, marked by a signal class (INFERRED)
- **Stakes for the customer:** Whether the qualities vendors advertise are the ones decision-makers reward with spend
- **Vendor view (INFERRED):** Share of wallet follows our scale, reach and brand (lexicon L04: share of wallet; account expansion)

**Result.** Q2: 79% spend more with strategic providers (57% significantly or moderately more, Wilson 0.5158–0.6238 (IS01)); about the same 17%; less 4%. Significantly or moderately more, by contact frequency: Between once a quarter or once a month 49%, Between once a month and once a week 59%, Once a week or more often 75% (differs (BH), p_bh 0.019229). Q1, most chosen: 'Understand our business, culture, and how to help us execute' 50% (costly to fake); 'Focus on helping us realize an end result' 45% (costly to fake); 'Responsive' 37% (cheap to claim). Median share by class: costly to fake 26%, cheap to claim 28%.

**Reading (INFERRED).** The reward for being strategic is real: four in five decision-makers say their firm spends more with strategic providers. What earns it, in their terms, starts with qualities only the customer can confirm — understanding their business and their end result. But the list does not sort cleanly by Spence's logic: as a class, customer-specific qualities are chosen no more often than generic ones, and 'responsive' is third. Those who meet salespeople weekly report concentrated spend most often; between groups, with no direction — frequent contact may follow strategic status rather than earn it.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-04_strategic_reward.svg`

**Limits.** The signal classes are a judgement, not blind (Q1 shares published the day before); the link between Q1 and Q2 is conceptual only — no arithmetic across them; contact-frequency association describes groups and has no direction

### L20261206-05 — Critical incident technique

**Question.** When decision-makers recall their most and least effective sales teams and their best and worst relationships, at which gate do those incidents sit — and where do they place 'what differentiates' in the abstract?

- **Method and citation:** QL02 Critical incident technique. Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin 51(4), 327–358
- **Combination and rule check:** `QL02:CODE:gate; QL02:CODE:behaviour` — valid (valid.csv); written answers only, no survey share (R08); best vs worst separated only beyond the worst-case standard error (same people write both); no role level or stakeholder type on any respondent
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L05_ql02_incidents_by_gate.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-05_gate_by_frame.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-05_behaviours_by_gate.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-05_incidents_by_gate.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-05_summary.csv`
- **Operation:** translation; mirror · **Line of demarcation:** gates of remembered incidents; best vs worst; abstract (Q21) vs remembered (Q22–Q25) · **Gate:** Target → Case; relationship
- **Scope:** Coded written answers: Q21 289; Q22 + Q24 227; Q23 + Q25 193
- **Items compared:** Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'which 3 companies have sales teams you find MOST / LEAST effective…why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…' (VERBATIM, abridged); Phase 5 gate and behaviour codes
- **Vantage point:** The decision-maker remembering what happened
- **Scale:** Share of coded answers whose primary gate is each gate (Wilson); behaviours per gate on the effective and ineffective side
- **Stakes for the customer:** Whether the moments that make or break a relationship are where vendors put their effort
- **Vendor view (INFERRED):** Deals are won and lost at the business case: price, ROI, the proposal (lexicon L20, L23)

**Result.** Share of coded answers by gate — relationship: Q21 13%, best 56%, worst 54%; Agree: 25%, 16%, 21%; Vision: 17%, 9%, 1%; Case: 16%, 2%, 8% (differentiator 289; best 227; worst 193 coded answers). Best vs worst separated: Vision +8.3 pts; Case -6.5 pts. Effective in the relationship: Knows my business (32); Continuity and long relationship (28); Responsive (19); ineffective: lacking: Puts my needs before their sale (23); lacking: Committed to us (16); lacking: Competent people (16). Ineffective at Case: lacking: Price and value for money (10); lacking: Puts my needs before their sale (6); lacking: Treats me with respect (3).

**Reading (INFERRED).** Remembered incidents sit where the vendor's process is least formal: more than half of best and worst answers are about the relationship itself, a fifth about the meeting. The business case appears mainly in worst accounts, almost always as price; the shared vision appears almost only in best accounts. Asked in the abstract (Q21), decision-makers place far more at Case and Vision than they do when they remember — the abstract answer sounds closer to a vendor's stage model than the memory does (PT08). Knowing the decision-maker's business leads the effective side at the meeting and in the relationship; putting the sale first leads the ineffective side.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-05_incidents_by_gate.svg`

**Limits.** Gate codes are INFERRED (Phase 5; agreement checked); one primary gate per answer; 'relationship' is a cross-gate code; Q22 and Q24 answers from one person count as two

### L20261206-06 — SERVQUAL dimensions

**Question.** Which of the five service dimensions do decision-makers write about — in the abstract (Q21) and in remembered best and worst relationships (Q22–Q25)?

- **Method and citation:** MK03 SERVQUAL dimensions. Parasuraman, A., Zeithaml, V. A., & Berry, L. L. (1988). SERVQUAL: a multiple-item scale for measuring consumer perceptions of service quality. Journal of Retailing 64(1), 12–40
- **Combination and rule check:** `MK03:CODE:servqual` — valid (valid.csv); lens, not the SERVQUAL scale; written answers only (R08); separations only beyond the worst-case standard error
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L06_mk03_servqual_by_frame.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-06_servqual_by_frame.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-06_servqual_profile.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-06_summary.csv`
- **Operation:** inversion; mirror · **Line of demarcation:** vendor tangibles vs the service dimensions decision-makers write about; best vs worst; abstract vs remembered · **Gate:** Cross-gate
- **Scope:** Coded written answers: Q21 289; best 227; worst 193
- **Items compared:** Phase 5 SERVQUAL codes on Q21–Q25: tangibles, reliability, responsiveness, assurance, empathy, none
- **Vantage point:** The decision-maker describing what a vendor is like to deal with
- **Scale:** Share of coded answers carrying each dimension (Wilson); an answer may carry two
- **Stakes for the customer:** Whether the vendor's tangible offer is what decision-makers notice at all
- **Vendor view (INFERRED):** We differentiate on what we can show: product, demo, collateral

**Result.** Share of coded answers carrying each dimension (Q21 / best / worst): empathy 46% / 51% / 59%; assurance 32% / 36% / 22%; responsiveness 10% / 24% / 17%; tangibles 3% / 1% / 3%. Best vs worst separated: Assurance +13.4 pts. Abstract vs remembered best separated: Responsiveness -13.8 pts; No SERVQUAL dimension +9.3 pts. Most carried in every frame: empathy.

**Reading (INFERRED).** Decision-makers describe vendors by how they are treated. Empathy — caring, individual attention — leads in every frame; tangibles — the product, the material, the presentation — are carried by a few answers in a hundred. Assurance (knowledge that inspires trust) is what separates best from worst. A vendor that competes on what it can show competes on the dimension decision-makers hardly mention.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-06_servqual_profile.svg`

**Limits.** Codes INFERRED in source; SERVQUAL 'tangibles' here includes the product as written about; shares within the written corpus only

### L20261206-07 — Cochran–Armitage test for trend along ordered lines

**Question.** Along each ordered line — seniority, company size, revenue, contact with salespeople, B2C → B2B — which answers rise or fall steadily, and which break from a straight line?

- **Method and citation:** LM06 (new) Cochran–Armitage test for trend along ordered lines. Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386
- **Combination and rule check:** `LM06 over every binary measure whose parent passes IS03 (valid.csv) × 5 ordered dimensions` — new candidate (method_candidates.csv); same rule checks as IS03: one exclusive dimension at a time (R06), groups n >= 25 only (R05), every expected count >= 5 or not reported (R15), BH across tests; groups, not people (R07)
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L07_lm06_ordered_lines_trend.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-07_trend_tests.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-07_trend_map.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-07_summary.csv`
- **Operation:** translation · **Line of demarcation:** ordered cohort lines (level, employees, revenue, contact frequency, own customers B2C → B2B) across every gate · **Gate:** Baseline → Case
- **Scope:** 99 binary measures × 5 ordered lines = 495 cells; 378 reported
- **Items compared:** Every binary measure with base 319 in the data register (several-answer options; 'Frequently' on frequency items; top two on agreement and importance; 'important and a differentiator'; built the case themselves) plus four named cuts (Q2, Q5, Q6, Q14)
- **Vantage point:** The vendor's segmentation ladder
- **Scale:** Trend z and departure chi-square per cell; BH-adjusted p
- **Stakes for the customer:** Whether 'more senior' or 'bigger' predicts what a decision-maker experiences
- **Vendor view (INFERRED):** The more senior or the bigger the customer, the more (or less) of everything — personas built on title and size

**Result.** 378 of 495 cells reported (R15). Steady trend after BH: 7; departure from a straight line: 2. By line: Level (manager → C-level): 2 trend, 2 depart of 77; Employees (small → large): 1 trend, 0 depart of 88; Revenue (low → high): 1 trend, 0 depart of 68; Contact with salespeople (rare → weekly): 3 trend, 0 depart of 81; Own customers (B2C → B2B): 0 trend, 0 depart of 64. By gate (cells with any result): Baseline: 1 of 49; Access: 6 of 124; Agree: 1 of 94; Vision: 0 of 89; Case: 0 of 22. Q6 '3 or more appointments' along level (manager, director, VP, C-level): 0.3919; 0.2581; 0.1666; 0.5576, departure BH 0.0092, lowest the vice presidents. Vice presidents are the lowest of the four levels on 47 of 99 measures and the highest on 17 (descriptive; by gate: Baseline: 4 of 12; Access: 9 of 30; Agree: 14 of 23; Vision: 15 of 28; Case: 5 of 6).

**Reading (INFERRED).** Seniority, size and revenue are not ladders. Almost nothing moves steadily along them; what does move is at Access — how decision-makers are reached (phone falls with company size; screening rises with seniority) — plus product preparation, which rises with revenue. Nothing at Vision or Case moves along any ordered line. The one clear break is the vice presidents' dip on appointments: the first corrected test behind PT13. Vice presidents also sit lowest on about half of all measures, mostly from Agree on; whether they experience less or answer more sparingly cannot be told from group tables (P20261206-02).

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-07_trend_map.svg`

**Limits.** Equal-spaced scores; reconstructed counts; items within one question are not independent, so the count of 'VP lowest' is descriptive only; revenue keeps its 4 usable bands

### L20261206-08 — Correlation of two measures across groups

**Question.** Do the groups whose salespeople more often come prepared also less often have to build the business case themselves?

- **Method and citation:** CM04 Correlation of two measures across groups. Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357; Spearman, C. (1904). The proof and measurement of association between two things. American Journal of Psychology 15(1), 72–101
- **Combination and rule check:** `CM04:Q8_1__topbox+Q18__self_built … CM04:Q8_7__topbox+Q18__self_built` — valid_with_condition (valid.csv): R07 ecological; both measures are 'received' (no valued-vs-received comparison); correlation only, never subtracted (R01); no p-value because groups of different dimensions share people
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L08_cm04_preparation_to_case.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-08_group_points.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-08_correlations.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-08_prep_to_case.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-08_summary.csv`
- **Operation:** translation · **Line of demarcation:** Agree → Case across groups (ecological) · **Gate:** Agree → Case
- **Scope:** 39 usable groups of 11 non-overlapping dimensions
- **Items compared:** Q8_1–Q8_7 'Frequently' under 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' against Q18 options 4–5 ('…We had to do most of the business justification ourselves'; 'Limited materials were provided. We had to do all of the business justification ourselves.') (VERBATIM)
- **Vantage point:** Across groups, not inside one
- **Scale:** Spearman rank correlation across groups; sign within each line with >= 4 usable groups
- **Stakes for the customer:** Whether preparation that centres the vendor or the customer travels with who carries the business case
- **Vendor view (INFERRED):** Preparation and the business case are separate stages owned by different teams

**Result.** Spearman across 39 groups (Q8 'Frequently' × built most or all of the case themselves, range 0.2037 to 0.4643): Q8_1 +0.59; Q8_2 -0.27; Q8_3 -0.17; Q8_4 -0.22; Q8_5 -0.08; Q8_6 -0.38; Q8_7 -0.03. Own products (Q8_1): 0.5852, negative within 0 of 5 lines. Customer-side measures negative in 6 of 6. No p-value (groups overlap across dimensions).

**Reading (INFERRED).** Across groups, preparation that centres the vendor and preparation that centres the customer point in opposite directions against the business case. Where salespeople more often know their own products, more decision-makers build the case alone; where they know the industry, the role and the questions, fewer do. Weak, ecological, no p-value — a lead, not a finding: product preparation does not seem to carry into the case; customer preparation might (PT15).

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-08_prep_to_case.svg`

**Limits.** Ecological: says nothing about any person; weak coefficients; signs differ between lines; no p-value

### L20261206-09 — Entropy of the answer distribution

**Question.** Along the gates, is there a 'typical' decision-maker answer — and where one answer dominates, which is it?

- **Method and citation:** IN01 Entropy of the answer distribution. Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal 27, 379–423
- **Combination and rule check:** `IN01:Q2 … IN01:Q20_PurchaseLimit (50 question combinations)` — valid (valid.csv); one question's own distribution per value, items side by side by gate, never subtracted (R01); formula identical to P6.S10 IN01:Q14 and reproduced
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L09_in01_typical_answer_by_gate.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-09_evenness_by_item.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-09_typical_answer.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-09_summary.csv`
- **Operation:** translation; identity · **Line of demarcation:** typical answer along the gates Baseline → Case · **Gate:** Baseline → Case
- **Scope:** All 319; 50 one-answer and grid questions
- **Items compared:** Every IN01 question combination (Q2 … Q20_PurchaseLimit); stems VERBATIM in the data file
- **Vantage point:** The vendor's persona looking for its typical customer
- **Scale:** Evenness H / log2(k); modal option and share
- **Stakes for the customer:** Whether one 'typical customer' answer can stand for decision-makers at each gate
- **Vendor view (INFERRED):** Our ideal customer profile and personas describe the typical decision-maker (lexicon L01)

**Result.** 50 questions. A majority answer exists on 26; on the Never–Frequently scale the most common answer is 'Occasionally' on 14 of 20 (otherwise: Q3_1 Frequently 0.39; Q3_3 Frequently 0.53; Q3_4 Never 0.36; Q3_5 Never 0.60; Q4_4 Frequently 0.47; Q8_1 Frequently 0.62). Median evenness by gate: Baseline 0.838 (1 item); Access 0.749 (12 items); Agree 0.710 (9 items); Vision 0.749 (21 items); Case 0.751 (7 items). Answers spread with no clear typical answer (evenness > 0.8) on 11. Q14 reproduces the P6.S10 value (Q14 evenness 0.8788 vs P6.S10 0.8788).

**Reading (INFERRED).** A 'typical customer' answer exists on about half the questions, and on frequency questions it is 'Occasionally'. The one received item where 'Frequently' is typical is the salesperson knowing their own company and products (PT01). Evenness hardly changes along the gates: there is no gate at which decision-makers become uniform. A persona built on typical answers would describe someone to whom most things happen occasionally (PT12) — and would miss the questions where answers spread almost evenly.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-09_typical_answer.svg`

**Limits.** Evenness depends on the number of options; an even distribution can come from real variety or from answer style; all respondents only

### L20261206-10 — Conceptually ordered meta-matrix across outputs

**Question.** Which readings of the decision-maker's experience now recur from a different vantage point or along a different line, on different questions — and which rest on a corrected test rather than on direction alone?

- **Method and citation:** LM04 Conceptually ordered meta-matrix across outputs. Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8
- **Combination and rule check:** `(LM04 over the 2026-12-05 meta-matrix, carried unchanged, and today's outputs)` — checked against rules.csv by hand: R12 no quantity of its own; R01, R08 no arithmetic across questions or answer forms; written beside structured is colour only; status rule unchanged since 2026-12-04
- **Data:** script `exploration/lab/runs/2026-12-06/scripts/L10_lm04_pattern_update.py`; outputs `exploration/lab/runs/2026-12-06/outputs/L20261206-10_meta_matrix.csv`, `exploration/lab/runs/2026-12-06/outputs/L20261206-10_meta_matrix.svg`, `exploration/lab/runs/2026-12-06/outputs/L20261206-10_summary.csv`, `exploration/lab/patterns.csv`
- **Operation:** cross-run pattern search · **Line of demarcation:** all lines used so far · **Gate:** all
- **Scope:** All earlier evidence cells (inputs/from_2026-12-05/L20261205-10_meta_matrix.csv) plus today's outputs
- **Items compared:** Pattern statements (INFERRED)
- **Vantage point:** Across outputs, not inside one
- **Scale:** Cell roles; status emerging / candidate / withdrawn by the rule fixed on 2026-12-04; a new 'tested' column, not used for status
- **Stakes for the customer:** Which readings of the customer survive a change of vantage
- **Vendor view (INFERRED):** n/a (holistic)

**Result.** 18 patterns: 8 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13), 9 candidate (PT05; PT08; PT09; PT11; PT14; PT15; PT16; PT17; PT18), 1 withdrawn. Status changes: PT13 candidate → emerging; PT15 new → candidate; PT16 new → candidate; PT17 new → candidate; PT18 new → candidate. Emerging on direction only (no corrected test or worst-case bound behind them): PT03; PT12. Today's cells: 22 (ROBUSTNESS 10; SUPPORTS 8; CONTRASTS 3; COLOUR 1) on 11 patterns. All cells: 75 (SUPPORTS 36; ROBUSTNESS 24; CONTRASTS 8; MIRROR 3; COLOUR 3; WITHDRAWN 1) across 37 outputs.

**Reading (INFERRED).** PT13 (vice presidents least seen) is now emerging by the unchanged rule: its direction recurs on Q10 and Q16, and the Q6 dip passes a corrected test. Its new supporting cells are direction only, though, and the corrected test reads the founding answers — so 'emerging' here is weaker than it looks. Four new candidates: PT15 (product preparation and the case), PT16 (authority withheld), PT17 (vision and assurance mark the best; price and the case the worst — written), PT18 (contact frequency and concentrated spend). PT03 and PT12 are emerging on direction alone.

**Visual:** `exploration/lab/runs/2026-12-06/outputs/L20261206-10_meta_matrix.svg`

**Limits.** Roles and the 'tested' column are judgements written beside each cell; patterns are INFERRED; none is a finding until Scott says so

## Patterns

Method LM04 (meta-matrix; `outputs/L20261206-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never count. New column, not used for status: whether any supporting or robustness cell rests on a corrected test or a worst-case bound ('tested') or on direction alone. Statements are INFERRED.

| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |
|---|---|---|---|---|---|---|---|
| PT01 | emerging (emerging) | yes | What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business | S10 DS07; S10 IN01 | L20261206-09 | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT02 | emerging (emerging) | yes | From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography | S10 IS04; V01 (12-03 review); L20261204-05; L20261204-08; L20261204-09; L20261205-01 | L20261206-07 | L20261204-01 | 6 supporting outputs, 6 vantages, 9 source questions |
| PT03 | emerging (emerging) | direction only | Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves | L20261203-02; S10 EC03 | — | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT04 | emerging (emerging) | yes | A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are | L20261203-04; S10 EC03; L20261204-05 | — | P5 attribution | 3 supporting outputs, 3 vantages, 2 source questions |
| PT05 | candidate (candidate) | yes | Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established) | L20261203-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT06 | withdrawn (withdrawn) | direction only | Praise is plural, blame is singular (withdrawn: explained by answer length) | — | — | — | founding claim withdrawn at the 2026-12-03 review |
| PT07 | emerging (emerging) | yes | Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher | V01 (12-03 review); L20261204-01; L20261204-08 | L20261206-02 | L20261204-01 | 3 supporting outputs, 3 vantages, 11 source questions |
| PT08 | candidate (candidate) | yes | Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct | L20261204-06; L20261204-07 | L20261206-05; L20261206-06 | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT09 | candidate (candidate) | direction only | The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write | L20261204-07; P5 lexicon pass 2 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT10 | emerging (emerging) | yes | C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff | L20261204-09; L20261204-08; L20261206-01 | L20261206-07 | L20261204-08; L20261206-01 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT11 | candidate (candidate) | yes | Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart | L20261204-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT12 | emerging (emerging) | direction only | Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it | L20261204-02; L20261204-03 | L20261206-09; L20261206-02 | — | 2 supporting outputs, 2 vantages, 6 source questions |
| PT13 | emerging (candidate) | yes | Vice presidents are the least-seen level: their requests are screened out about as often as C-level decision-makers', but they accept the fewest appointments | L20261205-03; L20261206-01; L20261206-02 | L20261206-07 | L20261206-01 | 3 supporting outputs, 3 vantages, 4 source questions |
| PT14 | candidate (candidate) | yes | Decision-makers write their best relationships as something done together ('we', 'our') and their worst as something the vendor does ('they') | L20261205-06 | — | L20261205-06 | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT15 | candidate (new) | direction only | Where salespeople come prepared on their own products, more decision-makers build the business case alone; where they come prepared on the customer, fewer do (groups, not people; weak) | L20261206-08 | — | L20261206-08 | 1 supporting output(s), 1 vantage(s), 2 source question(s) |
| PT16 | candidate (new) | direction only | Decision-makers keep back what a vendor qualifies on: about half have a purchase limit, and most of those will not say what it is | L20261206-03 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT17 | candidate (new) | yes | In remembered relationships, the shared vision and the vendor's assurance mark the best; price and the business case mark the worst | L20261206-05; L20261206-06 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT18 | candidate (new) | yes | The more often decision-makers meet salespeople, the more their firms concentrate spending with strategic providers (groups, not people; direction unknown) | L20261206-04 | L20261206-07 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |

## Rule-change proposals (nothing changes until Scott merges a fix/ branch)

- **Pattern status (for Scott).** The status rule counts any supporting cell whose own data show the pattern's direction. Today PT13 became emerging on two direction-only cells; PT03 and PT12 are emerging with no corrected test behind them. Proposal: an emerging pattern needs at least one supporting or robustness cell that rests on a corrected test or a worst-case bound. Today the `tested_INFERRED` column reports this without changing any status.
- **Valued vs received, by correlation (for Scott).** The engine passes CM04 pairs of Q8 (received) with Q13 (valued) across groups. The 2026-12-03 standard bars comparing valued with received across questions; a correlation is not a difference. Does the standard cover it? (P20261206-01.)

## Where to look next

- Vice presidents (PT13): the group tables cannot tell 'experience less' from 'answer more sparingly'. A response-style check needs respondent-level answers (P20261206-02); until then, look for a VP signal that cannot be answer style — a several-answer question, where choosing fewer options would show.
- France on Q16 (61% 'frequently' choose the vision vendor, against 11% in the United Kingdom): what do decision-makers at French-headquartered firms write about vision and value? Written beside structured, by concept only.
- PT16 (authority withheld) rests on one question. The decision-stage screener (S5 'Authorizing purchases') is an overlapping dimension: it can be shown beside Q20, never tested (R06).
- PT15 (product preparation and the case) is ecological and weak; Q12 (materials found useful or useless) is the nearest second source along the same Agree → Case line.

## Proposal only

- **P20261206-01** — Correlation of two measures across groups — valued vs received (CM04; Robinson, W. S. (1950). American Sociological Review 15(3), 351–357). Do the groups that more often get salespeople who know their business also more often call 'addresses my business problems' a differentiator? Why not run: the engine passes it (valid_with_condition, R07), but it sets 'received' (Q8) against 'valued' (Q13) across two questions, which the 2026-12-03 review standard keeps out; a correlation is not a difference, so the standard may or may not cover it. Needs Scott's ruling: does the 2026-12-03 standard cover correlations across groups, or only differences and ratios?
- **P20261206-02** — Response-style check (SM05; Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research: a cross-national investigation. Journal of Marketing Research 38(2), 143–156). Vice presidents are the lowest level on 47 of 99 measures (L20261206-07). Do they experience less, or do they answer more sparingly? Why not run: not runnable: SM05 needs each person's answers (R04, rejected in rejected.csv); the structured source holds group tables only. Would need respondent-level structured answers (schema slot exists, ADR-009)
- **P20261206-03** — McNemar test of two items (carried from P20261205-02) (IS05; McNemar, Q. (1947). Psychometrika 12(2), 153–157). Person by person, does the same decision-maker place their best relationship at a different gate (or SERVQUAL dimension) from their worst? Why not run: not expressible: valid.csv has no IS05 combination over written codes (R04 as coded in the engine); today L05 and L06 used the worst-case bound instead, which is valid whatever the pairing but weaker. Gap: engine entry for paired tests within written answers (rule change through a fix/ branch); never joins written to structured (R08)
- **P20261206-04** — Analogue: the bullet holes on returning aircraft (carried from P20261205-03) (—; Wald, A. (1943), reprinted (1980) Center for Naval Analyses CRC 432; Mangel, M., & Samaniego, F. J. (1984). JASA 79(386), 259–267). A vendor learns from the meetings it gets — the planes that came back. What does it never see? Why not run: not expressible: no analogue type in the run catalogue; GOVERNANCE §14 E5a (proposed, PR #62/#66) defines one. Now also pairs with L20261206-03: the purchase limit most decision-makers keep to themselves
- **P20261206-05** — Importance–performance analysis (carried from P20261205-01) (MK01; Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79). Would a quadrant of what decision-makers call important against how often they receive it show where vendors over- and under-deliver? Why not run: not expressible: valid.csv holds no MK01 combination (R01, R11); and the 2026-12-03 review standard on valued vs received. Gap: a rule decision by Scott; P6.S11 (PR #63) is the route the rules allow

## New method candidates (for Scott)

- **LM01** Kendall's W coefficient of concordance — Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill. Status: candidate — not in method_register.csv; for Scott.
- **LM02** Convergence coding across outputs (triangulation protocol) — Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394. Status: candidate — superseded for pattern synthesis by LM04 (2026-12-04): its scored thresholds were withdrawn at Scott's review of the 2026-12-03 run (brief, section 4); kept for the record.
- **LM03** Dictionary-based content analysis — Stone, P. J., Dunphy, D. C., Smith, M. S., & Ogilvie, D. M. (1966). The General Inquirer: A Computer Approach to Content Analysis. MIT Press; Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). The Development and Psychometric Properties of LIWC2015. University of Texas at Austin. Status: candidate — not in method_register.csv; for Scott.
- **LM04** Conceptually ordered meta-matrix across outputs (cross-case display) — Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8. Status: candidate — not in method_register.csv; for Scott; used again unchanged by L20261205-10 (2026-12-05) so pattern status stays comparable across runs; used again unchanged by L20261206-10 (2026-12-06), with a 'tested' column reported beside status, not used for it.
- **LM05** Pronoun and agency analysis (function-word analysis) — Pennebaker, J. W. (2011). The Secret Life of Pronouns. Bloomsbury; Tausczik, Y. R., & Pennebaker, J. W. (2010). The psychological meaning of words: LIWC and computerized text analysis methods. Journal of Language and Social Psychology 29(1), 24–54; Halliday, M. A. K., & Matthiessen, C. M. I. M. (2014). Halliday's Introduction to Functional Grammar (4th ed.). Routledge. Status: candidate — not in method_register.csv; for Scott.
- **LM06** Cochran–Armitage test for trend in proportions, with Armitage's partition — Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386. Status: candidate — not in method_register.csv; for Scott.

## How to accept or reject

Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):

```
accept L20261206-01
reject L20261206-02 — <reason>
verdict L20261206-03: useful|misleading|wrong|duplicate — <reason>
```

Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id (`accept PT13`, `reject PT15 — <reason>`).
