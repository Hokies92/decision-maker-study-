#!/usr/bin/env python3
"""L20261204-03 — DS04 median category, for every item asked on the Never / Rarely / Occasionally / Frequently scale,
laid out along the gates from Access to Vision.

Question: walking the gates from first contact to the path to value, what do decision-makers experience 'frequently',
and what sits in the middle of the scale ('occasionally') — and does the middle move for any group?
Combinations (valid.csv, status valid): DS04:Q3_1 … Q3_6, DS04:Q4_1 … Q4_4, DS04:Q8_1 … Q8_7, DS04:Q9, DS04:Q10, DS04:Q16.
Operation: TRANSLATION — the same scale read item by item along the gates (Access → Agree → Vision).
R01: items belong to different questions with different stems. They are shown side by side in gate order, each with its
own distribution; no difference or ratio is taken between questions. The median is the category where the cumulative
share first reaches 50% (Stevens 1946: ordinal data, no mean).
Robustness: the median of every usable group of every non-overlapping dimension (R05, R06) is compared with the
all-respondent median; the number of groups whose median differs is reported per item (groups overlap across
dimensions, R07).
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L03_ds04_frequency_median_map.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261204-03"
ITEMS = [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + [f"Q8_{i}" for i in range(1, 8)] + ["Q9", "Q10", "Q16"]
CATS = {1.0: "Never", 2.0: "Rarely", 3.0: "Occasionally", 4.0: "Frequently"}


def dist(gp, item, cohort):
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)].set_index("o").share_f
    return [float(q.get(o, 0.0)) for o in (1.0, 2.0, 3.0, 4.0)]


def median_cat(d):
    s = sum(d)
    cum = 0.0
    for k, v in enumerate(d):
        cum += v / s if s else 0
        if cum >= 0.5 - 1e-9:
            return k + 1
    return 4


def margin(d, m):
    """Distance (points) of the cumulative share at the median's lower edge from 50%: small = the median could flip."""
    s = sum(d)
    below = sum(d[: m - 1]) / s
    upto = sum(d[:m]) / s
    return round(min(abs(0.5 - below), abs(upto - 0.5)) * 100, 1)


def main():
    gp, coh, dims, qm = lc.gate_profile(), lc.cohorts(), lc.dimensions(), lc.question_map()
    groups = [c for c in coh.index if c != lc.ALL and coh.loc[c, "dimension_id"] in lc.exclusive_dims() and lc.usable(c, coh)]
    rows = []
    for it in ITEMS:
        d = dist(gp, it, lc.ALL)
        m = median_cat(d)
        gm = []
        for c in groups:
            if gp[(gp["item"] == it) & (gp.cohort == c)].empty:
                continue
            gm.append((c, median_cat(dist(gp, it, c))))
        differ = [lc.label(c, coh, dims) + f" → {CATS[float(k)]}" for c, k in gm if k != m]
        rows.append({"item": it, "gate": gp[gp["item"] == it].gate.iloc[0], "stem_VERBATIM": lc.stem(it, qm),
                     "item_VERBATIM": lc.item_text(it, qm),
                     "never": round(d[0], 4), "rarely": round(d[1], 4), "occasionally": round(d[2], 4), "frequently": round(d[3], 4),
                     "median_category": CATS[float(m)], "median_margin_pts": margin(d, m), "borderline_lt5pts": margin(d, m) < 5,
                     "groups_checked": len(gm), "groups_with_other_median": len(differ),
                     "groups_with_other_median_list": "; ".join(differ)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_frequency_medians.csv")
    lc.write_summary(OID, [
        ["items", len(D), "every item on the 4-point frequency scale"],
        ["median_frequently", int((D.median_category == "Frequently").sum()), "; ".join(D[D.median_category == "Frequently"]["item"])],
        ["median_occasionally", int((D.median_category == "Occasionally").sum()), ""],
        ["median_rarely_or_never", int(D.median_category.isin(["Rarely", "Never"]).sum()), "; ".join(D[D.median_category.isin(["Rarely", "Never"])]["item"])],
        ["borderline_items", int(D.borderline_lt5pts.sum()), "; ".join(D[D.borderline_lt5pts]["item"]) + " (cumulative share within 5 pts of 50%)"],
        ["items_median_same_in_every_group", int((D.groups_with_other_median == 0).sum()), f"of {len(D)} items; {len(groups)} usable groups checked"],
        ["max_groups_with_other_median", int(D.groups_with_other_median.max()), D.loc[D.groups_with_other_median.idxmax(), "item"]],
        ["Q9_frequently", D.set_index("item").loc["Q9", "frequently"], "meetings valuable — Frequently"],
        ["Q10_frequently", D.set_index("item").loc["Q10", "frequently"], "accept follow-on meetings — Frequently"],
        ["Q16_frequently", D.set_index("item").loc["Q16", "frequently"], "choose vendor who turned vision into path — Frequently"],
    ])

    # ---- visual: diverging stacked bars, centred between Rarely and Occasionally; gate bands; median marked in text
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(10.6, 8.4))
    cols = {"never": ("#B85A1A", "////"), "rarely": ("#E8A774", ""), "occasionally": ("#8FBEDC", ""), "frequently": (lc.C1, "\\\\\\\\")}
    labels = []
    for y, r in enumerate(D.itertuples()):
        left = -(r.never + r.rarely) * 100
        for k in ["never", "rarely", "occasionally", "frequently"]:
            w = getattr(r, k) * 100
            col, h = cols[k]
            ax.barh(y, w, left=left, color=col, edgecolor="white", hatch=h, lw=0.5, label=k.capitalize() if y == 0 else None)
            if w >= 7:
                ax.text(left + w / 2, y, f"{w:.0f}", ha="center", va="center", fontsize=7.2, color="white" if k in ("never", "frequently") else lc.INK)
            left += w
        ax.text(101, y, f"median: {r.median_category}" + (" (borderline)" if r.borderline_lt5pts else "") + (f" · {r.groups_with_other_median} of {r.groups_checked} groups differ" if r.groups_with_other_median else ""),
                va="center", fontsize=7.6, fontweight="bold" if r.median_category != "Occasionally" else "normal")
        labels.append(f"{r.item} · {lc.short(lc.fragment(r.item, qm), 44)}")
    ax.set_yticks(range(len(D)))
    ax.set_yticklabels(labels, fontsize=8)
    ax.invert_yaxis()
    ax.axvline(0, color=lc.INK, lw=0.8)
    ax.set_xlim(-90, 100)
    ax.set_xticks([-80, -60, -40, -20, 0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["80", "60", "40", "20", "0", "20", "40", "60", "80", "100"])
    ax.set_xlabel("% of all 319 decision-makers · left of 0: never or rarely · right of 0: occasionally or frequently")
    # gate separators
    prev = None
    for y, g in enumerate(D.gate):
        if g != prev:
            if prev is not None:
                ax.axhline(y - 0.5, color=lc.MUTED, lw=0.8, ls="--")
            ax.text(-89, y - 0.42, g.capitalize() + " gate", fontsize=7.8, color=lc.MUTED, fontweight="bold", va="bottom", ha="left")
            prev = g
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.065), ncol=4, fontsize=8, frameon=False)
    nf = D[D.median_category == "Frequently"]["item"].tolist()
    ax.set_title(f"From Access to Vision, {int((D.median_category == 'Occasionally').sum())} of {len(D)} items sit at 'occasionally'; only {' and '.join(nf)} reach 'frequently'",
                 loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS04 median category (Stevens 1946) · data: 04_analytics_library/outputs/T01/gate_profile.csv · unit: share of all respondents · "
              "items come from different questions with different stems: shown side by side, never subtracted (R01) · groups checked: every usable group of every "
              "non-overlapping dimension (R05, R06); groups overlap across dimensions (R07)", y=-0.075)
    lc.save(fig, f"{OID}_frequency_medians.svg")
    print(D[["item", "gate", "frequently", "median_category", "groups_with_other_median", "groups_with_other_median_list"]].to_string())


if __name__ == "__main__":
    main()
