#!/usr/bin/env python3
"""L20261227-04 — LM34 log-ratio (Aitchison) analysis of a several-part answer, used again unchanged on two one-answer questions: the agenda
decision-makers meet (Q14, Vision) and how far vendor material carries the business case (Q18, Case). Read as compositions, which kinds of
decision-maker meet an agenda that leans toward their own challenges, and which get material that carries the case — beyond what drawing
the same number of people from all 319 would give?

Lead: LM34 was new on 2026-12-26 (Q13, three parts). Q14 and Q18 are one-answer items whose five substantive options add to one; every
earlier run cut them at a box (Q14 options 3–5 or 4–5; Q18 options 1–3). Read whole, the question is where the weight sits.
Design (stated before results): parts = the five substantive options of each item, renormalised ('Other' and 'Don't know / Not applicable'
left out of Q18; Q14 has none); zeros replaced multiplicatively with delta = 0.5 / n (Martín-Fernández et al. 2003). Balances fixed before
results (Egozcue et al. 2003): Q14 TOWARD THE CUSTOMER = ilr of {4 'try to understand our challenges and offer suggestions', 5 'genuinely
interested in partnering'} against {1 'only want to tell me about their products', 2 'listen for a key word… prepared pitch', 3 'legitimately
interested in… how their products or services would work'}; Q14 PITCH OVER PRODUCT = ilr of {2} against {1}. Q18 MATERIAL CARRIES THE CASE =
ilr of {1 'simple task', 2 'quantify… limited customization', 3 'quantify… significant customization'} against {4 'identify… not quantify…
we had to do most', 5 'limited materials… all of the business justification ourselves'}. Groups: the 39 groups n >= 25. Per group: balances,
Aitchison distance from the all-319 composition, and a multinomial null (4,999 draws of the group's n from the all-319 composition, seed
20261227) for the distance and for each balance; BH across the 78 distance cells.
Rules: one item's own options, which add to 100% (R03); one question, one scale, one base at a time (R01, R11); groups n >= 25 (R05); the null
ignores that each group is part of the 319 (conservative); groups overlap across dimensions, so only BH across the whole set is reported;
groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261227-04_groups.csv, _all319.csv, _compositions.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L04_lm34_agenda_and_case_as_compositions.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-04"
SEED, DRAWS = 20261227, 4999
ITEMS = {"Q14": {"gate": "Vision", "parts": [1, 2, 3, 4, 5], "balances": {"toward_customer": ([4, 5], [1, 2, 3]), "pitch_over_product": ([2], [1])}},
         "Q18": {"gate": "Case", "parts": [1, 2, 3, 4, 5], "balances": {"material_carries_case": ([1, 2, 3], [4, 5])}}}


def comp(counts, n):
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
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    rng = np.random.default_rng(SEED)
    groups = lc.groups39(coh)
    rows, allrows = [], []
    for it, spec in ITEMS.items():
        parts = spec["parts"]
        na = lc.base_n(gp, it, lc.ALL)
        ca = lc.counts(gp, it, lc.ALL, na, options=parts)
        pa = comp(ca, sum(ca))
        labs = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
        for k, o in enumerate(parts):
            allrows.append({"item": it, "option": o, "label": labs[labs.o == o].option_label.iloc[0], "count": ca[k], "share": round(pa[k], 4)})
        ball = {b: ilr(pa, *nd, parts) for b, nd in spec["balances"].items()}
        for g in groups:
            n = lc.base_n(gp, it, g)
            c = lc.counts(gp, it, g, n, options=parts)
            m = sum(c)
            p = comp(c, m)
            dist = adist(p, pa)
            sims = rng.multinomial(m, pa, size=DRAWS)
            ps = np.array([comp(s, m) for s in sims])
            dn = np.array([adist(q, pa) for q in ps])
            row = {"item": it, "gate": spec["gate"], "cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": m,
                   **{f"share_opt{o}": round(p[k], 4) for k, o in enumerate(parts)}, "aitchison": round(dist, 4),
                   "p_distance": round(float((1 + (dn >= dist - 1e-12).sum()) / (DRAWS + 1)), 5)}
            for b, nd in spec["balances"].items():
                v = ilr(p, *nd, parts)
                bn = np.array([ilr(q, *nd, parts) for q in ps])
                row[f"{b}"] = round(v, 4)
                row[f"{b}_all319"] = round(ball[b], 4)
                row[f"{b}_null_lo"] = round(float(np.quantile(bn, 0.025)), 4)
                row[f"{b}_null_hi"] = round(float(np.quantile(bn, 0.975)), 4)
                row[f"{b}_p"] = round(float(min(1.0, 2 * min((1 + (bn >= v).sum()) / (DRAWS + 1), (1 + (bn <= v).sum()) / (DRAWS + 1)))), 5)
            row["combo_id"] = f"DS01:{it}; IS04:{it}"
            rows.append(row)
    G = pd.DataFrame(rows)
    G["p_distance_bh"] = np.round(lc.bh(G.p_distance.values), 5)
    lc.write_csv(G, f"{OID}_groups.csv")
    Aall = pd.DataFrame(allrows)
    lc.write_csv(Aall, f"{OID}_all319.csv")

    def out(b, it, side):
        d = G[G["item"] == it]
        sel = d[d[f"{b}_p"] < 0.05]
        sel = sel[sel[b] > sel[f"{b}_all319"]] if side == "up" else sel[sel[b] < sel[f"{b}_all319"]]
        return "; ".join(f"{r.label} {getattr(r, b):+.2f}" for r in sel.sort_values(b, ascending=side != "up").itertuples()) or "none"
    q14, q18 = G[G["item"] == "Q14"], G[G["item"] == "Q18"]
    a14, a18 = Aall[Aall["item"] == "Q14"], Aall[Aall["item"] == "Q18"]
    lc.write_summary(OID, [
        ["all319_q14", "; ".join(f"opt{r.option} {r.share:.3f}" for r in a14.itertuples()), f"agenda composition; toward the customer {q14.toward_customer_all319.iloc[0]:+.3f}; pitch over product {q14.pitch_over_product_all319.iloc[0]:+.3f}"],
        ["all319_q18", "; ".join(f"opt{r.option} {r.share:.3f}" for r in a18.itertuples()), f"case composition (Other, DK left out); material carries the case {q18.material_carries_case_all319.iloc[0]:+.3f}"],
        ["cells", len(G), "39 groups × 2 items; Aitchison distance against the multinomial null"],
        ["distance_p05", int((G.p_distance < 0.05).sum()), f"expected by chance about {0.05 * len(G):.1f}; Q14 {int((q14.p_distance < 0.05).sum())}, Q18 {int((q18.p_distance < 0.05).sum())}"],
        ["distance_bh", int((G.p_distance_bh < 0.05).sum()), "; ".join(f"{r.item} {r.label} d {r.aitchison:.2f}" for r in G[G.p_distance_bh < 0.05].itertuples()) or "none"],
        ["toward_customer_up", out("toward_customer", "Q14", "up"), "groups whose agenda leans more toward the customer than all 319 (balance p < 0.05)"],
        ["toward_customer_down", out("toward_customer", "Q14", "down"), "groups whose agenda leans less toward the customer"],
        ["pitch_up", out("pitch_over_product", "Q14", "up"), "more keyword-pitch than product-dump"],
        ["pitch_down", out("pitch_over_product", "Q14", "down"), "more product-dump than keyword-pitch"],
        ["case_up", out("material_carries_case", "Q18", "up"), "material carries the case more than for all 319"],
        ["case_down", out("material_carries_case", "Q18", "down"), "material carries the case less"],
        ["level_balances", "; ".join(f"{r.label.split(' ·')[0]}: agenda {r.toward_customer:+.2f}" for r in q14[q14.dimension == 'D-LEVEL'].itertuples()) + " | " +
         "; ".join(f"{r.label.split(' ·')[0]}: case {r.material_carries_case:+.2f}" for r in q18[q18.dimension == 'D-LEVEL'].itertuples()), "combined level"],
        ["toward_customer_range", f"{q14.toward_customer.min():+.2f} to {q14.toward_customer.max():+.2f}", "across 39 groups (all 319 " + f"{q14.toward_customer_all319.iloc[0]:+.2f})"],
    ])

    # ---- visual: balances per group with the null band, two panels (agenda, case)
    lc.setup_plot()
    fig, axs = plt.subplots(1, 2, figsize=(16, 10.5), sharey=True)
    dims = list(dict.fromkeys(G.dimension))
    lab = q14.label.tolist()
    for ax, (it, b, title) in zip(axs, [("Q14", "toward_customer", "Vision · Q14 agenda: toward the customer's challenges (options 4–5) vs about the vendor (1–3)"),
                                         ("Q18", "material_carries_case", "Case · Q18 material: lets me quantify (options 1–3) vs we did it ourselves (4–5)")]):
        d = G[G["item"] == it].reset_index(drop=True)
        for y, r in d.iterrows():
            ax.plot([r[f"{b}_null_lo"], r[f"{b}_null_hi"]], [y, y], color=lc.GRID, lw=6, solid_capstyle="butt")
            sig = r[f"{b}_p"] < 0.05
            ax.scatter(r[b], y, marker="D" if sig else "o", s=46, facecolor=lc.C1 if sig else "white", edgecolor=lc.INK, lw=0.9, zorder=3)
        ax.axvline(d[f"{b}_all319"].iloc[0], color=lc.INK, lw=1, ls="--")
        ax.set_title(title, loc="left", fontsize=8.8)
        ax.set_xlabel("isometric log-ratio balance (0 = the two sides equal in geometric mean; dashed = all 319)", fontsize=8)
        prev = None
        for y, r in d.iterrows():
            if prev is not None and r.dimension != prev:
                ax.axhline(y - 0.5, color=lc.MUTED, lw=0.4, ls=":")
            prev = r.dimension
    axs[0].set_yticks(range(len(lab)))
    axs[0].set_yticklabels(lab, fontsize=7.4)
    axs[0].set_ylim(len(lab) - 0.5, -0.6)
    hd = [plt.Line2D([], [], color=lc.GRID, lw=6, label="95% of multinomial draws of the group's n from all 319"),
          plt.Line2D([], [], marker="D", ls="", markerfacecolor=lc.C1, markeredgecolor=lc.INK, label="outside the band (p < 0.05, before correction)"),
          plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.INK, label="inside")]
    fig.legend(handles=hd, loc="lower center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.035))
    fig.suptitle("The agenda and the case read whole: where does the weight sit for each kind of decision-maker — toward their challenges, and on material that carries the case?",
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.07, 1, 0.96))
    lc.footer(fig, f"{OID} · LM34 log-ratio analysis (Aitchison 1986; Egozcue et al. 2003), used again unchanged · DS01 / IS04 on Q14 and Q18 · five substantive options renormalised, "
              "zeros replaced multiplicatively (0.5/n) · balances fixed before results · multinomial null 4,999 draws · groups overlap; groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_compositions.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
