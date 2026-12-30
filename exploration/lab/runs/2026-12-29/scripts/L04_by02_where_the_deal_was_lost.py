#!/usr/bin/env python3
"""L20261229-04 — BY02 probability that one group's share exceeds another's, at the Case gate, read by inversion of the vendor's loss codes:
a vendor files a lost purchase under its own codes — 'lost to competitor', 'no decision', an objection on risk, no champion, the buying
committee (asymmetry lexicon L24, L23, L21, L17, L18, L19). The decision-makers' own reasons for pulling back (Q15) — rotated across the
vendor's two first persona keys, IT vs business and North America vs Europe: does either key change where the purchase was lost?

Lead: BY02 has never been read on Q15 (engine pairs BY02:Q15_1 … Q15_8, never used). PT04 (emerging) holds that a large share of stalled
purchases stall inside the decision-maker's own company whoever they are; it has not been read with posterior probabilities by function or
region.
Design (stated before results): Q15_1 … Q15_6 (several answers; 'Other' and 'Don't know' left out), each read on its own. Pairs of groups that
do not overlap: ITDM (160) vs BDM (159); North America (157) vs Europe (162). Counts round(share × base); independent Beta(1 + k, 1 + n − k)
posteriors; P(share A > share B) by numerical integration (lab_common.beta_gt); posterior mean difference with a 95% interval from 20,000
seeded draws (seed 20261229). A pair is called 'clear' when P > 0.975 or P < 0.025 (rule fixed before results; 12 readings, about 0.6 clear
by chance alone). Class of each reason (INFERRED, authored before results from the item wording): the vendor's side — another vendor (Q15_1),
value not envisioned (Q15_2), too risky (Q15_3); inside the decision-maker's company — others got involved (Q15_4), could not get others on
board (Q15_5), no clear owner to delegate to (Q15_6). Classes are labels only: no share is summed or differenced across items (R01).
Prediction fixed before results (PT04): none of the three inside-the-company reasons is clear on either key.
Rules: one item per reading (R01); groups do not overlap (R06); n >= 25 (R05); groups, not people (R07). No respondent is given a role level or
stakeholder type. The study date is not used.
Writes outputs/L20261229-04_pairs.csv, _losses.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L04_by02_where_the_deal_was_lost.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261229-04"
SEED, DRAWS = 20261229, 20000
ITEMS = [("Q15_1", "vendor's side", "L24 lost to competitor"), ("Q15_2", "vendor's side", "L15 solution / vision sell"), ("Q15_3", "vendor's side", "L21 objection handling; risk"),
         ("Q15_4", "inside the company", "L18 buying committee"), ("Q15_5", "inside the company", "L17 champion"), ("Q15_6", "inside the company", "L19 implementation handoff")]
PAIRS = [("function", "C-FUNCTION-ITDM", "C-FUNCTION-BDM"), ("region", "C-REGION-NORTH-AMERICA", "C-REGION-EUROPE")]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    rng = np.random.default_rng(SEED)
    rows = []
    for it, cls, lex in ITEMS:
        assert f"BY02:{it}" in valid
        ka, na = lc.k_of(gp, it, lc.ALL)
        for key, a, b in PAIRS:
            k1, n1 = lc.k_of(gp, it, a)
            k2, n2 = lc.k_of(gp, it, b)
            pgt = lc.beta_gt(k1, n1, k2, n2)
            d = rng.beta(1 + k1, 1 + n1 - k1, DRAWS) - rng.beta(1 + k2, 1 + n2 - k2, DRAWS)
            rows.append({"item": it, "text": lc.item_text(it, qm), "class_INFERRED": cls, "vendor_code": lex, "key": key, "group_a": coh.loc[a, "label"], "n_a": n1, "k_a": k1,
                         "share_a": round(k1 / n1, 4), "group_b": coh.loc[b, "label"], "n_b": n2, "k_b": k2, "share_b": round(k2 / n2, 4),
                         "all319": round(ka / na, 4), "p_a_gt_b": round(pgt, 4), "diff_mean": round(float(d.mean()), 4), "diff_lo": round(float(np.quantile(d, 0.025)), 4),
                         "diff_hi": round(float(np.quantile(d, 0.975)), 4), "clear": bool(pgt > 0.975 or pgt < 0.025), "combo_id": f"BY02:{it}"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_pairs.csv")
    clear = D[D.clear]
    inside_clear = clear[clear.class_INFERRED == "inside the company"]
    al = D.drop_duplicates("item").set_index("item")

    def key_line(k):
        x = D[D.key == k]
        return "; ".join(f"{r.item} {r.share_a:.2f} vs {r.share_b:.2f} (P {r.p_a_gt_b:.3f})" for r in x.itertuples())
    lc.write_summary(OID, [
        ["readings", len(D), "6 reasons × 2 keys; 'clear' = P(A > B) > 0.975 or < 0.025 (about 0.6 clear by chance)"],
        ["all319", "; ".join(f"{i} {al.loc[i, 'all319']:.3f}" for i, _, _ in ITEMS), "share of all 319 choosing each reason"],
        ["function", key_line("function"), "IT (A) vs business (B): shares and P(IT > business)"],
        ["region", key_line("region"), "North America (A) vs Europe (B): shares and P(North America > Europe)"],
        ["clear", len(clear), "; ".join(f"{r.item} {r.key}: {r.group_a} {r.share_a:.2f} vs {r.group_b} {r.share_b:.2f} (diff {r.diff_mean:+.2f}, 95% {r.diff_lo:+.2f} to {r.diff_hi:+.2f})" for r in clear.itertuples()) or "none"],
        ["prediction_pt04", "held" if inside_clear.empty else "not held", f"PT04: no inside-the-company reason clear on either key — {len(inside_clear)} of 6 clear"],
        ["largest_gap", "; ".join(f"{r.item} {r.key} {r.diff_mean:+.2f}" for r in D.reindex(D.diff_mean.abs().sort_values(ascending=False).index).head(3).itertuples()), "largest posterior mean differences"],
    ])

    # ---- visual: per reason, the posterior difference (mean and 95% interval) for each key; vendor code on the label
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 6.4))
    off = {"function": -0.16, "region": 0.16}
    mk = {"function": ("o", lc.C1), "region": ("s", lc.C2)}
    for y, (it, cls, lex) in enumerate(ITEMS):
        for r in D[D["item"] == it].itertuples():
            m, c = mk[r.key]
            ax.plot([r.diff_lo, r.diff_hi], [y + off[r.key]] * 2, color=c, lw=2.2)
            ax.scatter(r.diff_mean, y + off[r.key], marker=m, s=60, facecolor=c if r.clear else "white", edgecolor=c, lw=1.5, zorder=3)
            ax.text(0.27, y + off[r.key], f"{r.share_a:.2f} vs {r.share_b:.2f} · P {r.p_a_gt_b:.3f}", va="center", fontsize=7.6)
        if y == 2:
            ax.axhline(2.5, color=lc.INK, lw=0.6, ls=":")
    ax.axvline(0, color=lc.INK, lw=0.8)
    ax.set_yticks(range(len(ITEMS)))
    ax.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm), 46)}\n[{cls}; vendor code {lex}]" for it, cls, lex in ITEMS], fontsize=7.6)
    ax.set_ylim(len(ITEMS) - 0.5, -0.6)
    ax.set_xlim(-0.25, 0.42)
    ax.set_xlabel("posterior difference in share (A − B), mean and 95% interval; filled = clear (P > 0.975 or < 0.025)")
    ax.legend(handles=[plt.Line2D([], [], marker="o", color=lc.C1, label="IT (A) − business (B)"), plt.Line2D([], [], marker="s", color=lc.C2, label="North America (A) − Europe (B)")],
              fontsize=8, frameon=False, loc="lower right")
    ax.set_title("Where the purchase was lost, in the decision-makers' words (Q15) — does the vendor's persona key change it?", loc="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    lc.footer(fig, f"{OID} · BY02 P(one share > another) with Beta(1, 1) priors (Gelman et al. 2013, ch. 2) · Q15 several answers, each read alone (R01) · classes and vendor codes "
              "(asymmetry lexicon) INFERRED · groups do not overlap (R06) · counts round(share × base) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_losses.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
