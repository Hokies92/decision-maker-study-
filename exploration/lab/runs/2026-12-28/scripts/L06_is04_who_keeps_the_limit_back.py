#!/usr/bin/env python3
"""L20261228-06 — IS04 chi-square test of homogeneity, read by inversion: the vendor qualifies on budget and authority ('BANT'; lexicon
L22 economic buyer; signing authority) and expects the customer to say what they can spend. From the decision-maker's side: who has a
purchase limit, and of those who do, who keeps it back — and does any kind of decision-maker tell?

Lead: PT16 (candidate, one output, 2026-12-06): about half have a purchase limit, and most of those will not say what it is; PT49 read the
limit by level only. Rotation along every exclusive segment line the source tabulates.
Design (stated before results): Q20 'Do you have a purchase limit? If so, what is it?' (VERBATIM) — options 1 'No purchase limit', 2 'Yes,
purchase limit and I'm willing to share', 3 'Yes, purchase limit and I'm not willing to share', 4 'Don't know/Not applicable' (VERBATIM
labels, typography as in the source). Two readings inside the one item (R01): (A) HAS A LIMIT = options 2–3 against option 1 (option 4 left
out); (B) KEEPS IT BACK = option 3 against option 2, among those with a limit. Each segment line with >= 2 groups of n >= 25: a 2 × k
chi-square test (counts round(share × base)); a test is reported only when every expected count is >= 5 (R15), else shown descriptively;
BH across every reported test. Wilson 95% intervals per group. No prediction about direction is made; the reading asks whether any line
separates who tells from who does not.
Rules: one item, readings inside it (R01); non-overlapping groups (R06); groups n >= 25 (R05); R15; groups, not people (R07). No respondent
is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261228-06_groups.csv, _tests.csv, _limit.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L06_is04_who_keeps_the_limit_back.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261228-06"
ITEM = "Q20_PurchaseLimit"


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert f"IS04:{ITEM}" in valid

    def cnt(g):
        n = lc.base_n(gp, ITEM, g)
        return dict(zip([1, 2, 3, 4], lc.counts(gp, ITEM, g, n, options=[1, 2, 3, 4]))), n
    grows, trows = [], []
    for d in lc.exclusive_dims():
        gs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
        if len(gs) < 2:
            continue
        A, B = [], []
        for g in gs:
            c, n = cnt(g)
            has, none, share, keep = c[2] + c[3], c[1], c[2], c[3]
            A.append([has, none])
            B.append([keep, share])
            la, ha = lc.wilson(has / (has + none), has + none)
            lb, hb = lc.wilson(keep / max(keep + share, 1), keep + share) if keep + share else (float("nan"), float("nan"))
            grows.append({"dimension": d, "dimension_name": dims.loc[d, "name"], "cohort": g, "label": lc.tagged(g, coh), "n": n,
                          "no_limit": none, "limit_share": share, "limit_keep_back": keep, "dont_know": c[4],
                          "has_limit_share": round(has / (has + none), 4), "has_limit_lo": round(la, 4), "has_limit_hi": round(ha, 4),
                          "keeps_back_share": round(keep / (keep + share), 4) if keep + share else float("nan"), "keeps_back_lo": round(lb, 4), "keeps_back_hi": round(hb, 4)})
        for rd_, T in (("A has a limit", A), ("B keeps it back (among those with a limit)", B)):
            t = lc.chi_test(T)
            trows.append({"reading": rd_, "dimension": d, "dimension_name": dims.loc[d, "name"], "groups": len(gs), "n": t["n"] if t else 0,
                          "chi2": round(t["chi2"], 4) if t else float("nan"), "df": t["df"] if t else 0, "p": round(t["p"], 5) if t else float("nan"),
                          "min_expected": round(t["min_expected"], 3) if t else float("nan"), "reported": bool(t and t["expected_ok"]),
                          "cramers_v": round(t["cramers_v"], 4) if t else float("nan"), "combo_id": f"IS04:{ITEM}"})
    G, T = pd.DataFrame(grows), pd.DataFrame(trows)
    rep = T.reported
    T["p_bh"] = np.nan
    T.loc[rep, "p_bh"] = np.round(lc.bh(T.loc[rep, "p"].values), 5)
    lc.write_csv(G, f"{OID}_groups.csv")
    lc.write_csv(T, f"{OID}_tests.csv")
    c, n = cnt(lc.ALL)
    has, none, share, keep = c[2] + c[3], c[1], c[2], c[3]
    A_, B_ = T[T.reading.str.startswith("A")], T[T.reading.str.startswith("B")]

    def tl(df):
        return "; ".join(f"{r.dimension_name}: χ² {r.chi2:.1f} df {r.df} p {r.p:.4f}" + (f" BH {r.p_bh:.4f}" if r.reported else " (not reported: min expected " + f"{r.min_expected:.1f})")
                         for r in df.itertuples())
    lc.write_summary(OID, [
        ["all_319", f"no limit {none}; limit, will share {share}; limit, will not share {keep}; don't know {c[4]}", f"of {n}"],
        ["has_limit_all", f"{has / (has + none):.3f}", f"{has} of {has + none} who answered yes or no"],
        ["keeps_back_all", f"{keep / (keep + share):.3f}", f"{keep} of {keep + share} with a limit will not say it"],
        ["tests_A", tl(A_), "has a limit, along each line"],
        ["tests_B", tl(B_), "keeps it back, among those with a limit, along each line"],
        ["reported", f"{int(rep.sum())} of {len(T)}", "tests with every expected count >= 5 (R15)"],
        ["beyond_bh", int((T.p_bh < 0.05).sum()), "; ".join(f"{r.reading[:1]} {r.dimension_name} (V {r.cramers_v:.2f}, BH {r.p_bh:.4f})" for r in T[T.p_bh < 0.05].itertuples()) or "none"],
        ["keeps_back_range", f"{G.keeps_back_share.min():.3f} to {G.keeps_back_share.max():.3f}",
         f"lowest {G.loc[G.keeps_back_share.idxmin(), 'label']}; highest {G.loc[G.keeps_back_share.idxmax(), 'label']} (of {len(G)} group rows)"],
        ["groups_majority_tell", int((G.keeps_back_share < 0.5).sum()), "; ".join(G[G.keeps_back_share < 0.5].label) or "none — in every group most of those with a limit keep it back"],
        ["level_has_limit", "; ".join(f"{r.label} {r.has_limit_share:.2f}" for r in G[G.dimension == 'D-LEVEL'].itertuples()), "combined level (PT49's line)"],
        ["level_keeps_back", "; ".join(f"{r.label} {r.keeps_back_share:.2f}" for r in G[G.dimension == 'D-LEVEL'].itertuples()), "combined level"],
    ])

    # ---- visual: two panels (has a limit | keeps it back), every group with Wilson interval, grouped by line; all-319 reference line
    lc.setup_plot()
    fig, axs = plt.subplots(1, 2, figsize=(15, 13), sharey=True)
    y = np.arange(len(G))
    for ax, (col, lo, hi, ttl, ref) in zip(axs, [("has_limit_share", "has_limit_lo", "has_limit_hi", "has a purchase limit (of yes / no)", has / (has + none)),
                                                 ("keeps_back_share", "keeps_back_lo", "keeps_back_hi", "will not say the limit (of those with a limit)", keep / (keep + share))]):
        for i, r in G.iterrows():
            ax.plot([r[lo], r[hi]], [i, i], color=lc.MUTED, lw=1.2)
            ax.scatter(r[col], i, marker="o" if col.startswith("has") else "s", s=30, color=lc.C1 if col.startswith("has") else lc.C2, zorder=3)
            ax.text(r[hi] + 0.01, i, f"{r[col]:.2f}", va="center", fontsize=6.4)
        ax.axvline(ref, color=lc.INK, lw=0.8, ls="--")
        ax.text(ref, -1.2, f"all 319: {ref:.2f}", ha="center", fontsize=7.5)
        ax.set_xlim(0, 1.05)
        ax.set_title(ttl, loc="left", fontsize=9.5)
        prev = None
        for i, r in G.iterrows():
            if r.dimension != prev and i > 0:
                ax.axhline(i - 0.5, color=lc.GRID, lw=0.8)
            prev = r.dimension
    axs[0].set_yticks(y)
    axs[0].set_yticklabels(list(G.label), fontsize=7)
    axs[0].set_ylim(len(G) - 0.5, -1.8)
    fig.suptitle("The vendor qualifies on budget and authority: who has a purchase limit — and who keeps it back? (Q20, every segment line, Wilson 95% intervals)", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    lc.footer(fig, f"{OID} · IS04 chi-square test of homogeneity, two readings inside Q20 (R01) · tests reported only when every expected count >= 5 (R15), BH across reported tests · "
              "counts round(share × base) · groups n >= 25 (R05), non-overlapping within a line (R06) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_limit.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
