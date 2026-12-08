# Analysis lab — 2026-12-07

Daily analysis lab, fifth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.

**Published page (private until shared):** https://claude.ai/artifact/6RL2XDmJytB453mmKBDWBt

## Reading taken (unattended run)

- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.
- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -06 runs (PR #67–#70) are not merged, so the shared files are carried forward from the 2026-12-06 branch (`e478f21`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).
- **Verdicts.** PR #67, #68, #69 and #70 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.
- **Where to look (chosen today).** Methods the lab had never used: seven from `method_register.csv` (DS05, EC03, MK02, QL01, SM01, MT01, CM03) and two new candidates (LM07, LM08); LM04 again, unchanged. Questions and layers not yet read closely: Q6 as a count, Q12 with Q17, the means–end layer of the written answers. The recurring proposal 'what does a vendor never see?' is answered in part from data (L20261207-02).
- **Validity.** One planned analysis was moved to proposal only during the run: the response audit of the written questions (who falls silent about the worst) — the engine has no SM01 combination for written fields, so it is P20261207-03 and none of its numbers are reported. L20261207-06 audits the structured fields only.
- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question, or two frames written by the same people, count only beyond the worst-case standard error; no comparison of valued with received across different questions; pattern status by the rule fixed in advance, unchanged.
- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers' codes from `05_open_ended/codes.csv`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.
- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.

## Analyses

| Output | Lane | Method | Operation | Line of demarcation | Result |
|---|---|---|---|---|---|
| L20261207-01 | analytical | DS05 Mean score of an ordinal scale (here a count) | identity; rotation | the average decision-maker taken at its word; every non-overlapping dimension | All 319: mean 2.85 appointments a week (2.37–3.48); median 2; most common answer 1 (37%). 46% accept none or one; 16% five or more. Without the single answer of 80 the mean is 2.60. The mean exceeds the median in 39 of… |
| L20261207-02 | analytical | LM07 (new) Size-biased (weighted) distribution | inversion | the vendor's meetings vs the decision-makers asked (size-biased) | 9% accept no appointments: absent from every vendor's meetings. Those accepting none or one are 46% of decision-makers but 13% of appointments (14% without the largest answer); those accepting five or more are 16% of de… |
| L20261207-03 | analytical | EC03 Transaction costs | translation; inversion | decision-maker's work with material, Vision → Case; content delivered vs work created | Q12, share agreeing: too much material to sort 75%, style over substance 75%, much of it useless 62%, scan then bin 59%, information comes from other sources 58%; on the saving side, easy to share inside the company 65%… |
| L20261207-04 | analytical | MK02 Satisfiers and dissatisfiers from accounts | mirror | best ↔ worst (written): satisfiers vs dissatisfiers | Decision-makers with a codable answer: best 160, worst 138, abstract (Q21) 289. Of 30 behaviours: 8 satisfiers (Knows my business 38%/21%; Continuity and long relationship 20%/4%; Solves my problem 19%/2%; Knows the pro… |
| L20261207-05 | analytical | QL01 Qualitative content analysis (means–end layer) | translation; mirror | up the means–end ladder; abstract vs best vs worst (written) | Answers that climb past the attribute to a consequence or value: abstract (Q21) 21% (62 of 289 answers), best 29% (65 of 227), worst 9% (17 of 193). Best vs worst separated beyond the worst-case SE: yes; abstract vs bes… |
| L20261207-06 | analytical | SM01 Base and routing audit | inversion; translation | whom each gate is heard from: the study vs a vendor's funnel | 106 asked structured fields audited; 84 of 84 experience fields (Baseline to Case) were asked of all 319 (bases 319–319); the only subsets are screener splits by function (S2 (160); S3 (159); S4 (160); S6_1 (159); S6_2… |
| L20261207-07 | analytical | MT01 Level-of-measurement classification | inversion; translation | what the answers permit vs how a vendor scores; along the gates | 106 asked fields classified (23 not classified: text fields (no MT01 combination in the engine) 18; below n = 25 (R05) 5: Q8_8; Q12_10; Q13_10; Q19_7; Q20_2). By level: nominal 5; binary 47; ordinal 51; binned_numeric 2… |
| L20261207-08 | holistic | CM03 Principal components of group profiles | translation; rotation | every gate × every non-overlapping dimension (principal components) | 10 questions, 39 groups. Spread of groups (pp): Q1 18.6; Q3 20.9; Q4 9.5; Q7 19.3; Q8 13.6; Q11 15.9; Q12 19.4; Q13 18.7; Q15 14.9; Q19 10.7. Share of spread on the first component: Q1 0.35; Q3 0.67; Q4 0.62; Q7 0.39; Q… |
| L20261207-09 | holistic | LM04 Conceptually ordered meta-matrix across outputs (pattern update) | cross-run pattern search | all operations and lines used so far | 20 patterns: 8 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13), 11 candidate, 1 withdrawn. Status changes: PT19 new → candidate; PT20 new → candidate. Emerging on direction only: PT12. Today's cells: 22 (ROBUS… |
| L20261207-10 | holistic | LM08 (new) Formal concept analysis of the lab's evidence | cross-run pattern search; inversion | the lab's own vantages: operations × answer form × gates × lines | 19 patterns × 20 vantage attributes; 95 formal concepts. Attribute frequency: op:identity 9; op:inversion 12; op:mirror 10; op:rotation 9; op:translation 14; form:structured 14; form:written 5; colour:written 2; gate:Ba… |

### L20261207-01 — Mean score of an ordinal scale (here a count)

**Question.** How many vendor appointments does 'the average decision-maker' accept in a week — and how well does that average describe the typical one, in every group?

- **Method and citation:** DS05 Mean score of an ordinal scale (here a count). Stevens, S. S. (1946). On the theory of scales of measurement. Science 103, 677–680; Jamieson, S. (2004). Likert scales: how to (ab)use them. Medical Education 38, 1217–1218
- **Combination and rule check:** `DS05:Q6; DS01:Q6` — valid (valid.csv): DS05 passes on Q6 only — the one count question; groups below n = 25 shown in the data file, not described (R05); groups described side by side, not tested
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L01_ds05_q6_mean_appointments.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-01_q6_means.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-01_q6_distribution.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-01_q6_means.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-01_summary.csv`
- **Operation:** identity; rotation · **Line of demarcation:** the average decision-maker taken at its word; every non-overlapping dimension · **Gate:** Access
- **Scope:** All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q6 'In a typical week, how many vendor sales person appointments do you accept?' (VERBATIM); values as written, 0 to 80
- **Vantage point:** The decision-maker deciding how much of their week to give salespeople
- **Scale:** Appointments a week: mean with a 95% percentile bootstrap interval; median; share accepting none or one
- **Stakes for the customer:** Whether planning on an 'average customer' describes anyone the vendor will actually meet
- **Vendor view (INFERRED):** Plan to the average customer; build the persona (lexicon L01: ideal customer profile; persona)

**Result.** All 319: mean 2.85 appointments a week (2.37–3.48); median 2; most common answer 1 (37%). 46% accept none or one; 16% five or more. Without the single answer of 80 the mean is 2.60. The mean exceeds the median in 39 of 39 groups. By level: C-level 4.44 (3.42–5.58, median 3), manager 3.85 (2.34–6.28, median 2), director 2.11 (1.75–2.54, median 1), vice president 1.74 (1.33–2.19, median 1). By headquarters: United States 1.59 (1.39–1.81, median 1), Germany 4.39 (3.43–5.48, median 3), France 3.52 (2.76–4.35, median 3), United Kingdom 4.26 (2.13–7.70, median 2).

**Reading (INFERRED).** The 'average decision-maker' accepts nearly three appointments a week; the typical one accepts two, and the most common answer is one. A plan built on the average is built on a person who is rarer than the mean suggests: a small number who take many meetings lift it. The level and geography lines repeat PT10 (C-level most reachable), PT13 (vice presidents least) and PT07 (geography) on a new measure of the same Q6 answers — robustness, not new recurrence. US-headquartered decision-makers accept about one and a half a week; German- and British-headquartered about four.

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-01_q6_means.svg`

**Limits.** Counts reconstructed as round(share × n); one answer of 80 a week pulls the mean (reported with and without it); Q6 counts appointments with any vendor; intervals describe, they do not compare groups that share people

### L20261207-02 — Size-biased (weighted) distribution

**Question.** A vendor learns about decision-makers from the meetings it gets. If meetings come from decision-makers in proportion to the appointments they accept, who is in those meetings — compared with who the decision-makers are?

- **Method and citation:** LM07 (new) Size-biased (weighted) distribution. Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Feld, S. L. (1991). Why your friends have more friends than you do. American Journal of Sociology 96(6), 1464–1477
- **Combination and rule check:** `LM07 on Q6 (method candidate; DS01:Q6 and DS05:Q6 in valid.csv)` — method candidate (not in the engine), prerequisites checked: one count field (Q6, numeric, R02) weighted by itself only — no other question's result is weighted (R01); groups of one non-overlapping dimension at a time (R06); groups below n = 25 shown, never compared (R05); group-level description (R07)
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L02_lm07_meeting_weighted_view.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-02_meeting_weighted.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-02_group_mix.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-02_meeting_weighted.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-02_summary.csv`
- **Operation:** inversion · **Line of demarcation:** the vendor's meetings vs the decision-makers asked (size-biased) · **Gate:** Access
- **Scope:** All 319; every non-overlapping dimension (all groups enter the totals; 39 with n >= 25 described)
- **Items compared:** Q6 'In a typical week, how many vendor sales person appointments do you accept?' (VERBATIM); each group's share of decision-makers set beside its share of appointments
- **Vantage point:** The vendor, looking at decision-makers through its own meetings (inverted against the 319 asked)
- **Scale:** Share of decision-makers vs share of appointments, by Q6 value and by group (95% bootstrap interval)
- **Stakes for the customer:** Whether what a vendor learns from its meetings describes the customers it is not meeting
- **Vendor view (INFERRED):** Our meetings tell us what customers think (lexicon L09: meeting set; appointment booked; qualified lead)

**Result.** 9% accept no appointments: absent from every vendor's meetings. Those accepting none or one are 46% of decision-makers but 13% of appointments (14% without the largest answer); those accepting five or more are 16% of decision-makers and 53% of appointments (48% without it). Half of all appointments come from 15% of decision-makers. By level (share of decision-makers → share of appointments): Manager 0.232→0.314; Director 0.473→0.351; Vice president 0.132→0.080; C-level 0.163→0.254. By region: North America 0.492→0.276 (0.222–0.335); Europe 0.508→0.724 (0.665–0.778). Of 39 usable groups, 6 are over-represented in meetings and 10 under-represented beyond the bootstrap interval.

**Reading (INFERRED).** If a vendor's meetings come from decision-makers in proportion to the meetings they accept, what a vendor learns in meetings is learned mostly from the minority who take many — more C-level, more Europe-headquartered, more of those in weekly contact — and least from the near-half who take one or none, from vice presidents and directors, and from US-headquartered firms. This is the friendship paradox in a sales calendar: the customer a vendor meets is, on average, a heavier meeting-taker than the customer it does not. It answers part of the long-standing proposal 'what does a vendor never see' (P20261206-04) from data, under a stated model (PT19, new candidate).

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-02_meeting_weighted.svg`

**Limits.** Model assumption (INFERRED): meetings are drawn from all accepted appointments in proportion; 9% accept none and are never met; one answer of 80 is reported with and without; describes groups, not people

### L20261207-03 — Transaction costs

**Question.** When vendor material arrives and a business case has to be made, what work falls to the decision-maker — and what work does the material save?

- **Method and citation:** EC03 Transaction costs. Williamson, O. E. (1985). The Economic Institutions of Capitalism. Free Press
- **Combination and rule check:** `EC03:Q12_1 … EC03:Q12_9; EC03:Q17; EC03:Q18; DS03:Q12_1 … DS03:Q12_9; IS01:Q12_1__top2 … IS01:Q12_9__top2; DS01:Q17; DS01:Q18; IS03:Q12_1 … IS03:Q12_9; IS03:Q17; IS03:Q18` — valid_with_condition (valid.csv): EC03 is a lens with no quantity of its own (R12) and speaks to Vision and Case only (R13); numbers are DS03/DS01 shares; Q12 items share stem, scale and base (R11), compared only beyond the worst-case SE; Q12, Q17 and Q18 on separate panels, never combined (R01); function groups do not overlap (R06), BH across 11 tests
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L03_ec03_material_to_case_costs.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-03_costs.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-03_pairs.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-03_function.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-03_costs.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-03_summary.csv`
- **Operation:** translation; inversion · **Line of demarcation:** decision-maker's work with material, Vision → Case; content delivered vs work created · **Gate:** Vision → Case
- **Scope:** All 319; function (IT 160, business 159)
- **Items compared:** Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials, such as collateral, case studies, data sheets, and ROI calculators…' nine statements (Agree + Strongly agree); Q17 'Which of the following best describes the process of developing a business case…'; Q18 '…how well those materials helps you develop convincing reasons to invest?' (VERBATIM, abridged)
- **Vantage point:** The decision-maker doing the work the material creates or saves
- **Scale:** Share agreeing (Q12, Wilson 95%); share choosing grouped options (Q17, Q18)
- **Stakes for the customer:** Whether the content a vendor counts as delivered is, for the decision-maker, an asset or a chore
- **Vendor view (INFERRED):** Content and collateral move the deal forward (lexicon L16: collateral; content; enablement assets; L20: business case; ROI calculator)

**Result.** Q12, share agreeing: too much material to sort 75%, style over substance 75%, much of it useless 62%, scan then bin 59%, information comes from other sources 58%; on the saving side, easy to share inside the company 65%, relevant and useful 55%, what I was looking for at that time 51%, written for people like me 50%. 16 of 36 pairs differ beyond the worst-case SE; the two highest (sort, style) sit above relevance, fit and timing. Q17: developing a business case is challenging or needs help for 89% (very easy 10%). Q18: built most or all of the case themselves 29%; simple or limited customization 40%. IT vs business: 0 of 11 tests differ after BH.

**Reading (INFERRED).** Seen as transaction costs, vendor material does both: it saves some work (most can share it, about half find it relevant) and makes more (three in four have too much to sort and find it more style than substance). The statements decision-makers agree with most are the ones that describe work the material creates. Building the case is hard for nearly nine in ten; but 'most build it themselves' (PT03's wording) overstates — under three in ten do most or all of it. IT and business decision-makers do not differ. Robustness for PT03 on Q12; a new supporting question (Q17); a contrast on its wording.

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-03_costs.svg`

**Limits.** Steps and cost sides are a judgement fixed before reading the numbers (INFERRED); Q12 asks about material 'in general', across vendors; the two-proportion tests read the parent item's IS03 combination (precedent: LM06, 2026-12-06)

### L20261207-04 — Satisfiers and dissatisfiers from accounts

**Question.** Is the worst vendor relationship the mirror image of the best — or do different behaviours win and lose?

- **Method and citation:** MK02 Satisfiers and dissatisfiers from accounts. Johnston, R. (1995). The determinants of service quality: satisfiers and dissatisfiers. International Journal of Service Industry Management 6(5), 53–71; Kano, N., Seraku, N., Takahashi, F., & Tsuji, S. (1984). Attractive quality and must-be quality. Journal of the Japanese Society for Quality Control 14(2), 39–48
- **Combination and rule check:** `MK02:CODE:behaviour` — valid (valid.csv); written answers only, no survey share (R08); best vs worst separated only beyond the worst-case standard error (same people write both frames); no role level or stakeholder type on any respondent
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L04_mk02_satisfiers_dissatisfiers.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-04_behaviour_classes.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-04_mirror.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-04_summary.csv`
- **Operation:** mirror · **Line of demarcation:** best ↔ worst (written): satisfiers vs dissatisfiers · **Gate:** Relationship (cross-gate)
- **Scope:** Decision-makers with a codable answer: best (Q22 or Q24), worst (Q23 or Q25), abstract (Q21)
- **Items compared:** Q22/Q23 'which 3 companies have sales teams you find MOST / LEAST effective…why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged); Phase 5 behaviour codes
- **Vantage point:** The decision-maker remembering what won and what lost them
- **Scale:** Share of decision-makers naming each behaviour in the frame; class fixed in advance
- **Stakes for the customer:** Whether fixing what customers complain about earns what they praise
- **Vendor view (INFERRED):** Win/loss: fix the reasons we lose and we win (lexicon L26: win/loss analysis; sales effectiveness)

**Result.** Decision-makers with a codable answer: best 160, worst 138, abstract (Q21) 289. Of 30 behaviours: 8 satisfiers (Knows my business 38%/21%; Continuity and long relationship 20%/4%; Solves my problem 19%/2%; Knows the product 17%/5%; Brings the vendor's organisation 12%/4%; Partners with us 11%/3%; Product quality 11%/2%; Professional 4%/0% (best/worst)); 2 dissatisfiers (Puts my needs before their sale 6%/32%; Treats me with respect 1%/12%); 11 on both sides; 9 rare. Top three in the best: Knows my business 0.375; Continuity and long relationship 0.200; Responsive 0.200; in the worst: Puts my needs before their sale 0.319; Knows my business 0.210; Committed to us 0.174.

**Reading (INFERRED).** The worst is not the best turned upside down. What wins is knowing the decision-maker's business, solving their problem, staying over time and bringing the vendor's organisation; what loses is a salesperson who puts their sale before the decision-maker's needs — named by about a third of those describing their worst — and disrespect. Those two are almost never praised when present; they are noticed when absent (Kano's 'must-be'). 'Knows my business' leads the best and is second in the worst: the one behaviour that cuts both ways. A vendor that only fixes its loss reasons removes the dissatisfiers and still has not done what wins (PT20, new candidate; written answers only).

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-04_mirror.svg`

**Limits.** One coder (INFERRED, blind-checked in Phase 5); half the decision-makers wrote a codable best answer; Q22/Q23 ask for companies first, so many answers name only companies; thresholds fixed before counting

### L20261207-05 — Qualitative content analysis (means–end layer)

**Question.** How far up the ladder from 'what the vendor is or has' to 'what it did for us' do decision-makers write — in the abstract, about their best, and about their worst?

- **Method and citation:** QL01 Qualitative content analysis (means–end layer). Mayring, P. (2014). Qualitative Content Analysis: Theoretical Foundation, Basic Procedures and Software Solution. SSOAR; Gutman, J. (1982). A means-end chain model based on consumer categorization processes. Journal of Marketing 46(2), 60–72
- **Combination and rule check:** `QL01:CODE:meansend; QL01:CODE:behaviour; QL01:CODE:attribution` — valid (valid.csv); written answers only (R08); frames compared only beyond the worst-case standard error; no role level or stakeholder type on any respondent
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L05_ql01_means_end_ladder.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-05_ladder.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-05_climbers.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-05_ladder.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-05_summary.csv`
- **Operation:** translation; mirror · **Line of demarcation:** up the means–end ladder; abstract vs best vs worst (written) · **Gate:** Relationship (cross-gate)
- **Scope:** Codable answers: Q21, best (Q22 + Q24), worst (Q23 + Q25)
- **Items compared:** Q21 'What most differentiates a vendor/supplier from their competition?' beside the best and worst questions (VERBATIM); Phase 5 means–end codes (attribute, consequence, value)
- **Vantage point:** The decision-maker putting the experience into words
- **Scale:** Share of answers that climb past the attribute to a consequence or value (Wilson 95%)
- **Stakes for the customer:** Whether vendors hear from customers what their work did for them, or only what they are like
- **Vendor view (INFERRED):** Lead with features and capabilities; customers buy what we are (lexicon L03: value proposition; differentiation)

**Result.** Answers that climb past the attribute to a consequence or value: abstract (Q21) 21% (62 of 289 answers), best 29% (65 of 227), worst 9% (17 of 193). Best vs worst separated beyond the worst-case SE: yes; abstract vs best: no. Answers reaching a value: differentiator 11; best 4; worst 0. Climbing answers in the best are about Solves my problem 23; Knows my business 21; Responsive 11; in the worst about Puts my needs before their sale 5; Honest and trustworthy 5; Keeps promises; delivers 3.

**Reading (INFERRED).** When a relationship went well, decision-makers write about what it did for them (solved the problem, knew the business); when it went badly, they describe what the vendor or salesperson was — pushy, unresponsive — and rarely what it cost them, though the coding frame would count 'wasted my time' as a consequence. A vendor reading complaints learns about its manner, not about the damage; reading praise, it learns about outcomes. Same written answers as PT14 (best as 'we', worst as 'they'), seen through another layer: robustness.

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-05_ladder.svg`

**Limits.** One coder (INFERRED); a consequence can be negative ('wastes my time') — the code does not presume praise; counts of behaviours and attribution among climbing answers are descriptive

### L20261207-06 — Base and routing audit

**Question.** At each gate, whom does the study's evidence come from — all 319, or only those a funnel would have kept?

- **Method and citation:** SM01 Base and routing audit. Groves, R. M., Fowler, F. J., Couper, M. P., Lepkowski, J. M., Singer, E., & Tourangeau, R. (2009). Survey Methodology (2nd ed.). Wiley
- **Combination and rule check:** `SM01 on the 106 asked structured fields with an SM01 combination in valid.csv` — valid (valid.csv); bases are counts, no statistic; written questions have no SM01 combination — their audit is P20261207-03, not run
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L06_sm01_who_answers_each_gate.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-06_bases_by_gate.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-06_fields.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-06_who_answers.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-06_summary.csv`
- **Operation:** inversion; translation · **Line of demarcation:** whom each gate is heard from: the study vs a vendor's funnel · **Gate:** Target → Case
- **Scope:** All 319; 58 published groups, 39 with n >= 25
- **Items compared:** Every asked structured field: its base, who was asked, and how many groups carry results
- **Vantage point:** The study's own vantage, set against a vendor's funnel
- **Scale:** Fields asked of all 319 vs a subset; groups with results per field
- **Stakes for the customer:** Whether what is known about the Case is heard from everyone, or only from those who got that far with a vendor
- **Vendor view (INFERRED):** We learn about later stages from the deals that reach them (lexicon L09: meeting set; qualified lead; L23: stalled; no decision; closed-lost)

**Result.** 106 asked structured fields audited; 84 of 84 experience fields (Baseline to Case) were asked of all 319 (bases 319–319); the only subsets are screener splits by function (S2 (160); S3 (159); S4 (160); S6_1 (159); S6_2 (159); S6_3 (159); S6_4 (159); S6_5 (159); S6_6 (159); S6_7 (159)). Groups with n >= 25 carrying results, by gate: Target (input) 35–39; Baseline 39–39; Access 39–39; Agree 39–39; Vision 39–39; Case 39–39. Written questions not audited: no SM01 combination for Q21–Q25 in valid.csv: proposal P20261207-03.

**Reading (INFERRED).** The study has no funnel. Every decision-maker answered every gate, so what it says about Vision and Case comes from all 319 — including the 9% who accept no appointments and the near-half who accept one or none (L20261207-01, -02). A vendor learns about later gates only from those who reached them with it. This is the vantage the study offers that a vendor's own records cannot: the Case as told by people the vendor may never have met.

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-06_who_answers.svg`

**Limits.** An audit of the instrument, not a finding about decision-makers; the vendor's funnel is an INFERRED contrast, not measured here

### L20261207-07 — Level-of-measurement classification

**Question.** At each gate, what does the decision-maker's answer allow a vendor to do with it — count it, order it, or average it?

- **Method and citation:** MT01 Level-of-measurement classification. Stevens, S. S. (1946). On the theory of scales of measurement. Science 103, 677–680
- **Combination and rule check:** `MT01 on every asked field with an MT01 combination in valid.csv` — valid (valid.csv); fields below n = 25 rejected (R05) and written text (no engine combination) counted as not classified
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L07_mt01_what_can_be_measured.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-07_levels_by_gate.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-07_fields.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-07_levels.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-07_summary.csv`
- **Operation:** inversion; translation · **Line of demarcation:** what the answers permit vs how a vendor scores; along the gates · **Gate:** Target → Case
- **Scope:** Every asked structured field with an MT01 combination
- **Items compared:** Each field's level of measurement and the statistics it permits
- **Vantage point:** The decision-maker's answer, as asked, set against a vendor's habit of scoring
- **Scale:** Fields by level per gate; fields that permit a mean
- **Stakes for the customer:** Whether a vendor's averaged scores about customers rest on answers that can be averaged
- **Vendor view (INFERRED):** Score the customer; average the satisfaction (INFERRED; lexicon L01: persona; L26: sales effectiveness)

**Result.** 106 asked fields classified (23 not classified: text fields (no MT01 combination in the engine) 18; below n = 25 (R05) 5: Q8_8; Q12_10; Q13_10; Q19_7; Q20_2). By level: nominal 5; binary 47; ordinal 51; binned_numeric 2; numeric 1. Of 84 experience fields, 82 are nominal, binary or ordinal; 1 permits a mean (Q6 (n >= 25)). Ordinal fields by gate: Target (input) 4; Baseline 1; Access 10; Agree 9; Vision 21; Case 6.

**Reading (INFERRED).** The decision-maker's experience, as asked, can be counted and put in order, not averaged — with one exception, the number of appointments. A vendor dashboard that averages how 'satisfied' or 'engaged' customers are imposes a scale the customer never answered on. Shares and orders are the honest unit; every lab analysis uses them, and this audit says why.

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-07_levels.svg`

**Limits.** An audit of the instrument, not a finding about decision-makers; the level is the one recorded in the data register

### L20261207-08 — Principal components of group profiles

**Question.** Question by question from Baseline to Case, along which line of demarcation do the published groups separate most — and does that line change along the gates?

- **Method and citation:** CM03 Principal components of group profiles. Jolliffe, I. T. (2002). Principal Component Analysis (2nd ed.). Springer
- **Combination and rule check:** `CM03 on Q1, Q3 (top-two), Q4 (top-two), Q7, Q8 (top-two), Q11, Q12 (top-two), Q13 (differentiator), Q15, Q19 (top-two) — ten combinations in valid.csv` — valid_with_condition (valid.csv): R07 describes groups, not individuals; R05 groups below n = 25 left out; one question at a time, never pooled (R01); groups of different dimensions share people — no test
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L08_cm03_pca_across_gates.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-08_pca_by_question.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-08_scores.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-08_pca_strips.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-08_summary.csv`
- **Operation:** translation; rotation · **Line of demarcation:** every gate × every non-overlapping dimension (principal components) · **Gate:** Baseline → Case
- **Scope:** 39 groups (n >= 25) of 11 non-overlapping dimensions; ten questions
- **Items compared:** Each question's items as shares per group (cuts from the variable dictionary)
- **Vantage point:** Every published group at once, question by question
- **Scale:** Group spread (percentage points); share of spread on the first component; separation of each dimension's groups relative to approximate sampling noise
- **Stakes for the customer:** Whether 'who the customer is' (level, function, geography, size) changes what they experience — and at which gate
- **Vendor view (INFERRED):** Segment by firmographics and title (lexicon L01: ideal customer profile; target account)

**Result.** 10 questions, 39 groups. Spread of groups (pp): Q1 18.6; Q3 20.9; Q4 9.5; Q7 19.3; Q8 13.6; Q11 15.9; Q12 19.4; Q13 18.7; Q15 14.9; Q19 10.7. Share of spread on the first component: Q1 0.35; Q3 0.67; Q4 0.62; Q7 0.39; Q8 0.42; Q11 0.47; Q12 0.56; Q13 0.32; Q15 0.36; Q19 0.47. Most separated line, noise-adjusted (letter, ratio): Q1 C 17.6; Q3 R 62.3; Q4 b 4.2; Q7 F 33.3; Q8 i 8.3; Q11 F 11.7; Q12 R 19.0; Q13 F 9.9; Q15 F 8.4; Q19 F 7.3 — function on 5, headquarters country or region on 3 (Q1; Q3; Q12 (noise-adjusted)), level on 2. Raw range (favours dimensions with many small groups): Q1 C; Q3 V; Q4 I; Q7 C; Q8 i; Q11 L; Q12 b; Q13 V; Q15 b; Q19 L.

**Reading (INFERRED).** Who the decision-maker is matters, but not along one line. Geography separates groups most on what makes a vendor strategic (Q1), how they can be reached (Q3) and how vendor material lands (Q12). From the reasons for taking a meeting (Q7) through what a valuable meeting is (Q11) and why a purchase is dropped (Q15) to what shapes a plan (Q19), IT vs business separates them most — partly by content (Q7 names an 'IT problem'). Q12 at Vision spreads groups about as much as Q3 at Access: a limit on PT02's 'mainly at Access'. No test (groups share people); ratios are approximate and inflated.

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-08_pca_strips.svg`

**Limits.** Groups share people: description, not test; the noise ratio is approximate (items treated as independent; the first component is chosen to maximise spread, so ratios are inflated) — compare ratios across dimensions, not against 1

### L20261207-09 — Conceptually ordered meta-matrix across outputs (pattern update)

**Question.** Which readings of the decision-maker's experience now recur from a different vantage point or along a different line, on other questions?

- **Method and citation:** LM04 Conceptually ordered meta-matrix across outputs (pattern update). Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). Sage, ch. 7–8
- **Combination and rule check:** `LM04 (method candidate) over all earlier cells (inputs/from_2026-12-06/) and today's outputs` — method candidate; status rule unchanged since 2026-12-04; written beside structured never counts; 'tested' column reported, not used for status
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L09_lm04_pattern_update.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-09_meta_matrix.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-09_meta_matrix.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-09_summary.csv`, `exploration/lab/patterns.csv`
- **Operation:** cross-run pattern search · **Line of demarcation:** all operations and lines used so far · **Gate:** All gates
- **Scope:** 20 patterns × 43 outputs (P6.S10, Phase 5, five lab runs)
- **Items compared:** Every evidence cell, earlier and today
- **Vantage point:** The lab's own record, read across runs
- **Scale:** Status by the fixed rule; cell roles
- **Stakes for the customer:** Which readings can be shown to a vendor as holding from more than one side
- **Vendor view (INFERRED):** —

**Result.** 20 patterns: 8 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13), 11 candidate, 1 withdrawn. Status changes: PT19 new → candidate; PT20 new → candidate. Emerging on direction only: PT12. Today's cells: 22 (ROBUSTNESS 13; CONTRASTS 4; SUPPORTS 4; COLOUR 1) on 10 patterns. All cells: 97 (SUPPORTS 40; ROBUSTNESS 37; CONTRASTS 12; COLOUR 4; MIRROR 3; WITHDRAWN 1) across 43 outputs.

**Reading (INFERRED).** No pattern changed status. PT03 gains a new supporting question (Q17) and now rests on a worst-case bound (tested), with a contrast on its word 'most'. PT07 gains Q1 (Baseline) but meets its strongest contrast yet: function, not geography, separates groups on half the questions. PT02 meets a limit at Vision. Most of today's cells are robustness: Q6 seen as a mean and as a meeting-weighted mix re-reads answers that already support PT07, PT10 and PT13. Two new candidates: PT19 (what a vendor meets is not who decision-makers are) and PT20 (the worst is not the mirror of the best).

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-09_meta_matrix.svg`

**Limits.** Cell roles are a judgement read from each output's data (INFERRED); patterns stay exploration until Scott accepts them

### L20261207-10 — Formal concept analysis of the lab's evidence

**Question.** Which readings are seen from the same set of vantage points — and which combinations of vantage point has no reading come from yet?

- **Method and citation:** LM08 (new) Formal concept analysis of the lab's evidence. Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer
- **Combination and rule check:** `LM08 on outputs/L20261207-09_meta_matrix.csv (method candidate)` — method candidate (not in the engine), prerequisites checked: binary context built from committed cells only; no decision-maker data read; attributes from SUPPORTS and ROBUSTNESS cells (COLOUR as its own attribute)
- **Data:** script `exploration/lab/runs/2026-12-07/scripts/L10_lm08_formal_concepts.py`; outputs `exploration/lab/runs/2026-12-07/outputs/L20261207-10_context.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-10_concepts.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-10_unseen_pairs.csv`, `exploration/lab/runs/2026-12-07/outputs/L20261207-10_concepts.svg`, `exploration/lab/runs/2026-12-07/outputs/L20261207-10_summary.csv`
- **Operation:** cross-run pattern search; inversion · **Line of demarcation:** the lab's own vantages: operations × answer form × gates × lines · **Gate:** All gates
- **Scope:** 19 patterns (not withdrawn) × 20 vantage attributes
- **Items compared:** Each pattern's operations, answer form, gates and kinds of line, read from its evidence cells
- **Vantage point:** The lab looking at its own vantage points
- **Scale:** Formal concepts (extent, intent); attribute pairs no pattern holds
- **Stakes for the customer:** Where the lab is still looking from one side only — so the next runs look from the other
- **Vendor view (INFERRED):** —

**Result.** 19 patterns × 20 vantage attributes; 95 formal concepts. Attribute frequency: op:identity 9; op:inversion 12; op:mirror 10; op:rotation 9; op:translation 14; form:structured 14; form:written 5; colour:written 2; gate:Baseline 3; gate:Access 7; gate:Agree 7; gate:Vision 8; gate:Case 6; gate:written 5; line:cohort 11; line:best-worst 5; line:abstract-remembered 4; line:valued-received 1; line:vendor-vs-decision-maker 10; line:gates 12. Largest shared vantages: K06 [form:structured; line:cohort] → PT02; PT04; PT05; PT07; PT10; PT11; PT12; PT13; PT15; PT18; PT19; K07 [op:translation; line:gates] → PT01; PT02; PT03; PT07; PT08; PT10; PT12; PT13; PT15; PT17; PT18; K08 [form:structured; line:gates] → PT01; PT02; PT03; PT05; PT07; PT10; PT12; PT13; PT15; PT18; K09 [op:inversion; line:vendor-vs-decision-maker] → PT05; PT07; PT08; PT09; PT10; PT13; PT16; PT17; PT18; PT19; K10 [op:… Written-only patterns: PT08; PT09; PT14; PT17; PT20; structured patterns with written colour: PT01; PT04. Line × gate combinations no pattern holds: 14.

**Reading (INFERRED).** The lab has mostly looked along cohort lines and along the gates, with structured answers: every emerging pattern was seen that way. It has hardly looked along valued vs received (one pattern, by the review standard of 2026-12-03), and best vs worst and abstract vs remembered exist only in the written answers. No emerging pattern has written support, by design. The blind spots are not in the data but in the lab's choice of vantage: the next runs should look at Access and Agree from the best-vs-worst and valued-vs-received sides (through P6.S11's joint display, PR #63, where the rules allow it).

**Visual:** `exploration/lab/runs/2026-12-07/outputs/L20261207-10_concepts.svg`

**Limits.** Line kinds are assigned by keyword from free text (INFERRED; rules in the script); the context reflects what the lab chose to run, not what is true of decision-makers

## Patterns

Method LM04 (meta-matrix; `outputs/L20261207-09_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. Statements are INFERRED.

| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |
|---|---|---|---|---|---|---|---|
| PT01 | emerging (emerging) | yes | What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business | S10 DS07; S10 IN01 | — | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT02 | emerging (emerging) | yes | From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography | S10 IS04; V01 (12-03 review); L20261204-05; L20261204-08; L20261204-09; L20261205-01 | L20261207-01; L20261207-08 | L20261204-01; L20261207-08 | 6 supporting outputs, 6 vantages, 9 source questions |
| PT03 | emerging (emerging) | yes | Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves | L20261203-02; S10 EC03; L20261207-03 | L20261207-03 | L20261207-03 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT04 | emerging (emerging) | yes | A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are | L20261203-04; S10 EC03; L20261204-05 | — | P5 attribution | 3 supporting outputs, 3 vantages, 2 source questions |
| PT05 | candidate (candidate) | yes | Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established) | L20261203-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT06 | withdrawn (withdrawn) | direction only | Praise is plural, blame is singular (withdrawn: explained by answer length) | — | — | — | founding claim withdrawn at the 2026-12-03 review |
| PT07 | emerging (emerging) | yes | Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher | V01 (12-03 review); L20261204-01; L20261204-08; L20261207-08 | L20261207-01; L20261207-02; L20261207-08 | L20261204-01; L20261207-08 | 4 supporting outputs, 4 vantages, 12 source questions |
| PT08 | candidate (candidate) | yes | Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct | L20261204-06; L20261204-07 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT09 | candidate (candidate) | direction only | The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write | L20261204-07; P5 lexicon pass 2 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT10 | emerging (emerging) | yes | C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff | L20261204-09; L20261204-08; L20261206-01 | L20261207-01; L20261207-02 | L20261204-08; L20261206-01 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT11 | candidate (candidate) | yes | Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart | L20261204-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT12 | emerging (emerging) | direction only | Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it | L20261204-02; L20261204-03 | — | — | 2 supporting outputs, 2 vantages, 6 source questions |
| PT13 | emerging (emerging) | yes | Vice presidents are the least-seen level: their requests are screened out about as often as C-level decision-makers', but they accept the fewest appointments | L20261205-03; L20261206-01; L20261206-02 | L20261207-01; L20261207-02 | L20261206-01 | 3 supporting outputs, 3 vantages, 4 source questions |
| PT14 | candidate (candidate) | yes | Decision-makers write their best relationships as something done together ('we', 'our') and their worst as something the vendor does ('they') | L20261205-06 | L20261207-05 | L20261205-06 | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT15 | candidate (candidate) | direction only | Where salespeople come prepared on their own products, more decision-makers build the business case alone; where they come prepared on the customer, fewer do (groups, not people; weak) | L20261206-08 | — | L20261206-08 | 1 supporting output(s), 1 vantage(s), 2 source question(s) |
| PT16 | candidate (candidate) | direction only | Decision-makers keep back what a vendor qualifies on: about half have a purchase limit, and most of those will not say what it is | L20261206-03 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT17 | candidate (candidate) | yes | In remembered relationships, the shared vision and the vendor's assurance mark the best; price and the business case mark the worst | L20261206-05; L20261206-06 | — | L20261207-04 | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT18 | candidate (candidate) | yes | The more often decision-makers meet salespeople, the more their firms concentrate spending with strategic providers (groups, not people; direction unknown) | L20261206-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT19 | candidate (new) | direction only | What a vendor meets is not who decision-makers are: meetings over-represent those who take many (C-level, Europe-headquartered, weekly contact) and under-represent those who take few (vice presidents, directors, US-headquartered) (model: meetings drawn in proportion to appointments accepted) | L20261207-02 | L20261207-01 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT20 | candidate (new) | yes | The worst is not the mirror of the best: what wins (knowing the business, solving the problem, continuity) and what loses (putting the sale before the customer, disrespect) are mostly different behaviours | L20261207-04 | L20261207-05 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |

## Rule-change proposals (nothing changes until Scott merges a fix/ branch)

- **Engine gap (for Scott).** SM01 has no combination for written fields, so a response audit of Q21–Q25 (non-answers, refusals) cannot run (P20261207-03). Proposal: add written fields to SM01's formats through a fix/ branch to `scripts/p6_build_inventory.py`.
- **New method candidates (for Scott).** LM07 (size-biased distribution) and LM08 (formal concept analysis) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted.
- **Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test or a worst-case bound. Today only PT12 is emerging on direction alone.

## Where to look next

- Look along the lines the lab has barely used (L20261207-10): best vs worst and valued vs received at Access and Agree. Valued vs received across questions needs Scott's ruling or P6.S11's joint display (PR #63).
- PT19 rests on one question and a stated model. A second vantage: Q10 (follow-on meetings) or Q5 (screening) describe who a vendor keeps meeting — a several-answer or frequency question read the same way, one question at a time.
- PT07 vs function (L20261207-08): geography separates groups on Q1, Q3, Q12; function on Q7, Q11, Q13, Q15, Q19. A corrected test per question (IS04 with BH) would show which of these survive.
- PT20: is 'puts my needs before their sale' the written side of Q14 (agenda centred on the vendor's products)? Shown side by side by concept only (R08).

## Proposal only

- **P20261207-01** — Monetary cost of lost or stalled decisions (EC05; Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio (register citation)). What does a stalled or lost decision cost, in money? Why not run: needs_data (R09): the survey holds no revenue, cost or deal-value data; the 23 written purchase limits (Q20_2) are below n = 25 and carry no currency. Would need money data (deal value, cost of delay) that this study never collected
- **P20261207-02** — Size-biased view of what vendors hear (extension of L20261207-02) (LM07; Patil, G. P., & Rao, C. R. (1978). Biometrics 34(2), 179–189). If a vendor judges its meetings by the decision-makers it meets most, how much better do those meetings look than the decision-makers' own view? Why not run: not runnable: weighting one question's result by another's is arithmetic across questions (R01), and a correct weighting needs each person's Q6 and Q9 together (R04). Would need respondent-level structured answers (schema slot exists, ADR-009)
- **P20261207-03** — Base and response audit of the written questions (SM01; Groves, R. M., et al. (2009). Survey Methodology (2nd ed.). Wiley). When asked about their worst vendor relationships, do more decision-makers fall silent (no answer, 'n/a', 'rather not say') than when asked about their best? Why not run: not expressible: valid.csv holds no SM01 combination for written fields (the engine audits structured fields only). Gap: an engine entry for response audits of written fields (rule change through a fix/ branch); the corpus already flags non-answers and refusals (05_open_ended/corpus.csv)
- **P20261207-04** — Importance–performance analysis (carried from P20261206-05) (MK01; Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79). Would a quadrant of what decision-makers call important against how often they receive it show where vendors over- and under-deliver? Why not run: not expressible: valid.csv holds no MK01 combination (R01, R11); and the 2026-12-03 review standard on valued vs received. Now also flagged by L20261207-10: 'valued vs received' is the line the lab has looked along least (one pattern); P6.S11 (PR #63) is the route the rules allow

## New method candidates (for Scott)

- **LM01** Kendall's W coefficient of concordance — Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill. Status: candidate — not in method_register.csv; for Scott.
- **LM02** Convergence coding across outputs (triangulation protocol) — Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394. Status: candidate — superseded for pattern synthesis by LM04 (2026-12-04): its scored thresholds were withdrawn at Scott's review of the 2026-12-03 run (brief, section 4); kept for the record.
- **LM03** Dictionary-based content analysis — Stone, P. J., Dunphy, D. C., Smith, M. S., & Ogilvie, D. M. (1966). The General Inquirer: A Computer Approach to Content Analysis. MIT Press; Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). The Development and Psychometric Properties of LIWC2015. University of Texas at Austin. Status: candidate — not in method_register.csv; for Scott.
- **LM04** Conceptually ordered meta-matrix across outputs (cross-case display) — Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8. Status: candidate — not in method_register.csv; for Scott; used again unchanged by L20261205-10 (2026-12-05) so pattern status stays comparable across runs; used again unchanged by L20261206-10 (2026-12-06), with a 'tested' column reported beside status, not used for it; used again unchanged by L20261207-09 (2026-12-07).
- **LM05** Pronoun and agency analysis (function-word analysis) — Pennebaker, J. W. (2011). The Secret Life of Pronouns. Bloomsbury; Tausczik, Y. R., & Pennebaker, J. W. (2010). The psychological meaning of words: LIWC and computerized text analysis methods. Journal of Language and Social Psychology 29(1), 24–54; Halliday, M. A. K., & Matthiessen, C. M. I. M. (2014). Halliday's Introduction to Functional Grammar (4th ed.). Routledge. Status: candidate — not in method_register.csv; for Scott.
- **LM06** Cochran–Armitage test for trend in proportions, with Armitage's partition — Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386. Status: candidate — not in method_register.csv; for Scott.
- **LM07** Size-biased (weighted) distribution — Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Cox, D. R. (1969). Some sampling problems in technology. In N. L. Johnson & H. Smith (Eds.), New Developments in Survey Sampling (pp. 506–527). Wiley; Feld, S. L. (1991). American Journal of Sociology 96(6), 1464–1477. Status: candidate — not in method_register.csv; for Scott.
- **LM08** Formal concept analysis — Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer. Status: candidate — not in method_register.csv; for Scott.

## How to accept or reject

Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):

```
accept L20261207-01
reject L20261207-02 — <reason>
verdict L20261207-03: useful|misleading|wrong|duplicate — <reason>
```

Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id (`accept PT19`, `reject PT20 — <reason>`).
