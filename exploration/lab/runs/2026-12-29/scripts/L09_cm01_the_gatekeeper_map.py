#!/usr/bin/env python3
"""L20261229-09 — CM01 correspondence analysis of how many meeting requests staff screen out (Q5, Access), across the 39 groups: the vendor
calls it 'getting past the gatekeeper' (asymmetry lexicon L06) — an obstacle to get around. Inverted: screening is part of how the
decision-maker holds access back (PT79). Where do the kinds of decision-maker sit on the map of screening — who keeps the door half shut, who
leaves it open — and is the map more than sampling?

Lead: CM01 has never been read on Q5 (engine combination CM01:Q5, valid.csv, never used). Q5 was read along the ordered lines (LM35, 2026-12-28:
screening rises toward C-level beyond BH) and as a door order (LM30, 2026-12-28), not as a map of all 39 groups.
Method: CM01 correspondence analysis (Greenacre 2017; lab_common.ca, unchanged since 2026-12-21) of the 39 groups × 5 screening bands
('0%–20%' … '81%–100%') table of counts reconstructed round(share × base). Null fixed before results (subsample null): total inertia of 300
tables whose rows are drawn without replacement from the 319 (multivariate hypergeometric of each group's n; seed 20261229) — the map counts
as structure only if the observed inertia exceeds the null 95th percentile (descriptive: groups of different dimensions share people).
Readings fixed before results: (a) the share of inertia on axis 1 and its order of the five bands; (b) predictions from earlier patterns —
PT13 / PT10: C-level and vice presidents sit on the heavy-screening side of axis 1; PT07: the four headquarters countries spread further along
axis 1 than the four levels (range of row coordinates, descriptive).
After the first run (stated, exploratory): axis 1 did not order the bands — it set the open door ('0%–20%') and, more weakly, '81%–100%'
against the middle bands; the screening gradient (bands in order) came out on axis 2. The orientation rule and readings (a) and (b) are kept
as fixed and reported as such; the same two readings on axis 2, and each group's share in the open-door band, were added after seeing the
map. No threshold, null or group set changed.
Rules: one question, its own five options (a partition, R03); groups n >= 25 (R05); groups share respondents across dimensions, so the map
describes groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261229-09_rows.csv, _columns.csv, _map.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L09_cm01_the_gatekeeper_map.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261229-09"
DRAWS, SEED = 300, 20261229
OPTS = [1, 2, 3, 4, 5]
BANDS = {1: "0%–20%", 2: "21%–40%", 3: "41%–60%", 4: "61%–80%", 5: "81%–100%"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "CM01:Q5" in valid
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    ns = [lc.base_n(gp, "Q5", g) for g in groups]
    N = np.array([lc.counts(gp, "Q5", g, n, options=OPTS) for g, n in zip(groups, ns)], float)
    na = lc.base_n(gp, "Q5", lc.ALL)
    allc = np.array(lc.counts(gp, "Q5", lc.ALL, na, options=OPTS), dtype=np.int64)
    res = lc.ca(N)
    F, Gc, sv = res["F"], res["G"], res["sv"]
    # orient axis 1 so that heavier screening (bands 4–5) lies on the positive side
    if Gc[3:, 0].mean() < Gc[:2, 0].mean():
        F[:, 0], Gc[:, 0] = -F[:, 0], -Gc[:, 0]
    if Gc.shape[1] > 1 and Gc[4, 1] < 0:
        F[:, 1], Gc[:, 1] = -F[:, 1], -Gc[:, 1]
    rng = np.random.default_rng(SEED)
    null = np.empty(DRAWS)
    for t in range(DRAWS):
        Nn = np.array([rng.multivariate_hypergeometric(allc, int(r.sum())) for r in N], float)
        null[t] = lc.ca(Nn)["inertia"]
    p95 = float(np.quantile(null, 0.95))
    p = (1 + int((null >= res["inertia"]).sum())) / (DRAWS + 1)
    share = sv ** 2 / (sv ** 2).sum()
    rows = pd.DataFrame({"cohort": groups, "label": [lc.tagged(g, coh) for g in groups], "dimension": [coh.loc[g, "dimension_id"] for g in groups], "n": ns,
                         **{f"share_band{o}": np.round(N[:, j] / N.sum(1), 4) for j, o in enumerate(OPTS)},
                         "screened_41plus": np.round(N[:, 2:].sum(1) / N.sum(1), 4), "axis1": np.round(F[:, 0], 4), "axis2": np.round(F[:, 1], 4), "combo_id": "CM01:Q5"})
    lc.write_csv(rows, f"{OID}_rows.csv")
    cols = pd.DataFrame({"option": OPTS, "band": [BANDS[o] for o in OPTS], "all319_share": np.round(allc / allc.sum(), 4), "axis1": np.round(Gc[:, 0], 4), "axis2": np.round(Gc[:, 1], 4)})
    lc.write_csv(cols, f"{OID}_columns.csv")
    lev = rows[rows.dimension == "D-LEVEL"].set_index("label")
    cty = rows[rows.dimension == "D-COUNTRY"]
    top_lv = lev.axis1.sort_values(ascending=False).index[:2].tolist()
    top_lv2 = lev.axis2.sort_values(ascending=False).index[:2].tolist()
    both = {"C-level", "Vice president"}
    p_lv = "held" if set(l.split(" ·")[0] for l in top_lv) == both else "not held"
    p_lv2 = "held" if set(l.split(" ·")[0] for l in top_lv2) == both else "not held"
    rng_c, rng_l = float(cty.axis1.max() - cty.axis1.min()), float(lev.axis1.max() - lev.axis1.min())
    rng_c2, rng_l2 = float(cty.axis2.max() - cty.axis2.min()), float(lev.axis2.max() - lev.axis2.min())
    s1 = rows.sort_values(["axis1", "cohort"], ascending=[False, True])
    s2 = rows.sort_values(["axis2", "cohort"], ascending=[False, True])
    lc.write_summary(OID, [
        ["groups", len(groups), "39 groups × 5 screening bands (counts round(share × base))"],
        ["all319", "; ".join(f"{BANDS[o]} {allc[j] / allc.sum():.3f}" for j, o in enumerate(OPTS)), "share of all 319 in each band"],
        ["inertia", round(res["inertia"], 5), f"subsample null mean {null.mean():.5f}, 95th pct {p95:.5f}; beyond: {res['inertia'] > p95}; p {p:.4f}"],
        ["axis_shares", "; ".join(f"axis {i + 1} {s:.3f}" for i, s in enumerate(share[:4])), "share of inertia by axis"],
        ["band_order_axis1", "; ".join(f"{r.band} {r.axis1:+.3f}" for r in cols.itertuples()), "column coordinates on axis 1 (orientation rule fixed in advance: bands 4–5 positive)"],
        ["band_order_axis2", "; ".join(f"{r.band} {r.axis2:+.3f}" for r in cols.itertuples()), "column coordinates on axis 2 (added after results: the screening gradient)"],
        ["axis1_open_door_low", "; ".join(f"{r.label} {r.axis1:+.3f} (0%–20% {r.share_band1:.2f})" for r in s1.tail(5).iloc[::-1].itertuples()), "groups furthest from the open door (axis 1 negative: few with 0%–20% screened)"],
        ["axis1_open_door_high", "; ".join(f"{r.label} {r.axis1:+.3f} (0%–20% {r.share_band1:.2f})" for r in s1.head(5).itertuples()), "groups toward the open door and the shut door (axis 1 positive)"],
        ["axis2_heavy", "; ".join(f"{r.label} {r.axis2:+.3f} (41%+ {r.screened_41plus:.2f})" for r in s2.head(5).itertuples()), "groups furthest toward heavy screening on the gradient (axis 2)"],
        ["axis2_light", "; ".join(f"{r.label} {r.axis2:+.3f} (41%+ {r.screened_41plus:.2f})" for r in s2.tail(5).iloc[::-1].itertuples()), "groups furthest toward light screening (axis 2)"],
        ["levels", "; ".join(f"{l.split(' ·')[0]} axis 1 {lev.loc[l, 'axis1']:+.3f} / axis 2 {lev.loc[l, 'axis2']:+.3f}" for l in lev.index), "level groups on both axes"],
        ["p_levels", p_lv, f"PT13 / PT10 as fixed (axis 1): top two levels {', '.join(l.split(' ·')[0] for l in top_lv)}"],
        ["p_levels_axis2", p_lv2, f"the same reading on axis 2 (after results): top two levels {', '.join(l.split(' ·')[0] for l in top_lv2)}"],
        ["p_countries", "held" if rng_c > rng_l else "not held", f"PT07 as fixed (axis 1): range countries {rng_c:.3f} against levels {rng_l:.3f}; axis 2 (after results): countries {rng_c2:.3f} against levels {rng_l2:.3f}"],
    ])

    # ---- visual: biplot (groups as labelled markers by dimension; bands as labelled squares), axis shares on the axes
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 9))
    dims = list(dict.fromkeys(rows.dimension))
    dmark = {d: m for d, m in zip(dims, ["o", "s", "D", "^", "v", "P", "X", "<", ">", "*", "d"])}
    for r in rows.itertuples():
        ax.scatter(r.axis1, r.axis2, marker=dmark[r.dimension], s=44, facecolor="white", edgecolor=lc.INK, lw=0.8, zorder=3)
        ax.annotate(r.label, (r.axis1, r.axis2), xytext=(4, 3), textcoords="offset points", fontsize=6.2, color=lc.MUTED)
    sc = max(np.abs(F[:, :2]).max() / max(np.abs(Gc[:, :2]).max(), 1e-9), 0.05)
    for r in cols.itertuples():
        ax.scatter(r.axis1 * sc, r.axis2 * sc, marker="s", s=110, color=lc.C2, zorder=4)
        ax.annotate(f"{r.band} screened ({r.all319_share:.2f})", (r.axis1 * sc, r.axis2 * sc), xytext=(6, -10), textcoords="offset points", fontsize=8.4, color=lc.C2, fontweight="bold")
    ax.axhline(0, color=lc.MUTED, lw=0.5)
    ax.axvline(0, color=lc.MUTED, lw=0.5)
    ax.set_xlabel(f"axis 1 ({share[0]:.0%} of inertia) — the open door (0%–20%) and the shut door (81%–100%) against the middle bands")
    ax.set_ylabel(f"axis 2 ({share[1]:.0%}) — the screening gradient: up = more requests screened out")
    ax.legend(handles=[plt.Line2D([], [], marker=dmark[d], ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=lc.DIM_TAG.get(d, d)) for d in dims] +
              [plt.Line2D([], [], marker="s", ls="", color=lc.C2, label="screening band (scaled)")], fontsize=7.2, frameon=False, loc="lower left", ncol=3)
    ax.set_title(f"The gatekeeper map: where each kind of decision-maker sits on how many meeting requests staff screen out (Q5) — inertia {res['inertia']:.4f}, "
                 f"null 95th pct {p95:.4f}", loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.footer(fig, f"{OID} · CM01 correspondence analysis (Greenacre 2017) of 39 groups × 5 bands · bands drawn on a common scale (multiplied by {sc:.2f}) · subsample null, 300 multivariate "
              "hypergeometric draws · groups share respondents across dimensions: the map describes groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_map.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
