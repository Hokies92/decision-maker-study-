#!/usr/bin/env python3
"""L20261217-02 — BY02 on Q2 (Baseline): is 'spending concentrates with strategic vendors' a trait of a segment the vendor can target?

Question. The vendor's promise taken at its word (identity; lexicon L04 'share of wallet; account expansion'): become strategic and the
wallet follows. Q2 asks whether the decision-maker's firm 'generally spend[s] more money with strategic providers'. Rotated across the
vendor's own segment keys — function, level, size, geography, contact with salespeople, whom the company sells to, industry: is the
firm that says 'significantly more' found in some segments more than others, or is it the same everywhere?

Method: BY02 probability that one group's share exceeds another's (Gelman et al. 2013, ch. 2; uniform Beta(1, 1) priors), engine
combination BY02:Q2 (valid.csv, condition R06: non-overlapping groups only). Measure fixed before results: top box 'Yes, significantly
more' (DS03:Q2 in valid.csv). Every pair of usable groups (n >= 25, R05) inside one non-overlapping dimension (R06), including the
published function × level cross. A pair is 'decisive' when P(A > B) >= 0.975 or <= 0.025; with no real differences about 5% of pairs
would be decisive by chance — the count is read against that, not one pair at a time. Counts reconstructed as round(share × n).
Writes outputs/L20261217-02_groups.csv, _pairs.csv, _wallet.svg, _summary.csv. Groups, not people (R07).
"""
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261217-02"
DIMS = ["D-FUNCTION", "D-LEVEL", "D-LEVEL-IT", "D-LEVEL-BUS", "D-REVENUE", "D-EMPLOYEES", "D-REGION", "D-COUNTRY", "D-CONTACTFREQ", "D-SELLSTO", "D-INDUSTRY7"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "BY02:Q2" in valid and "DS03:Q2" in valid
    gp, coh = lc.gate_profile(), lc.cohorts()
    dims = lc.dimensions()
    gpi = gp.dropna(subset=["o"]).set_index(["item", "cohort", "o"]).share_f
    rows = []
    for d in ["All"] + DIMS:
        gs = [lc.ALL] if d == "All" else [c for c in coh.index if coh.loc[c, "dimension_id"] == d]
        if d in lc.ORDERED:
            gs = sorted(gs, key=lambda c: lc.ORDERED[d].index(c) if c in lc.ORDERED[d] else 99)
        for g in gs:
            n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
            s = float(gpi.get(("Q2", g, 1.0), 0.0))
            s2 = s + float(gpi.get(("Q2", g, 2.0), 0.0))
            k = int(round(s * n))
            b = lc.beta_post(k, n)
            rows.append({"dimension": d, "dimension_name": "All" if d == "All" else dims.loc[d, "name"], "cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"],
                         "n": n, "usable": n >= lc.MIN_N, "share_significantly_more": round(s, 4), "share_significantly_or_moderately_more": round(s2, 4),
                         "k_reconstructed": k, "post_mean": round(b["mean"], 4), "post_lo": round(b["lo"], 4), "post_hi": round(b["hi"], 4)})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_groups.csv")
    pairs = []
    for d in DIMS:
        x = G[(G.dimension == d) & G.usable]
        for a, b in combinations(x.itertuples(), 2):
            p = lc.beta_gt(a.k_reconstructed, a.n, b.k_reconstructed, b.n)
            pairs.append({"dimension": d, "group_a": a.group, "n_a": a.n, "share_a": a.share_significantly_more, "group_b": b.group, "n_b": b.n,
                          "share_b": b.share_significantly_more, "p_a_gt_b": round(p, 4), "decisive": bool(p >= 0.975 or p <= 0.025), "combo_id": "BY02:Q2"})
    P = pd.DataFrame(pairs)
    lc.write_csv(P, f"{OID}_pairs.csv")
    dec = P[P.decisive]
    u = G[G.usable & (G.dimension != "All")]
    lo, hi = u.sort_values("share_significantly_more").iloc[0], u.sort_values("share_significantly_more").iloc[-1]
    allr = G[G.cohort == lc.ALL].iloc[0]
    byd = P.groupby("dimension").agg(pairs=("decisive", "size"), decisive=("decisive", "sum"))
    lc.write_summary(OID, [
        ["all_319", allr.share_significantly_more, f"'Yes, significantly more' (95% posterior {allr.post_lo:.3f}–{allr.post_hi:.3f}); significantly or moderately more {allr.share_significantly_or_moderately_more:.3f}"],
        ["pairs", len(P), f"pairs of usable groups within {P.dimension.nunique()} non-overlapping dimensions"],
        ["decisive", len(dec), f"expected by chance about {0.05 * len(P):.1f} (5% of pairs)"],
        ["decisive_pairs", "; ".join(f"{r.group_a} {r.share_a:.2f} vs {r.group_b} {r.share_b:.2f} (P {r.p_a_gt_b:.3f})" for r in dec.itertuples()) or "none", "P(A > B) >= 0.975 or <= 0.025"],
        ["by_dimension", "; ".join(f"{dims.loc[d, 'name']} {int(r.decisive)}/{int(r.pairs)}" for d, r in byd.iterrows()), "decisive / pairs"],
        ["range_usable", f"{lo.group} {lo.share_significantly_more:.2f} … {hi.group} {hi.share_significantly_more:.2f}", f"lowest and highest usable group ({lo.dimension_name}; {hi.dimension_name})"],
        ["contactfreq", "; ".join(f"{r.group} {r.share_significantly_more:.2f}" for r in G[G.dimension == "D-CONTACTFREQ"].itertuples()), "frequency of contact with salespeople"],
        ["sellsto", "; ".join(f"{r.group} {r.share_significantly_more:.2f}{'' if r.usable else ' (shown only)'}" for r in G[G.dimension == "D-SELLSTO"].itertuples()), "whom the company sells to"],
        ["level", "; ".join(f"{r.group} {r.share_significantly_more:.2f}" for r in G[G.dimension == "D-LEVEL"].itertuples()), "combined level"],
    ])

    # ---- visual: posterior interval of the 'significantly more' share for every group, by dimension; all-319 line
    lc.setup_plot()
    show = G.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10, 0.25 * len(show) + 1.8))
    for i, r in show.iterrows():
        c = lc.C1 if r.usable else lc.GRID
        ax.plot([r.post_lo, r.post_hi], [i, i], color=c, lw=2.2 if r.usable else 1.2, solid_capstyle="butt")
        ax.plot(r.share_significantly_more, i, "o" if r.usable else "x", color=lc.INK if r.usable else lc.MUTED, ms=5)
    involved = set(dec.group_a + "|" + dec.dimension) | set(dec.group_b + "|" + dec.dimension)
    for i, r in show.iterrows():
        if f"{r.group}|{r.dimension}" in involved:
            ax.text(r.post_hi + 0.01, i, "◆ in a decisive pair", va="center", fontsize=7, color=lc.INK)
    ax.axvline(allr.share_significantly_more, color=lc.INK, lw=0.8, ls=":")
    prev = None
    for i, r in show.iterrows():
        if r.dimension != prev and i:
            ax.axhline(i - 0.5, color=lc.GRID, lw=0.6)
        prev = r.dimension
    ax.set_yticks(range(len(show)))
    ax.set_yticklabels([("All 319" if r.cohort == lc.ALL else lc.tagged(r.cohort, coh, 30)) + (f" ({r.n})" if r.usable else f" ({r.n}, shown only)") for r in show.itertuples()], fontsize=7.6)
    ax.set_ylim(len(show) - 0.4, -0.6)
    ax.set_xlim(0, 0.75)
    ax.set_xlabel("Share whose firm spends 'significantly more' with strategic providers (Q2) — 95% posterior interval, Beta(1, 1) prior")
    ax.set_title(f"Where does the wallet follow 'strategic'? {len(dec)} of {len(P)} within-dimension pairs decisive (chance ≈ {0.05 * len(P):.0f})", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · BY02 P(A > B) for every pair of usable groups within one non-overlapping dimension (R06); decisive = P >= 0.975 or <= 0.025 · grey x = n < 25, "
                   "shown only (R05) · dotted = all 319 · counts reconstructed as round(share × n) · groups, not people (R07)")
    lc.save(fig, f"{OID}_wallet.svg")
    print(dec.to_string())
    print(byd)


if __name__ == "__main__":
    main()
