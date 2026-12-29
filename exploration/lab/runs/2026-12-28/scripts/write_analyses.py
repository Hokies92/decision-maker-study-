#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-28 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
No new method candidate today; notes the unchanged re-use of LM04, LM25, LM30 and LM35 in exploration/lab/method_candidates.csv.
Two analyses are replications named in advance on answers not yet behind the pattern (L20261228-03 for PT99, L20261228-07 for PT35),
following the replication quota proposed on 2026-12-27 (PT105) — applied here as the lab's own practice; the rule itself waits for Scott.
Structure carried from the 2026-12-27 run (commit 16eae0d).
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-28"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
VALUED = ("Q1 'What qualities make a vendor a strategic, value-added provider?' Q1_1 … Q1_10; Q7 'For what reasons do you to take an appointment?' Q7_1 … Q7_7; Q11 'What "
          "would you consider a valuable meeting with a vendor sales person?' Q11_1 … Q11_6; Q13 'How important and differentiating are the following for a meeting with a vendor "
          "sales person?' Q13_1 … Q13_9 ('Important, and a differentiator'); Q19 'How important are the following attributes for shaping a vision into a clear program plan?' Q19_1, "
          "Q19_2, Q19_3, Q19_5, Q19_6 ('Very important') (VERBATIM, abridged)")
ORDINAL = ("Q2 'Does your firm generally spend more money with strategic providers than with other vendors?'; Q5 'In your best estimate, what percentage of the requests to meet "
           "with you are screened out by a staff member or…' (0%-20% … 81%-100%); Q17 'Which of the following best describes the process of developing a business case to justify "
           "investment for you/…' ('Very easy, we do it all the time' … 'We don't have the capability to do this work, we would need external help for this') (VERBATIM, abridged)")
DOORS = ("Q4 'How often do you initiate a meeting after the following types of referrals?' Q4_1 'Referral from a colleague in the company' … Q4_4 'Referral from a superior' "
         "('Frequently'); Q5 (screened out, 0%-20% or 21%-40%); later: Q8_3 'Knowledgeable about my specific business', Q9, Q12_5 'The materials provided are relevant and useful to "
         "me.', Q14 options 4–5, Q18 options 1–3 (VERBATIM, abridged)")
WRITTEN = ("Q22 / Q23 (the sales team decision-makers find most / least effective, and why) and Q24 / Q25 (their best / worst relationship with a primary contact, and why) — "
           "SERVQUAL codes (Phase 5 layer, INFERRED); Q21 (what most differentiates a vendor) beside them, descriptive")
RECEIVE = ("Agree: Q8_1 … Q8_7 (how often salespeople are prepared), Q9, Q10; Vision: Q12_1 … Q12_9 (vendor material), Q14 (agenda), Q16; Case: Q18 — the 42 readings of "
           "L20261226-01 (VERBATIM wording in question_map.csv)")
LIMIT = ("Q20 'Do you have a purchase limit? If so, what is it?' — 'No purchase limit' / 'Yes, purchase limit and I'm willing to share' / 'Yes, purchase limit and I'm not "
         "willing to share' / 'Don't know/Not applicable' (VERBATIM)")
MIRROR = ("Q12_7 'The information is what I was looking for at that point in time.' ↔ Q13_7 (the same words); Q8_5 'Understands my issues and where they can help' ↔ Q11_3 "
          "'The sales person clearly shows they understand my business issues…'; Q8_4 'Can relate to my role and responsibilities in the organization' ↔ Q11_5 'It's clear that "
          "the sales person understands my role and my problems.'; anchor Q8_3 'Knowledgeable about my specific business' ↔ Q13_3 'Addresses not only their product, but my "
          "business problems.' (VERBATIM)")
APPTS = "Q6 'In a typical week, how many vendor sales person appointments do you accept?' (VERBATIM; values 0 … 80 as tabulated)"
GELMAN = "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC"
PO = "McCullagh, P. (1980). Regression models for ordinal data. Journal of the Royal Statistical Society B 42(2), 109–142; Agresti, A. (2010). Analysis of Ordinal Categorical Data (2nd ed.). Wiley, ch. 3; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300"
HASSE = ("Brüggemann, R., & Patil, G. P. (2011). Ranking and Prioritization for Multi-indicator Systems: Introduction to Partial Order Applications. Springer; Brüggemann, R., "
         "Halfon, E., Welzl, G., Voigt, K., & Steinberg, C. E. W. (2001). Journal of Chemical Information and Computer Sciences 41(4), 918–925")
SQ = ("Parasuraman, A., Zeithaml, V. A., & Berry, L. L. (1988). SERVQUAL: A multiple-item scale for measuring consumer perceptions of service quality. Journal of Retailing 64(1), "
      "12–40 (register MK03); McNemar, Q. (1947). Psychometrika 12, 153–157 (paired form, by permutation)")
DL = ("DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7(3), 177–188; " + GELMAN + ", ch. 5 (register BY03)")
AG = "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register IS04); Wilson, E. B. (1927). JASA 22(158), 209–212"
ROB = "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357 (register CM04)"
KESS = ("Kessler, M. M. (1963). Bibliographic coupling between scientific papers. American Documentation 14(1), 10–25; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Physical "
        "Review E 70, 066111; Strona, G., et al. (2014). Nature Communications 5, 4114; Hubert, L., & Arabie, P. (1985). Journal of Classification 2, 193–218")
LOR = ("register DS05 (mean of a count); Lorenz, M. O. (1905). Methods of measuring the concentration of wealth. Publications of the American Statistical Association 9(70), "
       "209–219; Gini, C. (1912). Variabilità e mutabilità; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261228-01", "analytical", "BY01", "Posterior for a share, mirrored to the valued side: does each decision stage — the signer above all — value something different from the decision-makers outside it?",
     GELMAN + ", ch. 2 (register BY01)", "BY01:<item> for the 37 valued items (listed in the data file)",
     "valid (valid.csv): BY01 posteriors per item; stage groups overlap (D-STAGE, D-STAGE-BUS), so no test and no stage compared with another (R06); 'outside' counts derived within one item (table total − stage; R01)",
     "run", "PT103: those who authorize purchases are better served than those outside the stage, those who choose vendors are not. Mirrored across the line between received and valued: does any decision stage value something different?",
     "Baseline; Access; Agree; Vision; Case", "S5 stages (setting budgets 255, requirements 226, choosing vendors 256, authorizing 207, RFP 148) against the rest of all 319; S6 IT stages of business decision-makers (74–96) against the rest of the 159", VALUED,
     "The vendor's buying-committee map, read on what each role values", "Posterior mean shares (uniform prior) of stage and outside group; difference per item; median |difference| over 37; 95% intervals apart",
     "Whether the vendor should bring a different case to the signer than to the chooser",
     "mirror", "received ↔ valued, across the decision stages (PT103 reflected)",
     "Each member of the buying committee wants something different: the economic buyer wants ROI, the user wants features, the chooser wants proof (lexicon L18 buying committee; L22 economic buyer)",
     "Descriptive only (overlapping groups, R06); 'outside' groups of the largest stages are small (63–112); Q13 and Q19 read at one cut each; groups, not people (R07)",
     S + "L01_by01_what_the_signer_values.py", outs("L20261228-01", "readings.csv", "stages.csv", "valued.svg", "summary.csv")],
    ["L20261228-02", "analytical", "LM35", "Proportional-odds trend on the whole answer, used again unchanged and translated to Baseline, Access and Vision: along the vendor's ordered segment lines, does spend with strategic providers, screening, or the difficulty of the case shift?",
     PO, "IS04:Q2; IS04:Q5; IS04:Q17",
     "method candidate LM35 (E7), used again unchanged, on engine-valid IS04 combinations (valid_with_condition: non-overlapping groups, n >= 25): one item per model (R01); one exclusive ordered dimension per model (R06); predictions P1–P3 fixed before results; BH across 15",
     "run", "L20261227-02 read Agree and Vision on the whole scale. Translated to the three other ordered one-answer questions — Q2 (Baseline), Q5 (Access), Q17 (Vision) — with a prediction from an earlier reading for each: does the whole answer shift along level, size, revenue, contact frequency or what the company sells to?",
     "Baseline; Access; Vision", "Five ordered lines, every group n >= 25: level (4), employees (3), revenue (4 bands >= 25), contact frequency (3), sells to (5)", ORDINAL,
     "The vendor's ordered segment keys (tier, seniority, engagement)", "Odds ratio per step (proportional odds, 95% CI); likelihood-ratio test; BH across 15; deviance against the saturated table; predictions held / direction only / not held",
     "Whether the vendor's tiering predicts wallet concentration, the gatekeeper, and how hard the customer finds the case",
     "translation", "the vendor's ordered segment lines, Baseline → Access → Vision, on the whole scale",
     "Bigger and more senior accounts are harder to reach and easier to close; engaged accounts spend more with us (lexicon L01 target account; L04 share of wallet; L06 gatekeeper)",
     "Orientation of Q2 and Q17 is stated (Q17 option 5 read as the hardest; INFERRED); Q5's linear fit rejected on four lines (the screening distribution is not linear along them); counts reconstructed from rounded shares; groups, not people (R07)",
     S + "L02_lm35_spend_screening_and_case_along_the_lines.py", outs("L20261228-02", "models.csv", "groups.csv", "shift.svg", "summary.csv")],
    ["L20261228-03", "holistic", "LM30", "Partial order (Hasse diagram technique), used again unchanged as a replication named in advance: on two doors PT99 has not read — referrals and screening — are the kinds of decision-maker easier to reach the ones better served later?",
     HASSE, "IS03 combinations for Q4_1 … Q4_4, Q5 and the five later indicators (listed in the data file)",
     "method candidate LM30 (E7), used again unchanged (code carried from L20261227-06); every indicator an engine-valid IS03 field; readings, orientation and prediction fixed before results; restricted permutation null; BH across 12",
     "run", "PT99 holds on channels (Q3) and appointments (Q6). Named in advance, on answers it has not read: does the order of the kinds of decision-maker by referral (Q4) or by screening (Q5) agree with their order from the meeting to the case?",
     "Access → Agree → Vision → Case", "The 39 groups n >= 25 (exclusive lines)", DOORS,
     "The vendor's reachability vantage (who answers, who is screened), translated to what follows", "Concordant − discordant pairs between the door order and the later order; restricted permutation null (9,999); one-sided p; BH across 12",
     "Whether easier access predicts a better experience — or whether the door and the room are separate",
     "translation", "the door read two new ways (referrals | screening) → later indicators (replication named in advance)",
     "Warm intros and getting past the gatekeeper get us to the right accounts, and those accounts get our best work (lexicon L06 gatekeeper; L07 warm intro; referral)",
     "Orientation of Q5 (fewer screened = easier to reach) and of the later indicators INFERRED; the screening order is one indicator (a total order with ties); groups, not people (R07)",
     S + "L03_lm30_replication_two_held_out_doors.py", outs("L20261228-03", "readings.csv", "groups.csv", "reach.svg", "summary.csv")],
    ["L20261228-04", "analytical", "MK03", "SERVQUAL dimensions, paired inside each person: in which service dimension do decision-makers speak of their best and their worst sales team, and their best and worst contact?",
     SQ, "MK03:CODE:servqual", "valid (valid.csv): written codes only (R08); each respondent compared only with themself; within-person swap null; BH across 12; Q21 shown descriptively, never differenced",
     "run", "L20261227-05 read behaviours best ↔ worst inside each person. Rotated to the SERVQUAL layer of the same answers, read so far only as frame-level shares: which dimension marks the best, which the worst — for the team and for the person?",
     "Agree → Relationship (written)", "Respondents with a codable best and worst answer: sales team (Q22 / Q23), contact (Q24 / Q25)", WRITTEN,
     "The decision-maker's remembered best and worst, inside the same person", "Share naming each dimension in the best and in the worst (same people); separation; two-sided permutation p; BH across 12",
     "Whether what a vendor invests in (relationship, empathy) is what the customer praises — or what they miss",
     "mirror; rotation", "best ↔ worst within each respondent; sales team ↔ contact",
     "Customers buy relationships: empathy and rapport win deals; competence is assumed (lexicon L14 consultative selling; partnership)",
     "SERVQUAL codes are INFERRED (Phase 5; kappa reported in consistency_report.md); several dimensions are rare (tangibles, reliability); only assurance for the team is beyond BH; written answers only",
     S + "L04_mk03_servqual_best_and_worst_in_the_same_person.py", outs("L20261228-04", "dimensions.csv", "servqual.svg", "summary.csv")],
    ["L20261228-05", "analytical", "BY03", "Partial pooling across groups, rotated to the vendor's vertical key: once sampling noise is taken out, do industries differ in what decision-makers receive from the meeting to the case?",
     DL, "BY03 combinations for the 21 receiving items (listed in the data file)",
     "valid (valid.csv, valid_with_condition R07 / R05): one item and cut per reading (R01); industries do not overlap (R06); media (14) shown raw, never pooled or compared (R05); prediction fixed before results; heterogeneity BH across 42",
     "run", "The 42 receiving readings have been read along level, function, stage and the ordered lines — never along industry, the key vendors organise salespeople by. Do industries differ beyond sampling, and is any industry better or worse served?",
     "Agree; Vision; Case", "Six industries n >= 25 (finance 60, manufacturing and high tech 97, public sector 26, retail 33, services 60, utilities and telecoms 29); media 14 shown raw", RECEIVE,
     "The vendor's vertical (industry) key", "Between-industry tau (DerSimonian–Laird), shrinkage B, pooled shares; heterogeneity Q (BH across 42); pooled above / below the mean per industry",
     "Whether organising salespeople by industry matches a difference in what customers experience",
     "rotation", "industry (the vendor's vertical key), Agree → Case",
     "Every vertical is different: industry specialists and industry plays are what customers notice (lexicon L01 target account; L02 personalization)",
     "Moment estimator on the share scale; tau = 0 in most readings means the pooled shares coincide; public sector n 26 at the minimum; orientation INFERRED (carried); groups, not people (R07)",
     S + "L05_by03_the_vertical_key.py", outs("L20261228-05", "pooling.csv", "industries.csv", "cells.csv", "vertical.svg", "summary.csv")],
    ["L20261228-06", "analytical", "IS04", "Chi-square test of homogeneity, read by inversion: the vendor qualifies on budget and authority — who has a purchase limit, who keeps it back, and does any kind of decision-maker tell?",
     AG, "IS04:Q20_PurchaseLimit",
     "valid (valid.csv, valid_with_condition: non-overlapping groups, n >= 25): two readings inside one item (R01); a test reported only when every expected count >= 5 (R15); BH across reported tests",
     "run", "PT16: about half have a purchase limit and most will not say it. Rotated along every segment line: does any kind of decision-maker tell the vendor what it qualifies on?",
     "Case", "All 319; every exclusive segment line with >= 2 groups of n >= 25 (39 groups)", LIMIT,
     "The vendor's qualification checklist (budget, authority), inverted to what the customer discloses", "Share with a limit; share keeping it back among those with a limit (Wilson 95%); chi-square per line (R15), BH",
     "Whether a vendor that qualifies on the budget figure is asking for what customers keep back",
     "inversion; rotation", "vendor qualification ↔ decision-maker disclosure, along every segment line",
     "Qualify early: a real buyer will tell us budget and authority (BANT); if they will not, they are not serious (lexicon L22 economic buyer; signing authority)",
     "Counts round(share × base); most 'keeps it back' tests cannot be reported (expected counts < 5); groups, not people (R07)",
     S + "L06_is04_who_keeps_the_limit_back.py", outs("L20261228-06", "groups.csv", "tests.csv", "limit.svg", "summary.csv")],
    ["L20261228-07", "holistic", "CM04", "Correlation of two measures across groups, as a mirror on the same words and a replication named in advance: where more receive it, do fewer value it?",
     ROB, "CM04:Q12_7__top2+Q13_7__differentiator; CM04:Q11_3+Q8_5__topbox; CM04:Q11_5+Q8_4__topbox; CM04:Q8_3__topbox+Q13_3__differentiator",
     "valid (valid.csv, condition R07: ecological); pairs, roles and prediction (r < 0, from PT35) fixed before results; M4 anchor = robustness; restricted permutation null (9,999), BH across M1–M3; shares never differenced (R01)",
     "run", "PT35: what is common stops setting a vendor apart. Named in advance on pairs not yet behind it — above all the one item asked in identical words as received (Q12_7) and as valued (Q13_7): across kinds of decision-maker, where more receive it, do fewer value it?",
     "Agree; Vision", "The 39 groups n >= 25 (exclusive lines)", MIRROR,
     "The decision-maker's received and valued answers to the same words, side by side across groups", "Pearson r across 39 groups; restricted permutation null; one-sided p for r < 0; BH across M1–M3; r inside each line (descriptive)",
     "Whether doing more of what customers value makes it count for more — or for less",
     "mirror", "received ↔ valued on the same words, across groups (replication named in advance)",
     "Give customers more of what they value and they will value us more (lexicon L08 the moment of need; L11 preparation)",
     "Ecological: links describe groups, not people (R07); concept matching INFERRED; the four pairs sit among the 701 pairs of L20261227-09, not read for them before this design; groups overlap across lines",
     S + "L07_cm04_the_mirror_on_the_same_words.py", outs("L20261228-07", "pairs.csv", "within.csv", "mirror.svg", "summary.csv")],
    ["L20261228-08", "holistic", "LM25", "Bibliographic coupling of the lab's readings with modularity communities against a fixed-margins null, re-read eight runs on: do the families of readings hold?",
     KESS, "(method candidate LM25, unchanged since 2026-12-19; cross-run)",
     "method candidate LM25 (E7), used again unchanged (code carried from L20261220-08); stability rule (ARI against the families of 2026-12-20) fixed before results; lab evidence through 2026-12-27 read unchanged from the input snapshot",
     "run", "On 2026-12-20 the readings formed families beyond a curveball null. After eight more runs and about 28 new readings, do the families hold — where do the new readings sit, and which tensions cross families?",
     "all (cross-run)", "Every pattern with an evidence cell through 2026-12-27 (105)", "Patterns × outputs (shared evidence outputs; tensions = an output supporting one reading and contrasting another)",
     "The lab's readings as one network", "Modularity against 200 curveball draws; families; adjusted Rand index against 2026-12-20; bridges; tensions",
     "Which readings Scott can judge together, and which pull against each other",
     "translation", "the lab's runs, then ↔ now (cross-run topology)", "(not applicable — the lab's own synthesis)",
     "A reading about the lab's evidence, not about decision-makers; greedy modularity gives one partition among several; coupling by shared outputs favours readings read on the same day",
     S + "L08_lm25_families_eight_runs_on.py", outs("L20261228-08", "edges.csv", "families.csv", "tensions.csv", "moves.csv", "network.svg", "summary.csv")],
    ["L20261228-09", "analytical", "DS05", "Mean of a count, read from the vendor's calendar and inverted: how many of the meetings vendors get are with a few decision-makers — in every kind of decision-maker?",
     LOR, "DS05:Q6", "valid (valid.csv): one question (R01); Lorenz quantities from the reconstructed distribution; bootstrap for all 319; sensitivity without the single answer of 80 named before results; groups described only (R07)",
     "run", "PT19 modelled the meetings a vendor gets by group composition. Read inside the distribution itself: of all appointments the 319 accept in a typical week, how many are accepted by the few who accept most — and is that so inside every kind of decision-maker?",
     "Access", "All 319; the 39 groups n >= 25", APPTS,
     "The vendor's calendar (meetings counted), inverted to decision-makers (people counted)", "Mean per week (DS05); share of appointments by the top 10%, 20%, 50%; share by those accepting one or none; Gini; bootstrap 95% intervals",
     "Whether the customers a vendor meets most are the customers it serves — or a fifth of them",
     "identity; inversion", "meetings counted ↔ people counted, inside every segment",
     "Our meetings are a sample of our market: what we hear in meetings is what customers think (lexicon L01 persona; target account)",
     "Counts round(share × base); values as tabulated (a typical week, self-reported); one answer of 80 a week moves the top shares by about four points (both shown); groups overlap across lines (R07)",
     S + "L09_ds05_the_vendors_calendar.py", outs("L20261228-09", "distribution.csv", "groups.csv", "lorenz.svg", "summary.csv")],
    ["L20261228-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells", MILES,
     "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-27 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast — above all in the two replications named in advance — and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-six runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)", "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261228-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---- proposal only
    ["P20261228-01", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent: is the account manager named for the best relationship and a salesperson for the worst?",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register)",
     "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "L20261228-04 finds empathy named at least as often in the worst contact as in the best; whether the worst contact is a salesperson and the best an account manager is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261228-02", "proposal_only", "BY03", "Partial pooling across industry inside function: is the public sector's worse experience (PT107) an IT or a business matter?",
     DL, "—", "not expressible: the published cross tables give industry and function separately, with no industry × function table; respondent-level structured answers do not exist (R04)",
     "proposal_only", "L20261228-05 finds the public sector below the pooled mean wherever industries differ; rotation inside each function needs a cross table the source does not publish.",
     "Agree → Case", "—", "—", "—", "—", "—", "rotation", "—", "—", "Needs an industry × function cross table from the source or respondent-level structured answers (reserved slots in the schema, ADR-009)", "", ""],
    ["P20261228-03", "proposal_only", "CM04", "Correlation across groups between appointments accepted (Q6) and the meeting living up to expectations (Q9): does the calendar's concentration sit where meetings are worth it?",
     ROB, "—", "not expressible: Q6 and Q9 have no binary field the engine pairs under CM04 (no top-box field for Q9; Q6 is a count), so valid.csv holds no such combination (engine gap carried since 2026-12-10)",
     "proposal_only", "L20261228-09 finds a fifth of decision-makers accept more than half the appointments in every kind of decision-maker; whether the groups that accept more also find meetings worth it needs a pairing the engine does not hold.",
     "Access → Agree", "—", "—", "—", "—", "—", "translation", "—", "—", "Top-box fields for Q9, Q10, Q16, Q19 and a binned Q6 field would let the engine pass it; would describe groups only", "", ""],
]

REUSE = {"LM04": ("L20261228-10", "used again unchanged by"), "LM25": ("L20261228-08", "used again unchanged, re-read eight runs on, by"),
         "LM30": ("L20261228-03", "used again unchanged, as a replication named in advance on two held-out doors (Q4, Q5), by"),
         "LM35": ("L20261228-02", "used again unchanged, translated to Q2, Q5 and Q17, by")}
NEW = []

if __name__ == "__main__":
    with open(RUN / "analyses.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(F)
        for r in ROWS:
            assert len(r) == len(F), (r[0], len(r))
        w.writerows(ROWS)
    mc = ROOT / "exploration/lab/method_candidates.csv"
    with open(mc, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        cols = list(rows[0].keys())
    ids = {n["method_id"] for n in NEW}
    rows = [r for r in rows if r["method_id"] not in ids] + NEW
    for r in rows:
        if r["method_id"] in REUSE:
            oid, phrase = REUSE[r["method_id"]]
            base = r["status"].split(f"; {phrase} {oid}")[0]
            r["status"] = base + f"; {phrase} {oid} ({DATE})"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
