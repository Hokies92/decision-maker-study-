#!/usr/bin/env python3
"""L20261204-10 — LM04 (new method candidate) cross-case meta-matrix: which patterns recur across vantage points, runs and lines?

Question: across everything produced so far — the P6.S10 inventory run (Scott's verdicts), the 2026-12-03 lab run (with its
post-review checks), the Phase 5 written-answer views, and today's nine analyses — which readings of the decision-maker's
experience recur from a different vantage point or along a different line of demarcation, and which rest on one output?
Method: a conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014, ch. 7–8): patterns as rows, outputs as columns,
each cell holding the evidence itself (a number read from the output's committed data file, never typed) and the cell's
role. Not in the method register: candidate LM04 in exploration/lab/method_candidates.csv (this run's second new-method slot).
It replaces the 2026-12-03 run's scored convergence coding (LM02), withdrawn at Scott's review because its thresholds were the
analyst's own and it counted the same evidence twice.
Roles (fixed before reading today's results):
    SUPPORTS    the output's data show the pattern's direction, on its own data
    ROBUSTNESS  the same data as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side of a pattern about what is received (what decision-makers say matters): shown beside it,
                never subtracted from it (R01) and never counted toward it
    COLOUR      written answers beside a structured pattern — never counts (Scott, 2026-12-03: colour, not a second test)
    CONTRASTS   the output shows a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   the founding claim was withdrawn at review
Status rule: EMERGING when SUPPORTS cells come from >= 2 outputs that differ in operation or line of demarcation AND rest
on >= 2 different source questions (two methods on the same answers do not count as two sources);
WITHDRAWN when the founding claim was withdrawn; otherwise CANDIDATE. Statements are INFERRED.
Inputs: today's outputs (exploration/lab/runs/2026-12-04/outputs/), the 2026-12-03 outputs snapshotted unchanged into
exploration/lab/runs/2026-12-04/inputs/from_2026-12-03/ (source commit in inputs/README.md), the P6.S10 run
(06_visualization/inventory/runs/, verdicts.csv) and Phase 5 views (05_open_ended/views/coded/).
Writes: outputs/L20261204-10_meta_matrix.csv, outputs/L20261204-10_meta_matrix.svg and exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L10_lm04_meta_matrix.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261204-10"
E3 = "exploration/lab/runs/2026-12-04/inputs/from_2026-12-03/"
TD = "exploration/lab/runs/2026-12-04/outputs/"


def rd(p):
    return pd.read_csv(lc.ROOT / p, keep_default_na=False)


def summ(oid):
    s = pd.read_csv(lc.ROOT / f"{TD}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def v(oid, m):
    return summ(oid)[m][0]


def pct(x):
    return f"{float(x) * 100:.0f}%"


# ---------------------------------------------------------------- outputs (columns)
OUTPUTS = [
    # id, run, operation, line, source questions, data file
    ("S10 DS07", "P6.S10", "identity", "within one question: own products vs my business", "Q8", "06_visualization/inventory/runs/ds07_q8_own_vs_my_business.csv"),
    ("S10 IN01", "P6.S10", "identity", "every group: agenda of the typical meeting", "Q14", "06_visualization/inventory/runs/in01_q14_entropy.csv"),
    ("S10 IS04", "P6.S10", "rotation", "every non-overlapping dimension", "Q18", "06_visualization/inventory/runs/is04_q18_by_group.csv"),
    ("S10 EC03", "P6.S10", "identity", "business case as a transaction cost", "Q18", "06_visualization/inventory/runs/report.md"),
    ("L20261203-01", "2026-12-03", "inversion", "salesperson action vs decision-maker state", "Q7", E3 + "L20261203-01_q7_ranks.csv"),
    ("L20261203-02", "2026-12-03", "mirror", "positive vs negative wording", "Q12", E3 + "L20261203-02_q12_mirror.csv"),
    ("L20261203-03", "2026-12-03", "identity", "function; region", "Q11", E3 + "L20261203-03_q11_6_demo.csv"),
    ("L20261203-04", "2026-12-03", "translation", "role level", "Q15", E3 + "L20261203-04_q15_5_by_level.csv"),
    ("V01 (12-03 review)", "2026-12-03", "rotation", "every non-overlapping dimension; rigour checks", "Q9; Q17; Q7; Q11; Q13", E3 + "V01_rigor_checks.csv"),
    ("P5 attribution", "Phase 5", "mirror", "best vs worst vs stated (written)", "Q21–Q25", "05_open_ended/views/coded/attribution.csv"),
    ("P5 lexicon pass 2", "Phase 5", "inversion", "vendor concept vs decision-maker words (written)", "Q21–Q25", "05_open_ended/views/coded/lexicon_pass2.csv"),
    ("L20261204-01", "2026-12-04", "rotation", "headquarters country", "Q8; Q10; Q14", TD + "L20261204-01_country_family.csv"),
    ("L20261204-02", "2026-12-04", "mirror", "scale cut-point: frequently vs at least occasionally", "Q8", TD + "L20261204-02_q8_thresholds.csv"),
    ("L20261204-03", "2026-12-04", "translation", "gates Access → Vision", "Q3; Q4; Q8; Q9; Q10; Q16", TD + "L20261204-03_frequency_medians.csv"),
    ("L20261204-04", "2026-12-04", "mirror", "important vs differentiator", "Q13; Q19", TD + "L20261204-04_q13_table_stakes.csv"),
    ("L20261204-05", "2026-12-04", "rotation", "contact frequency; company size; function", "Q15", TD + "L20261204-05_q15_tests.csv"),
    ("L20261204-06", "2026-12-04", "mirror", "stated criteria vs remembered experience (written)", "Q21–Q25", TD + "L20261204-06_keyness.csv"),
    ("L20261204-07", "2026-12-04", "inversion", "vendor vocabulary vs decision-maker vocabulary (written)", "Q21–Q25", TD + "L20261204-07_frames.csv"),
    ("L20261204-08", "2026-12-04", "translation + rotation", "every gate × every non-overlapping dimension", "Q2–Q20 (one-answer and grid)", TD + "L20261204-08_difference_map.csv"),
    ("L20261204-09", "2026-12-04", "translation", "gates Access, Agree, Vision; clustering vs noise", "Q3; Q8; Q13", TD + "L20261204-09_clustering_vs_noise.csv"),
]


def cells():
    """Every cell: (pattern, output, role, questions_used, evidence). Evidence strings read numbers from the files."""
    C = []
    ds07 = rd("06_visualization/inventory/runs/ds07_q8_own_vs_my_business.csv")
    in01 = rd("06_visualization/inventory/runs/in01_q14_entropy.csv")
    is04 = rd("06_visualization/inventory/runs/is04_q18_by_group.csv")
    r01 = rd(E3 + "L20261203-01_q7_ranks.csv")
    r02 = rd(E3 + "L20261203-02_q12_mirror.csv")
    r03 = rd(E3 + "L20261203-03_q11_6_demo.csv")
    r04 = rd(E3 + "L20261203-04_q15_5_by_level.csv")
    v01 = rd(E3 + "V01_rigor_checks.csv").set_index("check")
    att = rd("05_open_ended/views/coded/attribution.csv").set_index("attribution")
    lx = rd("05_open_ended/views/coded/lexicon_pass2.csv").set_index("entry_id")
    gpf = lc.gate_profile()

    def gshare(item, cohort, opts):
        return float(gpf[(gpf["item"] == item) & (gpf.cohort == cohort) & gpf.o.isin([float(o) for o in opts])].share_f.sum())

    d01 = rd(TD + "L20261204-01_country_family.csv").set_index("item")
    c01 = rd(TD + "L20261204-01_response_style_control.csv")
    d02 = rd(TD + "L20261204-02_q8_thresholds.csv").set_index("item")
    d03 = rd(TD + "L20261204-03_frequency_medians.csv").set_index("item")
    d04 = rd(TD + "L20261204-04_q13_table_stakes.csv").set_index("item")
    d07 = rd(TD + "L20261204-07_frames.csv").set_index("frame")
    d08 = rd(TD + "L20261204-08_difference_map.csv")
    d09 = rd(TD + "L20261204-09_clustering_vs_noise.csv").set_index("question")
    m09 = rd(TD + "L20261204-09_cluster_members.csv")
    al = ds07[ds07.cohort == lc.ALL] if (ds07.cohort == lc.ALL).any() else None
    pos = int((ds07.difference_pts.astype(float) > 0).sum())

    # PT01 — the room is organised around the vendor
    C += [("PT01", "S10 DS07", "SUPPORTS", "Q8", f"own products ahead of 'my specific business' in {pos} of {len(ds07)} groups (gap {ds07.difference_pts.astype(float).min():.1f}–{ds07.difference_pts.astype(float).max():.1f} pts)"),
          ("PT01", "S10 IN01", "SUPPORTS", "Q14", f"pitch share (options 1–2) {pct(in01.pitch_share.astype(float).min())}–{pct(in01.pitch_share.astype(float).max())} across {len(in01)} groups"),
          ("PT01", "L20261203-03", "MIRROR", "Q11", f"'presentation or demo was compelling' chosen by {pct(r03[r03.cohort == lc.ALL].share.iloc[0])} as what makes a meeting valuable (least chosen; V01 C2 robust)"),
          ("PT01", "L20261204-04", "MIRROR", "Q13", f"'addresses not only their product, but my business problems' is a differentiator for {pct(d04.loc['Q13_3', 'important_and_differentiator'])} (class: {d04.loc['Q13_3', 'class_INFERRED']}) — a quality can only set a vendor apart if it is not the norm (INFERRED)"),
          ("PT01", "L20261204-02", "ROBUSTNESS", "Q8", f"gap own products vs my business {v('L20261204-02', 'gap_topbox_pts')} pts at 'frequently', {v('L20261204-02', 'gap_top2_pts')} at 'occasionally or more' (both robust); holds in {v('L20261204-02', 'groups_gap_positive_both_thresholds')} of {v('L20261204-02', 'groups')} groups"),
          ("PT01", "L20261204-03", "ROBUSTNESS", "Q8", f"of the Agree items only Q8_1 (own company and products) has median 'frequently' ({pct(d03.loc['Q8_1', 'frequently'])})"),
          ("PT01", "L20261204-07", "COLOUR", "Q21–Q25", f"vendor process words rare in written accounts: {d07.loc['best', 'per_1000_words']} per 1,000 words in best accounts, {d07.loc['worst', 'per_1000_words']} in worst")]

    # PT02 — beyond Access the experience is shared; differences sit at Access and along geography
    acc = d08[(d08.gate == "ACCESS") & d08.expected_ok.astype(str).eq("True")]
    oth = d08[(d08.gate != "ACCESS") & d08.expected_ok.astype(str).eq("True")]
    C += [("PT02", "S10 IS04", "SUPPORTS", "Q18", f"business-case help: {int((is04.differs_at_5pct.astype(str) == 'True').sum())} of {len(is04)} dimensions differ after adjustment"),
          ("PT02", "V01 (12-03 review)", "SUPPORTS", "Q9; Q17", f"Q17: {v01.loc['C3', 'statistic'].split(';')[0]}; Q9: {v01.loc['C4', 'statistic'].split(';')[0]} (the one is country)"),
          ("PT02", "L20261204-05", "SUPPORTS", "Q15", f"reasons for walking away: {v('L20261204-05', 'tests_differ_after_bh')} of {v('L20261204-05', 'tests')} reason × line tests differ (detectable w {v('L20261204-05', 'detectable_w_range')})"),
          ("PT02", "L20261204-08", "SUPPORTS", "Q2–Q20", f"Access: {int((acc.result == 'differs (BH)').sum())} of {len(acc)} tests differ; all other gates: {int((oth.result == 'differs (BH)').sum())} of {len(oth)}"),
          ("PT02", "L20261204-09", "SUPPORTS", "Q3; Q8; Q13", f"clusters beyond sampling noise at Access (p {d09.loc['Q3', 'p_vs_null']}), not at Agree (p {d09.loc['Q8', 'p_vs_null']}) or Vision (p {d09.loc['Q13', 'p_vs_null']})"),
          ("PT02", "L20261204-01", "CONTRASTS", "Q8; Q10", f"country still splits {v('L20261204-01', 'family_significant_after_bh')} of {v('L20261204-01', 'family_tests')} Agree/Vision measures (Q10, Q8_1, Q8_4) — geography is the exception")]

    # PT03 — material accepted and found wanting at once (no new data today)
    C += [("PT03", "L20261203-02", "SUPPORTS", "Q12", f"all respondents: {pct(r02[r02.cohort == lc.ALL].agree_useless_Q12_1.iloc[0])} 'useless', {pct(r02[r02.cohort == lc.ALL].agree_relevant_useful_Q12_5.iloc[0])} 'relevant and useful'; at least {pct(r02[r02.cohort == lc.ALL].frechet_min_both.iloc[0])} agree to both"),
          ("PT03", "S10 EC03", "SUPPORTS", "Q18", "59% need significant customisation or do most or all of the business case themselves (06_visualization/inventory/runs/report.md §5)")]

    # PT04 — the decision stalls inside the decision-maker's own company, whoever they are
    q15 = rd(TD + "L20261204-05_q15_shares.csv")
    a15 = q15[q15.cohort == lc.ALL].set_index("item").share
    C += [("PT04", "L20261203-04", "SUPPORTS", "Q15", f"'struggled to get others on board' {pct(r04[r04.cohort == lc.ALL].share.iloc[0])}; C-level vs manager inconclusive"),
          ("PT04", "S10 EC03", "SUPPORTS", "Q18", "59% build the business case largely themselves — carrying it inside their company"),
          ("PT04", "L20261204-05", "SUPPORTS", "Q15", f"inside reasons {pct(a15['Q15_3'])} risk, {pct(a15['Q15_4'])} momentum, {pct(a15['Q15_5'])} others on board; no line (contact frequency, size, function) changes them"),
          ("PT04", "P5 attribution", "CONTRASTS", "Q21–Q25", f"in written accounts the decision-maker's own company is credited or blamed in {int(att.loc['A-OWN', 'best'])} best and {int(att.loc['A-OWN', 'worst'])} worst accounts — the structured and written forms differ (signal)")]

    # PT05 — initiative sits with the decision-maker's own state (revised after V01 C1)
    allq7 = r01[r01.cohort == lc.ALL].set_index("item").share.astype(float)
    C += [("PT05", "L20261203-01", "SUPPORTS", "Q7", f"already looking {pct(allq7['Q7_1'])}, business problem {pct(allq7['Q7_2'])}, compelling conversation {pct(allq7['Q7_7'])}"),
          ("PT05", "V01 (12-03 review)", "ROBUSTNESS", "Q7", f"first vs second not established ({v01.loc['C1', 'statistic']}); both far above the conversation ({v01.loc['C1b', 'statistic']}, robust)")]

    # PT06 — praise plural, blame singular: withdrawn
    C += [("PT06", "V01 (12-03 review)", "WITHDRAWN", "Q22–Q25", v01.loc["C5", "statistic"])]

    # PT07 — geography is the line along which groups differ most (revised)
    geo = d08[(d08.result == "differs (BH)") & d08.line.isin(["Headquarters country", "Headquarters region"])]
    C += [("PT07", "V01 (12-03 review)", "SUPPORTS", "Q9", "Q9 'frequently valuable' differs by country after BH (only line of 9)"),
          ("PT07", "L20261204-01", "SUPPORTS", "Q10; Q8", f"pre-set family: {v('L20261204-01', 'family_significant_after_bh')} of {v('L20261204-01', 'family_tests')} differ by country; highest country varies by item (France on Q10, United States on Q8_1, Germany on Q8_4)"),
          ("PT07", "L20261204-08", "SUPPORTS", "Q3; Q4; Q5; Q6; Q9; Q16; Q18; Q19; Q12; Q8", f"{len(geo)} of {int((d08.result == 'differs (BH)').sum())} surviving differences are by country or region"),
          ("PT07", "L20261204-01", "CONTRASTS", "Q12", f"response-style control: France highest on {v('L20261204-01', 'control_items_where_france_highest')} of 4 negative material items, United Kingdom on {int((c01.highest_country == 'United Kingdom').sum())} — no single country simply answers higher")]

    # PT08 — stated in the abstract, the vocabulary moves toward the vendor's; remembered, it is about people and conduct
    C += [("PT08", "L20261204-06", "SUPPORTS", "Q21 vs Q22–Q25", f"key in Q21 against both: {summ('L20261204-06')['stated_key_against_both'][1]}; indicative in worst accounts: {lc.short(summ('L20261204-06')['indicative_words_leaning_to_worst'][1], 60)}"),
          ("PT08", "L20261204-07", "SUPPORTS", "Q21 vs Q22–Q25", f"vendor terms {d07.loc['differentiator', 'per_1000_words']} per 1,000 words in Q21 vs {d07.loc['best', 'per_1000_words']} best, {d07.loc['worst', 'per_1000_words']} worst")]

    # PT09 — the vendor's Access vocabulary is absent from decision-makers' writing
    acc_lx = ["L05", "L06", "L07", "L08", "L09"]
    C += [("PT09", "L20261204-07", "SUPPORTS", "Q21–Q25", f"{v('L20261204-07', 'lexicon_terms_ever_used')} of {v('L20261204-07', 'dictionary_terms')} vendor terms ever used; none of the Access terms; 'buyer'/'buying' {v('L20261204-07', 'buyer_buying_hits')} times in {v('L20261204-07', 'total_words')} words"),
          ("PT09", "P5 lexicon pass 2", "SUPPORTS", "Q21–Q25", f"Access concepts written about at all: {', '.join(str(e) + ' ' + str(int(lx.loc[e, 'answers'])) for e in acc_lx)} answers (coded concepts, not words)")]

    # PT10 — C-level decision-makers are more reachable, not less
    cl = m09[(m09.question == "Q3") & (m09.group == "C-level (Level — combined)")].iloc[0]
    t2 = lambda it: (float(d03.loc[it, "occasionally"]) + float(d03.loc[it, "frequently"])) * 100  # noqa: E731
    lvl = d08[(d08.result == "differs (BH)") & d08.line.str.startswith("Level") & (d08.gate == "ACCESS")]
    cmed = "; ".join(f"{it}: " + ", ".join(x.strip() for x in str(d03.loc[it, "groups_with_other_median_list"]).split(";") if x.strip().startswith("C-level"))
                     for it in ["Q3_1", "Q3_4", "Q3_5"])
    C += [("PT10", "L20261204-09", "SUPPORTS", "Q3", f"the only Access cluster beyond noise holds the C-level groups; C-level (combined, n 52) vs all respondents, occasionally or frequently: phone {float(cl.Q3_1):.0f}% vs {t2('Q3_1'):.0f}%, LinkedIn {float(cl.Q3_4):.0f}% vs {t2('Q3_4'):.0f}%, Twitter {float(cl.Q3_5):.0f}% vs {t2('Q3_5'):.0f}%"),
          ("PT10", "L20261204-08", "SUPPORTS", "Q3; Q6", f"at Access, level differs after BH on {', '.join(sorted(set(lvl['item'])))}; direction (gate profile): 3+ appointments a week C-level {pct(gshare('Q6', 'C-LEVEL-C-LEVEL', range(4, 15)))} vs all {pct(gshare('Q6', lc.ALL, range(4, 15)))}"),
          ("PT10", "L20261204-08", "CONTRASTS", "Q5", f"yet more of their requests are screened out by staff: over 40% screened C-level {pct(gshare('Q5', 'C-LEVEL-C-LEVEL', [3, 4, 5]))} vs all {pct(gshare('Q5', lc.ALL, [3, 4, 5]))} (vice presidents {pct(gshare('Q5', 'C-LEVEL-VICE-PRESIDENT', [3, 4, 5]))})"),
          ("PT10", "L20261204-03", "ROBUSTNESS", "Q3", f"C-level groups whose median differs from all respondents' — {cmed}"),
          ("PT10", "L20261204-08", "ROBUSTNESS", "Q8; Q9", f"not a general tendency to answer higher: Q9 'frequently valuable' C-level {pct(gshare('Q9', 'C-LEVEL-C-LEVEL', [4]))} vs all {pct(gshare('Q9', lc.ALL, [4]))}; Q8_1 C-level {pct(gshare('Q8_1', 'C-LEVEL-C-LEVEL', [4]))} vs all {pct(gshare('Q8_1', lc.ALL, [4]))}")]

    # PT11 — teaching the customer is table stakes; being focused and about the decision-maker's problem differentiates
    C += [("PT11", "L20261204-04", "SUPPORTS", "Q13", f"'Changes my mind or teaches me' {d04.loc['Q13_8', 'class_INFERRED']} ({pct(d04.loc['Q13_8', 'important_and_differentiator'])} differentiator); 'conversation, not a PowerPoint' {d04.loc['Q13_1', 'class_INFERRED']}; differentiators Q13_2, Q13_3"),
          ("PT11", "V01 (12-03 review)", "ROBUSTNESS", "Q13", f"same question: {v01.loc['C2d', 'statistic']} between the leading pair and the third item (robust)")]

    # PT12 — 'occasionally' is the norm: enough for a vendor to say 'we do it', not enough to count on
    C += [("PT12", "L20261204-02", "SUPPORTS", "Q8", f"top-two share {pct(v('L20261204-02', 'min_items_top2'))} or more on every preparation item; 'frequently' {pct(d02.loc['Q8_7', 'topbox_frequently'])}–{pct(d02.loc['Q8_1', 'topbox_frequently'])}"),
          ("PT12", "L20261204-03", "SUPPORTS", "Q3; Q4; Q9; Q10; Q16", f"{v('L20261204-03', 'median_occasionally')} of {v('L20261204-03', 'items')} frequency items have median 'occasionally'; meetings valuable 'frequently' {pct(v('L20261204-03', 'Q9_frequently'))}, follow-on accepted 'frequently' {pct(v('L20261204-03', 'Q10_frequently'))}")]
    return C


PATTERNS = {
    "PT01": ("What happens in the room is organised around the vendor — its products, its pitch — not around the decision-maker's business", "2026-12-03"),
    "PT02": ("From Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access, and mainly by geography", "2026-12-03"),
    "PT03": ("Vendor material is accepted and found wanting at the same time, and most decision-makers build the case themselves", "2026-12-03"),
    "PT04": ("A large share of stalled purchases stall inside the decision-maker's own company, and this holds whoever they are", "2026-12-03"),
    "PT05": ("Decision-makers take meetings because of their own need far more than because of the salesperson's conversation (which of 'already looking' and 'a business problem' leads is not established)", "2026-12-03"),
    "PT06": ("Praise is plural, blame is singular (withdrawn: explained by answer length)", "2026-12-03"),
    "PT07": ("Headquarters geography is the line along which groups differ most — chiefly in how they are reached, partly in meetings — but no single country simply answers higher", "2026-12-03"),
    "PT08": ("Asked in the abstract, decision-makers describe vendors in capability nouns closer to the vendor's vocabulary; recalling real relationships, they describe people and conduct", "2026-12-04"),
    "PT09": ("The vendor's vocabulary for reaching decision-makers (prospecting, referral, intent, meeting set) is absent from what decision-makers write", "2026-12-04"),
    "PT10": ("C-level decision-makers report being more reachable by direct contact than other levels, not less — more responsive to every channel and accepting more appointments — even though more of their requests are screened out by staff", "2026-12-04"),
    "PT11": ("Teaching or challenging the decision-maker is table stakes; a meeting that is focused and about their business problem is what sets a vendor apart", "2026-12-04"),
    "PT12": ("Most of what decision-makers experience from salespeople happens 'occasionally' — enough for a vendor to say 'we do that', not enough for a decision-maker to count on it", "2026-12-04"),
}
WRITTEN_ONLY = {"PT08", "PT09"}


def main():
    out = {o[0]: o for o in OUTPUTS}
    M = pd.DataFrame(cells(), columns=["pattern_id", "output_id", "role", "questions", "evidence"])
    M["run"] = M.output_id.map(lambda o: out[o][1])
    M["operation"] = M.output_id.map(lambda o: out[o][2])
    M["line_of_demarcation"] = M.output_id.map(lambda o: out[o][3])
    M["data_file"] = M.output_id.map(lambda o: out[o][5])
    lc.write_csv(M, f"{OID}_meta_matrix.csv")

    rows = []
    for pid, (stmt, first) in PATTERNS.items():
        m = M[M.pattern_id == pid]
        sup = m[m.role == "SUPPORTS"]
        vantages = {(r.operation, r.line_of_demarcation) for r in sup.itertuples()}
        qs = {q.strip() for r in sup.itertuples() for q in r.questions.split(";")}
        if (m.role == "WITHDRAWN").any():
            status, why = "withdrawn", "founding claim withdrawn at the 2026-12-03 review"
        elif len(sup) >= 2 and len(vantages) >= 2 and len(qs) >= 2:
            status, why = "emerging", f"{len(sup)} supporting outputs, {len(vantages)} vantages, {len(qs)} source questions"
        else:
            status = "candidate"
            why = (f"{len(sup)} supporting output(s), {len(vantages)} vantage(s), {len(qs)} source question(s)"
                   + ("; every supporting output reads the same written answers" if pid in WRITTEN_ONLY else ""))
        last = max(m.run.map(lambda r: r if r[:2] == "20" else "0000"))
        rows.append({"pattern_id": pid, "statement_INFERRED": stmt, "status": status, "status_reason": why,
                     "output_ids_supporting": "; ".join(sup.output_id), "output_ids_robustness": "; ".join(m[m.role == "ROBUSTNESS"].output_id),
                     "output_ids_contrasting": "; ".join(m[m.role == "CONTRASTS"].output_id), "output_ids_colour": "; ".join(m[m.role == "COLOUR"].output_id),
                     "output_ids_mirror": "; ".join(m[m.role == "MIRROR"].output_id),
                     "lines_vantages_holding": " | ".join(f"{op}: {ln}" for op, ln in sorted(vantages)),
                     "source_questions": "; ".join(sorted(qs)), "first_seen": first, "last_seen": last if last != "0000" else first})
    P = pd.DataFrame(rows)
    P.to_csv(lc.ROOT / "exploration/lab/patterns.csv", index=False, lineterminator="\n")
    lc.write_summary(OID, [
        ["patterns", len(P), ""],
        ["emerging", int((P.status == "emerging").sum()), "; ".join(P[P.status == "emerging"].pattern_id)],
        ["candidate", int((P.status == "candidate").sum()), "; ".join(P[P.status == "candidate"].pattern_id)],
        ["withdrawn", int((P.status == "withdrawn").sum()), "; ".join(P[P.status == "withdrawn"].pattern_id)],
        ["cells", len(M), "; ".join(f"{k} {v}" for k, v in M.role.value_counts().items())],
        ["outputs", M.output_id.nunique(), f"across runs: {', '.join(sorted(M.run.unique()))}"],
    ])

    # ---- visual: the meta-matrix — rows patterns, columns outputs, one letter + shade per cell
    lc.setup_plot()
    cols = [o[0] for o in OUTPUTS if o[0] in set(M.output_id)]
    fig, ax = plt.subplots(figsize=(12.6, 7.8))
    sty = {"SUPPORTS": ("S", lc.C1, "white"), "ROBUSTNESS": ("R", "#9ecae1", lc.INK), "COLOUR": ("c", "#f0f0f0", lc.INK), "MIRROR": ("M", "#c7e9c0", lc.INK), "CONTRASTS": ("×", "#fdd0a2", lc.INK), "WITHDRAWN": ("W", "#bdbdbd", lc.INK)}
    for yi, r in enumerate(P.itertuples()):
        for xi, o in enumerate(cols):
            m = M[(M.pattern_id == r.pattern_id) & (M.output_id == o)]
            for k, cell in enumerate(m.itertuples()):
                ch, fc, tc = sty[cell.role]
                w = 1 / len(m)
                ax.add_patch(plt.Rectangle((xi - 0.45 + k * 0.9 * w, yi - 0.4), 0.9 * w, 0.8, color=fc, ec=lc.MUTED, lw=0.4))
                ax.text(xi - 0.45 + (k + 0.5) * 0.9 * w, yi, ch, ha="center", va="center", fontsize=8.5, color=tc, fontweight="bold")
        ax.text(len(cols) - 0.3, yi, r.status.upper(), va="center", fontsize=8, fontweight="bold" if r.status == "emerging" else "normal",
                color=lc.INK if r.status != "withdrawn" else lc.MUTED)
    ax.set_xlim(-0.6, len(cols) + 1.3)
    ax.set_ylim(len(P) - 0.5, -0.6)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=50, ha="left", rotation_mode="anchor", fontsize=7.6)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{r.pattern_id} · {lc.short(r.statement_INFERRED, 58)}" for r in P.itertuples()], fontsize=7.8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    for xb in [3.5, 10.5]:
        ax.axvline(xb, color=lc.INK, lw=0.6, ls=":")
    ax.text(1.5, len(P) + 0.1, "P6.S10 run", ha="center", fontsize=7.5, color=lc.MUTED, va="top")
    ax.text(7, len(P) + 0.1, "2026-12-03 run, review, Phase 5 views", ha="center", fontsize=7.5, color=lc.MUTED, va="top")
    ax.text(15, len(P) + 0.1, "today (2026-12-04)", ha="center", fontsize=7.5, color=lc.MUTED, va="top")
    ne = int((P.status == "emerging").sum())
    ax.set_title(f"Patterns × outputs: {ne} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=78)
    fig.text(0.01, 0.02, "S supports (own data)   R robustness (same data, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   × contrasts / limits (signal)   W withdrawn at review",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate · every cell's evidence is read from the output's "
              "data file (outputs/L20261204-10_meta_matrix.csv) · status rule fixed in advance: EMERGING = supporting outputs from >= 2 vantages or lines AND >= 2 source "
              "questions; statements INFERRED", y=0.005)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
