#!/usr/bin/env python3
"""L20261230-04 — LM39 van der Eijk's agreement A (NEW method candidate, exploration/lab/method_candidates.csv): along the gates Baseline → Case,
is there a typical customer on each ordered answer — one place most decision-makers stand — or is the answer spread flat, or split into two camps?

Why this vantage (identity → inversion): a vendor reads a rating question by its mean or its 'favourable' share and builds one message for the
customer that number describes (lexicon L02 messaging; L03 value proposition). A mean is the same whether everyone stands in the middle, people
spread evenly, or two camps stand at the ends. Van der Eijk's A tells those apart from the shape of the distribution alone, without a respondent
file (R04): +1 everyone in one category, 0 uniform, −1 two equal camps at the extremes. Tastle–Wierman consensus (LM11, 2026-12-09) measures
distance from the mean; A measures unimodality, so it separates a flat spread from two camps.
Method: van der Eijk (2001), Quality & Quantity 35(3), 325–341 — layer decomposition of the frequency vector; per layer A = U(1 − (S−1)/(K−1)),
U from the counts of unimodal (110, 011) and bimodal (101) triples; A = layer-weighted mean (lab_common.vdeijk_A, added today, checked on the
four reference shapes: one category 1, uniform 0, two extremes −1).
Design (stated before results): every ordered one-answer or grid item Baseline → Case with a DS01 combination in valid.csv — Q2; Q3_1 … Q3_6,
Q4_1 … Q4_4, Q5; Q8_1 … Q8_7, Q9, Q10; Q12_1 … Q12_9, Q13_1 … Q13_9, Q14, Q16, Q17; Q18, Q19_1, 2, 3, 5, 6 (gate from the data register);
substantive options only, renormalised (lab_common.substantive). All 319: A with a multinomial bootstrap 95% interval (1,999 draws, seed
20261230). Each of the 39 groups n >= 25: A and a two-sided p against 999 draws of the group's n from the all-319 distribution; BH across every
group × item cell. Counts round(share × base).
Predictions fixed before results: P1: no item is split into two camps for all 319 (A < 0 in none). P2 (PT02, groups differ mainly at Access):
the Access gate has the lowest median A of the five gates. P3 (PT62, segments answer alike): fewer than 5% of group × item cells depart from the
all-319 A beyond BH.
Rules: one item at a time, never a difference between items (R01); groups n >= 25 (R05); groups overlap across dimensions, so only BH across the
whole set is reported; groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261230-04_items.csv, _cells.csv, _gates.csv, _agreement.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L04_lm39_is_there_a_typical_customer.py
"""
import sys
from functools import lru_cache
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-04"
SEED, BOOT, NULL = 20261230, 1999, 999
ITEMS = (["Q2"] + [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + ["Q5"] + [f"Q8_{i}" for i in range(1, 8)] + ["Q9", "Q10"]
         + [f"Q12_{i}" for i in range(1, 10)] + [f"Q13_{i}" for i in range(1, 10)] + ["Q14", "Q16", "Q17", "Q18"] + [f"Q19_{i}" for i in (1, 2, 3, 5, 6)])
GATES = ["Baseline", "Access", "Agree", "Vision", "Case"]


@lru_cache(maxsize=None)
def layer_A(pat):
    """A of one binary pattern (tuple), as in lab_common.vdeijk_A; cached so that the null draws are fast."""
    K = len(pat)
    S = sum(pat)
    tu = tdu = 0
    for i, j, k in combinations(range(K), 3):
        t = (pat[i], pat[j], pat[k])
        if t in ((1, 1, 0), (0, 1, 1)):
            tu += 1
        elif t == (1, 0, 1):
            tdu += 1
    U = 1.0 if tu + tdu == 0 else ((K - 2) * tu - (K - 1) * tdu) / ((K - 2) * (tu + tdu))
    return U * (1 - (S - 1) / (K - 1))


def A_fast(x):
    x = np.asarray(x, float).copy()
    tot, acc = 0.0, 0.0
    while True:
        nz = x > 1e-12
        if not nz.any():
            break
        m = float(x[nz].min())
        acc += m * layer_A(tuple(int(v) for v in nz))
        tot += m
        x[nz] -= m
    return acc / tot if tot else float("nan")


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    rng = np.random.default_rng(SEED)
    groups = lc.groups39(coh)
    # check the fast version against the reference implementation on the four reference shapes
    for f in ([0, 0, 1, 0, 0], [1, 1, 1, 1, 1], [1, 0, 0, 0, 1], [1, 2, 3, 2, 1]):
        assert abs(A_fast(f) - lc.vdeijk_A(f)[0]) < 1e-12
    irows, crows = [], []
    for it in ITEMS:
        assert f"DS01:{it}" in valid, it
        gate = reg.loc[it, "gate"]
        n = lc.base_n(gp, it, lc.ALL)
        s, labs = lc.substantive(gp, it, lc.ALL)
        cnt = np.array([int(round(v * n)) for v in s])
        N = int(cnt.sum())
        p = cnt / N
        a = A_fast(cnt)
        bs = np.array([A_fast(d) for d in rng.multinomial(N, p, size=BOOT)])
        K = len(cnt)
        ga = []
        for g in groups:
            ng = lc.base_n(gp, it, g)
            sg, _ = lc.substantive(gp, it, g)
            cg = np.array([int(round(v * ng)) for v in sg])
            m = int(cg.sum())
            if m < lc.MIN_N:
                continue
            ag = A_fast(cg)
            nul = np.array([A_fast(d) for d in rng.multinomial(m, p, size=NULL)])
            pv = float(min(1.0, 2 * min((1 + (nul >= ag - 1e-12).sum()) / (NULL + 1), (1 + (nul <= ag + 1e-12).sum()) / (NULL + 1))))
            ga.append(ag)
            crows.append({"item": it, "gate": gate, "cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": m, "A": round(ag, 4),
                          "A_all319": round(a, 4), "null_lo": round(float(np.quantile(nul, 0.025)), 4), "null_hi": round(float(np.quantile(nul, 0.975)), 4),
                          "p": round(pv, 5), "combo_id": f"DS01:{it}"})
        modal = int(np.argmax(p))
        irows.append({"item": it, "gate": gate, "text": lc.short(lc.item_text(it, qm), 70), "K": K, "n": N, "A": round(a, 4),
                      "ci_lo": round(float(np.quantile(bs, 0.025)), 4), "ci_hi": round(float(np.quantile(bs, 0.975)), 4),
                      "modal_option": lc.short(labs[modal], 40), "modal_share": round(float(p[modal]), 4),
                      "shares": " | ".join(f"{v:.3f}" for v in p), "groups_min_A": round(min(ga), 4), "groups_max_A": round(max(ga), 4), "combo_id": f"DS01:{it}"})
    I = pd.DataFrame(irows)
    C = pd.DataFrame(crows)
    C["p_bh"] = np.round(lc.bh(C.p.values), 5)
    C["side"] = np.where(C.p_bh < 0.05, np.where(C.A > C.A_all319, "more agreement", "less agreement"), "")
    dep = C[C.p_bh < 0.05].groupby("item").size()
    I["groups_departing_bh"] = I["item"].map(dep).fillna(0).astype(int)
    lc.write_csv(I, f"{OID}_items.csv")
    lc.write_csv(C, f"{OID}_cells.csv")
    G = I.groupby("gate").agg(items=("item", "size"), median_A=("A", "median"), min_A=("A", "min"), max_A=("A", "max")).reindex(GATES).reset_index()
    G["median_A"] = G.median_A.round(4)
    G["lowest_item"] = [I[I.gate == g].sort_values("A").iloc[0]["item"] for g in GATES]
    lc.write_csv(G, f"{OID}_gates.csv")
    low_gate = G.sort_values("median_A").iloc[0].gate
    share_dep = (C.p_bh < 0.05).mean()
    p1 = "held" if (I.A < 0).sum() == 0 else "not held"
    p2 = "held" if low_gate == "Access" else "not held"
    p3 = "held" if share_dep < 0.05 else "not held"
    lo = I.sort_values("A").head(6)
    hi = I.sort_values("A", ascending=False).head(4)
    dd = C[C.p_bh < 0.05]
    lc.write_summary(OID, [
        ["items", len(I), "ordered one-answer and grid items Baseline → Case with a DS01 combination; substantive options only"],
        ["A_range", f"{I.A.min():+.3f} to {I.A.max():+.3f}", f"all 319; median {I.A.median():+.3f}; items below 0.5: {int((I.A < 0.5).sum())}; below 0.25: {int((I.A < 0.25).sum())}; below 0: {int((I.A < 0).sum())}"],
        ["by_gate", "; ".join(f"{r.gate} {r.median_A:+.3f} (n {r.items})" for r in G.itertuples()), "median A per gate, all 319"],
        ["lowest", "; ".join(f"{r.item} {r.A:+.3f} [{r.ci_lo:+.2f}, {r.ci_hi:+.2f}] modal '{r.modal_option}' {r.modal_share:.2f}" for r in lo.itertuples()), "least agreement: no typical customer"],
        ["highest", "; ".join(f"{r.item} {r.A:+.3f} modal '{r.modal_option}' {r.modal_share:.2f}" for r in hi.itertuples()), "most agreement"],
        ["p1_no_two_camps", p1, f"P1: items with A < 0 for all 319: {int((I.A < 0).sum())}"],
        ["p2_access_lowest", p2, f"P2 (PT02): gate with the lowest median A: {low_gate}"],
        ["p3_alike", p3, f"P3 (PT62): {int((C.p_bh < 0.05).sum())} of {len(C)} group × item cells depart beyond BH ({share_dep:.3f}); before correction {int((C.p < 0.05).sum())} (chance about {0.05 * len(C):.0f})"],
        ["departing_cells", "; ".join(f"{r.label} {r.item} {r.A:+.2f} vs {r.A_all319:+.2f}" for r in dd.sort_values(["item", "label"]).itertuples()) or "none", "group × item cells beyond BH"],
        ["departing_by_dimension", "; ".join(f"{lc.DIM_TAG.get(k, k)} {v}" for k, v in dd.dimension.value_counts().sort_index().items()) or "none", "cells beyond BH by dimension"],
    ])

    # ---- visual: A per item (all 319) with bootstrap interval, group range as a grey bar; gates separated; reference lines at 1, 0.5, 0
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(14, 12.5))
    y = 0
    yt, yl, ys = [], [], []
    mk = {"Baseline": "o", "Access": "s", "Agree": "D", "Vision": "^", "Case": "v"}
    for g in GATES:
        sub = I[I.gate == g]
        for r in sub.itertuples():
            ax.plot([r.groups_min_A, r.groups_max_A], [y, y], color=lc.GRID, lw=7, solid_capstyle="butt", zorder=1)
            ax.plot([r.ci_lo, r.ci_hi], [y, y], color=lc.INK, lw=1.2, zorder=2)
            ax.scatter(r.A, y, marker=mk[g], s=46, color=lc.C1 if r.A >= 0.25 else lc.C2, edgecolor=lc.INK, lw=0.6, zorder=3)
            ax.text(1.03, y, f"{r.A:+.2f} · modal {r.modal_share:.2f}" + (f" · {r.groups_departing_bh} grp ≠" if r.groups_departing_bh else ""), va="center", fontsize=6.8)
            yt.append(y)
            yl.append(f"{r.item} · {lc.short(r.text, 46)}")
            y += 1
        ys.append((y - len(sub) - 0.5, y - 0.5, g))
        y += 0.8
    for a0, a1, g in ys:
        ax.axhline(a1 + 0.4, color=lc.INK, lw=0.5, ls=":")
        ax.text(1.27, (a0 + a1) / 2, g.upper(), rotation=270, va="center", ha="center", fontsize=9, fontweight="bold")
    for v, t in ((0, "uniform (0)"), (0.5, "0.5"), (1, "one category (1)")):
        ax.axvline(v, color=lc.MUTED, lw=0.6, ls="--")
        ax.text(v, -1.2, t, ha="center", fontsize=7, color=lc.MUTED)
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=6.8)
    ax.set_ylim(y - 0.3, -1.8)
    ax.set_xlim(-0.45, 1.3)
    ax.set_xlabel("van der Eijk's agreement A (all 319): +1 = everyone in one category · 0 = spread evenly · −1 = two equal camps at the ends\n"
                  "marker = all 319 (orange below 0.25); black line = bootstrap 95%; grey bar = range across the 39 groups; right: A, modal share, groups departing beyond BH", fontsize=8)
    ax.set_title("Is there a typical customer? Agreement of decision-makers' answers, question by question, along the gates", loc="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.footer(fig, f"{OID} · LM39 van der Eijk's agreement A (van der Eijk 2001) — new method candidate · substantive options only · bootstrap 1,999 and group null 999 draws, "
              "seed 20261230 · BH across every group × item cell · counts round(share × base) · markers by gate and colour by band, never colour alone · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_agreement.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
