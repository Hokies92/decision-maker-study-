#!/usr/bin/env python3
"""L20261221-01 — Distribution of answer shares (DS01): whose agenda is the typical meeting on (Q14, Vision), in every kind of
decision-maker — presented to, shown the product, or helped?

Question (analytical; lead named on 2026-12-20: PT73 rests on Q8 alone). Yesterday the margins of Q8 forced at least four in ten of
all 319 to meet salespeople who arrive knowing the vendor's side but not the decision-maker's (Agree). Translated one gate on, to the
agenda in the room: when decision-makers characterise the majority of their sales calls (Q14, one answer), how many describe being
presented to, how many being shown how the product would work, and how many being helped — in every kind of decision-maker?

Method: DS01 distribution of answer shares (register; Agresti 2013). Combination DS01:Q14 (valid.csv). Classes fixed before results
from the asymmetry lexicon (01_instrument_reconstruction/asymmetry_lexicon.csv): L12 'Being presented to' = Q14 options 1–2 (VERBATIM
wording in the data file); option 3 (the vendor helps the decision-maker understand how its products or services would work) kept as
its own class 'shown the product'; L14 'Being helped' = options 4–5. Per group: the three class shares with Wilson 95% intervals (IS01,
precision only); 'presented to' minus 'helped' read as robust only beyond 1.96 × the worst-case standard error for two shares of the same
people (Scott's review standard, lab_common.bound_check); the share of decision-makers whose typical meeting is about the vendor's
products in any of the three product forms (options 1–3) with its Wilson interval. Each group is read against itself — no group is
tested against another (R06 not engaged); groups below 25 are shown only (R05). Counts are not needed (shares and bases).
Writes outputs/L20261221-01_classes.csv, _agenda.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L01_ds01_q14_whose_agenda.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-01"
ITEM = "Q14"
CLASSES = {"presented_to": [1, 2], "shown_product": [3], "helped": [4, 5]}
CROSS = ["C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-BUS-C-LEVEL"]  # published function × level cross groups below 25, shown only


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    shown = [c for c in coh.index if coh.loc[c, "dimension_id"] in ("D-LEVEL-IT", "D-LEVEL-BUS") and not lc.usable(c, coh)]
    opts = gp[(gp["item"] == ITEM) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
    wording = {int(o): l for o, l in zip(opts.o, opts.option_label)}
    rows = []
    for g in groups + shown:
        n = int(coh.loc[g, "n_i"])
        sh = {k: lc.top_share(gp, ITEM, g, v) for k, v in CLASSES.items()}
        prod = lc.top_share(gp, ITEM, g, [1, 2, 3])
        d, se, rob = lc.bound_check(sh["presented_to"], sh["helped"], n)
        r = {"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "usable": lc.usable(g, coh)}
        for k in CLASSES:
            lo, hi = lc.wilson(sh[k], n)
            r.update({k: round(sh[k], 4), f"{k}_lo": round(lo, 4), f"{k}_hi": round(hi, 4)})
        plo, phi = lc.wilson(prod, n)
        r.update({"vendor_products_any_form": round(prod, 4), "vendor_products_lo": round(plo, 4), "vendor_products_hi": round(phi, 4),
                  "presented_minus_helped": round(sh["presented_to"] - sh["helped"], 4), "worst_case_se": round(se, 4), "robust": bool(rob and r["usable"]),
                  "presented_majority_wilson": bool(r["presented_to_lo"] > 0.5), "helped_above_presented": bool(sh["helped"] > sh["presented_to"]),
                  "combo_id": "DS01:Q14", "classes": "presented to = options 1–2 (lexicon L12); shown the product = option 3; helped = options 4–5 (lexicon L14)",
                  "wording_VERBATIM": " | ".join(f"{k}: {v}" for k, v in wording.items())})
        rows.append(r)
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_classes.csv")
    U = D[D.usable & (D.cohort != lc.ALL)]
    a = D[D.cohort == lc.ALL].iloc[0]
    lvl = D[D.dimension == "D-LEVEL"]
    ctry = D[D.dimension == "D-COUNTRY"]
    hi_help = U.sort_values(["helped", "cohort"], ascending=[False, True]).head(4)
    hi_pres = U.sort_values(["presented_to", "cohort"], ascending=[False, True]).head(4)
    lc.write_summary(OID, [
        ["all_319", f"presented to {a.presented_to:.3f}; shown the product {a.shown_product:.3f}; helped {a.helped:.3f}",
         f"presented to minus helped {a.presented_minus_helped:.3f} (worst-case SE {a.worst_case_se:.3f}; robust {a.robust}); presented-to Wilson {a.presented_to_lo:.3f}–{a.presented_to_hi:.3f}"],
        ["vendor_products_all_319", f"{a.vendor_products_any_form:.3f}", f"options 1–3: the agenda is the vendor's products in any form; Wilson {a.vendor_products_lo:.3f}–{a.vendor_products_hi:.3f}"],
        ["groups", len(U), "groups (n >= 25) in the 11 non-overlapping dimensions"],
        ["presented_exceeds_helped_robust", int(U.robust.sum()), f"of {len(U)} groups; reversed (helped above presented to) in {int(U.helped_above_presented.sum())}"],
        ["presented_majority", int(U.presented_majority_wilson.sum()), f"groups where 'presented to' is a majority beyond the Wilson interval, of {len(U)}"],
        ["vendor_products_range", f"{U.vendor_products_any_form.min():.3f}–{U.vendor_products_any_form.max():.3f}", "options 1–3 across the groups"],
        ["helped_range", f"{U.helped.min():.3f}–{U.helped.max():.3f}", "options 4–5 across the groups"],
        ["presented_range", f"{U.presented_to.min():.3f}–{U.presented_to.max():.3f}", "options 1–2 across the groups"],
        ["highest_helped", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.helped:.2f}" for r in hi_help.itertuples()), "groups with the most decision-makers helped"],
        ["highest_presented", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.presented_to:.2f}" for r in hi_pres.itertuples()), "groups with the most decision-makers presented to"],
        ["level", "; ".join(f"{coh.loc[r.cohort, 'label']} {r.presented_to:.2f}/{r.shown_product:.2f}/{r.helped:.2f}" for r in lvl.itertuples()), "presented to / shown the product / helped"],
        ["country", "; ".join(f"{coh.loc[r.cohort, 'label']} {r.presented_to:.2f}/{r.shown_product:.2f}/{r.helped:.2f}" for r in ctry.itertuples()), "presented to / shown the product / helped"],
        ["shown_only", "; ".join(f"{lc.tagged(r.cohort, coh)} (n {r.n}) {r.presented_to:.2f}/{r.helped:.2f}" for r in D[~D.usable].itertuples()), "below 25: shown, not compared (R05)"],
    ])

    # ---- visual: one stacked bar per group (three classes, hatched differently), sorted by 'helped'; the half line marked
    lc.setup_plot()
    P = pd.concat([D[D.cohort == lc.ALL], U.sort_values(["helped", "cohort"], ascending=[True, True]), D[~D.usable]])
    fig, ax = plt.subplots(figsize=(12.5, 15))
    y = np.arange(len(P))
    sty = [("presented_to", lc.C2, "//", "Presented to (L12: options 1–2)"), ("shown_product", "#e0e0e0", "", "Shown how the product would work (option 3)"),
           ("helped", lc.C1, "..", "Helped (L14: options 4–5)")]
    left = np.zeros(len(P))
    for k, col, hat, lab in sty:
        v = P[k].values
        ax.barh(y, v, left=left, color=col, hatch=hat, edgecolor=lc.INK, lw=0.4, label=lab)
        for yi, (l, w) in enumerate(zip(left, v)):
            if w >= 0.07:
                ax.text(l + w / 2, yi, f"{w:.2f}", ha="center", va="center", fontsize=6.8, color="white" if k == "helped" else lc.INK,
                        bbox=dict(boxstyle="square,pad=0.1", fc=col if k != "presented_to" else "white", ec="none", alpha=0.9 if k == "presented_to" else 0))
        left = left + v
    ax.axvline(0.5, color=lc.INK, lw=0.8, ls="--")
    ax.text(0.5, -1.2, "half", ha="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels([lc.tagged(c, coh, 30) + ("" if u else " (shown only)") for c, u in zip(P.cohort, P.usable)], fontsize=7.4)
    ax.set_ylim(len(P) - 0.4, -1.6)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Share of the group (Q14, one answer)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=8.2)
    ax.set_title("Whose agenda is the typical sales meeting on? Q14 'how would you characterize their agenda' (VERBATIM), every kind of decision-maker\n"
                 f"All 319: presented to {a.presented_to:.2f} · shown the product {a.shown_product:.2f} · helped {a.helped:.2f} · the vendor's products in any form {a.vendor_products_any_form:.2f}",
                 loc="left", fontsize=10, pad=34)
    lc.footer(fig, f"{OID} · DS01 distribution of answer shares (Agresti 2013), DS01:Q14 · classes fixed before results from the asymmetry lexicon (L12 being presented to; L14 being helped) · "
                   "values printed on every segment and a hatch per class, not colour alone · groups sorted by 'helped' · groups, not people; groups of different dimensions share respondents (R07)",
              y=0.035)
    lc.save(fig, f"{OID}_agenda.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
