#!/usr/bin/env python3
"""L20261229-05 — LM34 log-ratio (Aitchison) analysis of a several-part answer, used again unchanged on an answer it has not read: how hard
it is for the decision-maker's organisation to build a business case (Q17, Case). A vendor's business-case play (lexicon L20: business case,
ROI calculator, value engineering) assumes the customer cannot build the case alone. Rotated across every kind of decision-maker: where does
the weight of the answer sit — 'we do it all the time' and 'sometimes challenging' against 'always' or 'extremely challenging' and 'we would
need outside help' — and does any group depart from all 319 beyond what drawing the same number of people would give?

Lead: Q17 was read on 2026-12-28 only along five ordered lines on the whole scale (LM35, proportional odds); read whole across all 39 groups
as a composition it has not been.
Design (stated before results; functions comp, ilr and adist carried unchanged from L20261227-04, commit 16eae0d): parts = the five
substantive options of Q17, renormalised ('Don't know/Not applicable' left out); zeros replaced multiplicatively with delta = 0.5 / n
(Martín-Fernández et al. 2003). Balances fixed before results (Egozcue et al. 2003): CAN BUILD IT = ilr of {1 'Very easy, we do it all the
time', 2 'Sometimes challenging'} against {3 'Always challenging', 4 'Extremely challenging, but we have done it before', 5 'We don't have the
capability… would need external help'}; ROUTINE = ilr of {1} against {2}. Groups: the 39 groups n >= 25. Per group: balances, Aitchison
distance from the all-319 composition, multinomial null (4,999 draws of the group's n from the all-319 composition, seed 20261229); BH across
the 39 distance cells.
Predictions fixed before results: P1 (PT62, segments answer alike): no group's composition departs beyond BH. P2 (PT43, the case easier toward
C-level): the C-level group's CAN BUILD IT balance lies above the all-319 balance.
Rules: one item's own options, which add to 100% (R03); one question, one scale, one base (R01, R11); groups n >= 25 (R05); groups overlap
across dimensions, so only BH across the whole set is reported; groups, not people (R07). No respondent is given a role level or stakeholder
type. The study date is not used.
Writes outputs/L20261229-05_groups.csv, _all319.csv, _case.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L05_lm34_the_business_case_as_a_composition.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261229-05"
SEED, DRAWS = 20261229, 4999
IT = "Q17"
PARTS = [1, 2, 3, 4, 5]
BAL = {"can_build_it": ([1, 2], [3, 4, 5]), "routine": ([1], [2])}


def comp(counts, n):
    """Carried unchanged from L20261227-04: multiplicative zero replacement, closed composition."""
    x = np.asarray(counts, float)
    d = 0.5 / max(n, 1)
    z = x == 0
    p = x / x.sum()
    if z.any():
        p = np.where(z, d, p * (1 - d * z.sum()))
    return p / p.sum()


def ilr(p, num, den, parts):
    i = [parts.index(k) for k in num]
    j = [parts.index(k) for k in den]
    r, s = len(i), len(j)
    return math.sqrt(r * s / (r + s)) * (np.log(p[i]).mean() - np.log(p[j]).mean())


def adist(p, q):
    lp, lq = np.log(p), np.log(q)
    cp, cq = lp - lp.mean(), lq - lq.mean()
    return float(np.sqrt(((cp - cq) ** 2).sum()))


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "DS01:Q17" in valid and "IS04:Q17" in valid
    rng = np.random.default_rng(SEED)
    groups = lc.groups39(coh)
    na = lc.base_n(gp, IT, lc.ALL)
    ca = lc.counts(gp, IT, lc.ALL, na, options=PARTS)
    pa = comp(ca, sum(ca))
    labs = gp[(gp["item"] == IT) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
    Aall = pd.DataFrame([{"item": IT, "option": o, "label": labs[labs.o == o].option_label.iloc[0], "count": ca[k], "share": round(pa[k], 4)} for k, o in enumerate(PARTS)])
    lc.write_csv(Aall, f"{OID}_all319.csv")
    ball = {b: ilr(pa, *nd, PARTS) for b, nd in BAL.items()}
    rows = []
    for g in groups:
        n = lc.base_n(gp, IT, g)
        c = lc.counts(gp, IT, g, n, options=PARTS)
        m = sum(c)
        p = comp(c, m)
        dist = adist(p, pa)
        sims = rng.multinomial(m, pa, size=DRAWS)
        ps = np.array([comp(s, m) for s in sims])
        dn = np.array([adist(q, pa) for q in ps])
        row = {"item": IT, "gate": "Case", "cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": m,
               **{f"share_opt{o}": round(p[k], 4) for k, o in enumerate(PARTS)}, "aitchison": round(dist, 4),
               "p_distance": round(float((1 + (dn >= dist - 1e-12).sum()) / (DRAWS + 1)), 5)}
        for b, nd in BAL.items():
            v = ilr(p, *nd, PARTS)
            bn = np.array([ilr(q, *nd, PARTS) for q in ps])
            row[b] = round(v, 4)
            row[f"{b}_all319"] = round(ball[b], 4)
            row[f"{b}_null_lo"] = round(float(np.quantile(bn, 0.025)), 4)
            row[f"{b}_null_hi"] = round(float(np.quantile(bn, 0.975)), 4)
            row[f"{b}_p"] = round(float(min(1.0, 2 * min((1 + (bn >= v).sum()) / (DRAWS + 1), (1 + (bn <= v).sum()) / (DRAWS + 1)))), 5)
        row["combo_id"] = "DS01:Q17; IS04:Q17"
        rows.append(row)
    G = pd.DataFrame(rows)
    G["p_distance_bh"] = np.round(lc.bh(G.p_distance.values), 5)
    lc.write_csv(G, f"{OID}_groups.csv")
    cl = G[G.cohort == "C-LEVEL-C-LEVEL"].iloc[0]

    def side(b, up):
        s = G[G[f"{b}_p"] < 0.05]
        s = s[s[b] > s[f"{b}_all319"]] if up else s[s[b] < s[f"{b}_all319"]]
        return "; ".join(f"{r.label} {getattr(r, b):+.2f}" for r in s.sort_values(b, ascending=not up).itertuples()) or "none"
    p1 = "held" if (G.p_distance_bh < 0.05).sum() == 0 else "not held"
    p2 = "held" if cl.can_build_it > cl.can_build_it_all319 else "not held"
    lc.write_summary(OID, [
        ["all319", "; ".join(f"opt{r.option} {r.share:.3f}" for r in Aall.itertuples()), f"Q17 composition (DK left out); can build it {ball['can_build_it']:+.3f}; routine {ball['routine']:+.3f}"],
        ["cells", len(G), "39 groups; Aitchison distance against the multinomial null"],
        ["distance_p05", int((G.p_distance < 0.05).sum()), f"expected by chance about {0.05 * len(G):.1f}"],
        ["distance_bh", int((G.p_distance_bh < 0.05).sum()), "; ".join(f"{r.label} d {r.aitchison:.2f}" for r in G[G.p_distance_bh < 0.05].itertuples()) or "none"],
        ["p1_alike", p1, "P1 (PT62): no group departs beyond BH"],
        ["p2_c_level", p2, f"P2 (PT43): C-level can-build-it {cl.can_build_it:+.2f} against all 319 {cl.can_build_it_all319:+.2f} (null 95% {cl.can_build_it_null_lo:+.2f} to {cl.can_build_it_null_hi:+.2f}; p {cl.can_build_it_p:.4f})"],
        ["can_build_up", side("can_build_it", True), "groups whose organisation builds the case more easily than all 319 (balance p < 0.05)"],
        ["can_build_down", side("can_build_it", False), "groups whose organisation finds it harder"],
        ["routine_up", side("routine", True), "more 'we do it all the time' than 'sometimes challenging'"],
        ["routine_down", side("routine", False), "fewer"],
        ["range", f"can build it {G.can_build_it.min():+.2f} to {G.can_build_it.max():+.2f}", f"across 39 groups (all 319 {ball['can_build_it']:+.2f})"],
        ["level", "; ".join(f"{r.label.split(' ·')[0]} {r.can_build_it:+.2f}" for r in G[G.dimension == 'D-LEVEL'].itertuples()), "can-build-it balance by level"],
    ])

    # ---- visual: (left) stacked composition of all 319; (right) the can-build-it balance per group with its null band
    lc.setup_plot()
    fig, (ax0, ax) = plt.subplots(1, 2, figsize=(15, 10.5), gridspec_kw={"width_ratios": [0.55, 1.45]})
    hat = ["", "//", "..", "xx", "\\\\"]
    cols = [lc.C3, lc.C6, lc.C5, lc.C2, lc.C4]
    bottom = 0.0
    for k, r in Aall.iterrows():
        ax0.bar(0, r.share, bottom=bottom, color=cols[k], hatch=hat[k], edgecolor=lc.INK, width=0.6)
        ax0.text(0.36, bottom + r.share / 2, f"{lc.short(r.label, 44)} — {r.share:.2f}", va="center", fontsize=7.6)
        bottom += r.share
    ax0.set_xlim(-0.4, 2.6)
    ax0.set_ylim(0, 1)
    ax0.set_xticks([])
    ax0.set_ylabel("share of all 319 (Don't know left out)")
    ax0.set_title("All 319 · Q17", loc="left", fontsize=9)
    for y, r in G.iterrows():
        ax.plot([r.can_build_it_null_lo, r.can_build_it_null_hi], [y, y], color=lc.GRID, lw=6, solid_capstyle="butt")
        sig = r.can_build_it_p < 0.05
        ax.scatter(r.can_build_it, y, marker="D" if sig else "o", s=46, facecolor=lc.C1 if sig else "white", edgecolor=lc.INK, lw=0.9, zorder=3)
        ax.text(1.2, y, f"d {r.aitchison:.2f} · p {r.p_distance:.3f}" + (" · BH<0.05" if r.p_distance_bh < 0.05 else ""), va="center", fontsize=6.8)
    ax.axvline(ball["can_build_it"], color=lc.INK, lw=0.8, ls="--")
    ax.set_yticks(range(len(G)))
    ax.set_yticklabels(G.label, fontsize=7)
    ax.set_ylim(len(G) - 0.5, -0.6)
    ax.set_xlim(G.can_build_it.min() - 0.3, 1.75)
    ax.set_xlabel("CAN BUILD IT balance: ilr of {very easy, sometimes challenging} against {always / extremely challenging, need outside help}\n(dashed = all 319; band = 95% of draws of the same n from all 319; diamond = p < 0.05)", fontsize=8)
    ax.set_title("Each group's balance; right: Aitchison distance from all 319 and its p", loc="left", fontsize=9)
    fig.suptitle("How hard is it to build the business case? Q17 as a composition across every kind of decision-maker", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    lc.footer(fig, f"{OID} · LM34 log-ratio analysis (Aitchison 1986; Egozcue et al. 2003), used again unchanged · balances fixed before results · multinomial null, 4,999 draws, BH "
              "across 39 · one item's own options (R03) · hatching and labels, not colour alone · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_case.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
