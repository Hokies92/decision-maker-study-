#!/usr/bin/env python3
"""L20261223-06 — IS03 two-proportion test between headquarters regions: do decision-makers in Europe and North America give different
reasons for a purchase that stalled (Q15) — does the line along which groups differ most (geography, PT07) reach past the meeting?

Question (analytical; rotation onto the geography line, at the Vision gate). Two emerging readings pull against each other here: PT02 —
from Agree to Case the experience is much the same whoever the decision-maker is — and PT07 — headquarters geography is the line along
which groups differ most, chiefly in how they are reached. Rotated onto why purchases stall: Europe against North America, reason by reason,
with the four countries of n >= 25 beside them.
Design (stated before results): engine combinations IS03:Q15_1 … IS03:Q15_6 (valid.csv; valid_with_condition: R06 non-overlapping groups —
the two regions do not overlap; R05). Two-proportion z test (pooled), counts reconstructed as round(share × base); BH across the six
reasons; Cohen's h as the effect size; the smallest h detectable at 80% power with these bases. Countries (France, Germany, United Kingdom,
United States; Canada n 7 shown only) are shown with Wilson 95% intervals, not tested (the lab's question is the region line). Options of
Q15 are separate yes/no answers of the same people: never added or differenced across options (R01, R03).
No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261223-06_tests.csv, _countries.csv, _regions.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L06_is03_stall_reasons_by_region.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261223-06"
ITEMS = ["Q15_1", "Q15_2", "Q15_3", "Q15_4", "Q15_5", "Q15_6"]
EU, NA = "C-REGION-EUROPE", "C-REGION-NORTH-AMERICA"
COUNTRIES = ["C-COUNTRY-FRANCE", "C-COUNTRY-GERMANY", "C-COUNTRY-UNITED-KINGDOM", "C-COUNTRY-UNITED-STATES", "C-COUNTRY-CANADA"]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    n1, n2 = int(coh.loc[EU, "n_i"]), int(coh.loc[NA, "n_i"])
    rows = []
    for it in ITEMS:
        p1, p2 = lc.sel_share(gp, it, EU), lc.sel_share(gp, it, NA)
        x1, x2 = round(p1 * n1), round(p2 * n2)
        pp = (x1 + x2) / (n1 + n2)
        z = (x1 / n1 - x2 / n2) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
        h = 2 * math.asin(math.sqrt(x1 / n1)) - 2 * math.asin(math.sqrt(x2 / n2))
        rows.append({"item": it, "item_text_VERBATIM": lc.item_text(it, qm), "europe_n": n1, "europe_share": round(p1, 4), "europe_count": x1,
                     "north_america_n": n2, "north_america_share": round(p2, 4), "north_america_count": x2, "difference_eu_minus_na": round(x1 / n1 - x2 / n2, 4),
                     "z": round(z, 4), "p": round(float(2 * norm.sf(abs(z))), 6), "cohens_h": round(h, 4),
                     "min_expected": round(min(n1 * pp, n2 * pp, n1 * (1 - pp), n2 * (1 - pp)), 2), "combo_id": f"IS03:{it}"})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p.values), 6)
    h80 = (norm.ppf(0.975) + norm.ppf(0.8)) * math.sqrt(1 / n1 + 1 / n2)
    T["detectable_h"] = round(h80, 4)
    lc.write_csv(T, f"{OID}_tests.csv")
    crow = []
    for g in COUNTRIES + [EU, NA, lc.ALL]:
        n = int(coh.loc[g, "n_i"])
        for it in ITEMS:
            s = lc.sel_share(gp, it, g)
            lo, hi = lc.wilson(s, n)
            crow.append({"cohort": g, "label": lc.label(g, coh), "n": n, "usable": lc.usable(g, coh), "item": it, "share": round(s, 4),
                         "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    C = pd.DataFrame(crow)
    lc.write_csv(C, f"{OID}_countries.csv")

    sig = T[T.p_bh < 0.05]
    raw = T[T.p < 0.05]
    U = C[C.usable & C.cohort.isin(COUNTRIES)]
    lc.write_summary(OID, [
        ["bases", f"Europe {n1}; North America {n2}", "non-overlapping regions (R06)"],
        ["regions", "; ".join(f"{r.item} EU {r.europe_share:.3f} / NA {r.north_america_share:.3f} (z {r.z:+.2f}, p {r.p:.3f}, BH {r.p_bh:.3f}, h {r.cohens_h:+.3f})" for r in T.itertuples()), ""],
        ["p_below_05", len(raw), "; ".join(f"{r.item} {r.difference_eu_minus_na:+.3f}" for r in raw.itertuples()) or "none"],
        ["bh_below_05", len(sig), "; ".join(f"{r.item} {r.difference_eu_minus_na:+.3f} (BH {r.p_bh:.3f})" for r in sig.itertuples()) or "none"],
        ["largest_difference", f"{T.loc[T.difference_eu_minus_na.abs().idxmax(), 'item']} {T.difference_eu_minus_na.abs().max():.3f}", "absolute EU − NA"],
        ["detectable_h", round(h80, 4), "smallest Cohen's h detectable at 80% power, two-sided 0.05, with these bases"],
        ["countries", "; ".join(f"{coh.loc[g, 'label']}: " + "/".join(f"{U[(U.cohort == g) & (U['item'] == it)].share.iloc[0]:.2f}" for it in ITEMS)
                                for g in COUNTRIES if lc.usable(g, coh)), "Q15_1 … Q15_6, n >= 25, shown not tested"],
        ["country_range", "; ".join(f"{it} {U[U['item'] == it].share.min():.2f}–{U[U['item'] == it].share.max():.2f}" for it in ITEMS), "across the four countries of n >= 25"],
        ["shown_only", f"Canada (n {coh.loc['C-COUNTRY-CANADA', 'n_i']}): " + "/".join(f"{C[(C.cohort == 'C-COUNTRY-CANADA') & (C['item'] == it)].share.iloc[0]:.2f}" for it in ITEMS), "n < 25, never compared (R05)"],
    ])

    # ---- visual: per reason, Europe vs North America dots with Wilson bars, countries as small labelled ticks
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    mk = {"C-COUNTRY-FRANCE": "F", "C-COUNTRY-GERMANY": "D", "C-COUNTRY-UNITED-KINGDOM": "UK", "C-COUNTRY-UNITED-STATES": "US"}
    for i, r in T.iterrows():
        for g, dy, m, col in ((EU, -0.12, "o", lc.C1), (NA, 0.12, "s", lc.C2)):
            row = C[(C.cohort == g) & (C["item"] == r["item"])].iloc[0]
            ax.plot([row.wilson_lo, row.wilson_hi], [i + dy, i + dy], color=col, lw=1.4)
            ax.scatter(row.share, i + dy, marker=m, s=46, color=col, edgecolor=lc.INK, lw=0.4, zorder=3)
        for g, lab in mk.items():
            s = C[(C.cohort == g) & (C["item"] == r["item"])].share.iloc[0]
            ax.text(s, i + 0.36, lab, ha="center", va="center", fontsize=6.5, color=lc.MUTED)
        ax.text(0.71, i, f"z {r.z:+.2f}, p {r.p:.3f}, BH {r.p_bh:.3f}", va="center", fontsize=8)
    ax.scatter([], [], marker="o", color=lc.C1, label=f"Europe (n {n1})")
    ax.scatter([], [], marker="s", color=lc.C2, label=f"North America (n {n2})")
    ax.set_yticks(range(len(T)))
    ax.set_yticklabels([f"{r.item} · {lc.short(r.item_text_VERBATIM, 60)}" for r in T.itertuples()], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.92)
    ax.set_xlabel("share selecting (several answers), Wilson 95%; small letters = countries (F, D, UK, US; shown, not tested)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title("Why a purchase stalled (Q15, Vision): Europe against North America, reason by reason", loc="left", fontsize=11)
    lc.footer(fig, f"{OID} · IS03 two-proportion z test (Agresti 2013), BH across 6 reasons · detectable h {h80:.2f} at 80% power · counts = round(share × base) · "
              "options never added or differenced (R01) · groups, not people (R07)", y=0.0)
    lc.save(fig, f"{OID}_regions.svg")
    print(T[["item", "europe_share", "north_america_share", "z", "p", "p_bh"]].to_string())


if __name__ == "__main__":
    main()
