#!/usr/bin/env python3
"""L20270101-01 — DS03 top-box and top-two-box share, translated from the meeting and the material to the door: do the decision-makers who
meet salespeople most often answer in stronger terms, not different ones, about how they let salespeople in (Q3 channels, Q4 referrals)?

Lead named on 2026-12-31 ('Where to look next', fixed before today's results): "PT116 is now emerging on two vantages. What would limit it:
if the weekly group's louder top box is a response style, it should appear on items where the other groups disagree too. Named now: the
same top-box-only rise along contact at Access (Q3 channels, Q4 referrals) — prediction: top box weekly-highest on more items than top two
in both."
Why this vantage: at the door the vendor chooses the channel. If the customers a vendor meets weekly also answer the door questions at the
top of the scale without a different view, the 'louder' reading travels from the room to the door; if not, it belongs to the room.
Design (stated before results; carried unchanged from L20261231-04, commit 58ede7e): Q3 (six channels, Never → Frequently) and Q4 (four
referral sources, Never → Frequently). For each item and the three contact-frequency groups (quarterly-to-monthly 148, monthly-to-weekly
115, weekly or more 56): top-box share ('Frequently') and top-two share ('Occasionally' or 'Frequently'). 'Rises' (fixed): the weekly
group's share is above both other groups'. Count of items rising, top box against top two, per grid. Cochran–Armitage along the three
groups for every item × cut (scores 1–3), BH across all 20 main tests; where any expected count is below 5 (R15) the exact conditional trend
test gives the p instead. Companion (stated before results): the bottom box ('Never'), since PT81 reads the weekly group at both ends.
Predictions (fixed 2026-12-31): P1 Q3: top box weekly-highest on more items than top two; P2 Q4: the same.
Rules: one item and cut at a time, never a difference between items (R01); contact groups do not overlap (R06), all n >= 25 (R05); groups,
not people (R07); the cut is a choice, both reported (DS03). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20270101-01_items.csv, _grids.csv, _contact.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L01_ds03_louder_at_the_door.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-01"
GRIDS = {"Q3": [f"Q3_{i}" for i in range(1, 7)], "Q4": [f"Q4_{i}" for i in range(1, 5)]}
CUTS = {"top box": [4], "top two": [3, 4], "bottom box": [1]}
G = lc.ORDERED["D-CONTACTFREQ"]


def main():
    gp = lc.gate_profile()
    qm = lc.question_map()
    coh = lc.cohorts()
    rows = []
    for q, items in GRIDS.items():
        for it in items:
            for cut, opts in CUTS.items():
                kn = [lc.k_of(gp, it, g, opts) for g in G]
                sh = [k / n for k, n in kn]
                t = lc.cochran_armitage([k for k, _ in kn], [n for _, n in kn])
                if not t["expected_ok"]:  # R15: below an expected count of 5 the exact conditional trend test replaces the asymptotic one
                    t["p_trend"] = lc.exact_trend([k for k, _ in kn], [n for _, n in kn])
                rows.append({"grid": q, "item": it, "label": lc.item_text(it, qm), "cut": cut, "quarterly": round(sh[0], 4), "monthly": round(sh[1], 4),
                             "weekly": round(sh[2], 4), "weekly_highest": bool(sh[2] > sh[0] and sh[2] > sh[1]), "z": round(t["z"], 4), "p_trend": round(t["p_trend"], 6),
                             "expected_ok": t["expected_ok"], "p_method": "asymptotic" if t["expected_ok"] else "exact (R15)", "combo_id": f"DS03:{it}"})
    T = pd.DataFrame(rows)
    main_tests = T.cut.isin(["top box", "top two"])
    T["p_bh"] = np.nan
    T.loc[main_tests, "p_bh"] = np.round(lc.bh(T.loc[main_tests, "p_trend"].values), 6)
    T.loc[~main_tests, "p_bh"] = np.round(lc.bh(T.loc[~main_tests, "p_trend"].values), 6)
    lc.write_csv(T, f"{OID}_items.csv")
    gr = []
    for q in GRIDS:
        for cut in CUTS:
            s = T[(T.grid == q) & (T.cut == cut)]
            if len(s):
                gr.append({"grid": q, "cut": cut, "items": len(s), "weekly_highest": int(s.weekly_highest.sum()), "z_positive": int((s.z > 0).sum()),
                           "beyond_bh": int((s.p_bh < 0.05).sum()), "median_weekly_minus_quarterly": round(float((s.weekly - s.quarterly).median()), 4)})
    R = pd.DataFrame(gr)
    lc.write_csv(R, f"{OID}_grids.csv")
    r = R.set_index(["grid", "cut"])

    def pv(q):
        a, b = r.loc[(q, "top box"), "weekly_highest"], r.loc[(q, "top two"), "weekly_highest"]
        return ("held" if a > b else "not held"), f"weekly highest: top box {a} of {r.loc[(q, 'top box'), 'items']}, top two {b}"
    p1, p2 = pv("Q3"), pv("Q4")
    bb = T[main_tests & (T.p_bh < 0.05)]
    lc.write_summary(OID, [
        ["groups", "; ".join(f"{coh.loc[g, 'label']} {coh.loc[g, 'n_i']}" for g in G), "contact-frequency groups (S10), all n >= 25"],
        ["grids", "; ".join(f"{x.grid} {x.cut}: weekly highest {x.weekly_highest}/{x.items}, z > 0 {x.z_positive}/{x.items}, beyond BH {x.beyond_bh} (median weekly − quarterly {x.median_weekly_minus_quarterly:+.3f})" for x in R.itertuples()), "per grid and cut"],
        ["p1_q3", p1[0], f"P1 (fixed 2026-12-31): Q3 — {p1[1]}"],
        ["p2_q4", p2[0], f"P2 (fixed 2026-12-31): Q4 — {p2[1]}"],
        ["beyond_bh", f"{len(bb)} of {int(main_tests.sum())}", "; ".join(f"{x.item} {x.cut} {x.quarterly:.2f}→{x.monthly:.2f}→{x.weekly:.2f} (z {x.z:+.2f}, BH {x.p_bh:.4f})" for x in bb.itertuples()) or "none"],
        ["bottom_box", f"Q3 weekly highest {r.loc[('Q3', 'bottom box'), 'weekly_highest']} of 6, beyond BH {r.loc[('Q3', 'bottom box'), 'beyond_bh']}; Q4 weekly highest {r.loc[('Q4', 'bottom box'), 'weekly_highest']} of 4, beyond BH {r.loc[('Q4', 'bottom box'), 'beyond_bh']}", "companion: 'Never' along contact (PT81 reads both ends)"],
        ["expected_ok", f"{int(T.expected_ok.sum())} of {len(T)}", "tests with every expected count >= 5 (R15); the others use the exact conditional trend test"],
    ])

    # ---- visual: for each item, three dots (quarterly, monthly, weekly) per cut; top box and top two side by side
    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1, 1, 0.8]})
    panels = [("top box", "Top box ('Frequently')"), ("top two", "Top two ('Occasionally' or 'Frequently')"), ("bottom box", "Bottom box ('Never')")]
    order = [it for q in GRIDS for it in GRIDS[q]]
    for ax, (cut, title) in zip(axes, panels):
        s = T[T.cut == cut].set_index("item")
        its = [i for i in order if i in s.index]
        y = np.array([order.index(i) for i in its])
        for j, it in zip(y, its):
            x = s.loc[it]
            ax.plot([x.quarterly, x.monthly, x.weekly], [j] * 3, color=lc.GRID, lw=1)
            ax.scatter(x.quarterly, j, marker="o", facecolor="white", edgecolor=lc.INK, s=26, zorder=3)
            ax.scatter(x.monthly, j, marker="s", color=lc.C6, s=26, zorder=3)
            ax.scatter(x.weekly, j, marker="D", color=lc.C2 if x.weekly_highest else lc.MUTED, s=30, zorder=4)
            if x.p_bh < 0.05:
                ax.text(1.0, j, "BH", va="center", fontsize=7, fontweight="bold")
        ax.set_yticks(y)
        ax.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm), 30)}" for it in its] if cut == "top box" else [it for it in its], fontsize=7.4)
        ax.set_ylim(len(order) - 0.5, -0.5)
        ax.set_xlim(0, 1.05)
        ax.set_title(title, fontsize=9, loc="left")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.axhline(order.index("Q3_6") + 0.5, color=lc.MUTED, lw=0.6, ls=":")
    axes[0].scatter([], [], marker="o", facecolor="white", edgecolor=lc.INK, label="quarterly to monthly")
    axes[0].scatter([], [], marker="s", color=lc.C6, label="monthly to weekly")
    axes[0].scatter([], [], marker="D", color=lc.C2, label="weekly or more (highest of three)")
    axes[0].scatter([], [], marker="D", color=lc.MUTED, label="weekly or more (not highest)")
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.95), ncol=4, frameon=False, fontsize=8)
    fig.suptitle(f"Stronger terms at the door? Q3 channels: weekly highest on {r.loc[('Q3', 'top box'), 'weekly_highest']} of 6 at the top box, "
                 f"{r.loc[('Q3', 'top two'), 'weekly_highest']} at the top two · Q4 referrals: {r.loc[('Q4', 'top box'), 'weekly_highest']} of 4 vs "
                 f"{r.loc[('Q4', 'top two'), 'weekly_highest']}", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS03 top-box / top-two share along contact frequency (S10), Cochran–Armitage per item and cut, BH across 20 ('BH' marks a trend beyond it) · "
              "Q3 above the dotted line, Q4 below · counts reconstructed as share × base · groups, not people (R07) · readings INFERRED", y=0.01)
    lc.save(fig, f"{OID}_contact.svg")


if __name__ == "__main__":
    main()
