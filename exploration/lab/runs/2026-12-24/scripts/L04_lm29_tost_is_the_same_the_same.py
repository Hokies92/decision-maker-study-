#!/usr/bin/env python3
"""L20261224-04 — LM29 (new) two one-sided tests (TOST) for equivalence: when the lab says kinds of decision-maker answer 'the same', is
that shown — or only not disproved?

Question (analytical; rotation across every line of demarcation). Several of the lab's readings are readings of sameness: PT02 (emerging)
'from Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access'; PT57 (the vertical
does not separate), PT76 (more contact does not make the experience better), PT28 (companies that sell to businesses answer as everyone
else). Each rests on tests that found no difference. A non-significant difference is not evidence of sameness (Altman & Bland 1995); an
equivalence test is. Rotated across all eleven lines at once: for every pair of groups inside a line, is the gap on each answer shown to
be smaller than a margin a vendor would treat as a segment difference?
Design (stated before results): pairs of groups inside each of the 11 exclusive, tabulated dimensions, both n >= 25 (R05, R06) — 57
pairs. Fields: 65 items from Access to Case, one binary reading each fixed in advance (several answers: selected; frequency scales Q3,
Q4, Q8, Q9, Q10, Q16: 'Frequently'; Q12: agree or strongly agree; Q13: 'Important, and a differentiator'; Q14: the two most
customer-centred agendas (options 4–5); Q17: 'Very easy' or 'Sometimes challenging'; Q18: can quantify (options 1–3); Q19: 'Very
important'; 'Other' and 'Don't know' items left out). Margin ±0.10 (ten points), robustness ±0.15. Per comparison: TOST (Schuirmann
1987; Wald z, unpooled SE) and the ordinary two-sided difference test (pooled SE); BH across all comparisons, separately for the TOST
p-values and the difference p-values. Class: 'equivalent' (TOST beyond BH), 'different' (difference beyond BH), else 'inconclusive'.
Read by gate and by line. Counts reconstructed as round(share × n).
Added after the first run (stated; nothing in the design above changed): BH across 3,705 comparisons is strict for an equivalence claim,
so the per-comparison count (TOST p < 0.05 unadjusted, i.e. the 90% interval inside the margin) is reported beside it as a lenient
reading — an upper bound on what equivalence the data could show.
Rules: one item per test, no arithmetic across items (R01); non-overlapping groups (R06); n >= 25 (R05); groups, not people (R07). No
respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261224-04_pairs.csv (one row per comparison), _by_gate_line.csv, _equivalence.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L04_lm29_tost_is_the_same_the_same.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-04"
MARGIN, MARGIN_R = 0.10, 0.15
FIELDS = ([(f"Q3_{k}", "Access", [4]) for k in range(1, 7)] + [(f"Q4_{k}", "Access", [4]) for k in range(1, 5)] + [(f"Q7_{k}", "Access", None) for k in range(1, 8)]
          + [(f"Q8_{k}", "Agree", [4]) for k in range(1, 8)] + [("Q9", "Agree", [4]), ("Q10", "Agree", [4])] + [(f"Q11_{k}", "Agree", None) for k in range(1, 7)]
          + [(f"Q12_{k}", "Vision", [3, 4]) for k in range(1, 10)] + [(f"Q13_{k}", "Vision", [3]) for k in range(1, 10)] + [("Q14", "Vision", [4, 5])]
          + [(f"Q15_{k}", "Vision", None) for k in range(1, 7)] + [("Q16", "Vision", [4]), ("Q17", "Vision", [1, 2])]
          + [("Q18", "Case", [1, 2, 3])] + [(f"Q19_{k}", "Case", [1]) for k in [1, 2, 3, 5, 6]])
GATES = ["Access", "Agree", "Vision", "Case"]


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    dims = lc.dimensions()
    gpi = gp.set_index(["item", "cohort"]).sort_index()

    def share(item, g, opts):
        q = gpi.loc[(item, g)]
        q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
        if opts is None:
            return float(q.share_f.iloc[0])
        return float(q[q.o.isin([float(o) for o in opts])].share_f.sum())
    rows = []
    for d in lc.exclusive_dims():
        groups = [g for g in coh.index if coh.loc[g, "dimension_id"] == d and lc.usable(g, coh)]
        for a, b in itertools.combinations(groups, 2):
            na, nb = int(coh.loc[a, "n_i"]), int(coh.loc[b, "n_i"])
            for item, gate, opts in FIELDS:
                ka, kb = int(round(share(item, a, opts) * na)), int(round(share(item, b, opts) * nb))
                t = lc.tost_two_prop(ka, na, kb, nb, MARGIN)
                tr = lc.tost_two_prop(ka, na, kb, nb, MARGIN_R)
                rows.append({"dimension": d, "line": dims.loc[d, "name"], "group_a": a, "group_b": b, "n_a": na, "n_b": nb, "item": item, "gate": gate,
                             "reading": "selected" if opts is None else "options " + "+".join(str(o) for o in opts), "share_a": round(ka / na, 4), "share_b": round(kb / nb, 4),
                             "difference": round(t["d"], 4), "ci90_lo": round(t["ci90"][0], 4), "ci90_hi": round(t["ci90"][1], 4),
                             "p_tost_10": t["p_tost"], "p_tost_15": tr["p_tost"], "p_diff": t["p_diff"], "combo_id": f"IS03:{item}"})
    P = pd.DataFrame(rows)
    P["p_tost_10_bh"] = lc.bh(P.p_tost_10.values)
    P["p_tost_15_bh"] = lc.bh(P.p_tost_15.values)
    P["p_diff_bh"] = lc.bh(P.p_diff.values)
    for m in ["10", "15"]:
        P[f"class_{m}"] = np.where(P[f"p_tost_{m}_bh"] < 0.05, "equivalent", np.where(P.p_diff_bh < 0.05, "different", "inconclusive"))
    for c in ["p_tost_10", "p_tost_15", "p_diff", "p_tost_10_bh", "p_tost_15_bh", "p_diff_bh"]:
        P[c] = P[c].round(5)
    lc.write_csv(P, f"{OID}_pairs.csv")

    def tally(df, m="10"):
        v = df[f"class_{m}"].value_counts()
        return {k: int(v.get(k, 0)) for k in ["equivalent", "inconclusive", "different"]}
    BG = []
    for key, df in [("all", P)] + [(f"gate:{g}", P[P.gate == g]) for g in GATES] + [(f"line:{l}", P[P.line == l]) for l in P.line.unique()]:
        t10, t15 = tally(df, "10"), tally(df, "15")
        BG.append({"slice": key, "comparisons": len(df), **{f"{k}_10": v for k, v in t10.items()}, **{f"{k}_15": v for k, v in t15.items()},
                   "equivalent_share_10": round(t10["equivalent"] / len(df), 4), "different_share": round(t10["different"] / len(df), 4),
                   "median_abs_difference": round(float(df.difference.abs().median()), 4), "share_abs_diff_below_margin": round(float((df.difference.abs() < MARGIN).mean()), 4)})
    B = pd.DataFrame(BG)
    lc.write_csv(B, f"{OID}_by_gate_line.csv")
    a = B.set_index("slice")
    diff = P[P.class_10 == "different"].sort_values("p_diff")
    big_pairs = P.groupby(["group_a", "group_b"]).agg(n_min=("n_a", "first")).reset_index()
    eq_by_size = P.assign(nmin=np.minimum(P.n_a, P.n_b)).groupby(pd.cut(np.minimum(P.n_a, P.n_b), [24, 49, 99, 400])).class_10.apply(lambda s: round(float((s == "equivalent").mean()), 3))
    lc.write_summary(OID, [
        ["pairs", int(P.groupby(["group_a", "group_b"]).ngroups), "pairs of groups inside 11 lines, both n >= 25"],
        ["fields", len(FIELDS), "Access 17; Agree 15; Vision 27; Case 6"],
        ["comparisons", len(P), "pairs × fields"],
        ["all_10", f"{a.loc['all', 'equivalent_10']} / {a.loc['all', 'inconclusive_10']} / {a.loc['all', 'different_10']}", "equivalent / inconclusive / different at ±0.10 (BH)"],
        ["all_15", f"{a.loc['all', 'equivalent_15']} / {a.loc['all', 'inconclusive_15']} / {a.loc['all', 'different_15']}", "equivalent / inconclusive / different at ±0.15 (BH)"],
        ["by_gate_10", "; ".join(f"{g} {a.loc['gate:' + g, 'equivalent_share_10']:.3f} eq / {a.loc['gate:' + g, 'different_share']:.3f} diff" for g in GATES), "share equivalent / share different, ±0.10"],
        ["by_gate_15", "; ".join(f"{g} {a.loc['gate:' + g, 'equivalent_15'] / a.loc['gate:' + g, 'comparisons']:.3f}" for g in GATES), "share equivalent at ±0.15"],
        ["by_line_10", "; ".join(f"{l} {a.loc['line:' + l, 'equivalent_share_10']:.2f}/{a.loc['line:' + l, 'different_share']:.3f}" for l in P.line.unique()), "share equivalent / share different, ±0.10"],
        ["equivalent_unadjusted", f"±0.10: {int((P.p_tost_10 < 0.05).sum())}; ±0.15: {int((P.p_tost_15 < 0.05).sum())}",
         "; ".join(f"{g} {int((P[P.gate == g].p_tost_10 < 0.05).sum())} of {int((P.gate == g).sum())}" for g in GATES) + " (±0.10, per comparison, no correction; lenient reading added after the first run)"],
        ["abs_diff_below_margin", round(float((P.difference.abs() < MARGIN).mean()), 4), "share of comparisons whose observed gap is under ten points (not a test)"],
        ["median_abs_difference", round(float(P.difference.abs().median()), 4), "all comparisons"],
        ["different", len(diff), "; ".join(f"{r.item} {lc.label(r.group_a, coh, short=True)} vs {lc.label(r.group_b, coh, short=True)} {r.difference:+.2f}" for r in diff.head(8).itertuples()) or "none"],
        ["equivalent_by_smaller_group", "; ".join(f"n {str(k)} {v:.3f}" for k, v in eq_by_size.items()), "share equivalent at ±0.10 by the smaller group's size"],
    ])

    # ---- visual: (left) stacked bars per gate, (right) per line; three classes with hatching
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 6.4), gridspec_kw={"width_ratios": [1, 2.1]})
    sty = [("equivalent", lc.C3, ""), ("inconclusive", "#e6e6e6", ".."), ("different", lc.C2, "//")]

    def stack(axis, keys, labels):
        for i, k in enumerate(keys):
            left = 0.0
            row = a.loc[k]
            for cls, col, h in sty:
                v = row[f"{cls}_10"] / row["comparisons"]
                axis.barh(i, v, left=left, color=col, hatch=h, edgecolor=lc.INK, lw=0.4, label=cls if i == 0 else None)
                if v >= 0.05:
                    axis.text(left + v / 2, i, f"{v:.2f}", ha="center", va="center", fontsize=7.5)
                left += v
            axis.text(1.01, i, f"{int(row['comparisons'])}", va="center", fontsize=7, color=lc.MUTED)
        axis.set_yticks(range(len(keys)))
        axis.set_yticklabels(labels, fontsize=8)
        axis.invert_yaxis()
        axis.set_xlim(0, 1)
        axis.set_xlabel("share of comparisons (±0.10 margin; BH)")
    stack(ax, ["all"] + [f"gate:{g}" for g in GATES], ["All gates"] + GATES)
    ax.set_title("By gate (Access → Case)", loc="left", fontsize=9.5)
    lines = list(P.line.unique())
    stack(bx, [f"line:{l}" for l in lines], [lc.short(l, 40) for l in lines])
    bx.set_title("By line of demarcation (pairs inside one line)", loc="left", fontsize=9.5)
    bx.legend(loc="lower right", fontsize=8, frameon=True)
    fig.suptitle(f"Is 'the same' shown to be the same? {a.loc['all', 'equivalent_10']} of {len(P)} group comparisons are equivalent within ten points, "
                 f"{a.loc['all', 'different_10']} are different, the rest cannot tell", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 0.98, 0.94))
    lc.footer(fig, f"{OID} · LM29 two one-sided tests for equivalence (Schuirmann 1987; Lakens 2017) — method candidate, new today · margin ±0.10 fixed in advance (±0.15 in the data "
              "file) · BH across all comparisons · one binary reading per item fixed in advance · numbers at right = comparisons · counts reconstructed · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_equivalence.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
