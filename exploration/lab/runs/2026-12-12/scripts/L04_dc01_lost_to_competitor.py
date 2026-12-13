#!/usr/bin/env python3
"""L20261212-04 — DC01 Reasons for not deciding, inverted: a vendor's win/loss record files an interested decision-maker who walked away
as 'lost to competitor'. Q15 lets each decision-maker give several reasons. How much of 'I pursued the opportunity with a different vendor'
can be the whole story — and how much must come with a reason that lies with the vendor's value or inside the customer's company?

Method: DC01 (method_register.csv; Q15 several-answer reasons; engine combinations DC01:Q15_1 … DC01:Q15_7 in valid.csv), read with
Fréchet bounds (Fréchet 1951; Manski 2003, partial identification): from the shares alone, the share who gave ONLY the competitor reason
is at most min(Q15_1, 1 − max share of any other reason), and the share who gave the competitor reason TOGETHER WITH another is at least
max(0, Q15_1 + max other − 1). No respondent-level data are needed or used. Within Q15 two reasons are compared only beyond the
worst-case standard error for two shares from the same people (adopted at the 2026-12-03 review).
Groups: all 319 and the 39 groups with n >= 25 of the 11 non-overlapping dimensions — side by side, not tested (R05, R06).
Written colour (never counted, never joined by respondent to a share — R08): the 'Other (please specify)' answers to Q15 (Q15_Other)
with their Phase 5 gate and attribution codes, and up to three VERBATIM answers.
Writes outputs/L20261212-04_bounds.csv, _written.csv, _bounds.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-04"
OTHERS = ["Q15_2", "Q15_3", "Q15_4", "Q15_5", "Q15_6", "Q15_7"]


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = [lc.ALL] + lc.groups39(coh)
    rows = []
    for g in groups:
        s = {it: float(gp[(gp["item"] == it) & (gp.cohort == g)].share_f.iloc[0]) for it in ["Q15_1"] + OTHERS + ["Q15_8"]}
        n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
        mx_it = max(OTHERS, key=lambda k: s[k])
        mx = s[mx_it]
        gap, se, sep = lc.bound_check(s["Q15_1"], s["Q15_2"], n)
        rows.append({"cohort": g, "group": lc.label(g, coh, dims), "n": n, **{k: round(v, 4) for k, v in s.items()},
                     "largest_other_reason": mx_it, "largest_other_share": round(mx, 4),
                     "only_competitor_upper": round(min(s["Q15_1"], 1 - mx), 4),
                     "competitor_with_other_lower": round(max(0.0, s["Q15_1"] + mx - 1), 4),
                     "some_other_reason_lower": round(mx, 4),
                     "only_competitor_upper_as_share_of_q15_1": round(min(s["Q15_1"], 1 - mx) / s["Q15_1"], 4) if s["Q15_1"] else "",
                     "q15_1_minus_q15_2": round(s["Q15_1"] - s["Q15_2"], 4), "worst_case_se": round(se, 4), "separated": bool(sep)})
    B = pd.DataFrame(rows)
    lc.write_csv(B, f"{OID}_bounds.csv")

    codes = lc.rd("05_open_ended/codes.csv")
    corp = lc.rd("05_open_ended/corpus.csv")
    q = codes[codes["item"] == "Q15_Other"]
    codable = q[q.layer == "valence"].answer_id.unique()
    w = (q[q.answer_id.isin(codable) & q.layer.isin(["gate", "attribution"]) & (q.primary == "True")]
         .groupby(["layer", "code"]).answer_id.nunique().reset_index(name="answers"))
    w["base_codable_answers"] = len(codable)
    texts = corp[corp.answer_id.isin(codable)].copy()
    texts["text"] = texts.text.str.strip()
    texts["nw"] = pd.to_numeric(texts.n_words)
    quotes = texts[(texts.nw >= 4) & (texts.nw <= 18)].sort_values(["nw", "answer_id"]).head(3)
    qrows = pd.DataFrame({"layer": "quote_VERBATIM", "code": quotes.answer_id, "answers": quotes.text, "base_codable_answers": len(codable)})
    W = pd.concat([w, qrows], ignore_index=True)
    lc.write_csv(W, f"{OID}_written.csv")

    a = B.iloc[0]
    S = B.iloc[1:]
    gate_case = int(w[(w.layer == "gate") & (w.code == "G-CASE")].answers.sum()) if len(w) else 0
    lc.write_summary(OID, [
        ["all_319_shares", "; ".join(f"{k} {a[k]:.3f}" for k in ["Q15_1"] + OTHERS + ["Q15_8"]), "share choosing each reason (several answers)"],
        ["all_only_competitor_upper", a.only_competitor_upper, f"at most this share gave the competitor reason alone (min(Q15_1, 1 − {a.largest_other_reason} {a.largest_other_share:.3f}))"],
        ["all_only_competitor_upper_of_q15_1", a.only_competitor_upper_as_share_of_q15_1, "the same bound as a share of those who gave the competitor reason"],
        ["all_some_other_reason_lower", a.some_other_reason_lower, f"at least this share gave a reason other than a competitor ({a.largest_other_reason})"],
        ["all_q15_1_vs_q15_2", f"{a.Q15_1:.3f} vs {a.Q15_2:.3f}", f"gap {a.q15_1_minus_q15_2:+.3f}; worst-case SE {a.worst_case_se:.3f}; separated {a.separated}"],
        ["groups_usable", len(S), ""],
        ["groups_largest_other_q15_2", int((S.largest_other_reason == "Q15_2").sum()), "groups where 'could not envision how the value would be delivered' is the largest non-competitor reason"],
        ["groups_q15_1_separated_above_q15_2", int(((S.q15_1_minus_q15_2 > 0) & S.separated).sum()), "groups where the competitor reason exceeds the value reason beyond the worst-case SE"],
        ["groups_q15_2_ge_q15_1", int((S.Q15_2 >= S.Q15_1).sum()), "groups where the value reason is as common as or more common than the competitor reason"],
        ["only_competitor_upper_range", f"{S.only_competitor_upper.min():.3f} to {S.only_competitor_upper.max():.3f}", "across the 39 groups"],
        ["written_other", f"{len(codable)} codable answers; gate Case {gate_case}", "Q15_Other, Phase 5 primary gate codes (colour only)"],
    ])

    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(16, 8.6), gridspec_kw={"width_ratios": [5, 3]})
    fig.subplots_adjust(wspace=0.6)
    S2 = B.sort_values("Q15_1", ascending=True).reset_index(drop=True)
    y = np.arange(len(S2))
    ax.barh(y, S2.Q15_1, color="white", edgecolor=lc.INK, lw=0.7, label="Q15_1 'a different vendor' (share choosing it)")
    ax.barh(y, S2.only_competitor_upper, color=lc.C2, edgecolor=lc.INK, lw=0.5, hatch="///", label="at most: the competitor reason alone (Fréchet bound)")
    ax.scatter(S2.Q15_2, y, marker="D", s=22, color=lc.C1, zorder=3, label="Q15_2 'could not envision how the value would be delivered'")
    ax.set_yticks(y)
    ax.set_yticklabels([lc.short(g, 44) + ("  ◆" if c == lc.ALL else "") for g, c in zip(S2.group, S2.cohort)], fontsize=7)
    ax.set_xlim(0, 0.8)
    ax.set_xlabel("share of decision-makers (several reasons allowed)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.legend(fontsize=7.5, loc="lower right", frameon=True)
    ax.set_title("A vendor files it as 'lost to competitor'. How much of that can be the whole story?", loc="left", fontsize=10)
    reasons = ["Q15_1"] + OTHERS + ["Q15_8"]
    ax2.barh(range(len(reasons)), [a[k] for k in reasons], color=[lc.C2] + [lc.C1] * 6 + [lc.GRID], edgecolor=lc.INK, lw=0.5)
    for i, k in enumerate(reasons):
        ax2.text(a[k] + 0.01, i, f"{a[k]:.0%}", va="center", fontsize=8)
    ax2.set_yticks(range(len(reasons)))
    ax2.set_yticklabels([f"{k} {lc.short(lc.item_text(k), 44)}" for k in reasons], fontsize=7.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 0.62)
    ax2.set_title(f"All 319: at most {a.only_competitor_upper:.0%} gave the competitor\nreason alone; at least {a.some_other_reason_lower:.0%} gave another reason", loc="left", fontsize=9.5)
    lc.footer(fig, f"{OID} · DC01 on Q15 (several answers) with Fréchet bounds — no respondent-level data · groups side by side, not tested (R05, R06) · bars per "
              f"group on one question only (R01) · data: outputs/{OID}_bounds.csv; written colour in outputs/{OID}_written.csv")
    lc.save(fig, f"{OID}_bounds.svg")


if __name__ == "__main__":
    main()
