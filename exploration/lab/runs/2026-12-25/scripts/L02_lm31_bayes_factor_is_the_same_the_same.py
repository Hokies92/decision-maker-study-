#!/usr/bin/env python3
"""L20261225-02 — LM31 (new) Bayes factor for equality of two shares: read without a margin, do the published group sizes give
evidence that two kinds of decision-maker answer alike — or is 'the same' still silence?

Lead (2026-12-24): PT89 reads the lab's sameness readings as silence — at a ±0.10 margin (TOST, L20261224-04) almost no pair of groups
is shown alike. That reading rests on a margin the lab chose; the rule-change proposal asks Scott to set one. Rotation of the same
3,705 comparisons through another inferential vantage that needs no margin: the Bayes factor BF01 of 'one common share' against 'two
separate shares' (Kass & Raftery 1995; Gunel & Dickey 1974; Jamil et al. 2017).
Design (stated before results): the 3,705 comparisons of L20261224-04 read unchanged from inputs/from_2026-12-24/L20261224-04_pairs.csv
(57 pairs of non-overlapping groups inside 11 lines, both n >= 25, × 65 items Access → Case, one binary reading per item fixed on
2026-12-24); counts reconstructed as round(share × n). Prior: uniform Beta(1, 1) on every share (primary); Jeffreys Beta(½, ½)
(robustness). Classes (Jeffreys 1961; Lee & Wagenmakers 2013): BF01 >= 3 'evidence for the same'; BF01 <= 1/3 'evidence for a
difference'; between 'anecdotal / inconclusive'. Strong: >= 10 or <= 1/10. Cross-tabulated against yesterday's TOST class (±0.10, BH).
Known property, stated before results: with a diffuse prior the Bayes factor leans toward 'the same' as n grows (Lindley 1957) — the
uniform prior treats every difference from −1 to +1 as possible under H1, so the classes depend on the prior; the Jeffreys prior shows the
direction of that dependence. No margin, no correction (Bayes factors are not p-values).
Rules: one binary share of one item per comparison (R01); non-overlapping groups of one dimension (R06); n >= 25 (R05); groups, not
people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261225-02_pairs.csv, _by_gate_line.csv, _bayes.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L02_lm31_bayes_factor_is_the_same_the_same.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261225-02"
SRC = "exploration/lab/runs/2026-12-25/inputs/from_2026-12-24/L20261224-04_pairs.csv"
GATES = ["Access", "Agree", "Vision", "Case"]


def cls(bf):
    return "same" if bf >= 3 else ("different" if bf <= 1 / 3 else "inconclusive")


def main():
    P = pd.read_csv(lc.ROOT / SRC, keep_default_na=False)
    coh = lc.cohorts()
    P["k_a"] = (P.share_a.astype(float) * P.n_a.astype(int)).round().astype(int)
    P["k_b"] = (P.share_b.astype(float) * P.n_b.astype(int)).round().astype(int)
    P["bf01_uniform"] = [lc.bf01_two_prop(r.k_a, r.n_a, r.k_b, r.n_b, 1.0, 1.0) for r in P.itertuples()]
    P["bf01_jeffreys"] = [lc.bf01_two_prop(r.k_a, r.n_a, r.k_b, r.n_b, 0.5, 0.5) for r in P.itertuples()]
    P["class_uniform"] = P.bf01_uniform.map(cls)
    P["class_jeffreys"] = P.bf01_jeffreys.map(cls)
    P["strong_same_uniform"] = P.bf01_uniform >= 10
    P["strong_diff_uniform"] = P.bf01_uniform <= 0.1
    P["tost_class_10_20261224"] = P.class_10
    out = P[["dimension", "line", "group_a", "group_b", "n_a", "n_b", "item", "gate", "reading", "k_a", "k_b", "share_a", "share_b", "difference",
             "bf01_uniform", "bf01_jeffreys", "class_uniform", "class_jeffreys", "strong_same_uniform", "strong_diff_uniform", "tost_class_10_20261224", "combo_id"]].copy()
    out["bf01_uniform"] = out.bf01_uniform.map(lambda x: float(f"{x:.5g}"))
    out["bf01_jeffreys"] = out.bf01_jeffreys.map(lambda x: float(f"{x:.5g}"))
    lc.write_csv(out, f"{OID}_pairs.csv")
    N = len(P)
    cu = P.class_uniform.value_counts()
    cj = P.class_jeffreys.value_counts()
    rows = []
    for key, sub in [("gate", g) for g in GATES] + [("line", l) for l in dict.fromkeys(P.line)]:
        s = P[P.gate == sub] if key == "gate" else P[P.line == sub]
        rows.append({"by": key, "value": sub, "comparisons": len(s), "same_uniform": round((s.class_uniform == "same").mean(), 4),
                     "different_uniform": round((s.class_uniform == "different").mean(), 4), "same_jeffreys": round((s.class_jeffreys == "same").mean(), 4),
                     "strong_same_uniform": round(s.strong_same_uniform.mean(), 4), "tost_equivalent": round((s.class_10 == "equivalent").mean(), 4),
                     "median_n_smaller_group": int(np.median(np.minimum(s.n_a.astype(int), s.n_b.astype(int))))})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_by_gate_line.csv")
    X = pd.crosstab(P.class_uniform, P.class_10)
    sm = P[P.class_uniform == "same"]
    # how the share 'same' rises with the smaller group's size (the Lindley property, shown not tested)
    P["nmin"] = np.minimum(P.n_a.astype(int), P.n_b.astype(int))
    bands = [(25, 49), (50, 99), (100, 199)]
    byn = []
    for lo, hi in bands:
        s = P[(P.nmin >= lo) & (P.nmin <= hi)]
        byn.append((f"{lo}–{hi}", len(s), (s.class_uniform == "same").mean() if len(s) else float("nan"), (s.class_jeffreys == "same").mean() if len(s) else float("nan")))
    g = G[G.by == "gate"].set_index("value")
    lc.write_summary(OID, [
        ["comparisons", N, "57 pairs × 65 items of L20261224-04, read unchanged"],
        ["uniform", f"{cu.get('same', 0)} / {cu.get('inconclusive', 0)} / {cu.get('different', 0)}", "same (BF01 >= 3) / inconclusive / different (BF01 <= 1/3), Beta(1, 1)"],
        ["jeffreys", f"{cj.get('same', 0)} / {cj.get('inconclusive', 0)} / {cj.get('different', 0)}", "same / inconclusive / different, Beta(1/2, 1/2)"],
        ["share_same_uniform", round(cu.get("same", 0) / N, 4), f"Jeffreys {cj.get('same', 0) / N:.4f}"],
        ["strong", f"same {int(P.strong_same_uniform.sum())}; different {int(P.strong_diff_uniform.sum())}", "BF01 >= 10 / <= 1/10, uniform prior"],
        ["by_gate_same", "; ".join(f"{k} {g.loc[k, 'same_uniform']:.3f} (Jeffreys {g.loc[k, 'same_jeffreys']:.3f}; TOST {g.loc[k, 'tost_equivalent']:.3f})" for k in GATES), "share of comparisons 'same'"],
        ["by_gate_different", "; ".join(f"{k} {g.loc[k, 'different_uniform']:.3f}" for k in GATES), "share 'different' (uniform)"],
        ["by_line_same", "; ".join(f"{r.value} {r.same_uniform:.2f}" for r in G[G.by == 'line'].itertuples()), "share 'same' (uniform) per line"],
        ["vs_tost", "; ".join(f"BF {a} & TOST {b}: {int(X.loc[a, b]) if (a in X.index and b in X.columns) else 0}" for a in ["same", "inconclusive", "different"] for b in ["equivalent", "inconclusive", "different"]),
         "cross-tabulation with the TOST classes of 2026-12-24 (±0.10, BH)"],
        ["same_but_tost_inconclusive", int(((P.class_uniform == "same") & (P.class_10 == "inconclusive")).sum()), "comparisons the Bayes factor calls 'same' that the ±0.10 TOST could not"],
        ["same_abs_difference", f"median {sm.difference.astype(float).abs().median():.3f}; max {sm.difference.astype(float).abs().max():.3f}" if len(sm) else "none", "observed gap among comparisons called 'same' (uniform)"],
        ["by_smaller_n", "; ".join(f"n {b}: {k} comparisons, same {u:.3f} (Jeffreys {j:.3f})" for b, k, u, j in byn), "Lindley property shown, not tested"],
        ["different_uniform_list", int((P.class_uniform == "different").sum()),
         "; ".join(f"{r.item} {coh.loc[r.group_a, 'label']} vs {coh.loc[r.group_b, 'label']} {float(r.difference):+.2f} (BF01 {r.bf01_uniform:.3g})" for r in P[P.class_uniform == "different"].sort_values("bf01_uniform").head(8).itertuples())],
    ])

    # ---- visual: (left) log10 BF01 against observed difference, coloured+shaped by TOST class; (right) share 'same' by gate, both priors and TOST
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 6.6), gridspec_kw={"width_ratios": [1.6, 1]})
    sty = {"equivalent": ("^", lc.C3), "inconclusive": (".", "#9a9a9a"), "different": ("x", lc.C2)}
    for c in ["inconclusive", "equivalent", "different"]:
        s = P[P.class_10 == c]
        m, col = sty[c]
        ax.scatter(s.difference.astype(float), np.log10(s.bf01_uniform), marker=m, s=14 if c != "inconclusive" else 6, color=col, alpha=0.8 if c != "inconclusive" else 0.35,
                   label=f"TOST ±0.10 (2026-12-24): {c} ({len(s)})")
    for y, t in [(math.log10(3), "BF01 = 3: evidence for 'the same'"), (math.log10(1 / 3), "BF01 = 1/3: evidence for a difference"), (1, "BF01 = 10 (strong)")]:
        ax.axhline(y, color=lc.INK, lw=0.7, ls="--" if abs(y) < 0.9 else ":")
        ax.text(-0.58, y + 0.05, t, fontsize=7.5)
    ax.axvspan(-0.10, 0.10, color=lc.GRID, alpha=0.35, lw=0)
    ax.text(0, ax.get_ylim()[0] if False else -3.9, "±0.10 margin of 2026-12-24", ha="center", fontsize=7.5, color=lc.MUTED)
    ax.set_xlim(-0.6, 0.6)
    ax.set_ylim(-4.2, 1.6)
    ax.set_xlabel("observed difference of shares between the two groups")
    ax.set_ylabel("log10 Bayes factor for 'one common share' (uniform prior)")
    ax.legend(fontsize=7.5, frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.06))
    ax.set_title(f"{N} comparisons: {cu.get('same', 0)} 'same', {cu.get('inconclusive', 0)} inconclusive, {cu.get('different', 0)} 'different' (uniform prior)", loc="left", fontsize=9)
    x = np.arange(len(GATES))
    w = 0.26
    for k, (col, lab, h, c) in enumerate([("same_uniform", "Bayes factor >= 3, uniform prior", "", lc.C1), ("same_jeffreys", "Bayes factor >= 3, Jeffreys prior", "//", lc.C6),
                                          ("tost_equivalent", "TOST within ±0.10 (2026-12-24)", "..", lc.C3)]):
        vals = [g.loc[gg, col] for gg in GATES]
        bx.bar(x + (k - 1) * w, vals, w, color=c, hatch=h, edgecolor=lc.INK, lw=0.5, label=lab)
        for xi, v in zip(x + (k - 1) * w, vals):
            bx.text(xi, v + 0.01, f"{v:.2f}", ha="center", fontsize=7)
    bx.set_xticks(x)
    bx.set_xticklabels([f"{gg}\n({int(g.loc[gg, 'comparisons'])})" for gg in GATES])
    bx.set_ylim(0, 1.05)
    bx.set_ylabel("share of comparisons read as 'the same'")
    bx.legend(fontsize=7.5, frameon=False, loc="upper right")
    bx.set_title("'The same' depends on how sameness is asked", loc="left", fontsize=9)
    fig.suptitle("Without a margin: do the published group sizes give evidence that kinds of decision-maker answer alike?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · LM31 Bayes factor for equality of two shares (Kass & Raftery 1995; Gunel & Dickey 1974; Jamil et al. 2017) — method candidate, new today · classes after Jeffreys (1961) / "
              "Lee & Wagenmakers (2013) · comparisons and readings of L20261224-04 read unchanged · counts reconstructed from rounded shares · diffuse priors lean toward 'the same' as n grows "
              "(Lindley 1957) · groups, not people (R07)", y=0.02)
    lc.save(fig, f"{OID}_bayes.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
