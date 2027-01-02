#!/usr/bin/env python3
"""L20270101-02 — LM16 ordinal dominance (Agresti's ordinal superiority / Cliff's delta, Brunner–Munzel test), used again unchanged, on the
middle against the ends: is a superior's referral the door of the middle of the hierarchy (PT118) — and is it also the door of the middle-sized
company, or does the shape belong to the hierarchy alone?

Lead named on 2026-12-31 ('Where to look next', fixed before today's results): "PT118 (the superior's referral is the middle's door) rests on
one ordered line. Rotation named now: the same inverted U along company size (employees, three groups) — does the referral from above peak in
mid-size companies? Prediction: no curvature along size (the shape belongs to the hierarchy, not the company)."
Why this statistic (chosen today, before results): PT118 was read on 2026-12-31 from the 'Frequently' shares only (Cochran–Armitage z +0.16;
the curvature was read from shares, not tested). Ordinal dominance tests the whole four-point answer (Never → Frequently) of the middle against
the two ends pooled, so the inverted U becomes one test: delta = P(middle answers higher) − P(ends answer higher).
Design (stated before results): Q4 'How often do you initiate a meeting after the following types of referrals?' four sources (VERBATIM). Two
lines, groups that do not overlap inside each (R06), all n >= 25 (R05):
  level    — middle = director (151) + vice president (42); ends = manager (74) + C-level (52)   [replication of PT118 on the full answer]
  size     — middle = 5,000 to 19,999 employees (94); ends = 1,000 to 4,999 (96) + 20,000 or more (129)   [the rotation named in advance]
Counts reconstructed round(share × base), summed within ONE item only (R01). Brunner–Munzel p per item × line; BH across the 8 tests.
Companion: the Cochran–Armitage departure-from-linear-trend chi-square on the 'Frequently' share (1 df along size; 2 df along level), so the
2026-12-31 reading of curvature gets the test it lacked.
Predictions (P2 fixed 2026-12-31; P1 fixed today before results): P1 level: Q4_4 middle above the ends (delta > 0, p < 0.05). P2 size: Q4_4
no peak in the middle (Brunner–Munzel p >= 0.05 and departure p >= 0.05).
Rules: one item at a time (R01); pooled groups never overlap (R06); groups, not people (R07). No respondent is given a role level or stakeholder
type. The study date is not used.
Writes outputs/L20270101-02_tests.csv, _shares.csv, _middle.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L02_lm16_the_middle_door_along_size.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-02"
ITEMS = ["Q4_1", "Q4_2", "Q4_3", "Q4_4"]
LINES = {
    "level": {"order": lc.ORDERED["D-LEVEL"], "middle": ["C-LEVEL-DIRECTOR", "C-LEVEL-VICE-PRESIDENT"], "ends": ["C-LEVEL-MANAGER", "C-LEVEL-C-LEVEL"]},
    "size": {"order": lc.ORDERED["D-EMPLOYEES"], "middle": ["C-EMPLOYEES-5-000-TO-19-999-EMPLOYEES"],
             "ends": ["C-EMPLOYEES-1-0000-TO-4-999-EMPLOYEES", "C-EMPLOYEES-20-000-EMPLOYEES"]},
}


def cnt(gp, it, groups):
    """Reconstructed counts over the four substantive options, summed across non-overlapping groups within one item."""
    tot = np.zeros(4)
    for g in groups:
        n = lc.base_n(gp, it, g)
        tot += np.array(lc.counts(gp, it, g, n, options=[1.0, 2.0, 3.0, 4.0]), float)
    return tot


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    rows, shares = [], []
    for ln, spec in LINES.items():
        for g in spec["order"]:
            assert lc.usable(g, coh)
        for it in ITEMS:
            mid, ends = cnt(gp, it, spec["middle"]), cnt(gp, it, spec["ends"])
            od = lc.ordinal_dominance(mid, ends)
            kn = [lc.k_of(gp, it, g, [4]) for g in spec["order"]]
            ca = lc.cochran_armitage([k for k, _ in kn], [n for _, n in kn])
            rows.append({"line": ln, "item": it, "label": lc.item_text(it, qm), "middle_n": int(mid.sum()), "ends_n": int(ends.sum()),
                         "middle_frequently": round(mid[3] / mid.sum(), 4), "ends_frequently": round(ends[3] / ends.sum(), 4),
                         "delta": round(od["delta"], 4), "p_middle_higher": round(od["p_x_gt_y"], 4), "p_ends_higher": round(od["p_y_gt_x"], 4),
                         "p_tie": round(od["p_tie"], 4), "p_bm": round(od["p"], 6), "departure_chi2": round(ca["chi2_departure"], 4),
                         "departure_df": ca["df_departure"], "p_departure": round(ca["p_departure"], 6), "trend_z": round(ca["z"], 4),
                         "expected_ok": ca["expected_ok"], "combo_id": f"IS03:{it}"})
            for g, (k, n) in zip(spec["order"], kn):
                shares.append({"line": ln, "item": it, "cohort": g, "group": coh.loc[g, "label"], "n": n, "frequently": round(k / n, 4),
                               "part": "middle" if g in spec["middle"] else "end"})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p_bm.values), 6)
    T["p_departure_bh"] = np.round(lc.bh(T.p_departure.values), 6)
    lc.write_csv(T, f"{OID}_tests.csv")
    Sh = pd.DataFrame(shares)
    lc.write_csv(Sh, f"{OID}_shares.csv")
    t = T.set_index(["line", "item"])
    a, b = t.loc[("level", "Q4_4")], t.loc[("size", "Q4_4")]
    p1 = "held" if (a.delta > 0 and a.p_bm < 0.05) else ("direction only" if a.delta > 0 else "not held")
    p2 = "held" if (b.p_bm >= 0.05 and b.p_departure >= 0.05) else "not held"
    bb = T[T.p_bh < 0.05]
    lc.write_summary(OID, [
        ["groups", "level: middle director + vice president 193, ends manager + C-level 126; size: middle 5,000–19,999 94, ends 1,000–4,999 + 20,000+ 225",
         "non-overlapping groups pooled within one item (R01, R06); all n >= 25"],
        ["p1_level_middle", p1, f"P1 (fixed today): Q4_4 level — delta {a.delta:+.3f} (middle higher {a.p_middle_higher:.2f}, ends higher {a.p_ends_higher:.2f}), "
                                f"Brunner–Munzel p {a.p_bm:.4f}, BH {a.p_bh:.4f}; departure from linear trend p {a.p_departure:.4f}"],
        ["p2_size_no_peak", p2, f"P2 (fixed 2026-12-31): Q4_4 size — delta {b.delta:+.3f}, Brunner–Munzel p {b.p_bm:.4f}; departure from linear trend p {b.p_departure:.4f}; "
                                f"'Frequently' {' → '.join(f'{x:.2f}' for x in Sh[(Sh.line == 'size') & (Sh['item'] == 'Q4_4')].frequently)}"],
        ["by_item", "; ".join(f"{r.line} {r.item}: delta {r.delta:+.3f} (p {r.p_bm:.4f}, BH {r.p_bh:.4f}; departure p {r.p_departure:.4f})" for r in T.itertuples()),
         "middle against ends, whole four-point answer"],
        ["beyond_bh", f"{len(bb)} of {len(T)}", "; ".join(f"{r.line} {r.item} delta {r.delta:+.3f}" for r in bb.itertuples()) or "none"],
        ["departure_below_05", f"{int((T.p_departure < 0.05).sum())} of {len(T)}",
         "; ".join(f"{r.line} {r.item} χ² {r.departure_chi2:.2f} df {r.departure_df} p {r.p_departure:.4f}" for r in T[T.p_departure < 0.05].itertuples()) or "none"],
        ["level_q4_4_shares", " → ".join(f"{x:.2f}" for x in Sh[(Sh.line == 'level') & (Sh['item'] == 'Q4_4')].frequently), "manager → director → vice president → C-level, 'Frequently'"],
        ["expected_ok", f"{int(T.expected_ok.sum())} of {len(T)}", "departure tests with every expected count >= 5 (R15)"],
    ])

    # ---- visual: left, 'Frequently' along each line (middle marked); right, delta per item and line with the BM p
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    mk = dict(zip(ITEMS, ["o", "s", "^", "D"]))
    col = dict(zip(ITEMS, [lc.C6, lc.C3, lc.C4, lc.C2]))
    xpos = {"level": [0, 1, 2, 3], "size": [5, 6.5, 8]}
    for ln in LINES:
        for it in ITEMS:
            s = Sh[(Sh.line == ln) & (Sh["item"] == it)]
            ax.plot(xpos[ln], s.frequently, color=col[it], lw=1.4 if it == "Q4_4" else 0.8, ls="-" if it == "Q4_4" else ":", marker=mk[it], ms=6,
                    label=f"{it} {lc.short(lc.item_text(it, qm), 30)}" if ln == "level" else None)
        for x, r in zip(xpos[ln], Sh[(Sh.line == ln) & (Sh["item"] == "Q4_4")].itertuples()):
            ax.text(x, r.frequently + 0.025, f"{r.frequently:.2f}", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_xticks(xpos["level"] + xpos["size"])
    ax.set_xticklabels(["Manager\n(end)", "Director\n(middle)", "Vice pres.\n(middle)", "C-level\n(end)", "1,000–4,999\n(end)", "5,000–19,999\n(middle)", "20,000+\n(end)"], fontsize=8)
    ax.axvline(4, color=lc.MUTED, lw=0.6, ls="--")
    ax.text(1.5, 0.66, "role level", ha="center", fontsize=9, color=lc.MUTED)
    ax.text(6.5, 0.66, "company size (employees)", ha="center", fontsize=9, color=lc.MUTED)
    ax.set_ylim(0, 0.7)
    ax.set_ylabel("'Frequently' initiate a meeting after the referral")
    ax.legend(frameon=False, fontsize=7.5, loc="lower center", ncol=2)
    ax.grid(axis="y", color=lc.GRID, lw=0.5)
    ax = axes[1]
    lab = [f"{r.line} · {r.item}" for r in T.itertuples()]
    y = np.arange(len(T))
    for j, r in enumerate(T.itertuples()):
        ax.barh(j, r.delta, color=lc.C1 if r.line == "level" else lc.C5, hatch="" if r.line == "level" else "//", edgecolor=lc.INK, lw=0.5, height=0.6)
        ax.text(0.205, j, f"p {r.p_bm:.3f} · BH {r.p_bh:.3f}" + (" *" if r.p_bh < 0.05 else ""), va="center", fontsize=7.5,
                fontweight="bold" if r.p_bh < 0.05 else "normal")
    ax.axvline(0, color=lc.INK, lw=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(lab, fontsize=8)
    ax.set_ylim(len(T) - 0.5, -0.5)
    ax.set_xlim(-0.2, 0.36)
    ax.set_xlabel("delta = P(middle higher) − P(ends higher), whole answer")
    fig.suptitle(f"Is a superior's referral the middle's door? Level: delta {a.delta:+.2f} (p {a.p_bm:.3f}) · size: delta {b.delta:+.2f} (p {b.p_bm:.3f})",
                 x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM16 ordinal dominance (Cliff's delta; Brunner–Munzel), middle against the two ends pooled within one item · level bars solid, size "
              "bars hatched · BH across 8 · counts reconstructed as share × base · groups, not people (R07) · readings INFERRED", y=0.0)
    lc.save(fig, f"{OID}_middle.svg")


if __name__ == "__main__":
    main()
