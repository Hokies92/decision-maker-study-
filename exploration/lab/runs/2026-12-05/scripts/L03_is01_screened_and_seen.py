#!/usr/bin/env python3
"""L20261205-03 — IS01 Confidence interval for a share: what a vendor sees (appointments granted) and what it does not
(requests screened out before they reach the decision-maker), by role level and by function.

Question: a vendor learns about decision-makers from the meetings it gets. How large is the part it never sees — requests
screened out by staff — and does it differ by role level or stakeholder type (IT vs business)?
Method: IS01 Wilson 95% interval for a share (Wilson 1927), for each band of Q5 ('…what percentage of the requests to meet
with you are screened out by a staff member…') and Q6 ('In a typical week, how many vendor sales person appointments do you
accept?'), in all respondents and in the groups of two non-overlapping lines (level — combined; function). Groups are shown
side by side with their intervals; no test is run here (the 2026-12-04 difference map tested these items) and no arithmetic
crosses the two questions (R01).
Operation: inversion (the vendor's observed world — appointments — against the unobserved one — the screened requests).
Line of demarcation: role level; stakeholder type (function). Pairs with the analogue proposal P20261204-03 (survivorship).
Combinations: IS01:Q5, IS01:Q6 (valid.csv). Groups below n = 25 are not used (R05); every group here has n >= 42.
Writes outputs/L20261205-03_screened_and_seen.csv, outputs/L20261205-03_screened_and_seen.svg, outputs/L20261205-03_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-03"
GROUPS = [lc.ALL, "C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER", "C-FUNCTION-ITDM", "C-FUNCTION-BDM"]
# measures: (id, item, options, label)
MEASURES = [("q5_over_40pct_screened", "Q5", [3, 4, 5], "more than 40% of requests screened out (41%–100%)"),
            ("q5_up_to_20pct_screened", "Q5", [1], "up to 20% screened out (0%–20%)"),
            ("q6_none", "Q6", [1], "accepts no appointments in a typical week (0)"),
            ("q6_three_or_more", "Q6", list(range(4, 15)), "accepts 3 or more appointments a week")]


def median_band(gp, item, cid):
    q = gp[(gp["item"] == item) & (gp.cohort == cid)].dropna(subset=["o"]).sort_values("o")
    c = q.share_f.cumsum().values
    i = int((c >= 0.5).argmax())
    return q.option_label.iloc[i], bool(abs(c[i] - 0.5) < 0.03 or (i > 0 and abs(c[i - 1] - 0.5) < 0.03))


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    rows = []
    for cid in GROUPS:
        n = int(coh.loc[cid, "n_i"])
        for mid, it, opts, lab in MEASURES:
            s = float(gp[(gp["item"] == it) & (gp.cohort == cid) & gp.o.isin([float(o) for o in opts])].share_f.sum())
            lo, hi = lc.wilson(s, n)
            rows.append({"cohort": cid, "group": lc.label(cid, coh), "n": n, "measure": mid, "item": it, "measure_label": lab,
                         "stem_VERBATIM": lc.stem(it), "share": round(s, 4), "lo": round(lo, 4), "hi": round(hi, 4)})
        for it in ["Q5", "Q6"]:
            mb, near = median_band(gp, it, cid)
            rows.append({"cohort": cid, "group": lc.label(cid, coh), "n": n, "measure": f"{it.lower()}_median_band", "item": it,
                         "measure_label": f"median band{' (borderline: cumulative share within 3 pts of 50%)' if near else ''}",
                         "stem_VERBATIM": lc.stem(it), "share": "", "lo": "", "hi": "", "value": mb})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_screened_and_seen.csv")

    def g(cid, m):
        r = D[(D.cohort == cid) & (D.measure == m)].iloc[0]
        return r

    a40, c40 = g(lc.ALL, "q5_over_40pct_screened"), g("C-LEVEL-C-LEVEL", "q5_over_40pct_screened")
    a3, c3 = g(lc.ALL, "q6_three_or_more"), g("C-LEVEL-C-LEVEL", "q6_three_or_more")
    lc.write_summary(OID, [
        ["all_q5_over_40pct", a40.share, f"Wilson {a40.lo}–{a40.hi}"],
        ["all_q5_up_to_20pct", g(lc.ALL, "q5_up_to_20pct_screened").share, ""],
        ["all_q5_median_band", g(lc.ALL, "q5_median_band").value, ""],
        ["all_q6_none", g(lc.ALL, "q6_none").share, ""],
        ["all_q6_three_or_more", a3.share, f"Wilson {a3.lo}–{a3.hi}"],
        ["all_q6_median_band", g(lc.ALL, "q6_median_band").value, "appointments a week"],
        ["clevel_q5_over_40pct", c40.share, f"Wilson {c40.lo}–{c40.hi}; n {c40.n}"],
        ["clevel_q6_three_or_more", c3.share, f"Wilson {c3.lo}–{c3.hi}"],
        ["manager_q5_over_40pct", g("C-LEVEL-MANAGER", "q5_over_40pct_screened").share, ""],
        ["clevel_vs_manager_q5_intervals_overlap", not (float(c40.lo) > float(g("C-LEVEL-MANAGER", "q5_over_40pct_screened").hi)), "interval overlap only; no test here"],
        ["itdm_q5_over_40pct", g("C-FUNCTION-ITDM", "q5_over_40pct_screened").share, ""],
        ["bdm_q5_over_40pct", g("C-FUNCTION-BDM", "q5_over_40pct_screened").share, ""],
    ])

    # ---- visual: two dot-interval panels (two questions, two axes — R01)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.2), sharey=True)
    order = GROUPS[::-1]
    mk = {"q5_over_40pct_screened": ("o", lc.C2, "full"), "q5_up_to_20pct_screened": ("s", lc.C1, "none"),
          "q6_three_or_more": ("o", lc.C3, "full"), "q6_none": ("s", lc.C4, "none")}
    for ax, ms, title in [(axes[0], ["q5_over_40pct_screened", "q5_up_to_20pct_screened"], "Unseen: Q5 share of requests screened out by staff"),
                          (axes[1], ["q6_three_or_more", "q6_none"], "Seen: Q6 appointments accepted in a typical week")]:
        for k, m in enumerate(ms):
            for yi, cid in enumerate(order):
                r = g(cid, m)
                sym, col, fill = mk[m]
                y = yi + (0.15 if k == 0 else -0.15)
                ax.plot([float(r.lo) * 100, float(r.hi) * 100], [y, y], color=col, lw=1.2)
                ax.plot(float(r.share) * 100, y, sym, color=col, mfc=col if fill == "full" else "white", ms=6, label=r.measure_label if yi == 0 else None)
                ax.text(float(r.hi) * 100 + 1, y, f"{float(r.share) * 100:.0f}%", va="center", fontsize=7.5)
        ax.axhline(len(order) - 1.5, color=lc.MUTED, lw=0.6, ls=":")
        ax.axhline(1.5, color=lc.MUTED, lw=0.6, ls=":")
        ax.set_xlim(0, 100)
        ax.grid(axis="x", color=lc.GRID, lw=0.6)
        ax.set_title(title, loc="left", fontsize=9.5)
        ax.set_xlabel("Share of the group (Wilson 95% interval)")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.36), fontsize=7.8, frameon=False)
    axes[0].set_yticks(range(len(order)))
    axes[0].set_yticklabels([f"{lc.label(c, coh, short=True)} (n {int(coh.loc[c, 'n_i'])})" for c in order], fontsize=8.5)
    fig.suptitle(f"What a vendor sees and what it does not: {a40.share * 100:.0f}% of decision-makers have more than 40% of meeting requests screened out "
                 f"before they see them (C-level {c40.share * 100:.0f}%)", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IS01 Wilson (1927) 95% intervals · groups: level (combined) and function, non-overlapping lines, each n >= 42 · intervals shown, no test "
              "(tested in L20261204-08) · Q5 and Q6 are different questions: two axes, never combined (R01) · group-level data; no role level or stakeholder type on any respondent",
              y=-0.08)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    lc.save(fig, f"{OID}_screened_and_seen.svg")
    print(D[D.measure.str.contains("over_40|three|median")][["group", "measure", "share", "lo", "hi", "value"]].to_string())


if __name__ == "__main__":
    main()
