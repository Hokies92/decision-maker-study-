# Analysis lab — 2026-12-08

Daily analysis lab, sixth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.

**Published page (private until shared):** https://claude.ai/artifact/TYEmiC6ESCoZ7mEgEWJPqd

## Reading taken (unattended run)

- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.
- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -07 runs (PR #67–#71) are not merged, so the shared files are carried forward from the 2026-12-07 branch (`e5d5ef3`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).
- **Verdicts.** PR #67, #68, #69, #70 and #71 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.
- **Where to look (chosen today).** The candidates waiting for a second vantage (PT05, PT08, PT11, PT14, PT15, PT19, PT20), each approached from a line it had not crossed: PT05 through every group; PT08 and PT14 through the attribution layer and through network structure; PT11 and PT20 across structured vs written; PT15 from material instead of preparation; PT19 from screening instead of meetings. Two questions read for the first time from a new angle: Q19 (the plan) and the vendor names in Q22/Q23.
- **Validity.** One planned analysis changed method during the run: the screening view (L20261208-03) was planned under LM07, whose first prerequisite is a count field with a DS05 combination; Q5 is a banded percentage, so it runs under a new candidate, LM10, which reports every result at the band midpoint and both bounds. Two attribution and co-occurrence frames combine two questions each; their decision-maker shares are therefore compared question by question or by mention share, not frame against Q21 alone.
- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question, or two frames written by the same people, count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.
- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers' codes from `05_open_ended/codes.csv`; vendor mentions from `05_open_ended/index/vendor_mentions.csv`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.
- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.

## Analyses

| Output | Lane | Method | Operation | Line of demarcation | Result |
|---|---|---|---|---|---|
| L20261208-01 | analytical | DC02 Stated importance of attributes | mirror; rotation | scale cut-point: very important vs important, at the Case gate (valued); every non-overlapping dimension | All 319, 'Very important': Q19_6 39%; Q19_2 37%; Q19_1 33%; Q19_5 32%; Q19_3 28% (Q19_6 a way to keep adding value with reporting and measurement, highest; Q19_3 skills, lowest). 'Very or somewhat important': Q19_6 86%;… |
| L20261208-02 | analytical | DS06 Rank items within one question | rotation | every non-overlapping dimension: own need vs the salesperson's conversation | All 319: Q7_1 63%; Q7_2 57%; Q7_3 44%; Q7_6 41%; Q7_5 34%; Q7_4 30%; Q7_7 19%; 'compelling conversation with the salesperson' ranks 7 of 7. In 35 of 39 groups both own-need reasons (already looking; a business problem)… |
| L20261208-03 | analytical | LM10 (new) Weighted distribution with a banded weight and bound sensitivity | inversion; rotation | the vendor's requests that get past staff vs the decision-makers asked (weighted) | Under the stated model (equal requests per decision-maker), 62% of requests get past staff on average. The 18% whose staff screen out more than 60% receive 7% of the requests that get through (8% / 5% at the lower / upp… |
| L20261208-04 | analytical | QL01 Qualitative content analysis (attribution layer) | mirror; translation | credit and blame: abstract vs best vs worst (written), question by question | Share of decision-makers whose answers credit or blame each actor, question by question — the salesperson: Q21 53%; Q22 15%; Q24 90%; Q23 20%; Q25 83%; the vendor organisation: Q21 43%; Q22 89%; Q24 10%; Q23 83%; Q25 15… |
| L20261208-05 | analytical | BY02 Probability one group's share exceeds another's | rotation; mirror | every non-overlapping dimension: vendor- vs customer-centred agenda (Bayesian pairs) | All 319: the agenda is centred on the vendor (present their products; pitch on a key word) for 60% (0.541–0.648), on the customer (understand our challenges; partner) for 15%. Vendor-centred exceeds customer-centred in… |
| L20261208-06 | holistic | CM04 Correlation of two measures across groups | translation | material (Vision) → building the case (Case) across groups (ecological) | Across 39 groups (building most or all of the case themselves: 20%–46%): 'fit' items run negative with building alone in 3 of 4 (Q12_3 +0.17; Q12_5 -0.44; Q12_6 -0.56; Q12_7 -0.55); 'cost' items positive in 3 of 5 (Q12_… |
| L20261208-07 | holistic | QL04 Joint display of survey and written results (convergence coding) | mirror; inversion | structured vs written, concept by concept (Q13 ↔ best/worst behaviours) | Survey (Q13, all 319): split 5; table stakes 2; differentiator 2 (beyond the worst-case SE). Written classes: Q13_1 dissatisfier; Q13_2 both sides; Q13_3 satisfier; Q13_4 both sides; Q13_5 both sides; Q13_6 satisfier; Q… |
| L20261208-08 | holistic | NS03 Code co-occurrence network | translation; mirror | co-occurrence structure: abstract vs best vs worst (written) | differentiator: 289 answers, 152 with two or more behaviours, 161 edges; best: 226 answers, 154 with two or more behaviours, 196 edges; worst: 193 answers, 103 with two or more behaviours, 120 edges. Share of behaviour… |
| L20261208-09 | holistic | LM09 (new) Two-mode (affiliation) network, signed by frame | inversion | one brand vs the field: vendors named most and least effective (written) | Decision-makers naming at least one company: most effective 210, least effective 142; 822 decision-maker–vendor edges (most effective 533, least effective 289) across 303 vendors. 54 vendors are named on both sides and… |
| L20261208-10 | holistic | LM04 Conceptually ordered meta-matrix across outputs (pattern update) | cross-run pattern search | all operations and lines used so far | 22 patterns: 9 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13; PT15), 12 candidate, 1 withdrawn. Status changes: PT15 candidate → emerging; PT21 new → candidate; PT22 new → candidate. Emerging on direction onl… |

### L20261208-01 — Stated importance of attributes

**Question.** Where a vision becomes a plan, which help do decision-makers call very important — and does the order change when the bar is 'important at all'?

- **Method and citation:** DC02 Stated importance of attributes. Keeney, R. L., & Raiffa, H. (1976). Decisions with Multiple Objectives. Wiley
- **Combination and rule check:** `DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6` — valid (valid.csv); one question, one stem, scale and base (R11): pairs separated only beyond the worst-case SE; valued side only, never set against a received result (R01); groups described side by side, not tested
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L01_dc02_q19_vision_to_plan.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-01_q19_importance.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-01_pairs.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-01_groups.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-01_q19_importance.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-01_summary.csv`
- **Operation:** mirror; rotation · **Line of demarcation:** scale cut-point: very important vs important, at the Case gate (valued); every non-overlapping dimension · **Gate:** Case
- **Scope:** All 319; 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q19 'How important are the following attributes for shaping a vision into a clear program plan?' — five attributes: a conceptual model or framework; a process map; recommendations for required skills; a technical schematic; a clear way to make sure the initiative continuously adds value, with reporting and measurement (VERBATIM, abridged)
- **Vantage point:** The decision-maker turning a vision into a program plan
- **Scale:** Share 'Very important' (Wilson 95%) beside share 'Very or somewhat important'; pairs beyond the worst-case SE
- **Stakes for the customer:** Whether the help a vendor offers at the plan stage is the help the decision-maker would act on, or only the help they would not refuse
- **Vendor view (INFERRED):** Customers say all of it is important, so deliver all of it (lexicon L15: solution; vision selling; L19: implementation handoff)

**Result.** All 319, 'Very important': Q19_6 39%; Q19_2 37%; Q19_1 33%; Q19_5 32%; Q19_3 28% (Q19_6 a way to keep adding value with reporting and measurement, highest; Q19_3 skills, lowest). 'Very or somewhat important': Q19_6 86%; Q19_2 85%; Q19_1 90%; Q19_5 80%; Q19_3 84%; every attribute is important to at least 80%. Of those calling an attribute important, 33%–45% call it very important. Pairs beyond the worst-case SE: 1 of 10 at 'very' (Q19_6>Q19_3), 1 at 'important'; all five ranks change between the two cut-points (conceptual model first at 'important', 90%; third at 'very'). Across 39 groups, the attribute most often 'very important' is Q19_6 in 21; in 34 groups no attribute is very important to half.

**Reading (INFERRED).** At the gate where a vision becomes a plan, decision-makers do not refuse any of the help listed — four in five or more call each item important — but none is 'very important' to as many as two in five. A vendor that hears 'important' hears consensus; the priority a decision-maker would act on is smaller and sits elsewhere: a way to keep proving value (measurement and reporting) leads 'very' in about half the groups, while a conceptual model of how the pieces fit is the most widely accepted and only third as a priority. The two cut-points tell different stories, which is the point of reading both (new candidate PT21; mirror for PT12 on the valued side).

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-01_q19_importance.svg`

**Limits.** Valued side only; 'very' vs 'somewhat' is the decision-maker's own scale, read as stated importance, not revealed; Q19_4 (quality control) and Q19_7 (Other, n < 25) excluded

### L20261208-02 — Rank items within one question

**Question.** Does the decision-maker's own need lead the reasons for taking an appointment in every kind of decision-maker — and where does the salesperson's conversation rank?

- **Method and citation:** DS06 Rank items within one question. Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley
- **Combination and rule check:** `DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8` — valid (valid.csv); items of one question share stem, scale and base (R11), compared within a group only beyond the worst-case SE; groups described side by side, not tested against each other; Q7_8 'Other' listed, not ranked
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L02_ds06_q7_reasons_every_group.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-02_q7_by_group.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-02_q7_ranks.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-02_summary.csv`
- **Operation:** rotation · **Line of demarcation:** every non-overlapping dimension: own need vs the salesperson's conversation · **Gate:** Access
- **Scope:** All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q7 'For what reasons do you to take an appointment?' (VERBATIM, several answers): own need (Q7_1 already actively looking; Q7_2 a business problem I currently have) vs Q7_7 'I had a compelling conversation with the sales person who scheduled the meeting.'
- **Vantage point:** The decision-maker deciding whether to give a salesperson an hour
- **Scale:** Share choosing each reason; rank within the group; own-need items above Q7_7 beyond the worst-case SE
- **Stakes for the customer:** Whether the meeting a vendor books was won by its salesperson or was already the decision-maker's to give
- **Vendor view (INFERRED):** The meeting was set by a good conversation (lexicon L09: meeting set; appointment booked; qualified lead)

**Result.** All 319: Q7_1 63%; Q7_2 57%; Q7_3 44%; Q7_6 41%; Q7_5 34%; Q7_4 30%; Q7_7 19%; 'compelling conversation with the salesperson' ranks 7 of 7. In 35 of 39 groups both own-need reasons (already looking; a business problem) sit above the salesperson's conversation beyond the worst-case SE; in 38 at least one does (not separated: Utilities and Telecommunications (Industry — 7 groups)). The conversation ranks last of seven in 36 groups (range 9%–30%). 'Already looking' leads 'a business problem' in 33 groups, but the two are separated in none.

**Reading (INFERRED).** Through every line of demarcation the lab can draw — level, function, size, revenue, headquarters, industry, contact frequency, B2B or B2C — the appointment belongs to the decision-maker's own need, not to the salesperson who booked it. What a vendor records as 'meeting set by our rep' is, for the decision-maker, a need that already existed. PT05 now holds in nearly every group, on the same answers (robustness, not new recurrence); which own-need reason leads stays open.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-02_q7_ranks.svg`

**Limits.** Q7 is several answers: shares do not add to 100%; recall of reasons in general, not of one meeting; groups share people across dimensions

### L20261208-03 — Weighted distribution with a banded weight and bound sensitivity

**Question.** If a vendor sends the same number of meeting requests to every decision-maker, whose requests get past staff — compared with who the decision-makers are?

- **Method and citation:** LM10 (new) Weighted distribution with a banded weight and bound sensitivity. Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer
- **Combination and rule check:** `LM10 on Q5 (method candidate; DS01:Q5 and IS04:Q5 in valid.csv)` — method candidate (not in the engine), prerequisites checked: one banded field (Q5, ordinal bands of a percentage) weighted by itself only (R01); results at the band midpoint and both bounds, direction claimed only where all three agree; groups one non-overlapping dimension at a time (R06), groups below n = 25 in the totals, never described (R05); group-level (R07). LM07 does not apply (its weight must be a count with a DS05 combination)
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L03_lm10_q5_requests_that_get_through.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-03_reach_by_band.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-03_group_mix.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-03_reach.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-03_summary.csv`
- **Operation:** inversion; rotation · **Line of demarcation:** the vendor's requests that get past staff vs the decision-makers asked (weighted) · **Gate:** Access
- **Scope:** All 319; every non-overlapping dimension (all groups in the totals; 39 with n >= 25 described)
- **Items compared:** Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?' (VERBATIM); five bands, 0%-20% … 81%-100%
- **Vantage point:** The vendor, looking at decision-makers through the requests that reach them (inverted against the 319 asked)
- **Scale:** Share of decision-makers vs share of requests that get through, by band and by group (95% bootstrap; midpoint, lower and upper band bound)
- **Stakes for the customer:** Whether the decision-makers a vendor's outreach reaches are the ones it was aiming at
- **Vendor view (INFERRED):** More touches, more reach; get past the gatekeeper (lexicon L05: prospecting; cadence; touches; L06: getting past the gatekeeper)

**Result.** Under the stated model (equal requests per decision-maker), 62% of requests get past staff on average. The 18% whose staff screen out more than 60% receive 7% of the requests that get through (8% / 5% at the lower / upper band bound); the 29% who screen out 20% or less receive 43%. By level (share of decision-makers → share of requests reaching): Manager 0.232→0.250 (0.235–0.266); Director 0.473→0.493 (0.472–0.512); Vice president 0.132→0.116 (0.103–0.130); C-level 0.163→0.141 (0.129–0.154); mean pass-through Manager 0.67; Director 0.65; Vice president 0.55; C-level 0.54. Less reached beyond the interval, same direction at every band bound: C-level (Level — IT decision-makers); C-level (Level — combined); Vice president (Level — combined); 20,000+ employees (Company employees); United Kingdom (Headquarters country); more reached: Manager (Level — IT decision-makers); Manager (Level — combined); $1 billion to $4.9 billion (Company revenue); Utilities and Telecommunications (Industry — 7 groups). Largest gap 2.84 points; direction stable at the band bounds in 38 of 39 groups.

**Reading (INFERRED).** Staff screening tilts whom a vendor's outreach reaches, but only a little: managers are slightly over-represented among the requests that get through, C-level and vice presidents slightly under. Set beside yesterday's meeting-weighted view (L20261207-02), the C-level runs the other way: fewer of a vendor's requests reach them, yet they accept more of the meetings that happen. Which crowd a vendor sees depends on the door it looks through — requests or meetings — and vice presidents are the one level under-represented through both. Contrast for PT19 and PT10, robustness for PT13.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-03_reach.svg`

**Limits.** Model assumption (INFERRED): equal requests per decision-maker, pass-through at 1 − the band's screened share; the true volume of requests per level is unknown; counts reconstructed as round(share × n); groups, not people

### L20261208-04 — Qualitative content analysis (attribution layer)

**Question.** Whom do decision-makers credit or blame — the vendor organisation, the salesperson, the product, their own company — in the abstract, about their best, and about their worst?

- **Method and citation:** QL01 Qualitative content analysis (attribution layer). Mayring, P. (2014). Qualitative Content Analysis: Theoretical Foundation, Basic Procedures and Software Solution. SSOAR; Weiner, B. (1985). An attributional theory of achievement motivation and emotion. Psychological Review 92(4), 548–573
- **Combination and rule check:** `QL01:CODE:attribution` — valid (valid.csv); written answers only (R08); frames and questions compared only beyond the worst-case SE (same people write several); no role level or stakeholder type on any respondent
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L04_ql01_attribution_by_frame.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-04_attribution.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-04_frame_pairs.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-04_attribution.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-04_summary.csv`
- **Operation:** mirror; translation · **Line of demarcation:** credit and blame: abstract vs best vs worst (written), question by question · **Gate:** Relationship (cross-gate)
- **Scope:** Codable answers: Q21 (abstract), best (Q22 + Q24), worst (Q23 + Q25); and each question on its own
- **Items compared:** Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'which 3 companies have sales teams you find MOST / LEAST effective…why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged); Phase 5 attribution codes
- **Vantage point:** The decision-maker deciding who made the relationship good or bad
- **Scale:** Share of decision-makers naming each actor (Wilson 95%); pairs of frames and of matched questions beyond the worst-case SE
- **Stakes for the customer:** Whether a vendor can learn from praise and blame who, on its side, made the difference
- **Vendor view (INFERRED):** Our brand and our product win deals; a bad rep loses them (lexicon L26: win/loss analysis)

**Result.** Share of decision-makers whose answers credit or blame each actor, question by question — the salesperson: Q21 53%; Q22 15%; Q24 90%; Q23 20%; Q25 83%; the vendor organisation: Q21 43%; Q22 89%; Q24 10%; Q23 83%; Q25 15%; the product: Q21 8%; Q22 10%; Q24 0%; Q23 1%; Q25 2%; their own company: at most 0.4%. Best vs worst (frames) separated on 0 of 5 actors; matched wording: Q22 vs Q23 on 1 (The product or service (Q22)), Q24 vs Q25 on 0. Q21 vs each remembered question: Q22: 2; Q23: 3; Q24: 3; Q25: 3.

**Reading (INFERRED).** Whom decision-makers credit or blame follows what they were asked about — companies' sales teams (Q22/Q23) bring the vendor organisation, a point of contact (Q24/Q25) brings the salesperson — and barely differs between the best and the worst. The same actors carry praise and blame; what differs is how they behaved (L20261207-04) and how the decision-maker tells it (PT14's pronouns), not who is named. In the abstract (Q21) decision-makers split between the salesperson and the vendor organisation, and almost never name their own company. Contrast for PT14 and PT08.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-04_attribution.svg`

**Limits.** One coder (INFERRED), blind-checked in Phase 5; the frames combine two questions each, so frame shares are not comparable with Q21's single question — compare question by question; Q22/Q23 ask about companies' sales teams and Q24/Q25 about a point of contact, which steers attribution

### L20261208-05 — Probability one group's share exceeds another's

**Question.** Is the salesperson's agenda centred on the vendor for every kind of decision-maker, or do some groups meet a different salesperson?

- **Method and citation:** BY02 Probability one group's share exceeds another's. Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press
- **Combination and rule check:** `BY02:Q14` — valid_with_condition (valid.csv): R06 — pairs only within one non-overlapping dimension; R05 — groups below n = 25 shown, not compared; 'clear' fixed in advance at Pr > 0.975 or < 0.025, with the count expected by chance reported
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L05_by02_q14_agenda_every_line.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-05_groups.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-05_pairs.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-05_agenda.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-05_summary.csv`
- **Operation:** rotation; mirror · **Line of demarcation:** every non-overlapping dimension: vendor- vs customer-centred agenda (Bayesian pairs) · **Gate:** Vision
- **Scope:** All 319 and 39 groups (n >= 25); 57 within-dimension pairs
- **Items compared:** Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your interactions?' (VERBATIM, abridged): options 1–2 ('They only want to tell me about their products and services and present what they do.'; 'They listen for a key word or two so they can launch into a prepared pitch…') vs options 4–5 ('They try to understand our challenges and offer suggestions…'; 'They are genuinely interested in partnering with us…')
- **Vantage point:** The decision-maker across the table, by who they are and where they work
- **Scale:** Share per side with a 95% Beta posterior interval; Pr(group A > group B) within each line
- **Stakes for the customer:** Whether a salesperson who pitches is a property of some customers or of the meeting itself
- **Vendor view (INFERRED):** Some segments want product detail; tailor the pitch by persona (lexicon L12: pitch; demo; value proposition)

**Result.** All 319: the agenda is centred on the vendor (present their products; pitch on a key word) for 60% (0.541–0.648), on the customer (understand our challenges; partner) for 15%. Vendor-centred exceeds customer-centred in 39 of 39 groups; vendor-centred ranges 48%–73% (lowest United Kingdom (Headquarters country); highest Once a week or more often (Frequency of contact with salespeople)). Within a line, 4 of 57 pairs differ clearly on the vendor-centred side (United States > United Kingdom (Headquarters country; 0.983); Once a week or more often > Between once a quarter or once a month (Frequency of contact with salespeople; 0.990); Services > Finance and Insurance (Industry — 7 groups; 0.978); Public Sector > Finance and Insurance (Industry — 7 groups; 0.982)) and 0 on the customer-centred side; about 2.9 clear pairs per side are expected by chance.

**Reading (INFERRED).** No group of decision-makers meets a salesperson whose agenda is more often about them than about the vendor. The pitch is not a property of a segment a vendor could re-target; it is what the meeting is. The few clear differences are about as many as chance would give; the one that reads as the largest is contact frequency — those who meet salespeople weekly or more report the vendor-centred agenda most. Robustness for PT01 and PT02 on Q14.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-05_agenda.svg`

**Limits.** Option 3 belongs to neither side; counts reconstructed as round(share × n); 'clear' pairs are expected by chance at about 5% of pairs

### L20261208-06 — Correlation of two measures across groups

**Question.** Do the groups that find vendor material fitting also less often have to build the business case themselves?

- **Method and citation:** CM04 Correlation of two measures across groups. Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15, 351–357
- **Combination and rule check:** `CM04:Q12_1__top2+Q18__self_built; CM04:Q12_2__top2+Q18__self_built; CM04:Q12_3__top2+Q18__self_built; CM04:Q12_4__top2+Q18__self_built; CM04:Q12_5__top2+Q18__self_built; CM04:Q12_6__top2+Q18__self_built; CM04:Q12_7__top2+Q18__self_built; CM04:Q12_8__top2+Q18__self_built; CM04:Q12_9__top2+Q18__self_built` — valid_with_condition (valid.csv): R07 — describes groups, not individuals (ecological); correlation only, never subtracted (R01); no p-value (groups share people across dimensions); expected signs fixed before computing
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L06_cm04_material_to_case.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-06_group_points.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-06_correlations.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-06_material_to_case.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-06_summary.csv`
- **Operation:** translation · **Line of demarcation:** material (Vision) → building the case (Case) across groups (ecological) · **Gate:** Vision → Case
- **Scope:** 39 groups (n >= 25) of 11 non-overlapping dimensions
- **Items compared:** Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials, such as collateral, case studies, data sheets, and ROI calculators…' nine statements (Agree + Strongly agree) against Q18 options 4–5 ('I can identify potential impact, but not quantify…'; 'Limited materials were provided. We had to do…') (VERBATIM, abridged)
- **Vantage point:** Groups of decision-makers, seen side by side (not people)
- **Scale:** Spearman ρ across groups, pooled and line by line
- **Stakes for the customer:** Whether material a vendor writes for the customer takes work off the customer at the business case
- **Vendor view (INFERRED):** Content is a marketing deliverable; the business case is a sales deliverable (lexicon L16: collateral; L20: business case; ROI calculator)

**Result.** Across 39 groups (building most or all of the case themselves: 20%–46%): 'fit' items run negative with building alone in 3 of 4 (Q12_3 +0.17; Q12_5 -0.44; Q12_6 -0.56; Q12_7 -0.55); 'cost' items positive in 3 of 5 (Q12_1 +0.34; Q12_2 -0.06; Q12_4 +0.38; Q12_8 +0.15; Q12_9 -0.35). Strongest: Q12_6__top2 'The content feels like it's written for people like me.' (ρ −0.56); median |ρ| 0.35. Line by line, 27 of 45 signs as expected.

**Reading (INFERRED).** The shape found on 2026-12-06 for preparation (PT15) appears again for material: groups that more often find vendor material relevant, timely and written for people like them less often carry the business case alone, and groups that more often find it useless or more style than substance more often do. Three items run against expectation (easy to share; too much to sort, near zero; information from other sources). Ecological: this describes groups, not any decision-maker. PT15 is restated to cover both preparation and material and becomes emerging, on direction only — for Scott's verdict.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-06_material_to_case.svg`

**Limits.** Ecological: a group-level association says nothing about any decision-maker; the 'fit' / 'cost' split is a judgement fixed before computing (INFERRED); |ρ| moderate at most

### L20261208-07 — Joint display of survey and written results (convergence coding)

**Question.** What the survey calls table stakes or a differentiator in a meeting — is it what decision-makers praise in their best relationships, or blame in their worst?

- **Method and citation:** QL04 Joint display of survey and written results (convergence coding). Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Achieving integration in mixed methods designs. Health Services Research 48, 2134–2156; Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394
- **Combination and rule check:** `QL04:CODE:behaviour+Q13_1__differentiator; QL04:CODE:behaviour+Q13_2__differentiator; QL04:CODE:behaviour+Q13_3__differentiator; QL04:CODE:behaviour+Q13_4__differentiator; QL04:CODE:behaviour+Q13_5__differentiator; QL04:CODE:behaviour+Q13_6__differentiator; QL04:CODE:behaviour+Q13_7__differentiator; QL04:CODE:behaviour+Q13_8__differentiator; QL04:CODE:behaviour+Q13_9__differentiator` — valid_with_condition (valid.csv): R12 — interpretation only, states no quantity of its own; joined by concept only, never by respondent; survey shares and written counts in separate panels, never on one axis or differenced (R08, R01); concept links and judgements INFERRED, fixed before reading
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L07_ql04_joint_display_q13_kano.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-07_joint_display.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-07_joint_display.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-07_summary.csv`
- **Operation:** mirror; inversion · **Line of demarcation:** structured vs written, concept by concept (Q13 ↔ best/worst behaviours) · **Gate:** Vision; Relationship (cross-gate)
- **Scope:** Survey: all 319 (Q13). Written: decision-makers with a codable best (Q22/Q24) or worst (Q23/Q25) answer; Q21 as colour
- **Items compared:** Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' nine statements (VERBATIM) beside Phase 5 behaviour codes linked by concept (INFERRED)
- **Vantage point:** The decision-maker answering a survey and the same population writing about real relationships
- **Scale:** Survey: 'table stakes' vs 'differentiator' beyond the worst-case SE; written: satisfier / dissatisfier / both / rare; judgement agree / expand / disagree / silent
- **Stakes for the customer:** Whether a vendor that does what customers call table stakes avoids the complaints, and whether doing what they call differentiating earns the praise
- **Vendor view (INFERRED):** Differentiate on insight and challenge (lexicon L13: insight selling; thought leadership; L28: challenging the customer)

**Result.** Survey (Q13, all 319): split 5; table stakes 2; differentiator 2 (beyond the worst-case SE). Written classes: Q13_1 dissatisfier; Q13_2 both sides; Q13_3 satisfier; Q13_4 both sides; Q13_5 both sides; Q13_6 satisfier; Q13_7 both sides; Q13_8 both sides; Q13_9 satisfier. Convergence: expand 6; agree 3. Agree: Q13_1 'a conversation, not a PowerPoint' is table stakes (61% vs 30%) and its written side is a dissatisfier (worst 37%, best 9%); Q13_3 'addresses … my business problems' is a differentiator (63%) and a satisfier (best 49%, worst 22%); Q13_8 'changes my mind or teaches me' is table stakes and named on both sides. Insight alone is named by 14% of best and 7% of worst accounts.

**Reading (INFERRED).** Where the two sources meet, they tell one story in Kano's terms: a conversation rather than a pitch is expected — nobody praises it, its absence fills the worst accounts — while a meeting about the decision-maker's own business problem is what both the survey and the best accounts single out. Teaching and insight, which much vendor method is built on, are split in the survey and thin in the written accounts. Concept-level only; colour for PT11 and PT20, never a count.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-07_joint_display.svg`

**Limits.** Concept links are a judgement (INFERRED) and several Q13 items share the same codes, so their written sides are not independent; one coder (written codes)

### L20261208-08 — Code co-occurrence network

**Question.** Which behaviours travel together in one answer — and is the abstract organised around what the vendor is or has, the remembered around how people treat the decision-maker?

- **Method and citation:** NS03 Code co-occurrence network. Carley, K. (1993). Coding choices for textual analysis: a comparison of content analysis and map analysis. Sociological Methodology 23, 75–126; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Finding community structure in very large networks. Physical Review E 70, 066111
- **Combination and rule check:** `NS03:CODE:behaviour` — valid (valid.csv); written answers only (R08); frames compared only beyond the worst-case SE; 'is or has' vs 'how people treat me' fixed before counting (INFERRED); no role level or stakeholder type
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L08_ns03_cooccurrence_by_frame.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-08_frames.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-08_nodes.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-08_edges.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-08_networks.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-08_summary.csv`
- **Operation:** translation; mirror · **Line of demarcation:** co-occurrence structure: abstract vs best vs worst (written) · **Gate:** Relationship (cross-gate)
- **Scope:** Codable answers: Q21 (abstract), best (Q22 + Q24), worst (Q23 + Q25)
- **Items compared:** Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'which 3 companies have sales teams you find MOST / LEAST effective…why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged); Phase 5 behaviour codes (30)
- **Vantage point:** The decision-maker putting an experience into words, several behaviours at once
- **Scale:** Weighted co-occurrence networks; strength and edge mix by class; communities (greedy modularity)
- **Stakes for the customer:** Whether what customers write about vendors is about what vendors are, or how vendors behave
- **Vendor view (INFERRED):** We are chosen for what we are: products, stability, track record (lexicon L03: value proposition; differentiation)

**Result.** differentiator: 289 answers, 152 with two or more behaviours, 161 edges; best: 226 answers, 154 with two or more behaviours, 196 edges; worst: 193 answers, 103 with two or more behaviours, 120 edges. Share of behaviour mentions on 'what the vendor is or has': abstract 30%, best 32%, worst 24%; share of node strength: 26% / 31% / 24%. Hubs — abstract: Knows my business 80; Solves my problem 47; Price and value for money 45; Flexible 39; best: Knows my business 96; Responsive 57; Solves my problem 55; Brings insight and ideas 47; worst: Puts my needs before their sale 46; Knows my business 38; Flexible 28; Price and value for money 25. Strongest pairs — abstract: Knows my business + Solves my problem (18); Price and value for money + Product quality (10); Puts my needs before their sale + Knows my business (6); worst: Puts my needs before their sale + Knows my business (7); Puts my needs before their sale + Flexible (5); Puts my needs before their sale + Honest and trustworthy (5). Edge mix (is/has–is/has; treat–treat; across): has-has 0.131; treat-treat 0.603; across 0.266 (abstract), has-has 0.070; treat-treat 0.597; across 0.333 (worst).

**Reading (INFERRED).** Structurally, the abstract answers are not organised around what the vendor is or has: they centre on knowing the business and solving the problem, like the best accounts, with price close behind. The worst accounts centre on one hub — a salesperson who puts their sale first — tied to not knowing the business, inflexibility and dishonesty. So PT08's lexical contrast (capability nouns in the abstract) does not recur in how behaviours cluster; contrast for PT08, robustness for PT20 (best and worst have different hubs).

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-08_networks.svg`

**Limits.** One coder (INFERRED); answers with a single behaviour add no edge; frames combine two questions each, so decision-maker shares favour the best and worst frames — mention shares are the fairer comparison

### L20261208-09 — Two-mode (affiliation) network, signed by frame

**Question.** Does a vendor have one sales reputation, or is the same vendor one decision-maker's most effective sales team and another's least effective?

- **Method and citation:** LM09 (new) Two-mode (affiliation) network, signed by frame. Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Gini, C. (1912). Variabilità e mutabilità. Bologna
- **Combination and rule check:** `LM09 on Q22, Q23 vendor mentions (method candidate; the Phase 5 vendor index)` — method candidate (not in the engine), prerequisites checked: written answers only, no survey share (R08); edges from the committed vendor index, one per decision-maker × vendor × frame; counts described, not tested (one decision-maker names several vendors); no role level or stakeholder type on any respondent
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L09_lm09_vendor_two_mode_network.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-09_vendors.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-09_lorenz.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-09_vendor_network.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-09_summary.csv`
- **Operation:** inversion · **Line of demarcation:** one brand vs the field: vendors named most and least effective (written) · **Gate:** Relationship (cross-gate)
- **Scope:** Decision-makers naming at least one company in Q22 (most effective) or Q23 (least effective)
- **Items compared:** Q22 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST effective and please share your thoughts on why.'; Q23 '…LEAST effective…' (VERBATIM, abridged); vendors as matched in the Phase 5 index
- **Vantage point:** The field of vendors as decision-makers draw it, against each vendor's view of itself
- **Scale:** Edges per vendor per side; share most effective (Wilson 95%) beside the share across all vendors; Gini and Lorenz curves (bootstrap over decision-makers)
- **Stakes for the customer:** Whether a vendor's brand tells a customer what its salesperson will be like
- **Vendor view (INFERRED):** Our sales reputation is one thing we can measure and manage (lexicon L26: win/loss analysis; sales effectiveness)

**Result.** Decision-makers naming at least one company: most effective 210, least effective 142; 822 decision-maker–vendor edges (most effective 533, least effective 289) across 303 vendors. 54 vendors are named on both sides and carry 65% of all edges. Every one of the 11 vendors named by ten or more is named on both sides: IBM 85+/17− (above); HP 33+/24− (overlaps); Oracle 30+/11− (overlaps); Cisco 27+/14− (overlaps); Microsoft 23+/12− (overlaps); SAP 22+/6− (overlaps); Dell 9+/16− (below); Accenture 13+/9− (overlaps); Salesforce 10+/3− (overlaps); Xerox 10+/3− (overlaps); AT&T 4+/7− (below). Against the share across all vendors (65% most effective): overlaps 8; below 2; above 1. Concentration: Gini most effective 0.5548 (0.551–0.624; top five hold 37%), least effective 0.4602 (0.444–0.531; top five 29%). 8 decision-maker–vendor pairs are named on both sides by the same person.

**Reading (INFERRED).** A vendor sees one brand with one sales reputation; decision-makers draw a field in which every large vendor is somebody's most effective sales team and somebody else's least. Only one large vendor sits clearly above the field and two clearly below; the rest overlap it. Praise gathers on a few familiar names more than blame does, which may say as much about exposure as about effectiveness. What a decision-maker meets is a team or a person, not a brand (compare L20261208-04: the sales-team questions credit and blame the vendor organisation). New candidate PT22.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-09_vendor_network.svg`

**Limits.** Mentions follow exposure — large vendors are named more on both sides; vendor matching is INFERRED; the bootstrap of a concentration index runs high, so its interval is descriptive

### L20261208-10 — Conceptually ordered meta-matrix across outputs (pattern update)

**Question.** Which readings now recur from another vantage point, on other questions — and which met a contrast today?

- **Method and citation:** LM04 Conceptually ordered meta-matrix across outputs (pattern update). Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8
- **Combination and rule check:** `LM04 over all committed lab outputs (method candidate)` — method candidate, unchanged since 2026-12-04; states no quantity of its own (R12); status rule fixed in advance; same-answer cells count as robustness only; written beside structured is colour and never counts
- **Data:** script `exploration/lab/runs/2026-12-08/scripts/L10_lm04_pattern_update.py`; outputs `exploration/lab/runs/2026-12-08/outputs/L20261208-10_meta_matrix.csv`, `exploration/lab/runs/2026-12-08/outputs/L20261208-10_meta_matrix.svg`, `exploration/lab/runs/2026-12-08/outputs/L20261208-10_summary.csv`
- **Operation:** cross-run pattern search · **Line of demarcation:** all operations and lines used so far · **Gate:** All gates
- **Scope:** 22 patterns × every lab output so far (six runs) and the earlier step outputs
- **Items compared:** Every evidence cell, earlier and new (outputs/L20261208-10_meta_matrix.csv)
- **Vantage point:** The lab looking at its own readings
- **Scale:** Roles per cell; status emerging / candidate / withdrawn
- **Stakes for the customer:** Whether a reading that looks true from one side holds from another
- **Vendor view (INFERRED):** One study, one conclusion

**Result.** 22 patterns: 9 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12; PT13; PT15), 12 candidate, 1 withdrawn. Status changes: PT15 candidate → emerging; PT21 new → candidate; PT22 new → candidate. Emerging on direction only: PT12; PT15. Today's cells: 18 (CONTRASTS 6; ROBUSTNESS 5; COLOUR 3; SUPPORTS 3; MIRROR 1) on 14 patterns; all cells: 115 (SUPPORTS 43; ROBUSTNESS 42; CONTRASTS 18; COLOUR 7; MIRROR 4; WITHDRAWN 1).

**Reading (INFERRED).** Today found as many contrasts as supports. One candidate became emerging (PT15, under a widened statement that needs Scott's eye); two new candidates were added (PT21, PT22). Four candidates met a contrast from a new vantage: PT08 (abstract vs remembered) from attribution and from network structure; PT14 (we vs they) from attribution; PT19 (whom a vendor meets) and PT10 (C-level reachable) from screening. Read together, the contrasts say the same thing the patterns do from the other side: what a vendor sees depends on where it stands.

**Visual:** `exploration/lab/runs/2026-12-08/outputs/L20261208-10_meta_matrix.svg`

**Limits.** Role assignment is a judgement written next to each cell (INFERRED); PT15's statement was widened today and becomes emerging only under the wider wording

## Patterns

Method LM04 (meta-matrix; `outputs/L20261208-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. Statements are INFERRED.

| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |
|---|---|---|---|---|---|---|---|
| PT01 | emerging (emerging) | yes | What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business | S10 DS07; S10 IN01 | L20261208-05 | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT02 | emerging (emerging) | yes | From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography | S10 IS04; V01 (12-03 review); L20261204-05; L20261204-08; L20261204-09; L20261205-01 | L20261208-05 | L20261204-01; L20261207-08 | 6 supporting outputs, 6 vantages, 9 source questions |
| PT03 | emerging (emerging) | yes | Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves | L20261203-02; S10 EC03; L20261207-03 | — | L20261207-03 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT04 | emerging (emerging) | yes | A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are | L20261203-04; S10 EC03; L20261204-05 | — | P5 attribution | 3 supporting outputs, 3 vantages, 2 source questions |
| PT05 | candidate (candidate) | yes | Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established) | L20261203-01 | L20261208-02 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT06 | withdrawn (withdrawn) | direction only | Praise is plural, blame is singular (withdrawn: explained by answer length) | — | — | — | founding claim withdrawn at the 2026-12-03 review |
| PT07 | emerging (emerging) | yes | Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher | V01 (12-03 review); L20261204-01; L20261204-08; L20261207-08 | — | L20261204-01; L20261207-08 | 4 supporting outputs, 4 vantages, 12 source questions |
| PT08 | candidate (candidate) | yes | Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct | L20261204-06; L20261204-07 | — | L20261208-04; L20261208-08 | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT09 | candidate (candidate) | direction only | The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write | L20261204-07; P5 lexicon pass 2 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT10 | emerging (emerging) | yes | C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff | L20261204-09; L20261204-08; L20261206-01 | — | L20261204-08; L20261206-01; L20261208-03 | 3 supporting outputs, 3 vantages, 3 source questions |
| PT11 | candidate (candidate) | yes | Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart | L20261204-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT12 | emerging (emerging) | direction only | Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it | L20261204-02; L20261204-03 | — | — | 2 supporting outputs, 2 vantages, 6 source questions |
| PT13 | emerging (emerging) | yes | Vice presidents are the least-seen level: their requests are screened out about as often as C-level decision-makers', but they accept the fewest appointments | L20261205-03; L20261206-01; L20261206-02 | L20261208-03 | L20261206-01 | 3 supporting outputs, 3 vantages, 4 source questions |
| PT14 | candidate (candidate) | yes | Decision-makers write their best relationships as something done together ('we', 'our') and their worst as something the vendor does ('they') | L20261205-06 | — | L20261205-06; L20261208-04 | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT15 | emerging (candidate) | direction only | Where what the vendor brings is about the customer — preparation on their business, material written for them, relevant and timely — fewer decision-makers build the business case alone; where it is about the vendor, more do (groups, not people; ecological) | L20261206-08; L20261208-06 | — | L20261206-08; L20261208-06 | 2 supporting outputs, 2 vantages, 3 source questions; statement restated 2026-12-08 (was: 'Where salespeople come prepared on their own products, more decision-makers build the business case alone; where they come prepared on the customer, fewer do (groups, not people; weak)') |
| PT16 | candidate (candidate) | direction only | Decision-makers keep back what a vendor qualifies on: about half have a purchase limit, and most of those will not say what it is | L20261206-03 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT17 | candidate (candidate) | yes | In remembered relationships, the shared vision and the vendor's assurance mark the best; price and the business case mark the worst | L20261206-05; L20261206-06 | — | L20261207-04 | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT18 | candidate (candidate) | yes | The more often decision-makers meet salespeople, the more their firms concentrate spending with strategic providers (groups, not people; direction unknown) | L20261206-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT19 | candidate (candidate) | direction only | What a vendor meets is not who decision-makers are: meetings over-represent those who take many (C-level, Europe-headquartered, weekly contact) and under-represent those who take few (vice presidents, directors, US-headquartered) (model: meetings drawn in proportion to appointments accepted) | L20261207-02 | — | L20261208-03 | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT20 | candidate (candidate) | yes | The worst is not the mirror of the best: what wins (knowing the business, solving the problem, continuity) and what loses (putting the sale before the customer, disrespect) are mostly different behaviours | L20261207-04 | L20261208-08 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT21 | candidate (new) | yes | Where a vision becomes a plan, decision-makers call every kind of help important but few call any of it very important; the help most often very important is a way to keep proving value (measurement and reporting), the help most often important at all is a model of how the pieces fit | L20261208-01 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT22 | candidate (new) | direction only | A vendor does not have one sales reputation: every vendor named by ten or more decision-makers is named among both the most and the least effective sales teams, and praise is more concentrated on a few names than blame | L20261208-09 | — | — | 1 supporting output(s), 1 vantage(s), 2 source question(s); every supporting output reads the same written answers |

## Rule-change proposals (nothing changes until Scott merges a fix/ branch)

- **PT15 restated (for Scott).** The statement is widened from preparation to everything the vendor brings (preparation; material), because today's supporting cell reads Q12. Under the original wording PT15 stays a candidate. `accept PT15` keeps the widening; `reject PT15 — <reason>` returns it to the original wording at the next run.
- **Engine gap (carried).** IS05 (paired), CM01 (correspondence analysis) and SM01 (response audit) have no combinations for written fields, so best-vs-worst paired tests, a CA map of the written codes and a response audit of Q21–Q25 cannot run (P20261208-01, -02; P20261207-03). Proposal: add written fields to these methods' formats through a fix/ branch to `scripts/p6_build_inventory.py`.
- **New method candidates (for Scott).** LM09 (two-mode network) and LM10 (weighted distribution with a banded weight) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted.
- **Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test or a worst-case bound. Today PT12 and PT15 are emerging on direction alone.

## Where to look next

- PT15 now rests on a widened statement. A third vantage that does not read Q18 would test it properly: Q16 (choosing a vendor who turned a vision into a path to value) against Q8 or Q12 across groups (CM04 combinations exist for Q8 × Q19 and Q12 × Q19).
- Two doors, two crowds (L20261208-03 vs L20261207-02): a joint display of Q5 and Q6 by level, side by side and never combined, would show the C-level paradox on one page.
- PT22: is a contested vendor contested because of its people? The Q22/Q23 answers that name IBM, HP or Dell could be read for the behaviours named on each side (behaviour codes by vendor; the Phase 5 vendor view already lists them).
- PT21 (Case, valued): the received side at the same gate is Q18; set side by side by concept only (measurement and reporting vs 'quantify impacts'), never subtracted.

## Proposal only

- **P20261208-01** — McNemar test of two items (carried from P20261205-02, P20261206-03) (IS05; McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12, 153–157). Do the same decision-makers name a different kind of contact (account manager, consultant, executive…) for their best and their worst relationship? Why not run: not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); written fields are respondent-level but the engine has no IS05 text combination. Gap: an engine entry for paired tests on written codes (fix/ branch to scripts/p6_build_inventory.py)
- **P20261208-02** — Correspondence analysis of written codes × frame (CM01; Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press). On one map, which behaviours sit with the abstract, which with the best and which with the worst — a topology of the written answers? Why not run: not expressible: CM01's 25 combinations are structured fields (valid_with_condition); none reads Phase 5 codes. L20261208-08 reads the same codes as a network; a CA map would show the same contrasts on two axes
- **P20261208-03** — Importance–performance analysis (carried from P20261207-04) (MK01; Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79). Would a quadrant of what decision-makers call important against how often they receive it show where vendors over- and under-deliver? Why not run: not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received. Today L20261208-07 sets Q13 (valued) beside written accounts by concept instead — the route the rules allow
- **P20261208-04** — Monetary cost of lost or stalled decisions (carried from P20261207-01) (EC05; Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio). What does a stalled decision cost the decision-maker and the vendor? Why not run: needs_data (valid.csv): R09 — money figures need money data. Would need deal value or cost-of-delay data that this study never collected

## New method candidates (for Scott)

- **LM01** Kendall's W coefficient of concordance — Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill. Status: candidate — not in method_register.csv; for Scott.
- **LM02** Convergence coding across outputs (triangulation protocol) — Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394. Status: candidate — superseded for pattern synthesis by LM04 (2026-12-04): its scored thresholds were withdrawn at Scott's review of the 2026-12-03 run (brief, section 4); kept for the record.
- **LM03** Dictionary-based content analysis — Stone, P. J., Dunphy, D. C., Smith, M. S., & Ogilvie, D. M. (1966). The General Inquirer: A Computer Approach to Content Analysis. MIT Press; Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). The Development and Psychometric Properties of LIWC2015. University of Texas at Austin. Status: candidate — not in method_register.csv; for Scott.
- **LM04** Conceptually ordered meta-matrix across outputs (cross-case display) — Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8. Status: candidate — not in method_register.csv; for Scott; used again unchanged by L20261205-10 (2026-12-05) so pattern status stays comparable across runs; used again unchanged by L20261206-10 (2026-12-06), with a 'tested' column reported beside status, not used for it; used again unchanged by L20261207-09 (2026-12-07); used again unchanged by L20261208-10 (2026-12-08).
- **LM05** Pronoun and agency analysis (function-word analysis) — Pennebaker, J. W. (2011). The Secret Life of Pronouns. Bloomsbury; Tausczik, Y. R., & Pennebaker, J. W. (2010). The psychological meaning of words: LIWC and computerized text analysis methods. Journal of Language and Social Psychology 29(1), 24–54; Halliday, M. A. K., & Matthiessen, C. M. I. M. (2014). Halliday's Introduction to Functional Grammar (4th ed.). Routledge. Status: candidate — not in method_register.csv; for Scott.
- **LM06** Cochran–Armitage test for trend in proportions, with Armitage's partition — Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386. Status: candidate — not in method_register.csv; for Scott.
- **LM07** Size-biased (weighted) distribution — Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Cox, D. R. (1969). Some sampling problems in technology. In N. L. Johnson & H. Smith (Eds.), New Developments in Survey Sampling (pp. 506–527). Wiley; Feld, S. L. (1991). American Journal of Sociology 96(6), 1464–1477. Status: candidate — not in method_register.csv; for Scott.
- **LM08** Formal concept analysis — Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer. Status: candidate — not in method_register.csv; for Scott.
- **LM09** Two-mode (affiliation) network, signed by frame — Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Gini, C. (1912). Variabilità e mutabilità. Bologna. Status: candidate — not in method_register.csv; for Scott.
- **LM10** Weighted distribution with a banded weight and bound sensitivity — Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer. Status: candidate — not in method_register.csv; for Scott.

## How to accept or reject

Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):

```
accept L20261208-01
reject L20261208-02 — <reason>
verdict L20261208-03: useful|misleading|wrong|duplicate — <reason>
```

Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id (`accept PT15`, `reject PT22 — <reason>`).
