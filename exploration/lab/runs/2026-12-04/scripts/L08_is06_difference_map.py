#!/usr/bin/env python3
"""L20261204-08 — IS06 false discovery rate control over every group comparison the instrument allows: a map of where
groups of decision-makers differ at all, gate by gate and line by line.

Question: across the whole instrument, in which gates and along which cohort lines do groups of decision-makers answer
differently — and where is the experience the same whoever answers?
Combinations: every IS04 combination in valid.csv on a Q-item (one-answer and grid items; R03 keeps several-answer items
out) crossed with every non-overlapping tabulated dimension (R06), then IS06 (Benjamini & Hochberg 1995) over the lot.
Operation: TRANSLATION along the gates (Baseline → Case) and ROTATION across every cohort line at once.
Holistic lane: the unit of the result is the pattern of differences, not one test.
Per test: chi-square of homogeneity on groups (n >= 25, R05) × answer categories, counts = round(share × n);
'Don't know / Not applicable' and 'Other' options dropped; then, by a rule fixed in advance, the adjacent pair of categories
with the smallest combined total is merged until every expected count is >= 5 (R15) or only two categories remain
(a test that still fails R15 is 'not testable'). BH over all testable tests. Dimensions nested in one another (level within
function) are not independent; BH controls the false discovery rate under the positive dependence this gives
(Benjamini & Yekutieli 2001). Statistical power differs by line (more groups and larger groups detect smaller
differences); the minimal detectable effect (w at 80% power) is reported per test.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L08_is06_difference_map.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261204-08"


def merge_to_valid(T):
    """Merge adjacent columns (smallest combined total first) until min expected >= 5 or 2 columns. Returns (table, merges)."""
    T = T[:, T.sum(axis=0) > 0]
    merges = 0
    while T.shape[1] > 2:
        r = lc.chi_test(T)
        if r is None or r["expected_ok"]:
            break
        tot = T.sum(axis=0)
        k = int(np.argmin(tot[:-1] + tot[1:]))
        T = np.column_stack([T[:, :k], T[:, k] + T[:, k + 1], T[:, k + 2:]])
        merges += 1
    return T, merges


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    valid = lc.rd("06_visualization/inventory/valid.csv")
    items = [c.split(":", 1)[1] for c in valid[valid.method_id == "IS04"].combo_id if c.split(":", 1)[1].startswith("Q")]
    exd = lc.exclusive_dims()
    rows = []
    for it in items:
        q_all = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"])
        keep = [o for o, lab in zip(q_all.o, q_all.option_label) if not any(x in lab.lower() for x in ("don't know", "don’t know", "other, please", "other (please"))]
        gate = q_all.gate.iloc[0].upper()
        for d in exd:
            cs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
            cs = [c for c in cs if not gp[(gp["item"] == it) & (gp.cohort == c)].empty]
            if len(cs) < 2:
                continue
            T = np.array([lc.counts(gp, it, c, int(coh.loc[c, "n_i"]), keep) for c in cs], float)
            T, merges = merge_to_valid(T)
            r = lc.chi_test(T)
            if r is None:
                continue
            rows.append({"item": it, "gate": gate, "dimension": d, "line": dims.loc[d, "name"], "groups": len(cs), "categories_tested": T.shape[1],
                         "merges": merges, "n": r["n"], "chi2": round(r["chi2"], 3), "df": r["df"], "p": r["p"], "min_expected": round(r["min_expected"], 2),
                         "expected_ok": r["expected_ok"], "cramers_v": round(r["cramers_v"], 3),
                         "detectable_w_80pct": round(lc.detectable_w(r["n"], r["df"]), 3)})
    D = pd.DataFrame(rows)
    ok = D.expected_ok
    D["p_bh"] = np.nan
    D.loc[ok, "p_bh"] = lc.bh(D.loc[ok, "p"].values)
    D["result"] = np.where(~ok, "not testable", np.where(D.p_bh < 0.05, "differs (BH)", np.where(D.p < 0.05, "p<0.05 before correction only", "no difference found")))
    D["p"] = D.p.round(6)
    D["p_bh"] = D.p_bh.round(6)
    lc.write_csv(D, f"{OID}_difference_map.csv")

    byg = D[ok].groupby("gate").agg(tests=("item", "size"), differ=("result", lambda s: int((s == "differs (BH)").sum()))).reset_index()
    byd = D[ok].groupby("line").agg(tests=("item", "size"), differ=("result", lambda s: int((s == "differs (BH)").sum())),
                                     median_detectable_w=("detectable_w_80pct", "median")).reset_index()
    byg["gate_k"] = byg.gate.map({g: i for i, g in enumerate(lc.GATE_ORDER)})
    S = pd.concat([byg.sort_values("gate_k").drop(columns="gate_k").assign(view="by gate").rename(columns={"gate": "key"}),
                   byd.sort_values("differ", ascending=False).assign(view="by line").rename(columns={"line": "key"})], ignore_index=True)
    lc.write_csv(S, f"{OID}_difference_rollup.csv")
    sig = D[D.result == "differs (BH)"].sort_values("p_bh")
    from scipy.stats import fisher_exact
    acc = D[ok & (D.gate == "ACCESS")]
    oth = D[ok & (D.gate != "ACCESS")]
    a1, a2 = int((acc.result == "differs (BH)").sum()), len(acc)
    o1, o2 = int((oth.result == "differs (BH)").sum()), len(oth)
    odds, pf = fisher_exact([[a1, a2 - a1], [o1, o2 - o1]])
    lc.write_summary(OID, [
        ["tests", len(D), f"{D['item'].nunique()} items × up to {len(exd)} lines"],
        ["testable", int(ok.sum()), "R15 after merging"],
        ["differ_after_bh", len(sig), f"{len(sig) / ok.sum():.1%} of testable"],
        ["p05_unadjusted", int((D[ok].p < 0.05).sum()), f"expected by chance alone about {0.05 * ok.sum():.0f}"],
        ["lines_with_any_difference", sig.line.nunique(), "; ".join(f"{k} {v}" for k, v in sig.line.value_counts().items())],
        ["items_with_any_difference", sig["item"].nunique(), "; ".join(sorted(sig["item"].unique()))],
        ["strongest", f"{sig.iloc[0]['item']} by {sig.iloc[0].line}" if len(sig) else "", f"V {sig.iloc[0].cramers_v}, p(BH) {sig.iloc[0].p_bh}" if len(sig) else ""],
        ["access_share_differ", round(a1 / a2, 4), f"{a1} of {a2} Access tests"],
        ["other_gates_share_differ", round(o1 / o2, 4), f"{o1} of {o2} tests at Baseline, Agree, Vision, Case"],
        ["access_vs_other_fisher_p", round(float(pf), 6), "indicative only: tests share items and respondents, so they are not independent"],
        ["median_detectable_w", round(float(D[ok].detectable_w_80pct.median()), 3), "effect a typical test finds 80% of the time"],
    ])

    # ---- visual: item × line grid; symbol + shade per cell; gate bands; roll-up on the right
    lc.setup_plot()
    lines = byd.sort_values("tests", ascending=False).line.tolist()
    lines = [dims.loc[d, "name"] for d in exd if dims.loc[d, "name"] in set(D.line)]
    D["gk"] = D.gate.map({g: i for i, g in enumerate(lc.GATE_ORDER)})
    order_items = D.drop_duplicates("item").sort_values(["gk"], kind="stable")["item"].tolist()
    fig, ax = plt.subplots(figsize=(10.8, 13.2))
    sym = {"differs (BH)": ("●", lc.C2), "p<0.05 before correction only": ("○", lc.C2), "no difference found": ("·", lc.MUTED), "not testable": ("×", lc.MUTED)}
    for yi, it in enumerate(order_items):
        for xi, ln in enumerate(lines):
            r = D[(D["item"] == it) & (D.line == ln)]
            if r.empty:
                continue
            r = r.iloc[0]
            s, col = sym[r.result]
            if r.result == "differs (BH)":
                ax.add_patch(plt.Rectangle((xi - 0.5, yi - 0.5), 1, 1, color="#FBE3D3", zorder=0))
            ax.text(xi, yi, s, ha="center", va="center", fontsize=11 if s in "●○" else 10, color=col)
    ax.set_xlim(-0.5, len(lines) - 0.5)
    ax.set_ylim(len(order_items) - 0.5, -0.5)
    ax.set_xticks(range(len(lines)))
    ax.set_xticklabels([lc.short(l, 30) for l in lines], rotation=40, ha="left", rotation_mode="anchor", fontsize=8)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(order_items)))
    ax.set_yticklabels(order_items, fontsize=7.6)
    prev = None
    for yi, it in enumerate(order_items):
        g = D[D["item"] == it].gate.iloc[0]
        if g != prev:
            ax.axhline(yi - 0.5, color=lc.INK, lw=0.7)
            bg = byg[byg.gate == g]
            ax.text(len(lines) - 0.45, yi, f"{g.capitalize()}: {int(bg.differ.iloc[0])} of {int(bg.tests.iloc[0])} differ", fontsize=7.8, fontweight="bold", va="center")
            prev = g
    for xi, ln in enumerate(lines):
        b = byd[byd.line == ln]
        ax.text(xi, len(order_items) - 0.1, f"{int(b.differ.iloc[0])}/{int(b.tests.iloc[0])}", ha="center", va="top", fontsize=7.6, fontweight="bold")
    ax.text(-0.5, len(order_items) + 0.9, "tests that differ after correction / testable tests, per line", fontsize=7.6, color=lc.MUTED)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(f"Where groups differ at all: {len(sig)} of {int(ok.sum())} testable group comparisons survive false-discovery control", loc="left", fontsize=10.5, pad=70)
    fig.text(0.01, 0.005, "● differs after Benjamini–Hochberg (shaded)   ○ p < 0.05 before correction only   · no difference found   × not testable (expected count < 5 after merging)",
             fontsize=8, color=lc.INK)
    lc.footer(fig, f"{OID} · IS06 false discovery rate (Benjamini & Hochberg 1995) over IS04 chi-square tests (Agresti 2013) · data: 04_analytics_library/outputs/T01/gate_profile.csv; "
              "counts = round(share × n) · groups n >= 25, non-overlapping within a line (R05, R06); lines overlap each other (R07) · 'Don't know' and 'Other' dropped; adjacent "
              "categories merged by a fixed rule until expected counts >= 5 (R15) · median detectable effect w = "
              f"{float(D[ok].detectable_w_80pct.median()):.2f} at 80% power", y=-0.005)
    lc.save(fig, f"{OID}_difference_map.svg")
    print(S.to_string()); print(sig[["item", "line", "cramers_v", "p_bh", "detectable_w_80pct"]].to_string())


if __name__ == "__main__":
    main()
