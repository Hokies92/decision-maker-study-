#!/usr/bin/env python3
"""L20261221-04 — Top-box and top-two-box share (DS03) of the three one-answer frequency questions the trend method could not read —
how often meetings are valuable (Q9, Agree), how often decision-makers accept a follow-on meeting (Q10, Agree), how often they choose the
vendor who turned a vision into a clear path to value (Q16, Vision) — along how often they meet salespeople, and along level.

Question (analytical; rotation of PT76, gap named on 2026-12-20 as P20261220-02). Yesterday no yes/no answer from Baseline to Case moved
with contact frequency; Q9, Q10 and Q16 were left out because the data register holds no yes/no field for them. The register does hold
DS03 for each (valid.csv): the share at the favourable end of the scale. Read from the decision-maker's side: do those who meet
salespeople weekly find meetings valuable more often, accept follow-ons more often, choose the vendor who built the path more often?

Method: DS03 (register; Dillman, Smyth & Christian 2014): top box = 'Frequently' (option 4), top two = 'Occasionally' or 'Frequently'
(options 3–4) — the cut is a choice and is reported (register caveat). Wilson 95% intervals (IS01, precision only). Lines: contact
frequency (three groups, 148 / 115 / 56) and level (manager → C-level), each one ordered, non-overlapping dimension (R06), all n >= 25
(R05). Reading rule fixed before results, descriptive and conservative (no trend test: the register gap P20261220-02 stands): a line
'steps' on a measure only when the Wilson intervals of its lowest and highest group do not overlap; otherwise 'no step shown'. Each
question read on its own (R01). Combinations DS03:Q9, DS03:Q10, DS03:Q16 (valid.csv).
Writes outputs/L20261221-04_shares.csv, _steps.csv, _outcomes.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L04_ds03_meeting_outcomes_by_contact.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-04"
ITEMS = ["Q9", "Q10", "Q16"]
LINES = ["D-CONTACTFREQ", "D-LEVEL"]
LNAME = {"D-CONTACTFREQ": "how often they meet salespeople (low → high)", "D-LEVEL": "level (manager → C-level)"}
CUTS = {"top box ('Frequently')": [4], "top two ('Occasionally' or 'Frequently')": [3, 4]}
SHORT = {"Q9": "meetings valuable, live up to expectations", "Q10": "accept follow-on meetings", "Q16": "choose the vendor who turned a vision into a path"}


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    rows = []
    for it in ITEMS:
        assert f"DS03:{it}" in valid
        for line in ["ALL"] + LINES:
            cids = [lc.ALL] if line == "ALL" else [c for c in lc.ORDERED[line] if lc.usable(c, coh)]
            for pos, c in enumerate(cids):
                n = int(coh.loc[c, "n_i"])
                r = {"item": it, "stem_VERBATIM": lc.stem(it, qm), "line": line, "position": pos, "cohort": c, "group": coh.loc[c, "label"] if c != lc.ALL else "All 319", "n": n,
                     "occasionally": round(lc.top_share(gp, it, c, [3]), 4), "combo_id": f"DS03:{it}"}
                for k, (cut, opts) in enumerate(CUTS.items()):
                    s = lc.top_share(gp, it, c, opts)
                    lo, hi = lc.wilson(s, n)
                    key = "top" if k == 0 else "top2"
                    r.update({key: round(s, 4), f"{key}_lo": round(lo, 4), f"{key}_hi": round(hi, 4)})
                rows.append(r)
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_shares.csv")
    steps = []
    for it in ITEMS:
        for line in LINES:
            sub = D[(D["item"] == it) & (D.line == line)].sort_values("position")
            f, l = sub.iloc[0], sub.iloc[-1]
            for key in ("top", "top2"):
                sep = (l[f"{key}_lo"] > f[f"{key}_hi"]) or (f[f"{key}_lo"] > l[f"{key}_hi"])
                steps.append({"item": it, "line": line, "cut": key, "low_group": f.group, "high_group": l.group, "low": f[key], "high": l[key],
                              "change": round(l[key] - f[key], 4), "step_shown": bool(sep), "shares": "; ".join(f"{v:.3f}" for v in sub[key])})
    ST = pd.DataFrame(steps)
    a = D[D.line == "ALL"].set_index("item")
    lc.write_csv(ST.assign(output_id=OID), f"{OID}_steps.csv")
    rows = [["all_319", "; ".join(f"{it} top {a.loc[it, 'top']:.3f} / top two {a.loc[it, 'top2']:.3f} / occasionally {a.loc[it, 'occasionally']:.3f}" for it in ITEMS),
             "Q9 valuable; Q10 follow-on accepted; Q16 chose the vendor who turned a vision into a path"],
            ["steps_shown", int(ST.step_shown.sum()), f"of {len(ST)} (3 questions × 2 lines × 2 cuts); a step = Wilson intervals of the lowest and highest group do not overlap"]]
    for line in LINES:
        sub = ST[(ST.line == line) & (ST.cut == "top")]
        rows.append([f"top_{line.replace('D-', '').lower()}", "; ".join(f"{r.item} {r.shares}" for r in sub.itertuples()), f"'Frequently', {LNAME[line]}"])
        sub2 = ST[(ST.line == line) & (ST.cut == "top2")]
        rows.append([f"top2_{line.replace('D-', '').lower()}", "; ".join(f"{r.item} {r.shares}" for r in sub2.itertuples()), f"'Occasionally' or 'Frequently', {LNAME[line]}"])
    shown = ST[ST.step_shown]
    rows.append(["steps", "; ".join(f"{r.item} {r.cut} along {r.line.replace('D-', '').lower()}: {r.low:.2f} → {r.high:.2f}" for r in shown.itertuples()) or "none", "steps beyond the Wilson rule"])
    rows.append(["occasionally_majority", "; ".join(f"{it} {'yes' if a.loc[it, 'occasionally'] > 0.5 else 'no'}" for it in ITEMS), "'Occasionally' alone above half of all 319"])
    lc.write_summary(OID, rows)

    # ---- visual: 3 questions × 2 lines; top box and top two with Wilson intervals; distinct markers
    lc.setup_plot()
    fig, axes = plt.subplots(2, 3, figsize=(16, 9.5), sharey=True)
    for i, line in enumerate(LINES):
        for j, it in enumerate(ITEMS):
            ax = axes[i, j]
            sub = D[(D["item"] == it) & (D.line == line)].sort_values("position")
            x = np.arange(len(sub))
            for key, m, c, lab in [("top2", "s", lc.C6, "Occasionally or Frequently"), ("top", "o", lc.C1, "Frequently")]:
                ax.errorbar(x, sub[key], yerr=[sub[key] - sub[f"{key}_lo"], sub[f"{key}_hi"] - sub[key]], marker=m, color=c, mec=lc.INK, ms=7, capsize=3, lw=1.4,
                            ls="-" if key == "top" else "--", label=lab)
                for xi, v in zip(x, sub[key]):
                    ax.text(xi + 0.08, v, f"{v:.2f}", fontsize=7.4, va="center")
            al = a.loc[it]
            ax.axhline(al.top, color=lc.C1, lw=0.7, ls=":")
            ax.axhline(al.top2, color=lc.C6, lw=0.7, ls=":")
            ax.set_xticks(x)
            ax.set_xticklabels([f"{lc.short(g, 22)}\n(n {n})" for g, n in zip(sub.group, sub.n)], fontsize=7.4)
            ax.set_xlim(-0.4, len(sub) - 0.3)
            ax.set_ylim(0, 1.0)
            ax.grid(axis="y", color=lc.GRID, lw=0.5)
            st = ST[(ST["item"] == it) & (ST.line == line)]
            flag = "; ".join(f"{'step' if r.step_shown else 'no step'} ({'top' if r.cut == 'top' else 'top two'})" for r in st.itertuples())
            ax.set_title(f"{it} · {SHORT[it]}\nalong {LNAME[line]}\n{flag}", loc="left", fontsize=8.6)
            if j == 0:
                ax.set_ylabel("Share of the group")
            if i == 0 and j == 0:
                ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    fig.suptitle("Do meetings become valuable, followed up, and won by the vendor who built the path as contact grows? (dotted lines: all 319)", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · DS03 top-box and top-two-box share (Dillman, Smyth & Christian 2014), DS03:Q9, DS03:Q10, DS03:Q16 · Wilson 95% intervals · 'step' only when the lowest and "
                   "highest group's intervals do not overlap (rule fixed before results; no trend test, register gap P20261220-02) · marker and line style per cut, values printed · "
                   "groups, not people (R07)", y=0.0)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lc.save(fig, f"{OID}_outcomes.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
