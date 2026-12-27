#!/usr/bin/env python3
"""L20261226-03 — LM34 (new) compositional data analysis (Aitchison log-ratios) of a three-part answer: for each quality of a meeting,
how do decision-makers split between 'not important', 'important, but not a differentiator' and 'important, and a differentiator' — which
qualities are table stakes and which set a vendor apart — and which kinds of decision-maker split differently from all 319?

Question (analytical; mirror). Q13 asks importance and differentiation in one answer. A vendor reads 'important' as 'what to lead with';
the answer itself separates what is expected (table stakes) from what sets a vendor apart. Mirror, inside one question with one scale and
one base (R01, R11): the importance side against the differentiation side of the same answer. The three shares of each item are a
composition (they sum to 1), so they are read in log-ratios (Aitchison 1986), not as separate shares.
Design (fixed before results): parts N (not important), I (important, not a differentiator), D (important and a differentiator), options
1–3 of Q13_1 … Q13_9; zeros replaced multiplicatively with delta = 0.5 / n (Martín-Fernández, Barceló-Vidal & Pawlowsky-Glahn 2003).
Isometric log-ratio balances (Egozcue, Pawlowsky-Glahn, Mateu-Figueras & Barceló-Vidal 2003): b_diff = sqrt(1/2) ln(D / I) — set apart
against expected, among those who call it important; b_imp = sqrt(2/3) ln(sqrt(I·D) / N) — important against not. Classes for all 319
(fixed before results): 'table stakes' when b_imp > 0 and the 95% interval of b_diff lies below 0; 'differentiator' when it lies above 0;
'split' otherwise. Intervals by parametric bootstrap (multinomial at the published base, 4,999 draws, seed 20261226).
Groups: the 39 groups of the 11 exclusive tabulated dimensions with n >= 25 (R05). Departure of each group from all 319 on each item: the
Aitchison distance between compositions; null = multinomial draws of the group's n from the all-319 composition (1,999 draws; same seed
stream), one-sided p; BH across all 351 group × item cells. Direction read from b_diff (more or less often 'a differentiator').
Rules: one item's own three parts per composition (R01, R03: options of one rating row add to 100%); groups, not people (R07); groups
overlap across dimensions, so cells are not independent and only BH within the whole set is reported. Each group is part of the 319, so
the multinomial null (no finite-population correction) is conservative: fewer departures than 5% is expected even with no structure. No respondent is given a role
level or stakeholder type. The study date is not used.
Writes outputs/L20261226-03_items.csv, _groups.csv, _compositions.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L03_lm34_table_stakes_or_differentiator_compositions.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261226-03"
SEED = 20261226
ITEMS = [f"Q13_{i}" for i in range(1, 10)]
SHORTLAB = {"Q13_1": "a conversation, not a PowerPoint", "Q13_2": "well structured and to the point", "Q13_3": "addresses my business problems, not only their product",
            "Q13_4": "new knowledge about my industry or business", "Q13_5": "teaches me a new way of approaching my problems", "Q13_6": "insights outside the scope of their products",
            "Q13_7": "what I was looking for at that point in time", "Q13_8": "changes my mind or teaches me", "Q13_9": "a new or better way to approach my problem"}


def comp(k, n):
    """Counts -> composition with multiplicative zero replacement (delta = 0.5 / n)."""
    x = np.asarray(k, float) / n
    z = x == 0
    if z.any():
        d = 0.5 / n
        x = np.where(z, d, x * (1 - d * z.sum()))
    return x / x.sum()


def balances(x):
    x = np.asarray(x, float)
    n_, i_, d_ = x[..., 0], x[..., 1], x[..., 2]
    return math.sqrt(0.5) * np.log(d_ / i_), math.sqrt(2 / 3) * np.log(np.sqrt(i_ * d_) / n_)


def clr(x):
    lx = np.log(x)
    return lx - lx.mean(axis=-1, keepdims=True)


def aitchison(x, y):
    return np.sqrt(((clr(x) - clr(y)) ** 2).sum(axis=-1))


def counts(gp, it, c):
    n = lc.base_n(gp, it, c)
    return [int(round(lc.top_share(gp, it, c, [o]) * n)) for o in (1, 2, 3)], n


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    rng = np.random.default_rng(SEED)
    groups = lc.groups39(coh)
    items = []
    allc = {}
    for it in ITEMS:
        k, n = counts(gp, it, lc.ALL)
        x = comp(k, n)
        allc[it] = (x, n)
        draws = rng.multinomial(n, np.asarray(k) / n, size=4999)
        X = np.array([comp(d, n) for d in draws])
        bd, bi = balances(X)
        b_d, b_i = balances(x)
        lo, hi = np.quantile(bd, [0.025, 0.975])
        cls = "table stakes" if (b_i > 0 and hi < 0) else ("differentiator" if (b_i > 0 and lo > 0) else "split")
        items.append({"item": it, "label_VERBATIM": lc.item_text(it), "n": n, "share_not_important": round(x[0], 4), "share_important_not_differentiator": round(x[1], 4),
                      "share_differentiator": round(x[2], 4), "b_diff": round(float(b_d), 4), "b_diff_lo": round(float(lo), 4), "b_diff_hi": round(float(hi), 4),
                      "b_imp": round(float(b_i), 4), "b_imp_lo": round(float(np.quantile(bi, 0.025)), 4), "b_imp_hi": round(float(np.quantile(bi, 0.975)), 4),
                      "class_INFERRED": cls, "combo_id": f"DS01:{it}"})
    I = pd.DataFrame(items)
    lc.write_csv(I, f"{OID}_items.csv")
    rows = []
    for g in groups:
        for it in ITEMS:
            k, n = counts(gp, it, g)
            x = comp(k, n)
            xa, _ = allc[it]
            d = float(aitchison(x, xa))
            draws = rng.multinomial(n, xa, size=1999)
            null = aitchison(np.array([comp(dd, n) for dd in draws]), xa)
            p = float((1 + (null >= d - 1e-12).sum()) / (1999 + 1))
            bd, bi = balances(x)
            bda, bia = balances(xa)
            rows.append({"cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "item": it,
                         "share_not_important": round(x[0], 4), "share_important_not_differentiator": round(x[1], 4), "share_differentiator": round(x[2], 4),
                         "b_diff": round(float(bd), 4), "b_diff_minus_all": round(float(bd - bda), 4), "b_imp_minus_all": round(float(bi - bia), 4),
                         "aitchison_distance": round(d, 4), "null_mean": round(float(null.mean()), 4), "p": round(p, 5), "combo_id": f"IS04:{it}"})
    G = pd.DataFrame(rows)
    G["p_bh"] = np.round(lc.bh(G.p.values), 5)
    G["direction"] = np.where(G.b_diff_minus_all > 0, "more often a differentiator", "less often a differentiator")
    lc.write_csv(G, f"{OID}_groups.csv")
    sig = G[G.p_bh < 0.05]
    raw = G[G.p < 0.05]
    by_item = G.groupby("item").apply(lambda d: int((d.p < 0.05).sum()), include_groups=False)
    by_dim = raw.groupby("dimension").size().sort_values(ascending=False)
    lv = G[G.dimension == "D-LEVEL"]
    lc.write_summary(OID, [
        ["classes", "; ".join(f"{r.item} {r.class_INFERRED}" for r in I.itertuples()), "all 319; table stakes = important and the 95% interval of ln(D/I) below 0"],
        ["table_stakes", int((I.class_INFERRED == "table stakes").sum()), "; ".join(f"{r.item} D {r.share_differentiator:.2f} / I {r.share_important_not_differentiator:.2f}" for r in I[I.class_INFERRED == 'table stakes'].itertuples()) or "none"],
        ["differentiators", int((I.class_INFERRED == "differentiator").sum()), "; ".join(f"{r.item} D {r.share_differentiator:.2f} / I {r.share_important_not_differentiator:.2f}" for r in I[I.class_INFERRED == 'differentiator'].itertuples()) or "none"],
        ["split", int((I.class_INFERRED == "split").sum()), "; ".join(f"{r.item} D {r.share_differentiator:.2f} / I {r.share_important_not_differentiator:.2f}" for r in I[I.class_INFERRED == 'split'].itertuples()) or "none"],
        ["order_b_diff", "; ".join(f"{r.item} {r.b_diff:+.2f}" for r in I.sort_values("b_diff", ascending=False).itertuples()), "differentiation balance sqrt(1/2) ln(D/I), all 319"],
        ["not_important_max", f"{I.share_not_important.max():.3f}", f"{I.loc[I.share_not_important.idxmax(), 'item']} (highest share 'Not important')"],
        ["cells", len(G), f"{len(groups)} groups × {len(ITEMS)} items"],
        ["cells_p_below_05", len(raw), f"expected by chance about {0.05 * len(G):.0f}; by item: " + "; ".join(f"{k} {v}" for k, v in by_item.items())],
        ["cells_beyond_bh", len(sig), "; ".join(f"{r.label} {r.item} ({r.direction}, D {r.share_differentiator:.2f})" for r in sig.itertuples()) or "none"],
        ["raw_by_dimension", "; ".join(f"{lc.DIM_TAG.get(k, k)} {v}" for k, v in by_dim.items()) or "none", "cells with p < 0.05 by dimension (before correction)"],
        ["level_b_diff_q13_3", "; ".join(f"{r.label.split(' ·')[0]} {r.share_differentiator:.2f} (p {r.p:.3f})" for r in lv[lv.item == 'Q13_3'].itertuples()), "share 'a differentiator', combined level, Q13_3"],
    ])

    # ---- visual: (left) ternary diagram of the nine items, all 319, with bootstrap 95% clouds' hulls as error bars on b_diff; (right) groups × items departure glyphs
    lc.setup_plot()
    fig = plt.figure(figsize=(17, 9.2))
    ax = fig.add_axes([0.03, 0.12, 0.40, 0.76])
    bx = fig.add_axes([0.56, 0.12, 0.42, 0.76])

    def tern(x):
        n_, i_, d_ = x
        return d_ + i_ / 2, i_ * math.sqrt(3) / 2   # corners: N (0,0), D (1,0), I (0.5, 0.866)
    tri = np.array([[0, 0], [1, 0], [0.5, math.sqrt(3) / 2], [0, 0]])
    ax.plot(tri[:, 0], tri[:, 1], color=lc.INK, lw=0.8)
    for t in (0.2, 0.4, 0.6, 0.8):   # grid lines of constant D share
        a, b = tern((1 - t, 0, t)), tern((0, 1 - t, t))
        ax.plot([a[0], b[0]], [a[1], b[1]], color=lc.GRID, lw=0.6, ls=":")
        ax.text(a[0], a[1] - 0.025, f"{t:.1f}", ha="center", fontsize=7, color=lc.MUTED)
    # line D = I (equal split among those who call it important)
    p0, p1 = tern((1, 0, 0)), tern((0, 0.5, 0.5))
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=lc.INK, lw=0.8, ls="--")
    ax.text(p1[0] + 0.01, p1[1], "D = I", fontsize=8)
    ax.text(-0.02, -0.04, "Not important", ha="left", fontsize=8.5)
    ax.text(1.02, -0.04, "Important, and a differentiator", ha="right", fontsize=8.5)
    ax.text(0.5, math.sqrt(3) / 2 + 0.02, "Important, but not a differentiator", ha="center", fontsize=8.5)
    mk = {"table stakes": ("s", "white"), "differentiator": ("D", lc.C2), "split": ("o", lc.C6)}
    for r in I.itertuples():
        x, y = tern((r.share_not_important, r.share_important_not_differentiator, r.share_differentiator))
        m, fc = mk[r.class_INFERRED]
        ax.scatter(x, y, marker=m, s=70, facecolor=fc, edgecolor=lc.INK, lw=0.9, zorder=3)
        ax.text(x + 0.012, y + 0.008, f"{r.item[4:]}", fontsize=8, fontweight="bold")
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.08, 0.95)
    ax.set_aspect("equal")
    ax.axis("off")
    hd = [plt.Line2D([], [], marker=mk[k][0], ls="", markerfacecolor=mk[k][1], markeredgecolor=lc.INK, label=k) for k in mk]
    ax.legend(handles=hd, fontsize=8, frameon=False, loc="upper left", title="class (all 319; INFERRED)", title_fontsize=8)
    ax.set_title("All 319: where each quality of a meeting sits among the three answers (item numbers Q13_n)", loc="left", fontsize=9.5)
    key = "  ".join(f"{it[4:]} {SHORTLAB[it]}" for it in ITEMS[:5]) + "\n" + "  ".join(f"{it[4:]} {SHORTLAB[it]}" for it in ITEMS[5:])
    fig.text(0.03, 0.085, key, fontsize=7.2)
    # right: glyph grid
    dims = list(dict.fromkeys(G.dimension))
    gl = list(dict.fromkeys(G.cohort))
    for yi, g in enumerate(gl):
        for xi, it in enumerate(ITEMS):
            r = G[(G.cohort == g) & (G.item == it)].iloc[0]
            if r.p_bh < 0.05:
                ch = "▲" if r.b_diff_minus_all > 0 else "▼"
                bx.text(xi, yi, ch, ha="center", va="center", fontsize=10, color=lc.C2 if r.b_diff_minus_all > 0 else lc.C1, fontweight="bold")
            elif r.p < 0.05:
                ch = "△" if r.b_diff_minus_all > 0 else "▽"
                bx.text(xi, yi, ch, ha="center", va="center", fontsize=9, color=lc.INK)
            else:
                bx.text(xi, yi, "·", ha="center", va="center", fontsize=8, color=lc.MUTED)
    lab = G.drop_duplicates("cohort").set_index("cohort")
    bx.set_yticks(range(len(gl)))
    bx.set_yticklabels([f"{lab.loc[g, 'label']} ({lab.loc[g, 'n']})" for g in gl], fontsize=6.8)
    bx.set_xticks(range(len(ITEMS)))
    bx.set_xticklabels([it for it in ITEMS], fontsize=8, rotation=0)
    bx.xaxis.tick_top()
    bx.set_xlim(-0.6, len(ITEMS) - 0.4)
    bx.set_ylim(len(gl) - 0.5, -0.6)
    for sp in bx.spines.values():
        sp.set_visible(False)
    bx.tick_params(length=0)
    prev = None
    for yi, g in enumerate(gl):
        d = lab.loc[g, "dimension"]
        if prev is not None and d != prev:
            bx.axhline(yi - 0.5, color=lc.GRID, lw=0.6)
        prev = d
    bx.set_title(f"39 groups against all 319, composition by composition: {len(raw)} cells with p < 0.05 (about {0.05 * len(G):.0f} by chance), {len(sig)} beyond BH",
                 loc="left", fontsize=9.5, pad=22)
    fig.text(0.56, 0.085, "▲ / ▼ beyond BH: more / less often 'a differentiator' than all 319   △ / ▽ p < 0.05 before correction   · no departure shown", fontsize=7.6)
    fig.suptitle("Table stakes or what sets a vendor apart? The three-part answer read as one composition", x=0.01, ha="left", fontsize=12)
    lc.footer(fig, f"{OID} · LM34 compositional data analysis (Aitchison 1986; ilr balances, Egozcue et al. 2003; zero replacement, Martín-Fernández et al. 2003) — method candidate, "
              "new today · Aitchison distance against multinomial draws from all 319 (1,999), BH across 351 cells · classes fixed before results (INFERRED) · counts reconstructed "
              "from rounded shares · groups overlap across dimensions · groups, not people (R07)", y=0.03)
    lc.save(fig, f"{OID}_compositions.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
