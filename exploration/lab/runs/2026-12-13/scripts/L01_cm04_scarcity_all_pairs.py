#!/usr/bin/env python3
"""L20261213-01 — CM04 Correlation of two measures across groups, on every pair of Q8 (how often salespeople arrive prepared, Agree)
and Q13 (what sets a meeting apart, Vision): is 'what is common stops setting a vendor apart' (PT35) specific to the pair it was seen
on (Q8_3 × Q13_3), does it recur on other concept-matched pairs, or is it a general tilt between the two questions?

Lead from 2026-12-12 (report, 'Where to look next'): PT35 on a second pair.
Method: CM04 (method_register.csv; Spearman 1904; Robinson 1950). Engine combinations: all 63 CM04:Q8_i__topbox+Q13_j__differentiator
(i = 1..7, j = 1..9) are in valid.csv (checked by run_all.py).
Concept-matched pairs (authored before results, INFERRED): Q8_3 × Q13_3 (business; the pair PT35 rests on), Q8_5 × Q13_3 (issues →
business problems), Q8_2 × Q13_4 (industry → new knowledge of my industry), Q8_6 × Q13_7 (prepared for my questions → the information I
was looking for). Q8_1 (their own company and products) is the contrast row.
Units: the 39 published groups (n >= 25, 11 non-overlapping dimensions). The p-values come from one restricted permutation shared by all
pairs (groups relabelled within their own dimension; 9,999 seeded draws; Anderson & ter Braak 2003); BH over the 63 pairs.
Rules: R07 groups, not people; R01/R11 Q8 and Q13 each on its own axis — correlated across groups, never subtracted.
Writes outputs/L20261213-01_pairs.csv, _heatmap.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

OID = "L20261213-01"
PERMS = 9999
Q8 = [f"Q8_{i}" for i in range(1, 8)]
Q13 = [f"Q13_{j}" for j in range(1, 10)]
MATCHED = {("Q8_3", "Q13_3"): "seen 2026-12-12", ("Q8_5", "Q13_3"): "new", ("Q8_2", "Q13_4"): "new", ("Q8_6", "Q13_7"): "new"}


def share(gp, item, cohort, opt):
    q = gp[(gp["item"] == item) & (gp.cohort == cohort) & (gp.o == opt)]
    return float(q.share_f.iloc[0]) if len(q) else 0.0


def zrank(v):
    r = rankdata(v)
    r = r - r.mean()
    return r / np.sqrt((r ** 2).sum())


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    X = np.array([[share(gp, a, g, 4.0) for a in Q8] for g in groups])      # 'Frequently'
    Y = np.array([[share(gp, b, g, 3.0) for b in Q13] for g in groups])     # 'Important, and a differentiator'
    RX = np.column_stack([zrank(X[:, i]) for i in range(len(Q8))])
    RY = np.column_stack([zrank(Y[:, j]) for j in range(len(Q13))])
    rho = RX.T @ RY                                                       # Spearman = Pearson of ranks
    rng = np.random.default_rng(20261213)
    ge = np.zeros_like(rho)
    le = np.zeros_like(rho)
    nulls = np.empty((PERMS,) + rho.shape)
    for t in range(PERMS):
        idx = np.arange(len(groups))
        for bl in blocks:
            idx[bl] = bl[rng.permutation(len(bl))]
        nr = RX.T @ RY[idx]
        nulls[t] = nr
        ge += np.abs(nr) >= np.abs(rho) - 1e-12
        le += nr <= rho + 1e-12
    p_two = (ge + 1) / (PERMS + 1)
    p_neg = (le + 1) / (PERMS + 1)
    padj = lc.bh(p_two.ravel()).reshape(p_two.shape)
    lo, hi = np.quantile(nulls, 0.025, axis=0), np.quantile(nulls, 0.975, axis=0)
    rows = []
    for i, a in enumerate(Q8):
        for j, b in enumerate(Q13):
            rows.append({"combo_id": f"CM04:{a}__topbox+{b}__differentiator", "q8_item": a, "q8_label": lc.item_text(a), "q13_item": b, "q13_label": lc.item_text(b),
                         "concept_matched_INFERRED": MATCHED.get((a, b), ""), "spearman": round(float(rho[i, j]), 4),
                         "null_lo": round(float(lo[i, j]), 4), "null_hi": round(float(hi[i, j]), 4), "p_two": round(float(p_two[i, j]), 4),
                         "p_negative": round(float(p_neg[i, j]), 4), "p_bh": round(float(padj[i, j]), 4), "holds_after_bh": bool(padj[i, j] < 0.05),
                         "groups": len(groups)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_pairs.csv")
    m = D[D.concept_matched_INFERRED != ""]
    new = D[D.concept_matched_INFERRED == "new"]
    un = D[(D.concept_matched_INFERRED == "") & (D.q8_item != "Q8_1")]
    q81 = D[D.q8_item == "Q8_1"]
    # matched vs unmatched: is the matched mean lower than the unmatched mean beyond the restricted null?
    mi = [(Q8.index(a), Q13.index(b)) for a, b in MATCHED]
    ui = [(Q8.index(r.q8_item), Q13.index(r.q13_item)) for r in un.itertuples()]
    obs_gap = float(np.mean([rho[i, j] for i, j in mi]) - np.mean([rho[i, j] for i, j in ui]))
    null_gap = np.array([np.mean([nulls[t, i, j] for i, j in mi]) - np.mean([nulls[t, i, j] for i, j in ui]) for t in range(PERMS)])
    p_gap = float((np.sum(null_gap <= obs_gap + 1e-12) + 1) / (PERMS + 1))
    hold = D[D.holds_after_bh]
    lc.write_summary(OID, [
        ["pairs", len(D), "7 Q8 items × 9 Q13 items; 39 groups; one restricted permutation shared by all pairs"],
        ["negative_pairs", f"{int((D.spearman < 0).sum())} of {len(D)}", "pairs whose Spearman across groups is below zero"],
        ["holding_after_bh", len(hold), "; ".join(f"{r.q8_item} × {r.q13_item} {r.spearman:+.3f} (BH p {r.p_bh:.4f})" for r in hold.itertuples()) or "none"],
        ["matched_pairs", "; ".join(f"{r.q8_item} × {r.q13_item} {r.spearman:+.3f} (p {r.p_two:.4f}; one-sided negative {r.p_negative:.4f}; BH {r.p_bh:.4f})" for r in m.itertuples()),
         "concept-matched pairs (INFERRED, authored before results)"],
        ["new_matched_negative", f"{int((new.spearman < 0).sum())} of {len(new)}", "the three matched pairs not seen before"],
        ["new_matched_p_negative_below_05", f"{int((new.p_negative < 0.05).sum())} of {len(new)}", "one-sided (negative) restricted permutation p < 0.05, uncorrected"],
        ["mean_rho_matched", round(float(m.spearman.mean()), 4), f"unmatched (Q8_2–Q8_7 rows) mean {un.spearman.mean():.4f}; Q8_1 row mean {q81.spearman.mean():.4f}"],
        ["matched_minus_unmatched", round(obs_gap, 4), f"restricted-permutation one-sided p (matched lower) {p_gap:.4f}"],
        ["q8_1_row", "; ".join(f"{r.q13_item} {r.spearman:+.2f}" for r in q81.itertuples()), "the contrast row: their own company and products"],
        ["q13_3_column", "; ".join(f"{r.q8_item} {r.spearman:+.3f} (p {r.p_two:.4f})" for r in D[D.q13_item == "Q13_3"].itertuples()),
         "every Q8 item against Q13_3 'addresses … my business problems' (differentiator)"],
        ["q13_3_column_negative", f"{int((D[(D.q13_item == 'Q13_3') & (D.q8_item != 'Q8_1')].spearman < 0).sum())} of 6", "Q8_2–Q8_7 (preparation on the customer) against Q13_3"],
        ["row_means", "; ".join(f"{a} {D[D.q8_item == a].spearman.mean():+.3f}" for a in Q8), "mean Spearman of each Q8 item across the nine Q13 items"],
        ["most_negative", "; ".join(f"{r.q8_item} × {r.q13_item} {r.spearman:+.3f}" for r in D.nsmallest(4, "spearman").itertuples()), ""],
        ["most_positive", "; ".join(f"{r.q8_item} × {r.q13_item} {r.spearman:+.3f}" for r in D.nlargest(4, "spearman").itertuples()), ""],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13.5, 7.2))
    from matplotlib.colors import TwoSlopeNorm
    norm = TwoSlopeNorm(vmin=-0.8, vcenter=0, vmax=0.8)
    im = ax.imshow(rho, cmap="RdBu_r", norm=norm, aspect="auto")
    for i, a in enumerate(Q8):
        for j, b in enumerate(Q13):
            r = D[(D.q8_item == a) & (D.q13_item == b)].iloc[0]
            txt = f"{r.spearman:+.2f}" + ("*" if r.holds_after_bh else "")
            ax.text(j, i, txt, ha="center", va="center", fontsize=8.5, color="white" if abs(r.spearman) > 0.5 else lc.INK,
                    fontweight="bold" if r.concept_matched_INFERRED else "normal")
            if r.concept_matched_INFERRED:
                ax.add_patch(plt.Rectangle((j - 0.48, i - 0.46), 0.96, 0.92, fill=False, ec=lc.INK, lw=2.2, ls="-" if r.concept_matched_INFERRED == "new" else "--"))
    ax.set_xticks(range(len(Q13)))
    import textwrap
    ax.set_xticklabels([f"{b}\n" + "\n".join(textwrap.wrap(lc.short(lc.item_text(b), 44), 15)) for b in Q13], fontsize=7, rotation=0)
    ax.set_yticks(range(len(Q8)))
    ax.set_yticklabels([f"{a} {lc.short(lc.item_text(a), 40)}" for a in Q8], fontsize=8)
    ax.xaxis.tick_top()
    cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.01)
    cb.set_label("Spearman across 39 groups (blue = negative)")
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    ax.set_title(f"Q8 'Frequently' (rows, Agree) × Q13 'differentiator' (columns, Vision), across 39 groups: {s['negative_pairs']} pairs negative; "
                 f"{s['holding_after_bh']} hold after BH;\nmatched pairs (boxed) mean {s['mean_rho_matched']} vs unmatched — gap {s['matched_minus_unmatched']}",
                 loc="left", fontsize=10, pad=58)
    lc.footer(fig, f"{OID} · CM04 across 39 groups (ecological, R07) · each question its own axis, never subtracted (R01) · boxes: concept-matched pairs "
              f"(INFERRED; dashed = seen 2026-12-12, solid = new); bold = matched; * = holds after BH over 63 · null: groups relabelled within dimension, "
              f"{PERMS} draws · data: outputs/{OID}_pairs.csv")
    lc.save(fig, f"{OID}_heatmap.svg")


if __name__ == "__main__":
    main()
