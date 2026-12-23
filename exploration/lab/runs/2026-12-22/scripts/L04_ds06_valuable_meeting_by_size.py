#!/usr/bin/env python3
"""L20261222-04 — DS06 rank items within one question: what makes a meeting valuable (Q11, Agree), ranked inside each company-size
and revenue band — the mirror of the agenda received (L20261222-03).

Question (analytical; lead named on 2026-12-21: PT78 rotated to what is valued). L20261222-03 reads the agenda decision-makers receive
along company size and revenue; this reads what they value in a meeting along the same lines. Does the larger customer value something
else — or does every band put the salesperson who understands the business issues first and the compelling presentation or demo
last? Valued and received are shown side by side as a mirror across the same line, never subtracted or divided (R01).
Method: DS06 rank items within one question (register; Agresti 2013). Combination DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7
(valid.csv): same stem, same several-answer format, same base (319). Q11_7 'Other' (0 selected in every group) kept in the data file,
left out of the ranks. Within each group: items ranked by share selecting; two adjacent items are 'apart' only when their difference
exceeds 1.96 × the worst-case standard error for two shares of the same people (Scott's review standard, lab_common.bound_check);
otherwise tied. Lines: D-EMPLOYEES and D-REVENUE (bands with n >= 25 ranked; bands below 25 shown only, R05); beside them the count,
over all 39 groups (n >= 25) of 11 non-overlapping dimensions, of groups where each item is first or last. Groups are read against
themselves, never tested against each other (R06 not engaged).
Writes outputs/L20261222-04_ranks.csv, _ranks.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L04_ds06_valuable_meeting_by_size.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261222-04"
ITEMS = [f"Q11_{i}" for i in range(1, 7)]
COMBO = "DS06:" + "+".join(f"Q11_{i}" for i in range(1, 8))
SHORT = {"Q11_1": "helps me think how to solve a business problem", "Q11_2": "paints a clear picture of a future vision",
         "Q11_3": "shows they understand my business issues…", "Q11_4": "shares insights I did not consider before",
         "Q11_5": "understands my role and my problems", "Q11_6": "the presentation or demo was compelling"}


def main():
    assert COMBO in set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    lines = ["D-EMPLOYEES", "D-REVENUE"]
    sel = [lc.ALL] + [g for d in lines for g in lc.ORDERED[d]]
    g39 = lc.groups39(coh)
    rows = []
    for g in dict.fromkeys(sel + g39):
        n = int(coh.loc[g, "n_i"])
        sh = {i: lc.sel_share(gp, i, g) for i in ITEMS}
        order = sorted(ITEMS, key=lambda i: (-sh[i], i))
        for rank, i in enumerate(order, 1):
            nxt = order[rank] if rank < len(order) else None
            apart = lc.bound_check(sh[i], sh[nxt], n)[2] if nxt else None
            lo, hi = lc.wilson(sh[i], n)
            rows.append({"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "usable": lc.usable(g, coh),
                         "in_lines": g in sel, "item": i, "item_label_VERBATIM": lc.item_text(i, qm), "share": round(sh[i], 4), "wilson_lo": round(lo, 4),
                         "wilson_hi": round(hi, 4), "rank": rank, "next_item": nxt or "", "apart_from_next": "" if apart is None else bool(apart and lc.usable(g, coh)),
                         "combo_id": COMBO})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_ranks.csv")
    U = D[D.usable & D.cohort.isin(g39)]
    first = U[U["rank"] == 1]["item"].value_counts()
    last = U[U["rank"] == 6]["item"].value_counts()
    # last apart from the fifth: the item ranked 5 is 'apart' from the next (rank 6)
    last_apart = U[(U["rank"] == 5) & (U.apart_from_next == True)]  # noqa: E712
    first_apart = U[(U["rank"] == 1) & (U.apart_from_next == True)]  # noqa: E712
    a = D[D.cohort == lc.ALL].sort_values("rank")

    def line(dim):
        out = []
        for g in lc.ORDERED[dim]:
            x = D[(D.cohort == g)].sort_values("rank")
            if not x.usable.iloc[0]:
                continue
            out.append(f"{lc.short(coh.loc[g, 'label'], 26)}: " + " > ".join(f"{r['item'].split('_')[1]} {r.share:.2f}" for _, r in x.iterrows()))
        return " | ".join(out)
    lc.write_summary(OID, [
        ["all_319", " > ".join(f"{r['item']} {r.share:.3f}" for _, r in a.iterrows()), "Q11 share selecting, ranked"],
        ["employees", line("D-EMPLOYEES"), "item number and share, ranked within each band (smallest → largest)"],
        ["revenue", line("D-REVENUE"), "the four bands with n >= 25, low → high"],
        ["groups", int(U.cohort.nunique()), "groups (n >= 25) of 11 non-overlapping dimensions"],
        ["first_by_item", "; ".join(f"{k} {v}" for k, v in first.items()), "groups where the item ranks first"],
        ["last_by_item", "; ".join(f"{k} {v}" for k, v in last.items()), "groups where the item ranks last"],
        ["demo_last_apart", int((last_apart.next_item == "Q11_6").sum()), f"groups of {U.cohort.nunique()} where Q11_6 ranks last AND sits below the fifth beyond the worst-case bound"],
        ["first_apart", "; ".join(f"{k} {v}" for k, v in first_apart["item"].value_counts().items()) or "none", "groups where the first item leads the second beyond the worst-case bound"],
        ["demo_range", f"{U[U['item'] == 'Q11_6'].share.min():.3f}–{U[U['item'] == 'Q11_6'].share.max():.3f}", "Q11_6 across the 39 groups"],
        ["issues_range", f"{U[U['item'] == 'Q11_3'].share.min():.3f}–{U[U['item'] == 'Q11_3'].share.max():.3f}", "Q11_3 across the 39 groups"],
        ["shown_only", "; ".join(f"{coh.loc[g, 'label']} (n {int(coh.loc[g, 'n_i'])}) first {D[(D.cohort == g) & (D['rank'] == 1)]['item'].iloc[0]}"
                                  for g in sel if not lc.usable(g, coh)), "below 25: shown, not compared (R05)"],
    ])

    # ---- visual: slope-style rank chart, one column per band (size then revenue), one line per item, share printed
    lc.setup_plot()
    cols = [lc.ALL] + [g for d in lines for g in lc.ORDERED[d] if lc.usable(g, coh)]
    fig, ax = plt.subplots(figsize=(13, 6.6))
    marks = ["o", "s", "D", "^", "v", "P"]
    colors = [lc.C1, lc.C3, lc.C5, lc.C6, lc.C4, lc.C2]
    for k, (i, m, c) in enumerate(zip(ITEMS, marks, colors)):
        xs, ys = [], []
        for j, g in enumerate(cols):
            r = D[(D.cohort == g) & (D["item"] == i)].iloc[0]
            xs.append(j)
            ys.append(r["rank"])
            ax.text(j + 0.12, r["rank"], f"{r.share:.2f}", va="center", fontsize=7)
        ax.plot(xs, ys, marker=m, color=c, mec=lc.INK, ms=7, lw=1.6 if i in ("Q11_3", "Q11_6") else 0.9, ls="-" if i != "Q11_6" else "--",
                label=f"{i} {SHORT[i]}")
    ax.axvline(0.5, color=lc.GRID, lw=1)
    ax.axvline(3.5, color=lc.GRID, lw=1)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(["All 319"] + [f"{lc.short(coh.loc[g, 'label'], 18)}\n(n {int(coh.loc[g, 'n_i'])})" for g in cols[1:]], fontsize=7.2, rotation=25, ha="right")
    ax.text(2, 0.35, "company size (employees) →", ha="center", fontsize=8)
    ax.text(5.5, 0.35, "company revenue →", ha="center", fontsize=8)
    ax.set_yticks(range(1, 7))
    ax.set_yticklabels([f"rank {k}" for k in range(1, 7)])
    ax.set_ylim(6.5, 0.1)
    ax.set_xlim(-0.3, len(cols) - 0.4)
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), frameon=False, fontsize=7.6, title="Q11 'What would you consider a valuable meeting…' (VERBATIM, abridged)", title_fontsize=7.6)
    ax.set_title("What makes a meeting valuable, ranked inside each company-size and revenue band (share selecting printed beside each marker)", loc="left", fontsize=9.6)
    lc.footer(fig, f"{OID} · DS06 rank items within one question (Agresti 2013), {COMBO} · ranks by share selecting; adjacent items 'apart' only beyond the worst-case bound "
                   "(data file) · revenue bands below n 25 left out (R05) · the mirror of L20261222-03 across the valued / received line — never subtracted (R01) · marker shape and "
                   "line style per item, not colour alone · groups, not people (R07)", y=0.0)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    lc.save(fig, f"{OID}_ranks.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
