#!/usr/bin/env python3
"""L20261205-08 — CY01 Requisite variety: where does the variety in decision-makers' answers live — between the published
groups (where a vendor's segments and personas could absorb it) or within them (where only the person in the room can)?

Question: Ashby's law says a regulator must hold at least as much variety as the system it regulates. A vendor that tailors by
segment can absorb only the variety that lies between segments. For every Agree and Vision item, how much of the variety of
answers lies between the groups of each cohort line, and how much within them? Access items are shown as a reference.
Method: CY01 requisite variety (Ashby 1956) — an interpretive lens (R12) that pairs with entropy (register note). The measured
quantity is the Shannon entropy decomposition H(answer) = H(answer | group) + I(group; answer) (Shannon 1948; Theil 1972):
I is the weighted mean of each group's divergence from the pooled answers (IN02) and H(answer | group) the weighted mean of
the groups' own entropies (IN01). Computed per item × non-overlapping dimension over its usable groups (n >= 25, R05; R06),
counts round(share × n). I is corrected for its small-sample bias under independence (Miller 1955: (groups − 1)(answers − 1)
/ (2 N ln 2) bits) and floored at 0. Share between groups = I_corrected / H(answer).
Operation: translation (Access → Agree → Vision) and rotation (every non-overlapping dimension). Line: between-group vs
within-group variety.
Combinations: CY01:Q8_1 … Q8_7, Q9, Q10, Q12_1 … Q12_9, Q13_1 … Q13_9, Q14, Q16, Q17 (valid_with_condition: R12); Access
reference IN02:Q3_1 … Q3_6, Q4_1 … Q4_4, Q5 (valid.csv). Groups describe groups, not people (R07).
Writes outputs/L20261205-08_variety.csv, outputs/L20261205-08_variety_by_item.csv, outputs/L20261205-08_requisite_variety.svg,
outputs/L20261205-08_summary.csv.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-08"
LENS = [f"Q8_{i}" for i in range(1, 8)] + ["Q9", "Q10"] + [f"Q12_{i}" for i in range(1, 10)] + [f"Q13_{i}" for i in range(1, 10)] + ["Q14", "Q16", "Q17"]
REF = [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + ["Q5"]


def H(p):
    p = np.asarray(p, float)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert all(f"CY01:{i}" in valid for i in LENS) and all(f"IN02:{i}" in valid for i in REF)
    rows = []
    for it in LENS + REF:
        gate = gp[gp["item"] == it].gate.iloc[0]
        for d in lc.exclusive_dims():
            gs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
            if len(gs) < 2:
                continue
            T = np.array([lc.counts(gp, it, g, int(coh.loc[g, "n_i"])) for g in gs], float)
            T = T[:, T.sum(0) > 0]
            N = T.sum()
            w = T.sum(1) / N
            pooled = T.sum(0) / N
            Ha = H(pooled)
            Hc = float(sum(w[i] * H(T[i] / T[i].sum()) for i in range(len(gs))))
            I = Ha - Hc
            bias = (len(gs) - 1) * (T.shape[1] - 1) / (2 * N * math.log(2))
            Ic = max(0.0, I - bias)
            rows.append({"item": it, "gate": gate, "role": "lens (CY01)" if it in LENS else "Access reference (IN02)", "dimension": d,
                         "line": dims.loc[d, "name"], "groups": len(gs), "n": int(N), "answers": T.shape[1], "H_answer_bits": round(Ha, 4),
                         "H_within_bits": round(Hc, 4), "I_between_bits": round(I, 5), "bias_bits": round(bias, 5), "I_corrected_bits": round(Ic, 5),
                         "share_between_pct": round(100 * Ic / Ha, 3) if Ha > 0 else 0.0, "share_within_pct": round(100 - 100 * Ic / Ha, 3) if Ha > 0 else 100.0})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_variety.csv")
    B = D.groupby(["item", "gate", "role"], sort=False).agg(H_answer_bits=("H_answer_bits", "max"), median_share_between_pct=("share_between_pct", "median"),
                                                            max_share_between_pct=("share_between_pct", "max")).reset_index()
    B["line_with_max"] = [D[(D["item"] == r["item"])].sort_values("share_between_pct", ascending=False).line.iloc[0] for _, r in B.iterrows()]
    lc.write_csv(B, f"{OID}_variety_by_item.csv")

    lens = D[D.role.str.startswith("lens")]
    ref = D[~D.role.str.startswith("lens")]
    lc.write_summary(OID, [
        ["cells_lens", len(lens), f"{lens['item'].nunique()} Agree/Vision items × up to 11 lines"],
        ["cells_reference", len(ref), f"{ref['item'].nunique()} Access items × up to 11 lines"],
        ["lens_median_share_between_pct", round(float(lens.share_between_pct.median()), 3), "Agree and Vision"],
        ["lens_p90_share_between_pct", round(float(lens.share_between_pct.quantile(0.9)), 3), ""],
        ["lens_max_share_between_pct", round(float(lens.share_between_pct.max()), 3), f"{lens.loc[lens.share_between_pct.idxmax(), 'item']} × {lens.loc[lens.share_between_pct.idxmax(), 'line']}"],
        ["lens_cells_above_5pct", int((lens.share_between_pct > 5).sum()), f"of {len(lens)}"],
        ["reference_median_share_between_pct", round(float(ref.share_between_pct.median()), 3), "Access"],
        ["reference_max_share_between_pct", round(float(ref.share_between_pct.max()), 3), f"{ref.loc[ref.share_between_pct.idxmax(), 'item']} × {ref.loc[ref.share_between_pct.idxmax(), 'line']}"],
        ["reference_cells_above_5pct", int((ref.share_between_pct > 5).sum()), f"of {len(ref)}"],
        ["lens_median_within_pct", round(float(lens.share_within_pct.median()), 3), ""],
        ["top_line_lens", lens.groupby("line").share_between_pct.median().idxmax(), f"median {lens.groupby('line').share_between_pct.median().max():.2f}%"],
    ])

    # ---- visual: one row per item (gate bands), 11 tick marks per row (one per line), median dot, max labelled
    lc.setup_plot()
    items = REF + LENS
    fig, ax = plt.subplots(figsize=(11.2, 11.0))
    for yi, it in enumerate(items):
        d = D[D["item"] == it]
        ax.scatter(d.share_between_pct, [yi] * len(d), marker="|", s=60, color=lc.MUTED, lw=1)
        med = d.share_between_pct.median()
        ax.plot(med, yi, "o", color=lc.C1 if it in LENS else lc.C2, mfc="white" if it in REF else lc.C1, ms=5.5)
        mx = d.sort_values("share_between_pct", ascending=False).iloc[0]
        ax.text(mx.share_between_pct + 0.25, yi, f"{mx.share_between_pct:.1f}% {lc.short(mx.line, 28)}", va="center", fontsize=6.8, color=lc.MUTED)
    ax.axhspan(-0.5, len(REF) - 0.5, color="#f2f2f2", zorder=-1)
    XMAX = max(8.0, float(D.share_between_pct.max()) + 2.6)
    ax.text(XMAX - 0.2, len(REF) / 2 - 0.5, "Access\n(reference)", fontsize=8, ha="right", va="center", color=lc.MUTED)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{it} {lc.short(lc.item_text(it), 34)}" for it in items], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0, XMAX)
    ax.set_xlabel("Share of the variety of answers that lies BETWEEN the groups of a line (%, bias-corrected); the rest lies within groups")
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    ax.plot([], [], "|", color=lc.MUTED, label="one cohort line (11 non-overlapping lines)")
    ax.plot([], [], "o", color=lc.C1, label="median over lines — Agree / Vision (CY01 lens)")
    ax.plot([], [], "o", color=lc.C2, mfc="white", label="median over lines — Access (reference)")
    ax.legend(loc="lower right", fontsize=8, frameon=True)
    ax.set_title(f"Requisite variety: at Agree and Vision a median {lens.share_between_pct.median():.1f}% of the variety in answers lies between published groups "
                 f"(Access {ref.share_between_pct.median():.1f}%) —\nthe rest sits within every group, where only the person in the room can meet it",
                 loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · CY01 requisite variety (Ashby 1956), interpretive lens (R12), on the entropy decomposition H = H(answer|group) + I (Shannon 1948; Theil 1972) "
              "with Miller (1955) bias correction · usable groups only (n >= 25), non-overlapping lines (R06) · groups, not people (R07) · counts round(share × n)", y=0.0)
    lc.save(fig, f"{OID}_requisite_variety.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
