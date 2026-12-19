#!/usr/bin/env python3
"""L20261218-02 — DS06 rank within one question: what makes a vendor 'strategic, value-added' (Q1, Baseline), ranked inside every group,
read in the vendor's terms (identity) and in the decision-maker's terms (inversion, lexicon L03).

Question. A vendor that calls itself strategic describes its position: aligned goals, influence, global capability. Asked what makes a
vendor strategic, which qualities do decision-makers pick first — and does any kind of decision-maker put the vendor's positioning first?

Method: DS06 rank items within one question (engine combination DS06:Q1_1+…+Q1_11, checked in valid.csv). Q1 is several-answer: each
quality is a yes/no share of the same people, so items are ranked within a group, never added. The lead of the first item over the
second is called robust only beyond 1.96 × the worst-case standard error for two shares of the same people (lc.bound_check; standard of
Scott's review of 2026-12-03). Groups are read against themselves (R06 not engaged); n < 25 shown only (R05). 'Other' (Q1_11) shown, not
ranked.
Classes (authored before results, INFERRED; fixed in this docstring):
    decision-maker's words (lexicon L03 'What makes a vendor worth it': the instrument's own decision-maker wording for the vendor term
        'value proposition; differentiation'): Q1_2 'Focus on helping us realize an end result', Q1_3 'Understand our business, culture, and
        how to help us execute'
    working together (how it is to deal with the vendor day to day): Q1_4 'Easy to do business with', Q1_6 'Responsive', Q1_7 'Flexible and
        reasonable', Q1_9 'Strong ability to communicate in our language', Q1_10 'Accountable'
    vendor's positioning (what a vendor claims when it calls itself strategic): Q1_1 'Sales goals are aligned with our success factors',
        Q1_5 'Strategic influence (both ways)', Q1_8 'Global understanding of our business and corresponding capabilities'
Groups: All 319, the 39 usable groups of the 11 non-overlapping dimensions, and the published function × level cross.
Writes outputs/L20261218-02_ranks.csv, _items.csv, _ranks.svg, _summary.csv. Groups, not people (R07). No respondent is given a role
level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261218-02"
ITEMS = [f"Q1_{k}" for k in range(1, 11)]
CLASS = {"Q1_2": "decision-maker's words (L03)", "Q1_3": "decision-maker's words (L03)",
         "Q1_4": "working together", "Q1_6": "working together", "Q1_7": "working together", "Q1_9": "working together", "Q1_10": "working together",
         "Q1_1": "vendor's positioning", "Q1_5": "vendor's positioning", "Q1_8": "vendor's positioning"}
CLS_ORDER = ["decision-maker's words (L03)", "working together", "vendor's positioning"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    combo = "DS06:" + "+".join(f"Q1_{k}" for k in range(1, 12))
    assert combo in valid
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    for d in ("D-LEVEL-IT", "D-LEVEL-BUS"):
        groups += [c for c in coh.index if coh.loc[c, "dimension_id"] == d and c not in groups]
    sel = gp[gp["item"].isin(ITEMS + ["Q1_11"])].copy()
    # several-answer items: one share per item (the 'selected' row)
    sh = sel.groupby(["item", "cohort"]).share_f.max()
    rows = []
    for g in groups:
        n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
        s = {i: float(sh.get((i, g), np.nan)) for i in ITEMS}
        order = sorted(ITEMS, key=lambda i: (-s[i], int(i.split("_")[1])))
        a, b = s[order[0]], s[order[1]]
        _, se, rob = lc.bound_check(a, b, n)
        for r_, i in enumerate(order, start=1):
            rows.append({"cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"], "dimension": "All" if g == lc.ALL else coh.loc[g, "dimension_id"],
                         "n": n, "usable": n >= lc.MIN_N, "item": i, "item_text_VERBATIM": lc.item_text(i, qm), "class_INFERRED": CLASS[i],
                         "share": round(s[i], 4), "rank": r_, "top_lead_over_second": round(a - b, 4) if r_ == 1 else "",
                         "top_lead_robust_1_96": bool(rob and n >= lc.MIN_N) if r_ == 1 else "", "other_Q1_11": round(float(sh.get(("Q1_11", g), np.nan)), 4)})
    R = pd.DataFrame(rows)
    lc.write_csv(R, f"{OID}_ranks.csv")
    U = R[R.usable]
    ng = U.cohort.nunique()
    I = (U.groupby("item").agg(class_INFERRED=("class_INFERRED", "first"), median_rank=("rank", "median"), best_rank=("rank", "min"), worst_rank=("rank", "max"),
                               groups_top1=("rank", lambda x: int((x == 1).sum())), groups_top3=("rank", lambda x: int((x <= 3).sum())))
         .reset_index())
    I["all_319_share"] = I["item"].map(R[R.cohort == lc.ALL].set_index("item").share)
    I["all_319_rank"] = I["item"].map(R[R.cohort == lc.ALL].set_index("item")["rank"])
    I["item_text_VERBATIM"] = I["item"].map(lambda i: lc.item_text(i, qm))
    I = I.sort_values(["all_319_rank"]).reset_index(drop=True)
    lc.write_csv(I, f"{OID}_items.csv")

    top = U[U["rank"] == 1]
    cls_top3 = U[U["rank"] <= 3].class_INFERRED.value_counts()
    pos = U[U.class_INFERRED == "vendor's positioning"]
    pos_best = pos.loc[pos["rank"].idxmin()]
    a319 = R[R.cohort == lc.ALL].sort_values("rank")
    lev = U[U.dimension == "D-LEVEL"]

    def tg(c):
        return "All 319" if c == lc.ALL else lc.tagged(c, coh)

    lc.write_summary(OID, [
        ["all_319_order", "; ".join(f"{r.rank}. {r.item} {r.share:.2f}" for r in a319.itertuples()), "share selecting each quality (several answers), all 319"],
        ["all_319_top", f"{a319.iloc[0]['item']} '{a319.iloc[0]['item_text_VERBATIM']}' {a319.iloc[0]['share']:.3f}",
         f"lead over second {a319.iloc[0]['top_lead_over_second']:+.3f}; robust {a319.iloc[0]['top_lead_robust_1_96']}"],
        ["groups_read", ng, "usable groups incl. All 319 and the function × level cross"],
        ["top_item_counts", "; ".join(f"{k} {v}" for k, v in top["item"].value_counts().items()), "which quality ranks first, groups"],
        ["top_lead_robust", int(top.top_lead_robust_1_96.astype(bool).sum()), "groups where the first quality leads the second beyond the worst-case bound: "
         + ("; ".join(f"{tg(r.cohort)} ({r.item})" for r in top[top.top_lead_robust_1_96.astype(bool)].itertuples()) or "none")],
        ["class_top3_slots", "; ".join(f"{c} {int(cls_top3.get(c, 0))}" for c in CLS_ORDER), f"of {3 * ng} top-three slots (3 × {ng} groups); class sizes 2 / 5 / 3 items"],
        ["class_median_rank", "; ".join(f"{c} {U[U.class_INFERRED == c]['rank'].median():.1f}" for c in CLS_ORDER), "median rank of the class's items across groups"],
        ["positioning_best", f"{pos_best['item']} rank {int(pos_best['rank'])} in {tg(pos_best['cohort'])}", "best rank any positioning quality reaches in any usable group"],
        ["positioning_in_top3_groups", int(pos[pos["rank"] <= 3].cohort.nunique()), f"of {ng} groups where a positioning quality is in the top three: "
         + ("; ".join(f"{tg(r.cohort)} ({r.item} rank {r.rank})" for r in pos[pos['rank'] <= 3].itertuples()) or "none")],
        ["level_top3", "; ".join(f"{r.group}: " + ", ".join(lev[(lev.cohort == r.cohort) & (lev['rank'] <= 3)].sort_values('rank')['item']) for r in lev[lev['rank'] == 1].itertuples()), "combined level"],
        ["items_median_rank", "; ".join(f"{r.item} {r.median_rank:g} ({r.best_rank}–{r.worst_rank})" for r in I.itertuples()), "median (best–worst) rank across usable groups"],
    ])

    # ---- visual: bump-style dot matrix — items (rows, ordered by all-319 rank) × groups (columns); dot = rank 1–3 with the rank printed
    lc.setup_plot()
    gcols = [g for g in groups if g == lc.ALL or int(coh.loc[g, "n_i"]) >= lc.MIN_N]
    fig, ax = plt.subplots(figsize=(15.5, 6.4))
    mk = {"decision-maker's words (L03)": ("o", lc.C3), "working together": ("s", lc.C1), "vendor's positioning": ("^", lc.C2)}
    for yi, it in enumerate(I["item"]):
        for xi, g in enumerate(gcols):
            r = R[(R.cohort == g) & (R["item"] == it)].iloc[0]
            m, c = mk[r.class_INFERRED]
            if r["rank"] <= 3:
                ax.plot(xi, yi, m, ms=15 - 2 * r["rank"], color=c, mec=lc.INK, mew=0.5)
                ax.text(xi, yi, str(r["rank"]), ha="center", va="center", fontsize=6.5, color="white", fontweight="bold")
            else:
                ax.text(xi, yi, str(r["rank"]), ha="center", va="center", fontsize=6.2, color=lc.MUTED)
    ax.set_yticks(range(len(I)))
    ax.set_yticklabels([f"{r.item} {lc.short(r.item_text_VERBATIM, 44)} [{r.class_INFERRED.split(' (')[0]}]" for r in I.itertuples()], fontsize=7.6)
    ax.set_xticks(range(len(gcols)))
    ax.set_xticklabels([("All 319" if g == lc.ALL else lc.tagged(g, coh, 24)) for g in gcols], rotation=60, ha="right", fontsize=6.6)
    ax.set_ylim(len(I) - 0.5, -0.5)
    ax.set_xlim(-0.6, len(gcols) - 0.4)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0)
    for c, (m, col) in mk.items():
        ax.plot([], [], m, color=col, mec=lc.INK, mew=0.5, ms=8, label=c + " (INFERRED class)")
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=7.6, frameon=False, title="marker = class; number = rank in the group", title_fontsize=7.6)
    ax.set_title("What makes a vendor 'strategic, value-added' (Q1, Baseline): each quality's rank inside every group (top three marked)", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS06 rank within one question (several answers; shares of the same people, never added) · usable groups only (n >= 25) · "
                   "classes authored before results (INFERRED; L03 = lexicon entry's decision-maker words) · groups, not people (R07)", y=0.01)
    fig.subplots_adjust(bottom=0.3)
    lc.save(fig, f"{OID}_ranks.svg")
    print(I.to_string())


if __name__ == "__main__":
    main()
