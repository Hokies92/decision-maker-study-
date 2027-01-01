#!/usr/bin/env python3
"""L20261231-03 — LM06 Cochran–Armitage test for trend, used again unchanged: is the door a superior's referral opens (Q4_4) the door of the
lower levels — and how do the other three referral doors run along level?

Lead named on 2026-12-30 ('Where to look next', fixed before today's results): "PT115 (the door from above): ecological. Named now: does the
superior's referral run against the direct channels inside role level — is it the managers' and directors' door? Q4_4 'Frequently' along
level with Cochran–Armitage (IS/LM06, expressible), prediction: rises toward the lower levels."
Why this vantage: PT115 was read across 39 overlapping groups (CM04, ecological). The vendor's persona key is the title (lexicon L01).
Reading the referral doors along the one ordered person line, manager → director → vice president → C-level, asks whether 'go through the
boss' is a door that exists for the people who have a boss — the plain reading — or whether it is spread across the hierarchy.
Design (stated before results): Q4 'How often do you initiate a meeting after the following types of referrals?' — each of the four
referral sources at its top box ('Frequently'), reconstructed counts round(share × base) for the four combined levels (all n >= 25);
Cochran–Armitage with scores 1–4 (manager low → C-level high), BH across the four sources. Rotation (robustness, stated before results):
the same test inside each function, on the levels with n >= 25 only (IT: manager, director, C-level — vice president 12 shown, not
compared; business: manager, director, vice president — C-level 18 shown, not compared), BH across those eight.
Prediction (fixed 2026-12-30): P1 Q4_4 'Frequently' falls along manager → C-level (z < 0) — held beyond BH; direction only if z < 0
without BH.
Rules: one item at a time (R01); level groups do not overlap (R06); groups below n = 25 shown, never compared (R05); R15 (expected >= 5)
checked; groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261231-03_trends.csv, _cells.csv, _level.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L03_lm06_referral_doors_along_level.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261231-03"
ITEMS = ["Q4_1", "Q4_2", "Q4_3", "Q4_4"]
LINES = {"combined": ["C-LEVEL-MANAGER", "C-LEVEL-DIRECTOR", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-C-LEVEL"],
         "IT": ["C-LEVEL-IT-MANAGER", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-IT-C-LEVEL"],
         "business": ["C-LEVEL-BUS-MANAGER", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-C-LEVEL"]}
SCORE = {"MANAGER": 1, "DIRECTOR": 2, "VICE-PRESIDENT": 3, "C-LEVEL": 4}


def score(c):
    for k in ("VICE-PRESIDENT", "DIRECTOR", "MANAGER"):
        if c.endswith(k):
            return SCORE[k]
    return 4


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    cells, rows = [], []
    for line, groups in LINES.items():
        for it in ITEMS:
            ks, ns, sc, used = [], [], [], []
            for g in groups:
                k, n = lc.k_of(gp, it, g, [4])
                ok = lc.usable(g, coh)
                cells.append({"line": line, "item": it, "label": lc.item_text(it, qm), "cohort": g, "level": coh.loc[g, "label"], "n": n, "k_frequently": k,
                              "share_frequently": round(k / n, 4), "compared": ok})
                if ok:
                    ks.append(k), ns.append(n), sc.append(score(g)), used.append(coh.loc[g, "label"])
            t = lc.cochran_armitage(ks, ns, sc)
            rows.append({"line": line, "item": it, "label": lc.item_text(it, qm), "levels_compared": " → ".join(used), "z": round(t["z"], 4), "p_trend": round(t["p_trend"], 6),
                         "p_departure": round(t["p_departure"], 6) if t["p_departure"] == t["p_departure"] else "", "min_expected": round(t["min_expected"], 2),
                         "expected_ok": t["expected_ok"], "shares": " → ".join(f"{k / n:.2f}" for k, n in zip(ks, ns)), "combo_id": f"IS03:{it}"})
    T = pd.DataFrame(rows)
    T["family"] = np.where(T.line == "combined", "primary", "rotation")
    T["p_bh"] = 0.0
    for fam in ("primary", "rotation"):
        m = T.family == fam
        T.loc[m, "p_bh"] = np.round(lc.bh(T.loc[m, "p_trend"].values), 6)
    lc.write_csv(T, f"{OID}_trends.csv")
    C = pd.DataFrame(cells)
    lc.write_csv(C, f"{OID}_cells.csv")
    P = T[T.line == "combined"].set_index("item")
    q4 = P.loc["Q4_4"]
    v = "held" if (q4.z < 0 and q4.p_bh < 0.05) else ("direction only" if q4.z < 0 else "not held")
    rot = T[T.line != "combined"]
    lc.write_summary(OID, [
        ["combined", "; ".join(f"{r.item} {lc.short(r.label, 34)}: {r.shares} (z {r.z:+.2f}, p {r.p_trend:.4f}, BH {r.p_bh:.4f})" for r in P.reset_index().itertuples()), "'Frequently' share, manager → director → vice president → C-level; Cochran–Armitage, BH across 4"],
        ["p1_superior_lower_levels", v, f"P1 (fixed 2026-12-30): Q4_4 falls toward C-level — z {q4.z:+.2f}, p {q4.p_trend:.4f}, BH {q4.p_bh:.4f}; shares {q4.shares}"],
        ["beyond_bh", f"{int((P.p_bh < 0.05).sum())} of 4", "referral sources with a trend along level beyond BH (combined levels)"],
        ["rotation", "; ".join(f"{r.line} {r.item}: {r.shares} (z {r.z:+.2f}, BH {r.p_bh:.3f})" for r in rot.itertuples()), "inside each function, levels n >= 25 only; BH across 8"],
        ["rotation_q4_4_direction", "; ".join(f"{r.line}: z {r.z:+.2f}" for r in rot[rot.item == 'Q4_4'].itertuples()), "Q4_4 inside each function"],
        ["expected_ok", f"{int(T.expected_ok.sum())} of {len(T)}", "tests with every expected count >= 5 (R15)"],
        ["not_compared", "IT vice president (12); business C-level (18)", "shown in the cells file, never in a test (R05)"],
    ])

    # ---- visual: four small panels, one per referral source; three lines (combined solid, IT dashed, business dotted)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 4, figsize=(12.5, 3.9), sharey=True)
    sty = {"combined": ("-", "o", lc.INK), "IT": ("--", "s", lc.C1), "business": (":", "^", lc.C2)}
    for ax, it in zip(axes, ITEMS):
        for line in LINES:
            s = C[(C.line == line) & (C["item"] == it)].copy()
            s["x"] = s.cohort.map(score)
            ls, mk, col = sty[line]
            ok = s[s.compared]
            ax.plot(ok.x, ok.share_frequently, ls=ls, marker=mk, color=col, lw=1.4, ms=5, label=line)
            for r in s[~s.compared].itertuples():
                ax.scatter(r.x, r.share_frequently, marker=mk, facecolor="white", edgecolor=col, s=30, zorder=3)
        r = T[(T.line == "combined") & (T["item"] == it)].iloc[0]
        ax.set_title(f"{it} · {lc.short(lc.item_text(it, qm), 30)}\ncombined z {r.z:+.2f}, BH {r.p_bh:.3f}", fontsize=8.5, loc="left")
        ax.set_xticks([1, 2, 3, 4])
        ax.set_xticklabels(["Mgr", "Dir", "VP", "C"], fontsize=8)
        ax.set_ylim(0, 0.8)
        ax.grid(axis="y", color=lc.GRID, lw=0.6)
    axes[0].set_ylabel("share initiating a meeting 'Frequently'")
    axes[0].legend(frameon=False, fontsize=7.5, loc="upper left")
    fig.suptitle(f"Referral doors along level: a superior's referral (Q4_4) — {v} (prediction: falls toward C-level)", x=0.01, y=1.06, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM06 Cochran–Armitage trend (scores manager 1 → C-level 4), BH across four sources; open markers = group below n = 25, shown, not compared "
              "(R05) · counts reconstructed as share × base · groups, not people (R07) · readings INFERRED", y=-0.03)
    lc.save(fig, f"{OID}_level.svg")


if __name__ == "__main__":
    main()
