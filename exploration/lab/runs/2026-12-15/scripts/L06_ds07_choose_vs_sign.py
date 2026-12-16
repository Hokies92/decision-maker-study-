#!/usr/bin/env python3
"""L20261215-06 — DS07 difference between two items of the same question, at the Target gate: the chooser and the signer, mirrored.

The vendor's vocabulary splits the customer into roles — the person who evaluates and chooses, and the 'economic buyer' who signs (lexicon
L22). The decision-maker answers one question, S5 'In which of the following stages of … decision-making are you currently involved?'
(several answers; same people, same base), and S6 for business decision-makers in IT decisions. Mirror, within each group: choosing or
recommending vendors (S5_3) against authorizing purchases (S5_4); setting or managing budgets (S5_1) against authorizing (S5_4); defining
requirements (S5_2) against choosing (S5_3); and for business decision-makers in IT decisions, choosing vendors (S6_3) against authorizing
purchases (S6_4). Pairs fixed before results.
DS07 (engine combinations DS07:S5_3+S5_4, DS07:S5_1+S5_4, DS07:S5_2+S5_3, DS07:S6_3+S6_4 in valid.csv, checked): the difference of two shares
answered by the same people is called robust only beyond 1.96 × the worst-case standard error (lab_common.bound_check). Within one question
and one base, the share of people who choose but do not authorize is bounded by Fréchet's inequalities: at least max(0, p_choose − p_auth),
at most min(p_choose, 1 − p_auth); and the share who authorize without choosing at least max(0, p_auth − p_choose) (Fréchet 1951) — bounds on
people, not a point value; both items of one question (R01 not engaged). Every group read on its own (39 groups n >= 25 and all 319);
nothing is compared between groups.
Writes outputs/L20261215-06_pairs.csv, _mirror.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-06"
PAIRS = [("S5_3", "S5_4", "choosing vendors vs authorizing purchases"), ("S5_1", "S5_4", "budgets vs authorizing purchases"),
         ("S5_2", "S5_3", "requirements vs choosing vendors"), ("S6_3", "S6_4", "IT decisions (business decision-makers): choosing vendors vs authorizing purchases")]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for a, b, _ in PAIRS:
        assert f"DS07:{a}+{b}" in valid, (a, b)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    rows = []
    for a, b, lab in PAIRS:
        for g in groups:
            qa = gp[(gp["item"] == a) & (gp.cohort == g)]
            qb = gp[(gp["item"] == b) & (gp.cohort == g)]
            base = int(round(float(qa.base.iloc[0]))) if qa.base.iloc[0] else 0
            if base < lc.MIN_N or qa.share_f.isna().all():
                continue
            pa, pb = float(qa.share_f.iloc[0]), float(qb.share_f.iloc[0])
            d, se, rob = lc.bound_check(pa, pb, base)
            rows.append({"pair": f"{a}+{b}", "pair_label": lab, "combo_id": f"DS07:{a}+{b}", "item_a": a, "item_a_VERBATIM": lc.item_text(a, qm), "item_b": b,
                         "item_b_VERBATIM": lc.item_text(b, qm), "cohort": g, "group": lc.label(g, coh), "dimension": "all" if g == lc.ALL else coh.loc[g, "dimension_id"],
                         "base": base, "share_a": round(pa, 4), "share_b": round(pb, 4), "difference_a_minus_b": round(pa - pb, 4), "worst_case_se": round(se, 4),
                         "robust_beyond_1_96_se": bool(rob), "a_not_b_at_least": round(max(0.0, pa - pb), 4), "a_not_b_at_most": round(min(pa, 1 - pb), 4),
                         "b_not_a_at_least": round(max(0.0, pb - pa), 4), "b_not_a_at_most": round(min(pb, 1 - pa), 4),
                         "both_at_least": round(max(0.0, pa + pb - 1), 4), "both_at_most": round(min(pa, pb), 4)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_pairs.csv")

    def pr(p):
        return D[D.pair == p]
    allr = {p: D[(D.pair == p) & (D.cohort == lc.ALL)].iloc[0] for p in D.pair.unique()}
    cs = pr("S5_3+S5_4")
    s6 = pr("S6_3+S6_4")
    lc.write_summary(OID, [
        ["groups_read", int(cs.cohort.nunique()), "all 319 and every group with n >= 25 on the item base (S6: business decision-makers only)"],
        ["all_choose_vs_authorize", f"{allr['S5_3+S5_4'].share_a} vs {allr['S5_3+S5_4'].share_b}", f"difference {allr['S5_3+S5_4'].difference_a_minus_b} (worst-case SE {allr['S5_3+S5_4'].worst_case_se}; robust {allr['S5_3+S5_4'].robust_beyond_1_96_se})"],
        ["all_choose_not_authorize_bounds", f"{allr['S5_3+S5_4'].a_not_b_at_least}–{allr['S5_3+S5_4'].a_not_b_at_most}", "share of all 319 who choose vendors but do not authorize purchases (Fréchet bounds)"],
        ["all_authorize_not_choose_bounds", f"{allr['S5_3+S5_4'].b_not_a_at_least}–{allr['S5_3+S5_4'].b_not_a_at_most}", "share of all 319 who authorize purchases but do not choose vendors"],
        ["all_both_bounds", f"{allr['S5_3+S5_4'].both_at_least}–{allr['S5_3+S5_4'].both_at_most}", "share of all 319 who both choose and authorize"],
        ["choose_vs_authorize_robust_groups", int(cs.robust_beyond_1_96_se.sum()), f"of {len(cs)}; choosing leads in {int((cs.difference_a_minus_b > 0).sum())}: " + "; ".join(f"{r.group} {r.difference_a_minus_b:+.3f}" for r in cs[cs.robust_beyond_1_96_se].itertuples())],
        ["choose_not_authorize_min_range", f"{cs.a_not_b_at_least.min()}–{cs.a_not_b_at_least.max()}", "lower bound across groups"],
        ["all_budgets_vs_authorize", f"{allr['S5_1+S5_4'].share_a} vs {allr['S5_1+S5_4'].share_b}", f"difference {allr['S5_1+S5_4'].difference_a_minus_b}; robust {allr['S5_1+S5_4'].robust_beyond_1_96_se}; robust in {int(pr('S5_1+S5_4').robust_beyond_1_96_se.sum())} of {len(pr('S5_1+S5_4'))} groups"],
        ["all_requirements_vs_choose", f"{allr['S5_2+S5_3'].share_a} vs {allr['S5_2+S5_3'].share_b}", f"difference {allr['S5_2+S5_3'].difference_a_minus_b}; robust {allr['S5_2+S5_3'].robust_beyond_1_96_se}; robust in {int(pr('S5_2+S5_3').robust_beyond_1_96_se.sum())} of {len(pr('S5_2+S5_3'))} groups"],
        ["s6_business_choose_vs_authorize", "; ".join(f"{r.group} {r.share_a} vs {r.share_b} (choose not sign >= {r.a_not_b_at_least}; robust {r.robust_beyond_1_96_se})" for r in s6.itertuples()), "business decision-makers in IT decisions"],
        ["level_choose_vs_authorize", "; ".join(f"{r.group.split(' (')[0]} {r.share_a}/{r.share_b}" for r in cs[cs.dimension == 'D-LEVEL'].itertuples()), "combined levels: choosing / authorizing"],
    ])

    # ---- visual: for each group, a dumbbell from authorizing (square) to choosing (circle); robust differences marked with a filled star and bold label
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 10), gridspec_kw={"width_ratios": [1.4, 1], "wspace": 0.55})
    d = cs.reset_index(drop=True)
    y = np.arange(len(d))
    for i, r in d.iterrows():
        a1.plot([r.share_b, r.share_a], [i, i], color=lc.MUTED, lw=1.2)
        a1.add_patch(plt.Rectangle((r.share_b, i - 0.32), r.a_not_b_at_least, 0.64, color=lc.C5, alpha=0.35, lw=0) if r.a_not_b_at_least > 0 else plt.Rectangle((0, 0), 0, 0))
    a1.scatter(d.share_b, y, marker="s", s=28, color=lc.C2, label="authorizing purchases (S5_4)", zorder=3)
    a1.scatter(d.share_a, y, marker="o", s=30, facecolor="white", edgecolor=lc.C1, lw=1.4, label="choosing / recommending vendors (S5_3)", zorder=3)
    for i, r in d.iterrows():
        if r.robust_beyond_1_96_se:
            a1.text(1.005, i, "robust", fontsize=7, va="center", color=lc.INK, fontweight="bold")
    a1.set_yticks(y)
    a1.set_yticklabels([f"{lc.tagged(c, coh, 30)} (n {b})" for c, b in zip(d.cohort, d.base)], fontsize=7.4)
    a1.invert_yaxis()
    a1.set_xlim(0.3, 1.06)
    a1.set_xlabel("share involved in the stage (same people, same question)", fontsize=8.5)
    a1.legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.04), ncol=2)
    a1.set_title("S5: choosing vendors vs authorizing purchases, every group\n(shaded: at least this share chooses without authorizing — Fréchet lower bound)", loc="left", fontsize=9.5)
    # right: all-319 bounds for the four pairs
    A = D[D.cohort == lc.ALL].reset_index(drop=True)
    yy = np.arange(len(A))
    a2.barh(yy, A.a_not_b_at_most - A.a_not_b_at_least, left=A.a_not_b_at_least, color=lc.C1, hatch="//", edgecolor=lc.INK, lw=0.4, height=0.35, label="first stage without the second")
    a2.barh(yy + 0.38, A.b_not_a_at_most - A.b_not_a_at_least, left=A.b_not_a_at_least, color=lc.C2, hatch="..", edgecolor=lc.INK, lw=0.4, height=0.35, label="second stage without the first")
    for i, r in A.iterrows():
        a2.text(r.a_not_b_at_most + 0.01, i, f"{r.a_not_b_at_least * 100:.0f}–{r.a_not_b_at_most * 100:.0f}%", va="center", fontsize=7.5)
        a2.text(r.b_not_a_at_most + 0.01, i + 0.38, f"{r.b_not_a_at_least * 100:.0f}–{r.b_not_a_at_most * 100:.0f}%", va="center", fontsize=7.5)
    a2.set_yticks(yy + 0.19)
    a2.set_yticklabels([x.replace(" vs ", "\nvs ") for x in A.pair_label.str.replace("IT decisions (business decision-makers): ", "S6 business, IT:\n")], fontsize=8)
    a2.invert_yaxis()
    a2.set_xlim(0, 0.75)
    a2.set_xlabel("range of the share of people (Fréchet bounds, all 319 / business 159)", fontsize=8.5)
    a2.legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=1)
    a2.set_title("How many take part in one stage but not the other — bounds", loc="left", fontsize=9.5)
    fig.suptitle("The chooser and the signer, mirrored inside one question: decision-makers who choose vendors are not a subset of those who authorize, nor the reverse", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS07 difference of two items of one question (same people, same base), robust only beyond 1.96 × worst-case SE · Fréchet (1951) bounds on people, within one question · "
              "every group read alone, never compared · counts not needed: shares and bases from the gate profile · no respondent given a level or stakeholder type", y=-0.01)
    lc.save(fig, f"{OID}_mirror.svg")
    print(D[D.cohort == lc.ALL].T.to_string())


if __name__ == "__main__":
    main()
