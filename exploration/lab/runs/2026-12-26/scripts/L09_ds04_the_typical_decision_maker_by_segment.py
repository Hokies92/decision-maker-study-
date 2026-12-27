#!/usr/bin/env python3
"""L20261226-09 — DS04 median category, from the vendor's own vantage (identity): for each segment a vendor keys on, is 'the typical
decision-maker' — the middle answer — different from the typical decision-maker of all 319 more often than sampling alone would make it?

Question (holistic; identity). A persona is a median: 'the typical IT director in a large company responds to email occasionally, finds
meetings valuable occasionally …'. Taken from the vendor's side, every segment has its own typical customer. Read across every ordinal
item from Baseline to Case and all 39 groups at once: where does a segment's typical answer differ from everyone's, and is that more often
than drawing the same number of people at random from the 319 would give?
Design (fixed before results): items = every DS04 combination in valid.csv from Q2 to Q19 (49 ordinal items: Q2, Q3_1–Q3_6, Q4_1–Q4_4,
Q5, Q6, Q8_1–Q8_7, Q9, Q10, Q12_1–Q12_9, Q13_1–Q13_9, Q14, Q16, Q17, Q18, Q19_1, _2, _3, _5, _6); substantive options only ('Don't
know' left out, response_scales.csv), renormalised. Median category = the first category whose cumulative share reaches 0.5. Groups =
the 39 of the 11 exclusive dimensions with n >= 25 (R05). Null per cell: 4,999 multinomial draws of the group's substantive base from the
all-319 distribution (seed 20261226); p = share of draws whose median is at least as far from the all-319 median as the group's (two-sided
by distance); expected number of departing cells = the sum over cells of the null probability of any departure. BH across cells with a
departure. Fragility beside it: how far the all-319 cumulative share at the category below the median sits from 0.5.
Rules: the median needs only order (R02: every item is ordinal in the data register); one item at a time (R01); groups overlap across
dimensions and each is part of the 319, so the multinomial null (no finite-population correction) is conservative and cells are not
independent — the total is compared with its expectation, not tested; groups, not people (R07). No respondent is given a role level or
stakeholder type. The study date is not used.
Writes outputs/L20261226-09_cells.csv, _items.csv, _typical.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L09_ds04_the_typical_decision_maker_by_segment.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261226-09"
SEED = 20261226
DRAWS = 4999
GATE_ORDER = ["Baseline", "Access", "Agree", "Vision", "Case"]


def median_cat(p):
    c = np.cumsum(p)
    return int(np.argmax(c >= 0.5 - 1e-9))


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    valid = lc.rd("06_visualization/inventory/valid.csv")
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    items = [c.split(":")[1] for c in valid[valid.method_id == "DS04"].combo_id if c.split(":")[1].startswith("Q")]
    rng = np.random.default_rng(SEED)
    irows, crows = [], []
    for it in items:
        p0, labels = lc.substantive(gp, it, lc.ALL)
        m0 = median_cat(p0)
        c0 = np.cumsum(p0)
        frag = float(min(abs(c0[m0] - 0.5), abs((c0[m0 - 1] if m0 > 0 else 0.0) - 0.5)))
        gate = reg.loc[it, "gate"].split(" ")[0]
        irows.append({"item": it, "gate": gate, "wording_VERBATIM": lc.item_text(it), "median_all319": labels[m0], "median_index": m0 + 1, "categories": len(p0),
                      "fragility": round(frag, 4), "combo_id": f"DS04:{it}"})
        for g in groups:
            pg, _ = lc.substantive(gp, it, g)
            base = lc.base_n(gp, it, g)
            subst = sum(lc.top_share(gp, it, g, [k + 1]) for k in range(len(p0)))
            n = int(round(base * subst))
            mg = median_cat(pg)
            draws = rng.multinomial(n, p0, size=DRAWS)
            md = np.argmax(np.cumsum(draws, axis=1) >= 0.5 * n - 1e-9, axis=1)
            dist = abs(mg - m0)
            p_any = float((md != m0).mean())
            p = float((1 + (np.abs(md - m0) >= dist).sum()) / (DRAWS + 1)) if dist > 0 else 1.0
            crows.append({"item": it, "gate": gate, "cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n_substantive": n,
                          "median_group": labels[mg], "median_all319": labels[m0], "shift": int(mg - m0), "p_any_departure_null": round(p_any, 4),
                          "p": round(p, 5), "combo_id": f"DS04:{it}"})
    I = pd.DataFrame(irows)
    C = pd.DataFrame(crows)
    dep = C[C["shift"] != 0].copy()
    C["p_bh"] = np.nan
    if len(dep):
        C.loc[dep.index, "p_bh"] = np.round(lc.bh(dep.p.values), 5)
    lc.write_csv(I, f"{OID}_items.csv")
    lc.write_csv(C, f"{OID}_cells.csv")
    obs = int((C["shift"] != 0).sum())
    exp = float(C.p_any_departure_null.sum())
    byg = C.groupby("gate").apply(lambda d: (int((d["shift"] != 0).sum()), float(d.p_any_departure_null.sum()), len(d)), include_groups=False)
    bydim = C.groupby("dimension").apply(lambda d: (int((d["shift"] != 0).sum()), float(d.p_any_departure_null.sum())), include_groups=False)
    bygrp = C.groupby("label").apply(lambda d: int((d["shift"] != 0).sum()), include_groups=False).sort_values(ascending=False)
    sig = C[C.p_bh < 0.05]
    items_dep = C.groupby("item").apply(lambda d: int((d["shift"] != 0).sum()), include_groups=False).sort_values(ascending=False)
    lc.write_summary(OID, [
        ["cells", len(C), f"{len(items)} items × {len(groups)} groups"],
        ["departing_cells", f"{obs} observed; {exp:.1f} expected by sampling", f"ratio {obs / exp:.2f}" if exp else ""],
        ["by_gate", "; ".join(f"{g} {byg[g][0]} vs {byg[g][1]:.1f} ({byg[g][2]} cells)" for g in GATE_ORDER if g in byg.index), "observed vs expected departing cells"],
        ["by_dimension", "; ".join(f"{lc.DIM_TAG.get(k, k)} {v[0]} vs {v[1]:.1f}" for k, v in bydim.sort_values(key=lambda s: s.map(lambda t: -t[0])).items()), "observed vs expected"],
        ["beyond_bh", len(sig), "; ".join(f"{r.label} {r.item} {r.median_group} (all: {r.median_all319})" for r in sig.itertuples()) or "none"],
        ["p_below_05", int((C.p < 0.05).sum()), "cells with a departure and p < 0.05 before correction"],
        ["groups_most_departures", "; ".join(f"{k} {v}" for k, v in bygrp.head(5).items()), f"of {len(items)} items"],
        ["items_most_departures", "; ".join(f"{k} {v}" for k, v in items_dep.head(6).items()), "groups (of 39) whose median differs"],
        ["fragile_items", "; ".join(f"{r.item} {r.fragility:.3f}" for r in I.sort_values(['fragility', 'item']).head(6).itertuples()), "all-319 cumulative within this distance of 0.5 at the median's edge"],
        ["typical_all319", "; ".join(f"{r.item} {lc.short(r.median_all319, 22)}" for r in I[I.item.isin(['Q3_3', 'Q8_3', 'Q9', 'Q10', 'Q12_5', 'Q14', 'Q16', 'Q18'])].itertuples()), "the all-319 typical answer on a few items"],
    ])

    # ---- visual: (left) observed vs expected departures by gate; (right) groups × items glyph grid
    lc.setup_plot()
    fig = plt.figure(figsize=(18, 10))
    ax = fig.add_axes([0.05, 0.55, 0.12, 0.33])
    bx = fig.add_axes([0.31, 0.1, 0.67, 0.78])
    gs = [g for g in GATE_ORDER if g in byg.index]
    y = np.arange(len(gs))
    ax.barh(y - 0.2, [byg[g][0] for g in gs], 0.38, color=lc.C2, edgecolor=lc.INK, lw=0.5, label="observed")
    ax.barh(y + 0.2, [byg[g][1] for g in gs], 0.38, color="white", hatch="///", edgecolor=lc.INK, lw=0.5, label="expected by sampling")
    for yi, g in zip(y, gs):
        ax.text(byg[g][0] + 1, yi - 0.2, str(byg[g][0]), va="center", fontsize=8)
        ax.text(byg[g][1] + 1, yi + 0.2, f"{byg[g][1]:.1f}", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{g}\n({byg[g][2]} cells)" for g in gs], fontsize=8)
    ax.set_ylim(len(gs) - 0.5, -0.6)
    ax.set_xlim(0, max(max(byg[g][0], byg[g][1]) for g in gs) * 1.35)
    ax.set_xlabel("cells where the typical\nanswer differs")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    ax.set_title(f"All gates: {obs} observed vs {exp:.0f} expected", loc="left", fontsize=9)
    gl = list(dict.fromkeys(C.cohort))
    it_order = sorted(items, key=lambda i: (GATE_ORDER.index(I.set_index('item').loc[i, 'gate']), items.index(i)))
    Ci = C.set_index(["cohort", "item"])
    for yi, g in enumerate(gl):
        for xi, it in enumerate(it_order):
            r = Ci.loc[(g, it)]
            if r["shift"] == 0:
                bx.text(xi, yi, "·", ha="center", va="center", fontsize=7, color=lc.MUTED)
            else:
                strong = r.p_bh < 0.05
                ch = ("▲" if strong else "△") if r["shift"] > 0 else ("▼" if strong else "▽")
                bx.text(xi, yi, ch, ha="center", va="center", fontsize=8 if strong else 7, color=lc.INK)
    lab = C.drop_duplicates("cohort").set_index("cohort")
    bx.set_yticks(range(len(gl)))
    bx.set_yticklabels([f"{lab.loc[g, 'label']}" for g in gl], fontsize=6.6)
    bx.set_xticks(range(len(it_order)))
    bx.set_xticklabels(it_order, rotation=90, fontsize=6.6)
    bx.xaxis.tick_top()
    bx.set_xlim(-0.6, len(it_order) - 0.4)
    bx.set_ylim(len(gl) - 0.5, -0.6)
    for sp in bx.spines.values():
        sp.set_visible(False)
    bx.tick_params(length=0)
    prev = None
    for xi, it in enumerate(it_order):
        gt = I.set_index("item").loc[it, "gate"]
        if prev is not None and gt != prev:
            bx.axvline(xi - 0.5, color=lc.INK, lw=0.6, ls=":")
        prev = gt
    bx.set_title("Each segment's typical answer against all 319: △ / ▽ one or more categories higher / lower (filled ▲ ▼: beyond BH)   · same typical answer",
                 loc="left", fontsize=9, pad=40)
    fig.suptitle("The typical decision-maker, segment by segment: 49 ordinal items, 39 segments", x=0.01, ha="left", fontsize=12)
    lc.footer(fig, f"{OID} · DS04 median category (Stevens 1946; Agresti 2013) from the vendor's vantage (identity) · null: multinomial draws of each segment's base from all 319 (4,999), "
              "conservative (no finite-population correction; segments overlap) · 'higher' = a later category on the item's own scale, not 'better' · substantive answers only · "
              "groups, not people (R07)", y=0.03)
    lc.save(fig, f"{OID}_typical.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
