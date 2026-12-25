#!/usr/bin/env python3
"""L20261224-03 — IS03 two-proportion test from the vendor's own vantage (identity): does the vendor's persona key — IT against business —
predict which help decision-makers call important for shaping a vision into a clear program plan (Q19, Case)?

Question (analytical; identity). Most of the lab's cells take a vantage other than the vendor's; PT59 reads that the identity vantage has
never found a limit (0 of 24 identity cells contrast). Here the vendor's frame is taken as the reference and stated as testable
predictions before the data are read (INFERRED, from the vendor's persona playbook: lexicon L19 'implementation handoff', L02 'message
fit'): IT decision-makers want the technical schematic (Q19_5) and the skills recommendations (Q19_3) more than business decision-makers;
business decision-makers want the conceptual model (Q19_1), the process map (Q19_2) and a way to keep adding value (Q19_6) more than IT.
If the persona key is the right lens at the plan, the differences should run as predicted.
Design (stated before results): ITDM (160) against BDM (159), one non-overlapping dimension (R06). Two readings per item fixed in advance:
'Very important' (option 1) and 'Very' or 'Somewhat important' (options 1–2). Two-sided two-proportion z test (IS03) per item and reading,
BH across all 10. A prediction is 'borne out' only beyond BH in the predicted direction; 'reversed' beyond BH against it; otherwise
'direction only' (with its sign). Inside level, IT against business is shown where both groups have n >= 25 (Manager 44 / 30, Director
70 / 81); vice president (12 IT) and C-level (18 business) shown only.
Rules: one item per test, no arithmetic across items (R01); n >= 25 (R05); groups, not people (R07). No respondent is given a role level
or stakeholder type. The study date is not used.
Writes outputs/L20261224-03_tests.csv, _persona_key.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L03_is03_persona_key_at_the_plan.py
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

OID = "L20261224-03"
IT, BUS = "C-FUNCTION-ITDM", "C-FUNCTION-BDM"
ITEMS = ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"]
PRED = {"Q19_1": "BDM", "Q19_2": "BDM", "Q19_3": "ITDM", "Q19_5": "ITDM", "Q19_6": "BDM"}
READS = {"very": [1.0], "very_or_somewhat": [1.0, 2.0]}
LEVELS = [("Manager", "C-LEVEL-IT-MANAGER", "C-LEVEL-BUS-MANAGER"), ("Director", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-BUS-DIRECTOR"),
          ("Vice president", "C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-BUS-VICE-PRESIDENT"), ("C-level", "C-LEVEL-IT-C-LEVEL", "C-LEVEL-BUS-C-LEVEL")]


def share(gp, item, g, opts):
    return lc.top_share(gp, item, g, opts)


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    n1, n2 = int(coh.loc[IT, "n_i"]), int(coh.loc[BUS, "n_i"])
    rows = []
    for it in ITEMS:
        for rk, opts in READS.items():
            k1 = sum(lc.counts(gp, it, IT, n1, options=opts))
            k2 = sum(lc.counts(gp, it, BUS, n2, options=opts))
            p1, p2 = k1 / n1, k2 / n2
            pp = (k1 + k2) / (n1 + n2)
            z = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
            lv = {}
            for name, gi, gb in LEVELS:
                lv[f"it_{name.split()[0].lower()}"] = round(share(gp, it, gi, opts), 4)
                lv[f"bus_{name.split()[0].lower()}"] = round(share(gp, it, gb, opts), 4)
            rows.append({"item": it, "label_VERBATIM": lc.item_text(it, qm), "reading": rk, "predicted_higher_INFERRED": PRED[it], "itdm_share": round(p1, 4),
                         "bdm_share": round(p2, 4), "itdm_minus_bdm": round(p1 - p2, 4), "z": round(z, 3), "p": round(float(2 * norm.sf(abs(z))), 4), **lv,
                         "combo_id": f"IS03:{it}"})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p.values), 4)
    sign_ok = np.where(T.predicted_higher_INFERRED == "ITDM", T.itdm_minus_bdm > 0, T.itdm_minus_bdm < 0)
    T["verdict"] = np.where(T.p_bh < 0.05, np.where(sign_ok, "borne out", "reversed"), np.where(sign_ok, "direction only (as predicted)", "direction only (against)"))
    lc.write_csv(T, f"{OID}_tests.csv")
    v = T[T.reading == "very"]
    vs = T[T.reading == "very_or_somewhat"]
    out = [["bases", f"ITDM {n1}; BDM {n2}", "inside level: Manager 44 / 30, Director 70 / 81 (compared); VP 12 IT and C-level 18 business shown only"],
           ["tests", len(T), "5 items × 2 readings, BH across 10"],
           ["borne_out", int((T.verdict == "borne out").sum()), "; ".join(f"{r.item} {r.reading}" for r in T[T.verdict == "borne out"].itertuples()) or "none"],
           ["reversed", int((T.verdict == "reversed").sum()), "; ".join(f"{r.item} {r.reading}" for r in T[T.verdict == "reversed"].itertuples()) or "none"],
           ["direction_as_predicted", int(sign_ok.sum()), f"of {len(T)} (direction only, any p)"],
           ["p_below_05", int((T.p < 0.05).sum()), "; ".join(f"{r.item} {r.reading} {r.itdm_minus_bdm:+.3f} (p {r.p:.3f})" for r in T[T.p < 0.05].itertuples()) or "none"],
           ["very_important", "; ".join(f"{r.item} IT {r.itdm_share:.2f} / bus {r.bdm_share:.2f}" for r in v.itertuples()), "share 'Very important'"],
           ["very_or_somewhat", "; ".join(f"{r.item} IT {r.itdm_share:.2f} / bus {r.bdm_share:.2f}" for r in vs.itertuples()), "share 'Very' or 'Somewhat important'"],
           ["largest_gap", f"{T.loc[T.itdm_minus_bdm.abs().idxmax(), 'item']} {T.loc[T.itdm_minus_bdm.abs().idxmax(), 'reading']} {T.itdm_minus_bdm.abs().max():.3f}", "IT minus business, absolute"],
           ["top_item_both", f"IT: {v.sort_values('itdm_share', ascending=False).iloc[0]['item']} {v.itdm_share.max():.2f}; business: {v.sort_values('bdm_share', ascending=False).iloc[0]['item']} {v.bdm_share.max():.2f}", "most often 'Very important'"],
           ["inside_level_very", "; ".join(f"{r.item} Mgr IT {r.it_manager:.2f}/bus {r.bus_manager:.2f}, Dir IT {r.it_director:.2f}/bus {r.bus_director:.2f}" for r in v.itertuples()), "shares only, not tested"]]
    lc.write_summary(OID, out)

    # ---- visual: per item two rows (very; very or somewhat), IT and business markers, predicted side marked with an arrow glyph
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(16, 6.8))
    y = 0
    yt, yl = [], []
    for it in ITEMS:
        for rk in ["very", "very_or_somewhat"]:
            r = T[(T["item"] == it) & (T.reading == rk)].iloc[0]
            ax.plot([r.itdm_share, r.bdm_share], [y, y], color=lc.MUTED, lw=1.3, zorder=1)
            ax.scatter(r.itdm_share, y, marker="s", s=52, facecolor=lc.C1, edgecolor=lc.INK, lw=0.5, zorder=3)
            ax.scatter(r.bdm_share, y, marker="o", s=52, facecolor="white", edgecolor=lc.INK, lw=1.1, zorder=3)
            ax.text(1.02, y, f"predicted higher: {'IT' if r.predicted_higher_INFERRED == 'ITDM' else 'business'} · IT − bus {r.itdm_minus_bdm:+.2f} · p {r.p:.2f} · {r.verdict}",
                    fontsize=7.6, va="center", transform=ax.get_yaxis_transform())
            yt.append(y)
            yl.append(f"{it} {lc.short(r.label_VERBATIM, 44)} — {'very' if rk == 'very' else 'very or somewhat'}")
            y -= 1
        y -= 0.6
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=7.6)
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of the function calling it important (Q19 'How important are the following attributes for shaping a vision into a clear program plan?')")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.legend(handles=[plt.Line2D([], [], marker="s", ls="", markerfacecolor=lc.C1, markeredgecolor=lc.INK, label="IT decision-makers (160)"),
                       plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.INK, label="Business decision-makers (159)")],
              loc="lower left", fontsize=8, frameon=False)
    ax.set_title("The vendor's persona key at the plan: do IT and business decision-makers want different help, as the playbook predicts?", loc="left", fontsize=10.5)
    fig.subplots_adjust(left=0.25, right=0.63, top=0.92, bottom=0.13)
    lc.footer(fig, f"{OID} · IS03 two-proportion z test, two-sided, BH across 10; predictions (INFERRED, the vendor's persona frame) fixed before the data were read · "
              "counts reconstructed as round(share × base) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_persona_key.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
