# Analysis lab — 2026-12-04

Daily analysis lab, second run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.

**Published page (private until shared):** https://claude.ai/artifact/HPuyzRGPF6H1rzYd1yYRuL

## Reading taken (unattended run)

- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's own shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.
- **Base.** Cut from `main` (`184f203`). The 2026-12-03 run (PR #67) is not merged, so its shared files are carried forward here: `exploration/lab/patterns.csv` and `method_candidates.csv` on this branch contain everything from that run, revised. If both PRs are merged, this branch's versions of those two files supersede the earlier ones.
- **Verdicts.** PR #67 has no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet. The 2026-12-03 brief records a review by Scott in chat on 2026-12-04; its standards are applied here (next point), but no verdict line was given.
- **Standards carried from that review** (brief, section 4): differences between two items of one question count only beyond the worst-case standard error for answers from the same people; no comparison of 'valued' with 'received' across different questions; written-answer rates normalised by length; null results reported with the effect size they could have detected; pattern status by a rule fixed in advance that does not count the same evidence twice.
- **Methods.** `06_visualization/inventory/method_register.csv` on `main` holds 51 methods (the order mentions 54; the other 3 are on the unmerged P6.S11 branch, PR #63, and were not used). Today's ten methods are all different from each other and from the 2026-12-03 run's: eight from the register, two new candidates (LM03, LM04) in `exploration/lab/method_candidates.csv`.
- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`. Counts used by tests are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.
- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`).

## Analyses

| Output | Lane | Method | Operation | Line of demarcation | Result |
|---|---|---|---|---|---|
| L20261204-01 | analytical | IS04 Chi-square test of homogeneity | rotation | headquarters country (confirmatory family, fixed before looking) | 3.0 of 9.0 pre-set measures differ by headquarters country after correction: Q10 ('…how often do you accept follow-on meetings?': highest France, lowest United States, V 0.166); Q8_1 ('Knowledgeable about their company… |
| L20261204-02 | analytical | DS03 Top-box and top-two-box share | mirror; inversion | scale cut-point: frequently vs at least occasionally (vendor's threshold vs decision-maker's) | At 'frequently', salespeople know their own company and products for 62% of decision-makers and 'my specific business' for 24% (gap 37.9 points, robust). At 'occasionally or frequently' the shares are 94% and 80% (gap 1… |
| L20261204-03 | analytical | DS04 Median category | translation | gates Access → Agree → Vision | 16.0 of 20.0 items have median 'occasionally'. Only Q3_3 and Q8_1 reach 'frequently' (Q3_3 is borderline); Q3_4 and Q3_5 sit at 'rarely' or 'never'. Meetings are frequently valuable for 16%, follow-on meetings frequentl… |
| L20261204-04 | analytical | DC02 Stated importance of attributes | mirror | valued: important (table stakes) vs differentiator | 2 of 9 qualities are differentiators: Q13_2 'Is well structured and to the point.' (72% differentiator); Q13_3 'Addresses not only their product, but my business problems.' (63% differentiator). 2 are table stakes: Q13_… |
| L20261204-05 | analytical | DC01 Reasons for not deciding | rotation | frequency of contact with salespeople; company employees; function — lines with no verdict yet | 0 of 18 reason × line tests differ after correction (smallest adjusted p 0.5262, Q15_1 by Function (IT vs business)). Differences of effect size w 0.16–0.17 or more would have been found 80% of the time. All respondents… |
| L20261204-06 | analytical | QL03 Keyness of best vs worst accounts (here: stated vs remembered) | mirror | stated criteria vs remembered experience (written) | Text: Q21 1085 words (291 answers), best 1437 (475 answers), worst 1071 (375 answers), after removing vendor names and 25 words of the questions' own wording. Key words (p < 0.0001) lean to the stated answers: against b… |
| L20261204-07 | analytical | LM03 (new) Dictionary-based content analysis | inversion | vendor vocabulary vs decision-maker vocabulary | 9 of 67 distinct vendor terms ever appear in 1361 answers (9404 words): 104 uses in 90 answers. Most used: solution 40, partnership 23, presentation 11, relevance 9, ROI calculator 7. Rate per 1,000 words: stated (Q21)… |
| L20261204-08 | holistic | IS06 False discovery rate control | translation; rotation | every gate × every non-overlapping dimension | 37 of 550 group comparisons differ after correction (6.7% of testable); 112 reach p < 0.05 before correction (expected by chance alone about 28). Access: 27 of 132 Access tests (20%); all other gates: 10 of 418 tests at… |
| L20261204-09 | holistic | CM02 Cohort profile clustering | translation | gates Access → Agree → Vision; clustering vs noise | Access (Q3): silhouette 0.517 vs noise 95th percentile 0.491 (p 0.0299; beyond noise); the separate cluster holds C-level (Level — IT decision-makers); C-level (Level — combined); $750 million to $999.9 million (Company… |
| L20261204-10 | holistic | LM04 (new) Conceptually ordered meta-matrix across outputs | cross-run pattern search | all lines used so far | 12 patterns: 7 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12), 4 candidate (PT05; PT08; PT09; PT11), 1 withdrawn (PT06). 39 evidence cells (SUPPORTS 25; ROBUSTNESS 6; CONTRASTS 4; MIRROR 2; COLOUR 1; WITHDRAWN 1) a… |

### L20261204-01 — Chi-square test of homogeneity

**Question.** Does the one group difference the 2026-12-03 run found — meetings 'frequently valuable' by headquarters country — recur on the related measures the brief named (follow-on meetings, the typical agenda, preparation)?

- **Method and citation:** IS04 Chi-square test of homogeneity. Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, ch. 3; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57, 289–300; Harzing, A.-W. (2006). Response styles in cross-national survey research. International Journal of Cross Cultural Management 6(2), 243–266
- **Combination and rule check:** `IS04:Q10; IS04:Q14; IS04:Q8_1 … IS04:Q8_7; IS04:Q9 (reference)` — valid_with_condition (valid.csv): R06 country groups do not overlap; R05 Canada (n 7) excluded; R15 every expected count >= 5 (Q8_1 on the pre-set fallback banding)
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L01_is04_country_replication.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-01_country_family.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-01_response_style_control.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-01_country_family.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-01_summary.csv`
- **Operation:** rotation · **Line of demarcation:** headquarters country (confirmatory family, fixed before looking) · **Gate:** Agree, Vision
- **Scope:** France, Germany, United Kingdom (n 54 each), United States (n 150)
- **Items compared:** Q10 '…how often do you accept follow-on meetings?'; Q14 '…how would you characterize their agenda…'; Q8_1–Q8_7 '…how often are they prepared for the meeting with you in the following ways?' (VERBATIM); control: Q12_1, Q12_2, Q12_4, Q12_8
- **Vantage point:** The decision-maker in a given home country, meeting salespeople
- **Scale:** Distribution of answers per country (3 bands, Q14 4 bands); chi-square, Cramér's V, BH within a family of 9 fixed in advance
- **Stakes for the customer:** Whether a country effect is real enough to change how a vendor runs meetings in that country
- **Vendor view (INFERRED):** We segment by size and industry; country is a sales-territory matter, not a difference in the customer's experience

**Result.** 3.0 of 9.0 pre-set measures differ by headquarters country after correction: Q10 ('…how often do you accept follow-on meetings?': highest France, lowest United States, V 0.166); Q8_1 ('Knowledgeable about their company and products': highest United States, lowest Germany, tested as top band vs rest, V 0.219); Q8_4 ('Can relate to my role and responsibilities in the organizat…': highest Germany, lowest United Kingdom, V 0.166). No difference: Q14, Q8_2, Q8_3, Q8_5, Q8_6, Q8_7. The 2026-12-03 reference (Q9) re-runs at p 0.00035. Control items: France is the most critical of the four countries on 0.0 of 4 negatively worded material items; the United Kingdom on 3.

**Reading (INFERRED).** The country result partly replicates. Country matters for whether meetings are worth it and lead to more (Q9, Q10) and for parts of preparation, but no country leads across the board, and the typical agenda (Q14) does not differ at all. The control does not settle response style: France is among the least critical of vendor material, which fits either a better experience or a more favourable way of answering; the United Kingdom is the most critical on material and the least likely to find meetings frequently valuable. For a vendor, headquarters country is a line worth testing for meeting follow-through, not a reason to change the agenda.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-01_country_family.svg`

**Limits.** Counts reconstructed as round(share × n); 'country' is where the company is headquartered; group-level only; response style can be checked only by proxy (control items), not removed (needs respondent data, R04)

### L20261204-02 — Top-box and top-two-box share

**Question.** How prepared are salespeople if the line is drawn where a vendor draws it ('at least occasionally') and where a decision-maker relies on it ('frequently')?

- **Method and citation:** DS03 Top-box and top-two-box share. Dillman, D. A., Smyth, J. D., & Christian, L. M. (2014). Internet, Phone, Mail, and Mixed-Mode Surveys (4th ed.). Wiley
- **Combination and rule check:** `DS03:Q8_1 … DS03:Q8_7` — valid (valid.csv); one question, one scale, one base (R01, R11); item differences only beyond 1.96 × worst-case SE
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L02_ds03_q8_threshold_mirror.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-02_q8_thresholds.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-02_q8_gap_by_threshold.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-02_q8_thresholds.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-02_summary.csv`
- **Operation:** mirror; inversion · **Line of demarcation:** scale cut-point: frequently vs at least occasionally (vendor's threshold vs decision-maker's) · **Gate:** Agree
- **Scope:** All 319; every usable group of every non-overlapping dimension (39) for the within-group check
- **Items compared:** Q8_1–Q8_7 under '…how often are they prepared for the meeting with you in the following ways?' (VERBATIM)
- **Vantage point:** The decision-maker across the table from a salesperson
- **Scale:** Share Frequently; share Occasionally or Frequently; share Never or Rarely
- **Stakes for the customer:** Whether the decision-maker can count on the salesperson knowing their business, or only sometimes
- **Vendor view (INFERRED):** Our people are prepared — nearly every customer says they are at least occasionally

**Result.** At 'frequently', salespeople know their own company and products for 62% of decision-makers and 'my specific business' for 24% (gap 37.9 points, robust). At 'occasionally or frequently' the shares are 94% and 80% (gap 14.1 points, robust). The gap is positive at both thresholds in 38.0 of 39.0 groups. 20% say salespeople never or rarely know their specific business. Every item reaches at least 78% at 'occasionally or more'; 4.0 of 7 items change rank when the line moves.

**Reading (INFERRED).** Both readings describe the same answers. At the vendor's threshold, preparation on the customer's business looks like a solved problem; at the threshold a decision-maker relies on, about one in four can count on it. Which line a vendor reports decides whether it sees a problem at all.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-02_q8_thresholds.svg`

**Limits.** The cut-point is a choice (Dillman et al. 2014): both are shown; two items answered by the same people are compared with the worst-case bound, not a paired test (R04)

### L20261204-03 — Median category

**Question.** Walking the gates from first contact to the path to value, what do decision-makers experience 'frequently', and what only 'occasionally'?

- **Method and citation:** DS04 Median category. Stevens, S. S. (1946). On the theory of scales of measurement. Science 103(2684), 677–680
- **Combination and rule check:** `DS04:Q3_1 … Q3_6; DS04:Q4_1 … Q4_4; DS04:Q8_1 … Q8_7; DS04:Q9; DS04:Q10; DS04:Q16` — valid (valid.csv); ordinal items, median only (R02); items of different questions shown side by side, never subtracted (R01)
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L03_ds04_frequency_median_map.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-03_frequency_medians.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-03_frequency_medians.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-03_summary.csv`
- **Operation:** translation · **Line of demarcation:** gates Access → Agree → Vision · **Gate:** Access, Agree, Vision
- **Scope:** All 319; median re-checked in every usable group (39)
- **Items compared:** Every item on the Never / Rarely / Occasionally / Frequently scale: Q3 (likely to respond to each contact method), Q4 (initiate after referrals), Q8 (prepared), Q9 (meetings valuable), Q10 (accept follow-on), Q16 (choose a vendor who turned a vision into a clear path to value)
- **Vantage point:** The decision-maker moving through the gates
- **Scale:** Full distribution and median category; groups whose median differs
- **Stakes for the customer:** Which parts of the experience a decision-maker can rely on
- **Vendor view (INFERRED):** Our process works stage by stage; we do each step

**Result.** 16.0 of 20.0 items have median 'occasionally'. Only Q3_3 and Q8_1 reach 'frequently' (Q3_3 is borderline); Q3_4 and Q3_5 sit at 'rarely' or 'never'. Meetings are frequently valuable for 16%, follow-on meetings frequently accepted by 12%, and a vendor who turned a vision into a clear path to value frequently chosen by 25%. 10.0 items keep the same median in every one of the 39 groups; Q4_4 (borderline) flips in 12.0.

**Reading (INFERRED).** From first contact to the path to value, the experience is intermittent rather than absent: most of what decision-makers describe happens sometimes. The two things that happen 'frequently' are the salesperson knowing their own products and the decision-maker answering email. Items on different questions are placed side by side here, never subtracted.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-03_frequency_medians.svg`

**Limits.** Medians are coarse on 4 points and flip near 50% (two items flagged borderline); different stems: no arithmetic across items

### L20261204-04 — Stated importance of attributes

**Question.** Of the meeting qualities decision-makers call important, which set a vendor apart and which are only the price of entry? Which aid most helps turn a vision into a program plan?

- **Method and citation:** DC02 Stated importance of attributes. Keeney, R. L., & Raiffa, H. (1976). Decisions with Multiple Objectives. Wiley
- **Combination and rule check:** `DC02:Q13_1+…+Q13_9; DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6` — valid (valid.csv); R14 scale family importance-differentiation and importance; arithmetic only inside one item (R01)
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L04_dc02_q13_table_stakes.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-04_q13_table_stakes.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-04_q19_very_important.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-04_q13_q19_importance.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-04_summary.csv`
- **Operation:** mirror · **Line of demarcation:** valued: important (table stakes) vs differentiator · **Gate:** Vision, Case
- **Scope:** All 319
- **Items compared:** Q13_1–Q13_9 'How important and differentiating are the following for a meeting with a vendor sales person?'; Q19_1–Q19_6 'How important are the following attributes for shaping a vision into a clear program plan?' (VERBATIM)
- **Vantage point:** The decision-maker judging what a meeting must have and what would set one vendor apart
- **Scale:** Q13: not important / important but not a differentiator / important and a differentiator; Q19: very important share
- **Stakes for the customer:** Whether vendors invest in what merely qualifies them or in what sets them apart
- **Vendor view (INFERRED):** Teaching and challenging the customer is what sets us apart

**Result.** 2 of 9 qualities are differentiators: Q13_2 'Is well structured and to the point.' (72% differentiator); Q13_3 'Addresses not only their product, but my business problems.' (63% differentiator). 2 are table stakes: Q13_1 'Is structured as a conversation, not a PowerPoint presentat…' (30% differentiator); Q13_8 'Changes my mind or teaches me.' (39% differentiator). 5 are split. At least 89% call every quality important. Importance and differentiation rank items alike (Spearman 0.837, p 0.005; 9 items of one question). Q19: 'A clear way to make sure the initiative continuously adds value, with…' is most often very important (39%), but no item is separable from its neighbour.

**Reading (INFERRED).** Two things a vendor would call its craft — running the meeting as a conversation rather than a deck, and teaching or changing the decision-maker's mind — are expected, not distinguishing. What sets a vendor apart is plainer: a meeting that is focused, and about the decision-maker's business problem rather than only the product. This is stated importance, not observed choice.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-04_q13_q19_importance.svg`

**Limits.** Stated, not revealed importance; class rule INFERRED (exact multinomial SE); Q19 separate panel, no item separable from its neighbour

### L20261204-05 — Reasons for not deciding

**Question.** When an interested decision-maker walks away, does the reason change with how often they meet salespeople, with company size or with function?

- **Method and citation:** DC01 Reasons for not deciding. Payne, J. W., Bettman, J. R., & Johnson, E. J. (1993). The Adaptive Decision Maker. Cambridge University Press; Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum
- **Combination and rule check:** `DC01:Q15_1 … DC01:Q15_8` — valid (valid.csv); several answers: shares never summed (R03); R05, R06 within each line; R15 every expected count >= 5
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L05_dc01_q15_rotation.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-05_q15_shares.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-05_q15_tests.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-05_q15_rotation.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-05_summary.csv`
- **Operation:** rotation · **Line of demarcation:** frequency of contact with salespeople; company employees; function — lines with no verdict yet · **Gate:** Vision
- **Scope:** Contact frequency (148, 115, 56), employees (96, 94, 129), function (160, 159)
- **Items compared:** Q15_1–Q15_8 under 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you changed your mind and did not make a purchase…' (VERBATIM)
- **Vantage point:** The decision-maker after initial interest, deciding not to buy
- **Scale:** Share citing each reason; Wilson intervals; chi-square per reason and line, BH over 18; detectable effect at 80% power
- **Stakes for the customer:** Whether the reasons purchases die are particular to some customers or common to all
- **Vendor view (INFERRED):** We lose deals to competitors; heavy-contact accounts and big companies stall for different reasons

**Result.** 0 of 18 reason × line tests differ after correction (smallest adjusted p 0.5262, Q15_1 by Function (IT vs business)). Differences of effect size w 0.16–0.17 or more would have been found 80% of the time. All respondents: pursued with a different vendor 47%; could not envision how the value would be delivered 42%; reasons inside the decision-maker's company 12%–27%.

**Reading (INFERRED).** Why interested decision-makers walk away does not change with how often they meet salespeople, with company size, or between IT and business decision-makers. Losing to another vendor and not seeing how value will be delivered lead everywhere; the internal reasons hold everywhere too. The null result rules out differences of moderate size only; small ones may exist.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-05_q15_rotation.svg`

**Limits.** Recall of one situation, not a rate; counts reconstructed; a null finding rules out only differences of about w 0.17 or more

### L20261204-06 — Keyness of best vs worst accounts (here: stated vs remembered)

**Question.** When decision-makers say in general what sets a vendor apart, do they use the same words as when they describe their best and worst sales teams?

- **Method and citation:** QL03 Keyness of best vs worst accounts (here: stated vs remembered). Dunning, T. (1993). Computational Linguistics 19(1), 61–74; Rayson, P., Berridge, D., & Francis, B. (2004). JADT 2004, 926–936; Hardie, A. (2014). Log ratio: an informal introduction. CASS, Lancaster University
- **Combination and rule check:** `QL03:Q21; QL03:Q22; QL03:Q23; QL03:Q24; QL03:Q25` — valid (valid.csv); written answers only; joined to nothing structured (R08)
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L06_ql03_stated_vs_experienced_keyness.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-06_keyness.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-06_keyness.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-06_summary.csv`
- **Operation:** mirror · **Line of demarcation:** stated criteria vs remembered experience (written) · **Gate:** Cross-gate
- **Scope:** Written answers: Q21 (stated), Q22 + Q24 (best), Q23 + Q25 (worst); non-answers dropped; vendor names and the questions' own words removed
- **Items compared:** Q21 'What most differentiates a vendor/supplier from their competition?' against Q22–Q25 (VERBATIM stems in question_map.csv)
- **Vantage point:** The decision-maker answering in the abstract, then remembering real relationships
- **Scale:** Word frequency; G2 log-likelihood; log ratio
- **Stakes for the customer:** Whether what customers say they value is the same thing they remember
- **Vendor view (INFERRED):** Ask customers what they value and you learn what wins

**Result.** Text: Q21 1085 words (291 answers), best 1437 (475 answers), worst 1071 (375 answers), after removing vendor names and 25 words of the questions' own wording. Key words (p < 0.0001) lean to the stated answers: against best accounts ability, price, knowledge; against worst accounts ability, knowledge, understanding, business. Only 1 key word leans to the accounts (representative, worst). Indicative words (p < 0.01): stated — commitment; competency; cost; industry; listen; meeting; need; presentation; price; problem; product; responsiveness; solution; trust; understanding; value; willingness; best — director; representative; good; responsive; professional; worst — poor; does; expensive; slow; sale; hard; level; rep; focused; acct; lack; mgr; reps; know.

**Reading (INFERRED).** Asked in the abstract what differentiates a vendor, decision-makers answer in capability nouns — ability, knowledge, understanding, price, and some of the vendor's own words (product, solution, value, presentation). Remembering real sales teams, they describe conduct and people: responsive, professional; poor, slow, hard to deal with; the rep. Part of the contrast is the form of the question: Q21 invites a short list.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-06_keyness.svg`

**Limits.** Word counts, not meanings; Q21 invites short noun lists, which shapes word class; prompt words removed by rule

### L20261204-07 — Dictionary-based content analysis

**Question.** When decision-makers write freely, how often do they use the vendor's own vocabulary — and which of those words never appear?

- **Method and citation:** LM03 (new) Dictionary-based content analysis. Stone, P. J., et al. (1966). The General Inquirer. MIT Press; Pennebaker, J. W., et al. (2015). LIWC2015. University of Texas at Austin
- **Combination and rule check:** `(new — LM03 × written answers × asymmetry_lexicon.csv vendor terms)` — checked against rules.csv by hand: written only; no arithmetic against survey shares (R08); no level or stakeholder on any respondent; not yet in the engine (method candidate)
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L07_lm03_vendor_vocabulary.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-07_terms.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-07_frames.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-07_vendor_vocabulary.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-07_summary.csv`
- **Operation:** inversion · **Line of demarcation:** vendor vocabulary vs decision-maker vocabulary · **Gate:** all
- **Scope:** All 1,361 written answers with content (Q21–Q25 and 'please specify')
- **Items compared:** Vendor terms of lexicon L01–L28 (INFERRED in source) plus 'buyer', 'buying'
- **Vantage point:** The decision-maker's own words, read for the vendor's vocabulary
- **Scale:** Uses per 1,000 words (exact Poisson); terms ever used
- **Stakes for the customer:** Whether the vendor's language describes anything the customer recognises
- **Vendor view (INFERRED):** Our process vocabulary (solution, champion, business case, pipeline) is how the customer thinks about the purchase too

**Result.** 9 of 67 distinct vendor terms ever appear in 1361 answers (9404 words): 104 uses in 90 answers. Most used: solution 40, partnership 23, presentation 11, relevance 9, ROI calculator 7. Rate per 1,000 words: stated (Q21) 21.1 (15.27–28.42), best 9.35 (6.62–12.84), worst 6.15 (3.7–9.6). None of the Access, Baseline or 'not yes' terms appears. 'buyer' and 'buying': 4 uses. Prompt echoes left out: 107.

**Reading (INFERRED).** Decision-makers do not describe their experience in the vendor's process vocabulary. The few vendor words they use are generic (solution, partner) and appear most when they answer in the abstract. The vocabulary for reaching them, and for deals that die, is absent — partly because no written question asked about first contact.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-07_vendor_vocabulary.svg`

**Limits.** Words, not meanings; variants INFERRED; Q21–Q25 do not ask about first contact, so absence of Access words partly reflects the questions

### L20261204-08 — False discovery rate control

**Question.** Across the whole instrument, in which gates and along which cohort lines do groups of decision-makers answer differently at all?

- **Method and citation:** IS06 False discovery rate control. Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57, 289–300; Benjamini, Y., & Yekutieli, D. (2001). Annals of Statistics 29(4), 1165–1188
- **Combination and rule check:** `IS06 over every IS04 Q-item combination in valid.csv × 11 non-overlapping dimensions` — valid_with_condition: R06 within each line; R05; R15 after a fixed merging rule; R07 lines overlap
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L08_is06_difference_map.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-08_difference_map.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-08_difference_rollup.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-08_difference_map.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-08_summary.csv`
- **Operation:** translation; rotation · **Line of demarcation:** every gate × every non-overlapping dimension · **Gate:** Baseline → Case
- **Scope:** 50 one-answer and grid items × 11 lines (550 tests)
- **Items compared:** Every one-answer and grid item from Q2 to Q20
- **Vantage point:** Every cohort line at once
- **Scale:** Chi-square per item × line; BH over all; detectable effect
- **Stakes for the customer:** Where segmenting customers would change anything a vendor does
- **Vendor view (INFERRED):** Our personas and segments see the sales process differently

**Result.** 37 of 550 group comparisons differ after correction (6.7% of testable); 112 reach p < 0.05 before correction (expected by chance alone about 28). Access: 27 of 132 Access tests (20%); all other gates: 10 of 418 tests at Baseline, Agree, Vision, Case (2.4%). By line: Headquarters country 10; Headquarters region 8; Level — combined 5; Level — IT decision-makers 5; Frequency of contact with salespeople 3; Company revenue 3; Company employees 2; Company's own customers (B2B/B2C) 1; function, industry and business decision-maker level: none. Strongest: Q3_6 by Headquarters region (V 0.417, p(BH) 0.0). A typical test detects w 0.203 at 80% power.

**Reading (INFERRED).** Where groups of decision-makers differ, they differ in how they are reached — which channels they answer, how many appointments they take, how much is screened out — and mostly by geography and level. From the meeting onward, almost every group answers alike. Segmenting by function or industry changes nothing measurable here.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-08_difference_map.svg`

**Limits.** Tests share items and respondents; power differs by line; several-answer items not covered (engine gap, proposal P20261204-01)

### L20261204-09 — Cohort profile clustering

**Question.** Do the published groups of decision-makers fall into distinct types at Access, Agree and Vision — or is any grouping no more than sampling noise?

- **Method and citation:** CM02 Cohort profile clustering. Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley; Rousseeuw, P. J. (1987). Journal of Computational and Applied Mathematics 20, 53–65
- **Combination and rule check:** `CM02:Q3_1__top2+…+Q3_6__top2; CM02:Q8_1__topbox+…+Q8_7__topbox; CM02:Q13_1__differentiator+…+Q13_9__differentiator` — valid_with_condition (valid.csv): R07 describes groups; R05 n >= 25
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L09_cm02_cluster_vs_noise.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-09_clustering_vs_noise.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-09_cluster_members.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-09_cluster_vs_noise.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-09_summary.csv`
- **Operation:** translation · **Line of demarcation:** gates Access → Agree → Vision; clustering vs noise · **Gate:** Access, Agree, Vision
- **Scope:** 39 usable groups of 11 non-overlapping dimensions
- **Items compared:** Q3 likely to respond (occasionally or frequently); Q8 prepared (frequently); Q13 important and a differentiator
- **Vantage point:** Each published group as a profile
- **Scale:** Silhouette of the best clustering against 300 parametric-bootstrap redraws
- **Stakes for the customer:** Whether customer 'types' exist to tailor to
- **Vendor view (INFERRED):** Our customers come in personas that want different things

**Result.** Access (Q3): silhouette 0.517 vs noise 95th percentile 0.491 (p 0.0299; beyond noise); the separate cluster holds C-level (Level — IT decision-makers); C-level (Level — combined); $750 million to $999.9 million (Company revenue). Agree (Q8): silhouette 0.321 vs noise 95th percentile 0.447 (p 0.6611; within noise). Vision (Q13): silhouette 0.435 vs noise 95th percentile 0.444 (p 0.0565; within noise).

**Reading (INFERRED).** Distinct types of decision-maker appear only at Access, and there the type is seniority: C-level groups answer every contact channel more often. On preparation and on what sets a meeting apart, the published groups are no more different than random groups of the same size would be. Personas built on firmographics would describe noise from the meeting onward.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-09_cluster_vs_noise.svg`

**Limits.** Items independent in the null (simplification); groups overlap across dimensions (R07); clusters of 2–5 groups

### L20261204-10 — Conceptually ordered meta-matrix across outputs

**Question.** Which readings of the decision-maker's experience recur from a different vantage point or along a different line, on different questions?

- **Method and citation:** LM04 (new) Conceptually ordered meta-matrix across outputs. Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8
- **Combination and rule check:** `(new — LM04 over P6.S10, 2026-12-03 and today's outputs, and Phase 5 views)` — checked against rules.csv by hand: R12 no quantity of its own; R01, R08 no arithmetic across questions or answer forms; written beside structured is colour only
- **Data:** script `exploration/lab/runs/2026-12-04/scripts/L10_lm04_meta_matrix.py`; outputs `exploration/lab/runs/2026-12-04/outputs/L20261204-10_meta_matrix.csv`, `exploration/lab/runs/2026-12-04/outputs/L20261204-10_meta_matrix.svg`, `exploration/lab/runs/2026-12-04/outputs/L20261204-10_summary.csv`, `exploration/lab/patterns.csv`
- **Operation:** cross-run pattern search · **Line of demarcation:** all lines used so far · **Gate:** all
- **Scope:** 20 outputs from four sources
- **Items compared:** 12 pattern statements (INFERRED)
- **Vantage point:** Across outputs, not inside one
- **Scale:** Cell roles; status emerging / candidate / withdrawn by a rule fixed in advance
- **Stakes for the customer:** Which readings of the customer survive a change of vantage
- **Vendor view (INFERRED):** n/a (holistic)

**Result.** 12 patterns: 7 emerging (PT01; PT02; PT03; PT04; PT07; PT10; PT12), 4 candidate (PT05; PT08; PT09; PT11), 1 withdrawn (PT06). 39 evidence cells (SUPPORTS 25; ROBUSTNESS 6; CONTRASTS 4; MIRROR 2; COLOUR 1; WITHDRAWN 1) across 20 outputs (across runs: 2026-12-03, 2026-12-04, P6.S10, Phase 5).

**Reading (INFERRED).** See the patterns section. Each statement is INFERRED; 'emerging' means it recurred under the rule, not that it is a finding.

**Visual:** `exploration/lab/runs/2026-12-04/outputs/L20261204-10_meta_matrix.svg`

**Limits.** Roles are judgements stated next to each cell; patterns are INFERRED; none is a finding until Scott says so

## Patterns

Method LM04 (meta-matrix; `outputs/L20261204-10_meta_matrix.csv` holds every evidence cell). A pattern is EMERGING only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; two methods on the same answers count once; written answers beside structured ones are colour and never count. Statements are INFERRED.

| Pattern | Status | Statement (INFERRED) | Supporting | Contrasts / limits | Why this status |
|---|---|---|---|---|---|
| PT01 | emerging | What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business | S10 DS07; S10 IN01 | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT02 | emerging | From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography | S10 IS04; V01 (12-03 review); L20261204-05; L20261204-08; L20261204-09 | L20261204-01 | 5 supporting outputs, 5 vantages, 8 source questions |
| PT03 | emerging | Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves | L20261203-02; S10 EC03 | — | 2 supporting outputs, 2 vantages, 2 source questions |
| PT04 | emerging | A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are | L20261203-04; S10 EC03; L20261204-05 | P5 attribution | 3 supporting outputs, 3 vantages, 2 source questions |
| PT05 | candidate | Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established) | L20261203-01 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT06 | withdrawn | Praise is plural, blame is singular (withdrawn: explained by answer length) | — | — | founding claim withdrawn at the 2026-12-03 review |
| PT07 | emerging | Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher | V01 (12-03 review); L20261204-01; L20261204-08 | L20261204-01 | 3 supporting outputs, 3 vantages, 11 source questions |
| PT08 | candidate | Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct | L20261204-06; L20261204-07 | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT09 | candidate | The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write | L20261204-07; P5 lexicon pass 2 | — | 2 supporting output(s), 2 vantage(s), 1 source question(s); every supporting output reads the same written answers |
| PT10 | emerging | C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff | L20261204-09; L20261204-08 | L20261204-08 | 2 supporting outputs, 2 vantages, 2 source questions |
| PT11 | candidate | Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart | L20261204-04 | — | 1 supporting output(s), 1 vantage(s), 1 source question(s) |
| PT12 | emerging | Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it | L20261204-02; L20261204-03 | — | 2 supporting outputs, 2 vantages, 6 source questions |

Changes from 2026-12-03: PT02 restated (shared from Agree to Case; differences at Access and by geography); PT05 restated after the review's ranking check; PT06 withdrawn (answer length); PT07 restated (geography, no single country higher). New: PT08–PT12.

## Proposal only

- **P20261204-01** — Chi-square test of homogeneity on several-answer items (IS04; Agresti (2013)). Would the difference map (L08) change if Q1, Q7, Q11 and Q15 options were included? Why not run: not expressible: R10 — the register gives IS04 formats 'one;grid'; each several-answer option is a valid yes/no field for a k-group test. Gap: register IS04 for several-answer options taken one at a time (rule change through a fix/ branch). L05 ran the equivalent by hand for Q15 under DC01
- **P20261204-02** — Response-style check (SM05; Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Journal of Marketing Research 38(2), 143–156; Harzing (2006)). Is the country split (PT07) partly a difference in how people use answer scales? Why not run: not expressible: R04 — needs each person's answers across items. Gap: respondent-level structured data are not held; L01 uses a group-level proxy (negatively worded control items)
- **P20261204-03** — Analogue: the bullet holes on returning aircraft (—; Wald, A. (1943), reprinted as A Method of Estimating Plane Vulnerability Based on Damage of Survivors (1980), Center for Naval Analyses CRC 432; Mangel, M., & Samaniego, F. J. (1984). JASA 79(386), 259–267). A vendor learns from the meetings it gets and the deals it closes — the planes that came back. What does it never see? Why not run: not expressible: the run's catalogue has no analogue type; GOVERNANCE §14 E5a (proposed, PR #62/#66) defines one. Pairs with PT02, PT05 and PT10: decision-makers screen out a large share of requests (Q5) and take meetings on their own need (Q7); the vendor's view is built from the survivors. Needs an analogue type before it runs

## New method candidates (for Scott)

- **LM01** Kendall's W coefficient of concordance — Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill. Status: candidate — not in method_register.csv; for Scott.
- **LM02** Convergence coding across outputs (triangulation protocol) — Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394. Status: candidate — superseded for pattern synthesis by LM04 (2026-12-04): its scored thresholds were withdrawn at Scott's review of the 2026-12-03 run (brief, section 4); kept for the record.
- **LM03** Dictionary-based content analysis — Stone, P. J., Dunphy, D. C., Smith, M. S., & Ogilvie, D. M. (1966). The General Inquirer: A Computer Approach to Content Analysis. MIT Press; Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). The Development and Psychometric Properties of LIWC2015. University of Texas at Austin. Status: candidate — not in method_register.csv; for Scott.
- **LM04** Conceptually ordered meta-matrix across outputs (cross-case display) — Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8. Status: candidate — not in method_register.csv; for Scott.

## How to accept or reject

Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):

```
accept L20261204-01
reject L20261204-02 — <reason>
verdict L20261204-03: useful|misleading|wrong|duplicate — <reason>
```

Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id (`accept PT12`, `reject PT10 — <reason>`).
