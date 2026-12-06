# Analysis lab — 2026-12-05

Daily analysis lab, third run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.

**Published page (private until shared):** https://claude.ai/artifact/XCZSk5tB7pLKyj2r4YcVY8

## Reading taken (unattended run)

- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.
- **Base.** Cut from `main` (`184f203`). The 2026-12-03 and 2026-12-04 runs (PR #67, PR #68) are not merged, so the shared files are carried forward from the 2026-12-04 branch (`0e57b12`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from both runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from the earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).
- **Verdicts.** PR #67 and PR #68 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.
- **Standards carried from Scott's review of 2026-12-03** (brief, section 4): differences between two items of one question count only beyond the worst-case standard error for answers from the same people; no comparison of 'valued' with 'received' across different questions (so MK01 is proposal only); written-answer rates normalised by length; pattern status by a rule fixed in advance. One tightening today: a new cell reading answers already behind a pattern counts as robustness, not support.
- **Methods.** Ten methods, all different from each other; nine are new to the lab (eight from `method_register.csv`, one new candidate, LM05). LM04 (pattern meta-matrix) is used again on purpose, unchanged, so that pattern status stays comparable across runs.
- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; source significance comments from `02_data_inventory/significance.csv`; the thread graph from `04_analytics_library/outputs/T06/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.
- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.

## Analyses

| Output | Lane | Method | Operation | Line of demarcation | Result |
|---|---|---|---|---|---|
| L20261205-01 | analytical | DS02 Share selecting an option | identity; rotation | stakeholder type: IT vs business decision-makers (function) | Top: Q1_3 'Understand our business, culture, and how to help us execute' 50% and Q1_2 'Focus on helping us realize an end result' 45% (not separated from each other; every other quality is). Mid-list, about a quarter ea… |
| L20261205-02 | analytical | SM02 Non-substantive answer share | mirror | structured list vs written-in words | No non-substantive option reaches 5%: 'Other' at most 4.7% (Q15_7), 'Don't know' at most 4.1% (Q20_PurchaseLimit). 94 written-in answers across 10 items; most from Q20_2_text (23), Q8_Other (17), Q15_Other (15). Of the… |
| L20261205-03 | analytical | IS01 Confidence interval for a share | inversion | role level; stakeholder type (function): what the vendor sees vs what is screened | All 319: 47% have more than 40% of meeting requests screened out by staff (Wilson 0.4162–0.5251); median band 21%-40%. 9% accept no appointments in a typical week, 33% accept 3 or more (median 2). Screened >40% / accept… |
| L20261205-04 | analytical | IS02 Source significance flags | mirror | source analyst's vantage vs corrected vantage, every gate × every non-overlapping dimension | 127 item × line pairs are flagged significant in the source; 92 are testable in the corrected map, of which 35 survive, 36 reach p < 0.05 only before correction and 21 show no difference. Surviving / flagged by gate: AC… |
| L20261205-05 | analytical | EC02 Search costs | inversion | vendor vocabulary (prospecting, referral, intent) vs decision-maker experience at Access | Q3, respond frequently: Email 53%, Phone 39%, Letter/mail 23%, Voicemail 18%, LinkedIn 6%, Twitter 3% (LinkedIn never or rarely 69%, Twitter 86%). Q4, initiate a meeting frequently after a superior 47%, colleague in the… |
| L20261205-06 | analytical | LM05 (new) Pronoun and agency analysis | inversion; mirror | best vs worst (written); who acts: vendor vs decision-maker | 573 best answers (4096 words), 523 worst (3233 words). 'we, us, our' 21.73 per 1,000 words in best vs 10.83 in worst (leans best, p_bh 0.001075); 'they, he, she' 24.66 vs 34.02 (leans worst, p_bh 0.038925); 'I, me, my'… |
| L20261205-07 | holistic | CM01 Correspondence analysis | rotation | every non-overlapping dimension at once (correspondence / topology) at Access | Axis 1 holds 48% of the inertia, axis 2 13%. Axis 1: Twitter: Occasionally; Twitter: Frequently; LinkedIn: Frequently ↔ Letter/mail: Rarely; LinkedIn: Rarely; Phone: Rarely; groups C-level (Level — combined); C-level (L… |
| L20261205-08 | holistic | CY01 Requisite variety | translation; rotation | between-group vs within-group variety, Access → Agree → Vision, every non-overlapping line | Agree and Vision (30 Agree/Vision items × up to 11 lines): a median 0.124% of the variety of answers lies between the groups of a line (90th percentile 1.568%; largest 6.387%, Q16 × Headquarters country; 1 of 330 cells… |
| L20261205-09 | holistic | NS01 Thread network centrality | inversion | design centrality vs lab attention (cross-run) | Recomputed degree and betweenness equal T06 for 37 threads (of 37). 31 lab outputs counted. 4 questions never had a focused analysis: Q2; Q10; Q16; Q20. Central and never focused: Q16 ('How often do you choose a vendor… |
| L20261205-10 | holistic | LM04 Conceptually ordered meta-matrix across outputs | cross-run pattern search | all lines used so far | 14 patterns: 7 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12), 6 candidate (PT05; PT08; PT09; PT11; PT13; PT14), 1 withdrawn (PT06). Status changes: PT13 new → candidate; PT14 new → candidate. Today's cells: 14 (RO… |

### L20261205-01 — Share selecting an option

**Question.** At the Baseline gate — not yet examined by the lab — which qualities do decision-makers say make a vendor strategic, and do IT and business decision-makers put them in the same order?

- **Method and citation:** DS02 Share selecting an option. Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley; Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. JASA 22, 209–212; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57, 289–300
- **Combination and rule check:** `DS02:Q1_1 … DS02:Q1_11` — valid (valid.csv); several answers: shares never summed (R03); function groups do not overlap (R06), n 160 and 159 (R05); neighbouring ranks separated only beyond the worst-case bound for answers of the same people
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L01_ds02_q1_strategic_qualities.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-01_q1_shares.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-01_q1_shares.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-01_summary.csv`
- **Operation:** identity; rotation · **Line of demarcation:** stakeholder type: IT vs business decision-makers (function) · **Gate:** Baseline
- **Scope:** All 319; IT decision-makers (160) and business decision-makers (159)
- **Items compared:** Q1_1–Q1_10 under 'What qualities make a vendor a strategic, value-added provider?' (VERBATIM); Q1_11 'Other' kept in the file
- **Vantage point:** The decision-maker deciding which vendors are strategic
- **Scale:** Share choosing each quality, Wilson interval; rank; IT vs business two-proportion test, BH over 10
- **Stakes for the customer:** Whether vendors invest in the qualities decision-makers use to sort strategic vendors from the rest
- **Vendor view (INFERRED):** Being strategic means our breadth: global capabilities, strategic influence, a value proposition

**Result.** Top: Q1_3 'Understand our business, culture, and how to help us execute' 50% and Q1_2 'Focus on helping us realize an end result' 45% (not separated from each other; every other quality is). Mid-list, about a quarter each: 'Easy to do business with' 29%, 'Flexible and reasonable' 28%, 'Global understanding of our business and corresponding capabilities' 26%, 'Strategic influence (both ways)' 25%, 'Sales goals are aligned with our success factors' 24%. Bottom: 'Strong ability to communicate in our language' 5%. IT vs business: 0 of 10 differ after BH (largest gap Q1_4, 8.3 pts); order agreement Kendall τ 0.733. 8 of 9 qualities are separated from the top one.

**Reading (INFERRED).** In the decision-maker's terms, a strategic vendor is one that understands their business and helps them reach an end result. The qualities that describe the vendor's own reach (global capabilities, strategic influence, sales goals aligned) sit mid-list, and none is chosen by more than half, so 'strategic' is not one thing. IT and business decision-makers sort the list in the same order, so at Baseline the stakeholder line does not split the view. The lexicon's vendor term for this concept ('value proposition; differentiation', L03) is about the vendor; the decision-maker's version is about themselves.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-01_q1_shares.svg`

**Limits.** Several-answer shares: a quality not chosen is not unimportant; the list was fixed by the designer (L02 shows how rarely 'Other' was used); group-level data

### L20261205-02 — Non-substantive answer share

**Question.** How often did decision-makers step outside the answer lists ('Other', 'Don't know'), and when they wrote something in, what was it about?

- **Method and citation:** SM02 Non-substantive answer share. Groves, R. M., Fowler, F. J., Couper, M. P., Lepkowski, J. M., Singer, E., & Tourangeau, R. (2009). Survey Methodology (2nd ed.). Wiley; Wilson (1927)
- **Combination and rule check:** `SM02:Q1_11; SM02:Q7_8; SM02:Q11_7; SM02:Q15_7; SM02:Q15_8; SM02:Q17; SM02:Q18; SM02:Q20_PurchaseLimit` — valid (valid.csv); items side by side, never subtracted across questions (R01); written-in counts on their own axis (R08)
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L02_sm02_outside_the_list.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-02_nonsubstantive.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-02_written_in.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-02_outside_the_list.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-02_summary.csv`
- **Operation:** mirror · **Line of demarcation:** structured list vs written-in words · **Gate:** Baseline, Access, Agree, Vision, Case
- **Scope:** All 319 (structured); 94 written-in answers with content (05_open_ended/corpus.csv, frame 'specify')
- **Items compared:** 'Other (Please specify)' in Q1, Q7, Q11, Q15, Q18; 'Don't know/Not applicable' in Q15, Q17, Q18, Q20 (VERBATIM labels); write-ins Q1_Other … Q20_2_text
- **Vantage point:** The decision-maker for whom the list did not fit
- **Scale:** Share choosing the non-substantive option (Wilson); count of written-in answers and their Phase 5 behaviour codes
- **Stakes for the customer:** Whether the instrument's frame — like a vendor's — left out something decision-makers needed to say
- **Vendor view (INFERRED):** Our sales stages and loss reasons capture why customers buy or walk away

**Result.** No non-substantive option reaches 5%: 'Other' at most 4.7% (Q15_7), 'Don't know' at most 4.1% (Q20_PurchaseLimit). 94 written-in answers across 10 items; most from Q20_2_text (23), Q8_Other (17), Q15_Other (15). Of the 15 Q15 write-ins (why an interested decision-maker did not buy), 7 name price or budget (dictionary written after reading them); Phase 5 coded 4 as B-PRICE.

**Reading (INFERRED).** The answer lists held for almost everyone. Where they did not, the gap is telling: the list of reasons an interested decision-maker walked away has no price or budget option, and that is what the write-ins add. It is a handful of people, so it does not displace the internal reasons (PT04); it marks the edge of the instrument's own frame — the place where a vendor's loss-reason list would put its centre.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-02_outside_the_list.svg`

**Limits.** Grid 'Other' rows (Q8_8, Q12_10, Q13_10, Q19_7) are not SM02 combinations and are left out of the structured panel; the price/budget dictionary for Q15 write-ins was written after reading them (INFERRED); codes INFERRED in source

### L20261205-03 — Confidence interval for a share

**Question.** A vendor learns about decision-makers from the meetings it gets. How large is the part it never sees — requests screened out by staff — and how does that differ by role level and by function?

- **Method and citation:** IS01 Confidence interval for a share. Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. JASA 22, 209–212
- **Combination and rule check:** `IS01:Q5; IS01:Q6` — valid (valid.csv); lines level (combined) and function do not overlap within themselves (R06); every group n >= 42 (R05); no test (tested in L20261204-08); Q5 and Q6 never combined (R01)
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L03_is01_screened_and_seen.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-03_screened_and_seen.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-03_screened_and_seen.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-03_summary.csv`
- **Operation:** inversion · **Line of demarcation:** role level; stakeholder type (function): what the vendor sees vs what is screened · **Gate:** Access
- **Scope:** All 319; level (combined): C-level 52, vice president 42, director 151, manager 74; function: IT 160, business 159
- **Items compared:** Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?'; Q6 'In a typical week, how many vendor sales person appointments do you accept?' (VERBATIM)
- **Vantage point:** The decision-maker behind the staff filter
- **Scale:** Share in each band with Wilson interval; median band
- **Stakes for the customer:** Whether the decision-makers a vendor meets are the ones it thinks it is reaching
- **Vendor view (INFERRED):** The executives we meet tell us what executives want

**Result.** All 319: 47% have more than 40% of meeting requests screened out by staff (Wilson 0.4162–0.5251); median band 21%-40%. 9% accept no appointments in a typical week, 33% accept 3 or more (median 2). Screened >40% / accept 3+ a week: C-level 63% / 56%; Vice president 64% / 17%; Director 40% / 26%; Manager 41% / 39%; ITDM 46% / 33%; BDM 48% / 32%.

**Reading (INFERRED).** Being screened and meeting many salespeople are not opposites. C-level decision-makers are screened most and still meet the most; vice presidents are screened as much but meet the fewest. A vendor that learns from the meetings it gets hears from C-level and managers and rarely from vice presidents — the least-seen level (PT13, candidate). Function makes no visible difference. Intervals overlap for most pairs; this is a description, not a test.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-03_screened_and_seen.svg`

**Limits.** Q5 is an estimate in bands; the meetings counted in Q6 are the ones accepted from all vendors, not one vendor's; group-level data; no respondent is given a level

### L20261205-04 — Source significance flags

**Question.** The original tables flag where groups differ. Which flags survive when groups are n >= 25, expected counts >= 5 and the tests are corrected together — and where does the original view see a difference the corrected one does not?

- **Method and citation:** IS02 Source significance flags. SRC-002 significance comments (02_data_inventory/significance.csv, P2.S05); mirrored against Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57, 289–300 (L20261204-08)
- **Combination and rule check:** `IS02:<Q item> × 11 non-overlapping dimensions (Q2–Q20 items with a source comment)` — valid_with_condition (valid.csv): R06 non-overlapping dimensions only; R05; the source's own test and group sizes are MISSING
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L04_is02_source_flags_mirror.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-04_flags_vs_corrected.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-04_crosstab.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-04_flags_mirror.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-04_summary.csv`
- **Operation:** mirror · **Line of demarcation:** source analyst's vantage vs corrected vantage, every gate × every non-overlapping dimension · **Gate:** Baseline → Case
- **Scope:** 846 item × dimension pairs with a source comment; L20261204-08 (550 corrected tests) snapshotted unchanged
- **Items compared:** Source comment 'There is a significant relationship between the Column Variable(s) and this Row Variable' (VERBATIM) per item × dimension
- **Vantage point:** The original analyst reading the deck vs the corrected reading
- **Scale:** Counts of item × line pairs: flagged and surviving, flagged and not, unflagged and differing
- **Stakes for the customer:** Whether the segment differences a reader of the original deck would act on are real
- **Vendor view (INFERRED):** The research shows our segments want different things

**Result.** 127 item × line pairs are flagged significant in the source; 92 are testable in the corrected map, of which 35 survive, 36 reach p < 0.05 only before correction and 21 show no difference. Surviving / flagged by gate: ACCESS 26/41; AGREE 3/16; CASE 1/8; VISION 4/24; baseline 1/3. At Access 26 of 41 survive; at every other gate 9 of 51. Function (IT vs business): 0/4. The corrected view finds 2 differences the source did not flag (Q6 × Level — IT decision-makers; Q18 × Headquarters country).

**Reading (INFERRED).** A reader of the original deck sees segment differences all along the journey. Corrected, most of those beyond Access dissolve, and the stakeholder line keeps none of its flags. The original analyst's view and a vendor's persona view lean the same way: both see decision-makers as more different from one another than they report being. The source's own test is undocumented (MISSING), so this shows what survives, not why the source flagged it.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-04_flags_mirror.svg`

**Limits.** The source test is undocumented (MISSING); several-answer items were not in the corrected map (proposal P20261204-01); the corrected map tests shares reconstructed as round(share × n)

### L20261205-05 — Search costs

**Question.** At Access, the vendor's words are about its own search for customers. Read through the economics of search, which routes to a meeting are cheap for the decision-maker and which are costly?

- **Method and citation:** EC02 Search costs. Stigler, G. J. (1961). The economics of information. Journal of Political Economy 69(3), 213–225
- **Combination and rule check:** `EC02:Q3_1__top2 … Q3_6__top2; EC02:Q4_1__top2 … Q4_4__top2 (and __topbox); EC02:Q7_1 … Q7_7; EC02:Q5` — valid_with_condition (valid.csv): R12 interpretation only, states no quantity of its own; R13 Access only; three questions on three axes (R01)
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L05_ec02_search_costs.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-05_access_routes.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-05_search_costs.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-05_summary.csv`
- **Operation:** inversion · **Line of demarcation:** vendor vocabulary (prospecting, referral, intent) vs decision-maker experience at Access · **Gate:** Access
- **Scope:** All 319
- **Items compared:** Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?'; Q4 'How often do you initiate a meeting after the following types of referrals?'; Q7 'For what reasons do you to take an appointment?'; Q5 (screened out) (VERBATIM)
- **Vantage point:** The decision-maker deciding whom to let in
- **Scale:** Share frequently / occasionally or more (Q3, Q4); share choosing the reason (Q7)
- **Stakes for the customer:** Whether vendors spend on the routes decision-makers actually use
- **Vendor view (INFERRED):** More touches across more channels find more customers

**Result.** Q3, respond frequently: Email 53%, Phone 39%, Letter/mail 23%, Voicemail 18%, LinkedIn 6%, Twitter 3% (LinkedIn never or rarely 69%, Twitter 86%). Q4, initiate a meeting frequently after a superior 47%, colleague in the company 28%, subordinate 20%, colleague outside of the company 14%. Q7, reasons to take an appointment: 'I was already actively looking for the prod…' 63%, 'The vendor addressed a business problem tha…' 57%, 'The vendor addressed an IT problem that I c…' 44%, 'I have met with this vendor in the past.' 41%, 'The timing worked out well.' 34%, 'The appointment was made through a referral…' 30%, 'I had a compelling conversation with the sa…' 19%. Q5: 47% have more than 40% of requests screened out.

**Reading (INFERRED).** Through Stigler's lens, the decision-maker economises on search. The cheap signals are their own need (already looking, a problem they have now) and a word from a superior inside their own company; the salesperson's conversation is the reason least chosen. The vendor's outbound 'touches' arrive as a cost the decision-maker pays down with staff screening, and the social channels vendor vocabulary prizes are the ones most decision-makers rarely or never answer. Q4 and Q7 are different questions and are not compared numerically; that a referral from a superior often prompts a meeting (Q4) while referral is a less common stated reason for taking an appointment (Q7) is a difference between question forms — signal, not error.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-05_search_costs.svg`

**Limits.** Lens only (R12); stated likelihood and stated reasons, not observed behaviour; group-level data

### L20261205-06 — Pronoun and agency analysis

**Question.** When decision-makers write about the sales teams and contacts they find best and worst, whom do they put in the sentence — themselves, their own side, or the vendor?

- **Method and citation:** LM05 (new) Pronoun and agency analysis. Pennebaker, J. W. (2011). The Secret Life of Pronouns. Bloomsbury; Tausczik, Y. R., & Pennebaker, J. W. (2010). Journal of Language and Social Psychology 29(1), 24–54; Halliday, M. A. K., & Matthiessen, C. M. I. M. (2014). Halliday's Introduction to Functional Grammar (4th ed.). Routledge; Dunning, T. (1993). Computational Linguistics 19(1), 61–74
- **Combination and rule check:** `(new — LM05 × written answers Q21–Q25)` — checked against rules.csv by hand: written only; never joined to survey answers (R08); no level or stakeholder on any respondent; not yet in the engine (method candidate)
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L06_lm05_pronoun_agency.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-06_pronoun_rates.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-06_pronoun_agency.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-06_summary.csv`
- **Operation:** inversion; mirror · **Line of demarcation:** best vs worst (written); who acts: vendor vs decision-maker · **Gate:** Cross-gate
- **Scope:** Written answers with content: Q21 (stated), Q22 + Q24 (best), Q23 + Q25 (worst)
- **Items compared:** Q22 '…which 3 companies have sales teams you find MOST effective and please share your thoughts on why.'; Q23 '…LEAST effective…'; Q24/Q25 '…who is your primary point of contact…and why?' (VERBATIM)
- **Vantage point:** The decision-maker remembering a real relationship
- **Scale:** Pronoun uses per 1,000 words (exact Poisson); G2 best vs worst, BH over 4; share of answers using each category
- **Stakes for the customer:** Whether a good relationship is one the decision-maker experiences as joint ('we') rather than done to them ('they')
- **Vendor view (INFERRED):** We run the relationship: our account plan, our cadence, our team

**Result.** 573 best answers (4096 words), 523 worst (3233 words). 'we, us, our' 21.73 per 1,000 words in best vs 10.83 in worst (leans best, p_bh 0.001075); 'they, he, she' 24.66 vs 34.02 (leans worst, p_bh 0.038925); 'I, me, my' 19.53 vs 16.08 (neither (BH)). Answers naming the vendor side at all: best 12%, worst 12%; naming self or own side: best 21%, worst 12%. Stated (Q21): 'they, he, she' 37.81.

**Reading (INFERRED).** Best relationships are written as something done together, worst ones as something the vendor does. The vendor appears about as often in both; what changes is whether the decision-maker's own side is in the sentence with it. A vendor that describes the relationship only through its own actions ('our process, our team') is using the grammar decision-makers use for their worst relationships. Language only: pronouns are a proxy for agency, not a measure of it.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-06_pronoun_agency.svg`

**Limits.** Pronouns name a participant, not an action; answers that omit the subject are counted by their words only; Q22/Q23 ask about 'sales teams', which invites 'they' in both frames; short answers

### L20261205-07 — Correspondence analysis

**Question.** Seen as a map rather than as tests, along which axis do the published groups separate at Access — which channels and answers pull them apart, and which groups sit at either end?

- **Method and citation:** CM01 Correspondence analysis. Greenacre, M. (2007). Correspondence Analysis in Practice (2nd ed.). Chapman & Hall/CRC, incl. ch. 16 (concatenated tables)
- **Combination and rule check:** `CM01:Q3_1+Q3_2+Q3_3+Q3_4+Q3_5+Q3_6` — valid_with_condition (valid.csv): R07 describes groups, not people; R05 usable groups only; one question, one scale (R01, R11)
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L07_cm01_access_map.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-07_rows.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-07_columns.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-07_inertia.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-07_access_map.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-07_summary.csv`
- **Operation:** rotation · **Line of demarcation:** every non-overlapping dimension at once (correspondence / topology) at Access · **Gate:** Access
- **Scope:** 39 usable groups of 11 non-overlapping dimensions
- **Items compared:** Q3_1–Q3_6 under 'How likely are you to respond to each method of being contacted by a vendor sales person?' (VERBATIM) × Never / Rarely / Occasionally / Frequently
- **Vantage point:** Every published group at once
- **Scale:** Symmetric CA map, principal coordinates; share of inertia per axis; contributions
- **Stakes for the customer:** Whether the line that separates decision-makers at first contact is the one vendors segment on
- **Vendor view (INFERRED):** Outreach should be tailored by persona and company size

**Result.** Axis 1 holds 48% of the inertia, axis 2 13%. Axis 1: Twitter: Occasionally; Twitter: Frequently; LinkedIn: Frequently ↔ Letter/mail: Rarely; LinkedIn: Rarely; Phone: Rarely; groups C-level (Level — combined); C-level (Level — IT decision-makers); Europe (Headquarters region) ↔ North America (Headquarters region); United States (Headquarters country); $10 billion or greater (Company revenue). Axis 2: Voicemail: Never; LinkedIn: Never; Letter/mail: Frequently ↔ LinkedIn: Occasionally; Twitter: Rarely; Letter/mail: Rarely; groups Director (Level — business decision-makers); Exclusively businesses (Company's own customers (B2B/B2C)); Germany (Headquarters country) ↔ Consumers and businesses roughly equally (Company's own customers (B2B/B2C)); United States (Headquarters country); North America (Headquarters region).

**Reading (INFERRED).** At first contact the groups separate along one main line: openness to every channel, social included, against selective response. C-level groups and Europe sit at the open end; North America, the United States and the largest companies at the selective end. The map adds a shape to PT07 and PT10 without adding a new source: it is the same Q3 answers the 2026-12-04 run clustered and tested.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-07_access_map.svg`

**Limits.** Groups of different dimensions share respondents (R07): the map is of groups, not people; no test; counts round(share × n)

### L20261205-08 — Requisite variety

**Question.** How much of the variety in decision-makers' answers lies between the published groups — where segments and personas could absorb it — and how much within them, where only the person in the room can?

- **Method and citation:** CY01 Requisite variety. Ashby, W. R. (1956). An Introduction to Cybernetics. Chapman & Hall; Shannon, C. E. (1948). Bell System Technical Journal 27, 379–423; Theil, H. (1972). Statistical Decomposition Analysis. North-Holland; Miller, G. A. (1955). Note on the bias of information estimates. In H. Quastler (Ed.), Information Theory in Psychology, 95–100
- **Combination and rule check:** `CY01:Q8_1 … Q8_7, Q9, Q10, Q12_1 … Q12_9, Q13_1 … Q13_9, Q14, Q16, Q17; reference IN02:Q3_1 … Q3_6, Q4_1 … Q4_4, Q5` — valid_with_condition (valid.csv): R12 lens on the measured entropy decomposition (IN01, IN02); R13 Agree and Vision (Access shown as reference); R05; R06; R07
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L08_cy01_requisite_variety.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-08_variety.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-08_variety_by_item.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-08_requisite_variety.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-08_summary.csv`
- **Operation:** translation; rotation · **Line of demarcation:** between-group vs within-group variety, Access → Agree → Vision, every non-overlapping line · **Gate:** Access (reference), Agree, Vision
- **Scope:** 41 items × 11 non-overlapping lines (usable groups only): 451 cells
- **Items compared:** Every Agree and Vision item in the CY01 combinations; Access items Q3, Q4, Q5 as reference (VERBATIM stems in question_map.csv)
- **Vantage point:** The vendor trying to match the variety of the customers it meets
- **Scale:** Bits; share of the answer entropy between groups (bias-corrected)
- **Stakes for the customer:** Whether tailoring by segment can meet what decision-makers need, or only the salesperson can
- **Vendor view (INFERRED):** Personas and segment plays tell our salespeople what each customer needs

**Result.** Agree and Vision (30 Agree/Vision items × up to 11 lines): a median 0.124% of the variety of answers lies between the groups of a line (90th percentile 1.568%; largest 6.387%, Q16 × Headquarters country; 1 of 330 cells above 5%). Access (11 Access items × up to 11 lines): median 0.495% (largest 6.694%, Q3_6 × Headquarters region; 3 of 121 above 5%). Line with the most between-group variety at Agree/Vision: Headquarters country (median 0.74%).

**Reading (INFERRED).** Almost all of the variety a salesperson meets lies inside every segment. A persona or segment play can absorb a fraction of a percent of it at Agree and Vision. By Ashby's law, the rest has to be matched in the conversation itself — by a salesperson able to listen and adapt — not by a finer segmentation. This is PT02 seen as information rather than as significance; part of the within-group variety is answer-style noise, so the reading is about where variety can be met, not how much of it is real.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-08_requisite_variety.svg`

**Limits.** Groups, not people (R07); within-group variety includes answer-style noise, not only real differences; plug-in entropy with a first-order bias correction

### L20261205-09 — Thread network centrality

**Question.** The lab has a vantage point too. Which questions are central in the instrument's design, and which of them has the lab never focused on?

- **Method and citation:** NS01 Thread network centrality. Newman, M. (2018). Networks (2nd ed.). Oxford University Press
- **Combination and rule check:** `NS01:THREAD-GRAPH` — valid (valid.csv); no survey numbers; coverage counted from committed run catalogues by a rule fixed before counting
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L09_ns01_lab_blind_spots.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-09_thread_coverage.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-09_lab_blind_spots.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-09_summary.csv`
- **Operation:** inversion · **Line of demarcation:** design centrality vs lab attention (cross-run) · **Gate:** All gates
- **Scope:** 25 question threads; 35 lab outputs (P6.S10 run + three daily runs)
- **Items compared:** Thread graph (questions only) from 04_analytics_library/outputs/T06/thread_network_questions.graphml; run catalogues analyses.csv
- **Vantage point:** The lab looking at itself
- **Scale:** Degree; betweenness; number of focused and sweep outputs per question
- **Stakes for the customer:** Whether the patterns reported so far rest on the questions that hold the instrument together
- **Vendor view (INFERRED):** n/a (the lab's own vantage)

**Result.** Recomputed degree and betweenness equal T06 for 37 threads (of 37). 31 lab outputs counted. 4 questions never had a focused analysis: Q2; Q10; Q16; Q20. Central and never focused: Q16 ('How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?', degree 7, betweenness 0.0124). Most focused: Q22 (4), Q25 (4), Q24 (4), Q23 (4), Q21 (4), Q8 (3).

**Reading (INFERRED).** The lab has looked hardest where groups differ (Access) and at the written answers. It has not yet looked directly at the question about choosing a vendor (Q16) — the outcome the gates lead to — nor at follow-on meetings (Q10), spend with strategic vendors (Q2) or purchase authority (Q20). The lab's own vantage has a shape, and the next run should start where it has not looked.

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-09_lab_blind_spots.svg`

**Limits.** Coverage is counted from catalogue text, so a question named only in passing counts; thread links are structural (defined by the instrument), not statistical

### L20261205-10 — Conceptually ordered meta-matrix across outputs

**Question.** Which readings of the decision-maker's experience now recur from a different vantage point or along a different line, on different questions — and what is new today?

- **Method and citation:** LM04 Conceptually ordered meta-matrix across outputs. Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8
- **Combination and rule check:** `(LM04 over the 2026-12-04 meta-matrix, carried unchanged, and today's outputs)` — checked against rules.csv by hand: R12 no quantity of its own; R01, R08 no arithmetic across questions or answer forms; written beside structured is colour only; status rule unchanged from 2026-12-04
- **Data:** script `exploration/lab/runs/2026-12-05/scripts/L10_lm04_pattern_update.py`; outputs `exploration/lab/runs/2026-12-05/outputs/L20261205-10_meta_matrix.csv`, `exploration/lab/runs/2026-12-05/outputs/L20261205-10_meta_matrix.svg`, `exploration/lab/runs/2026-12-05/outputs/L20261205-10_summary.csv`, `exploration/lab/patterns.csv`
- **Operation:** cross-run pattern search · **Line of demarcation:** all lines used so far · **Gate:** all
- **Scope:** All earlier evidence cells (inputs/from_2026-12-04/L20261204-10_meta_matrix.csv) plus today's outputs
- **Items compared:** Pattern statements (INFERRED)
- **Vantage point:** Across outputs, not inside one
- **Scale:** Cell roles; status emerging / candidate / withdrawn by the rule fixed on 2026-12-04
- **Stakes for the customer:** Which readings of the customer survive a change of vantage
- **Vendor view (INFERRED):** n/a (holistic)

**Result.** 14 patterns: 7 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12), 6 candidate (PT05; PT08; PT09; PT11; PT13; PT14), 1 withdrawn (PT06). Status changes: PT13 new → candidate; PT14 new → candidate. Today's cells: 14 (ROBUSTNESS 8; SUPPORTS 3; MIRROR 1; COLOUR 1; CONTRASTS 1) on 8 patterns (PT01; PT02; PT04; PT05; PT07; PT10; PT13; PT14). All cells: 53 (SUPPORTS 28; ROBUSTNESS 14; CONTRASTS 5; MIRROR 3; COLOUR 2; WITHDRAWN 1) across 28 outputs.

**Reading (INFERRED).** Today added evidence to eight patterns but changed no status: most new cells read answers already behind a pattern, which the stricter rule counts as robustness. PT02 (shared experience beyond Access) and PT07 (geography) now hold from the source analyst's flags and from an information measure as well as from tests. Two new candidates: PT13 (vice presidents least seen) and PT14 (best relationships written as 'we').

**Visual:** `exploration/lab/runs/2026-12-05/outputs/L20261205-10_meta_matrix.svg`

**Limits.** Roles are judgements written beside each cell; patterns are INFERRED; none is a finding until Scott says so; LM04 is the same method as on 2026-12-04, kept so that status is comparable across runs

## Patterns

Method LM04 (meta-matrix; `outputs/L20261205-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never count. Statements are INFERRED.

| Pattern | Status (was) | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |
|---|---|---|---|---|---|---|
| PT01 | emerging (emerging) | What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business | S10 DS07; S10 IN01 | — | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT02 | emerging (emerging) | From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography | S10 IS04; V01 (12-03 review); L20261204-05; L20261204-08; L20261204-09; L20261205-01 | L20261205-08; L20261205-04 | L20261204-01 | 6 supporting outputs, 6 vantages, 9 source questions |
| PT03 | emerging (emerging) | Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves | L20261203-02; S10 EC03 | — | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT04 | emerging (emerging) | A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are | L20261203-04; S10 EC03; L20261204-05 | — | P5 attribution | 3 supporting outputs, 3 vantages, 2 source questions |
| PT05 | candidate (candidate) | Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established) | L20261203-01 | L20261205-05 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT06 | withdrawn (withdrawn) | Praise is plural, blame is singular (withdrawn: explained by answer length) | — | — | — | founding claim withdrawn at the 2026-12-03 review |
| PT07 | emerging (emerging) | Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher | V01 (12-03 review); L20261204-01; L20261204-08 | L20261205-07; L20261205-04; L20261205-08 | L20261204-01 | 3 supporting outputs, 3 vantages, 11 source questions |
| PT08 | candidate (candidate) | Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct | L20261204-06; L20261204-07 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT09 | candidate (candidate) | The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write | L20261204-07; P5 lexicon pass 2 | — | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT10 | emerging (emerging) | C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff | L20261204-09; L20261204-08 | L20261205-07; L20261205-03 | L20261204-08 | 2 supporting outputs, 2 vantages, 2 source questions |
| PT11 | candidate (candidate) | Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart | L20261204-04 | — | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT12 | emerging (emerging) | Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it | L20261204-02; L20261204-03 | — | — | 2 supporting outputs, 2 vantages, 6 source questions |
| PT13 | candidate (new) | Vice presidents are the least-seen level: their requests are screened out about as often as C-level decision-makers', but they accept the fewest appointments | L20261205-03 | — | — | 1 supporting output(s), 1 vantage(s), 2 source question(s) |
| PT14 | candidate (new) | Decision-makers write their best relationships as something done together ('we', 'our') and their worst as something the vendor does ('they') | L20261205-06 | — | L20261205-06 | 1 supporting output(s), 1 vantage(s), 1 source question(s); every supporting output reads the same written answers |

## Where to look next (from L20261205-09)

- Q16 ('How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?') — central in the design, never the focus of an analysis (L20261205-09).
- Q10 (follow-on meetings), Q2 (spend with strategic vendors) and Q20 (purchase limit) — never focused.
- A second, independent source for PT13 (vice presidents least seen) and PT14 ('we' vs 'they'): each rests on one output today.

## Proposal only

- **P20261205-01** — Importance–performance analysis (MK01; Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79). Would a quadrant of what decision-makers call important (Q13) against how often they receive it (Q8) show where vendors over- and under-deliver? Why not run: not expressible: valid.csv holds no MK01 combination (R01, R11: two questions, two scales); and the 2026-12-03 review standard 'no comparison of valued with received across different questions'. Gap: a rule decision by Scott. The concept-level side-by-side of P6.S11 (PR #63) is the route the rules allow
- **P20261205-02** — McNemar test of two items (IS05; McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12(2), 153–157). Is the contact a decision-maker names in their best relationship a different role from the one in their worst — person by person? Why not run: not expressible: valid.csv has no IS05 combination over written codes (the engine treats IS05 as needing structured respondent data, R04); written codes are respondent-level, so the test is possible within written answers. Gap: engine entry for paired tests within written answers (rule change through a fix/ branch); never joins written to structured (R08)
- **P20261205-03** — Analogue: the bullet holes on returning aircraft (carried from P20261204-03) (—; Wald, A. (1943), reprinted (1980) Center for Naval Analyses CRC 432; Mangel, M., & Samaniego, F. J. (1984). JASA 79(386), 259–267). A vendor learns from the meetings it gets — the planes that came back. What does it never see? Why not run: not expressible: no analogue type in the run catalogue; GOVERNANCE §14 E5a (proposed, PR #62/#66) defines one. Now paired with L20261205-03 (requests screened out by staff, by level). Needs an analogue type before it runs

## New method candidates (for Scott)

- **LM01** Kendall's W coefficient of concordance — Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill. Status: candidate — not in method_register.csv; for Scott.
- **LM02** Convergence coding across outputs (triangulation protocol) — Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394. Status: candidate — superseded for pattern synthesis by LM04 (2026-12-04): its scored thresholds were withdrawn at Scott's review of the 2026-12-03 run (brief, section 4); kept for the record.
- **LM03** Dictionary-based content analysis — Stone, P. J., Dunphy, D. C., Smith, M. S., & Ogilvie, D. M. (1966). The General Inquirer: A Computer Approach to Content Analysis. MIT Press; Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). The Development and Psychometric Properties of LIWC2015. University of Texas at Austin. Status: candidate — not in method_register.csv; for Scott.
- **LM04** Conceptually ordered meta-matrix across outputs (cross-case display) — Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8. Status: candidate — not in method_register.csv; for Scott; used again unchanged by L20261205-10 (2026-12-05) so pattern status stays comparable across runs.
- **LM05** Pronoun and agency analysis (function-word analysis) — Pennebaker, J. W. (2011). The Secret Life of Pronouns. Bloomsbury; Tausczik, Y. R., & Pennebaker, J. W. (2010). The psychological meaning of words: LIWC and computerized text analysis methods. Journal of Language and Social Psychology 29(1), 24–54; Halliday, M. A. K., & Matthiessen, C. M. I. M. (2014). Halliday's Introduction to Functional Grammar (4th ed.). Routledge. Status: candidate — not in method_register.csv; for Scott.

## How to accept or reject

Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):

```
accept L20261205-01
reject L20261205-02 — <reason>
verdict L20261205-03: useful|misleading|wrong|duplicate — <reason>
```

Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id (`accept PT14`, `reject PT13 — <reason>`).
