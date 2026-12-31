#!/usr/bin/env python3
"""L20261230-03 — LM34 log-ratio (Aitchison) analysis of a several-part answer, used again unchanged, TRANSLATED from Vision to Case as a
reading NAMED IN ADVANCE: on 2026-12-29 (L20261229-05) decision-makers whose companies sell only to businesses found it harder to build the
business case (Q17, register gate Vision; before correction). Fixed then for a later run ('Where to look next'): do they also find vendor material
less useful for building the case (Q18, register gate Case, options 1–3)? LM34 unchanged on Q18, read across every kind of decision-maker with the
sells-to line in front.
Why this vantage: a vendor's business-case kit (lexicon L20: business case, ROI calculator, value engineering) is built once and handed to every
customer. Q18 asks the decision-maker what the material vendors typically provide does for that case. Customers who themselves sell to
businesses know the vendor's playbook from the inside (L20261210-03 read them as 'vendors themselves').
Design (stated before results; functions comp, ilr and adist carried unchanged from L20261229-05, commit a711d62): parts = the five substantive
options of Q18, renormalised ('Other' and 'Don't know/Not applicable' left out): 1 'It would be a simple task for me to develop convincing
business justification…', 2 'I can quantify specific impacts and how they change for different environments. Limited customization necessary.',
3 'I can quantify specific impacts, but not how they change… Significant customization necessary', 4 'I can identify potential impact, but not
quantify them. We had to do most of the business justification ourselves.', 5 'Limited materials were provided. We had to do all of the business
justification ourselves.' (VERBATIM). Zeros replaced multiplicatively (delta = 0.5 / n). Balances fixed before results: MATERIAL CARRIES = ilr of
{1, 2, 3} against {4, 5}; TRAVELS = ilr of {1, 2} against {3} (the material quantifies impact across environments vs needs significant
customisation). Groups: the 39 groups n >= 25. Per group: balances, Aitchison distance from the all-319 composition, multinomial null (4,999
draws of the group's n from all 319, seed 20261230); BH across the 39 distance cells. Along the ordered sells-to line (five groups): Cochran–Armitage
trend of the share choosing options 1–3 (reported, not a prediction).
Predictions fixed before results: P1 (fixed 2026-12-29): the 'Exclusively businesses' group's MATERIAL CARRIES balance lies below the all-319
balance. P2 (PT62, segments answer alike): no group's composition departs beyond BH.
Rules: one item's own options, which add to 100% (R03); one question, one scale, one base (R01, R11); groups n >= 25 (R05); groups overlap
across dimensions, so only BH across the whole set is reported; groups, not people (R07). No respondent is given a role level or stakeholder
type. The study date is not used.
Writes outputs/L20261230-03_groups.csv, _all319.csv, _sellsto.csv, _material.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L03_lm34_vendor_material_by_customer_type.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-03"
SEED, DRAWS = 20261230, 4999
IT = "Q18"
PARTS = [1, 2, 3, 4, 5]
BAL = {"carries": ([1, 2, 3], [4, 5]), "travels": ([1, 2], [3])}
EXB = "C-SELLSTO-EXCLUSIVELY-BUSINESSES"


def comp(counts, n):
    """Carried unchanged from L20261229-05 (and L20261227-04): multiplicative zero replacement, closed composition."""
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
    assert "DS01:Q18" in valid and "IS04:Q18" in valid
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
        row["combo_id"] = "DS01:Q18; IS04:Q18"
        rows.append(row)
    G = pd.DataFrame(rows)
    G["p_distance_bh"] = np.round(lc.bh(G.p_distance.values), 5)
    lc.write_csv(G, f"{OID}_groups.csv")
    eb = G[G.cohort == EXB].iloc[0]

    def side(b, up):
        s = G[G[f"{b}_p"] < 0.05]
        s = s[s[b] > s[f"{b}_all319"]] if up else s[s[b] < s[f"{b}_all319"]]
        return "; ".join(f"{r.label} {getattr(r, b):+.2f}" for r in s.sort_values(b, ascending=not up).itertuples()) or "none"
    # sells-to line: trend of options 1–3 along the order (reported, not a prediction)
    order = lc.ORDERED["D-SELLSTO"]
    st = G.set_index("cohort").loc[order].reset_index()
    xk = [int(round((r.share_opt1 + r.share_opt2 + r.share_opt3) * r.n)) for r in st.itertuples()]
    ca = lc.cochran_armitage(xk, list(st.n))
    st["k_opt123"] = xk
    st["share_opt123"] = [round(k / n, 4) for k, n in zip(xk, st.n)]
    lc.write_csv(st[["cohort", "label", "n", "k_opt123", "share_opt123", "carries", "carries_p", "travels", "travels_p", "aitchison", "p_distance", "p_distance_bh", "combo_id"]], f"{OID}_sellsto.csv")
    p1 = ("held" if eb.carries_p < 0.05 else "direction only (within sampling)") if eb.carries < eb.carries_all319 else "not held"
    p2 = "held" if (G.p_distance_bh < 0.05).sum() == 0 else "not held"
    lc.write_summary(OID, [
        ["all319", "; ".join(f"opt{r.option} {r.share:.3f}" for r in Aall.itertuples()), f"Q18 composition (Other and DK left out); carries {ball['carries']:+.3f}; travels {ball['travels']:+.3f}"],
        ["cells", len(G), "39 groups; Aitchison distance against the multinomial null"],
        ["distance_p05", int((G.p_distance < 0.05).sum()), f"expected by chance about {0.05 * len(G):.1f}"],
        ["distance_bh", int((G.p_distance_bh < 0.05).sum()), "; ".join(f"{r.label} d {r.aitchison:.2f}" for r in G[G.p_distance_bh < 0.05].itertuples()) or "none"],
        ["p1_exclusively_businesses", p1, f"P1 (fixed 2026-12-29): exclusively businesses carries {eb.carries:+.2f} against all 319 {eb.carries_all319:+.2f} (null 95% {eb.carries_null_lo:+.2f} to {eb.carries_null_hi:+.2f}; p {eb.carries_p:.4f}; n {eb.n})"],
        ["p2_alike", p2, "P2 (PT62): no group departs beyond BH"],
        ["sellsto_trend", f"z {ca['z']:+.2f}, p {ca['p_trend']:.4f}", "Cochran–Armitage, share choosing options 1–3 along exclusively consumers → exclusively businesses: " + "; ".join(f"{lc.short(r.label.split(' ·')[0], 24)} {r.share_opt123:.2f}" for r in st.itertuples()) + f"; departure from trend p {ca['p_departure']:.3f}; expected >= 5: {ca['expected_ok']}"],
        ["carries_up", side("carries", True), "groups for whom vendor material carries the case more than for all 319 (balance p < 0.05)"],
        ["carries_down", side("carries", False), "groups for whom it carries it less"],
        ["travels_up", side("travels", True), "material quantifies impact across environments more often than needing significant customisation"],
        ["travels_down", side("travels", False), "fewer"],
        ["range", f"carries {G.carries.min():+.2f} to {G.carries.max():+.2f}", f"across 39 groups (all 319 {ball['carries']:+.2f})"],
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
    ax0.set_title("All 319 · Q18", loc="left", fontsize=9)
    XR = max(G.carries.max(), G.carries_null_hi.max()) + 0.12
    for y, r in G.iterrows():
        ax.plot([r.carries_null_lo, r.carries_null_hi], [y, y], color=lc.GRID, lw=6, solid_capstyle="butt")
        sig = r.carries_p < 0.05
        ax.scatter(r.carries, y, marker="D" if sig else "o", s=46, facecolor=lc.C1 if sig else "white", edgecolor=lc.INK, lw=0.9, zorder=3)
        ax.text(XR + 0.05, y, f"d {r.aitchison:.2f} · p {r.p_distance:.3f}" + (" · BH<0.05" if r.p_distance_bh < 0.05 else ""), va="center", fontsize=6.8)
    ax.axvline(ball["carries"], color=lc.INK, lw=0.8, ls="--")
    ax.set_yticks(range(len(G)))
    ax.set_yticklabels(G.label, fontsize=7)
    for t, r in zip(ax.get_yticklabels(), G.itertuples()):
        if r.dimension == "D-SELLSTO":
            t.set_fontweight("bold")
    ax.set_ylim(len(G) - 0.5, -0.6)
    ax.set_xlim(min(G.carries.min(), G.carries_null_lo.min()) - 0.1, XR + 0.75)
    ax.axvline(XR, color=lc.GRID, lw=0.6)
    ax.set_xlabel("MATERIAL CARRIES balance: ilr of {simple task; can quantify (limited or significant customisation)} against {can only identify impact; limited materials}\n(dashed = all 319; band = 95% of draws of the same n from all 319; diamond = p < 0.05; sells-to groups in bold)", fontsize=8)
    ax.set_title("Each group's balance; right: Aitchison distance from all 319 and its p", loc="left", fontsize=9)
    fig.suptitle("What does vendor material do for the business case? Q18 as a composition across every kind of decision-maker (sells-to line in bold)", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    lc.footer(fig, f"{OID} · LM34 log-ratio analysis (Aitchison 1986; Egozcue et al. 2003), used again unchanged; reading named in advance on 2026-12-29 · balances fixed before results · multinomial null, 4,999 draws, BH "
              "across 39 · one item's own options (R03) · hatching and labels, not colour alone · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_material.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
