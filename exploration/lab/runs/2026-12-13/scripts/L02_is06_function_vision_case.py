#!/usr/bin/env python3
"""L20261213-02 — IS06 False discovery rate control over IS03 two-proportion tests: carried from the meeting (Agree, Q11/Q13_3) to the
material, the agenda, the plan and the case (Vision → Case) — do business decision-makers still hold vendors to their business more
than IT decision-makers do (PT36), or does the function line fade after the meeting?

Lead from 2026-12-12 (report, 'Where to look next'): PT36 on a second question at Vision or Case.
Method: IS03 two-proportion z test (pooled) per item and comparison; IS06 Benjamini–Hochberg over every test run here (Agresti 2013 §2;
Benjamini & Hochberg 1995). Engine combinations: IS03:<item> for every item tested (checked against valid.csv; items without one are
skipped and listed). Binary outcomes stated before results: Q12 agree (Agree + Strongly agree); Q13 'Important, and a differentiator';
Q14 a vendor-centred agenda (options 1–2: 'only want to tell me about their products' / 'listen for a key word … prepared pitch');
Q16 'Frequently'; Q17 'Always' or 'Extremely' challenging or no capability (options 3–5); Q18 the decision-maker built the case
(options 4–5); Q19 'Very important'; Q20 has a purchase limit (options 2–3).
Comparisons (non-overlapping, R06; n >= 25, R05): ITDM 160 vs BDM 159; IT vs business Director (70 vs 81); IT vs business Manager (44 vs 30).
IT Vice president (12) and business C-level (18) are below n = 25 and not compared.
Counts reconstructed as round(share × base). No respondent is given a role level or stakeholder type.
Writes outputs/L20261213-02_tests.csv, _forest.svg, _summary.csv.
"""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261213-02"
OUTCOME = {}
for i in range(1, 10):
    OUTCOME[f"Q12_{i}"] = ([3.0, 4.0], "agree", "VISION")
    OUTCOME[f"Q13_{i}"] = ([3.0], "differentiator", "VISION")
for i in (1, 2, 3, 5, 6):
    OUTCOME[f"Q19_{i}"] = ([1.0], "very important", "CASE")
OUTCOME["Q14"] = ([1.0, 2.0], "vendor-centred agenda (1–2)", "VISION")
OUTCOME["Q16"] = ([4.0], "frequently", "VISION")
OUTCOME["Q17"] = ([3.0, 4.0, 5.0], "always/extremely challenging or no capability (3–5)", "VISION")
OUTCOME["Q18"] = ([4.0, 5.0], "built the case themselves (4–5)", "CASE")
OUTCOME["Q20_PurchaseLimit"] = ([2.0, 3.0], "has a purchase limit (2–3)", "CASE")
COMP = [("Function", "C-FUNCTION-ITDM", "C-FUNCTION-BDM"), ("Director", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-BUS-DIRECTOR"),
        ("Manager", "C-LEVEL-IT-MANAGER", "C-LEVEL-BUS-MANAGER")]


def kn(gp, item, cohort, opts):
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)]
    base = float(q.base.astype(float).iloc[0])
    s = float(q[q.o.isin(opts)].share_f.sum())
    n = int(round(base))
    return int(round(s * n)), n


def ztest(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se0 = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se0 if se0 > 0 else 0.0
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    return p1 - p2, z, float(2 * norm.sf(abs(z))), (p1 - p2 - 1.96 * se, p1 - p2 + 1.96 * se), min(p * n1, p * n2, (1 - p) * n1, (1 - p) * n2)


def main():
    gp = lc.gate_profile()
    with open(lc.ROOT / "06_visualization/inventory/valid.csv", newline="", encoding="utf-8") as fh:
        valid = {r["combo_id"] for r in csv.DictReader(fh)}
    items = [i for i in OUTCOME if f"IS03:{i}" in valid]
    skipped = [i for i in OUTCOME if f"IS03:{i}" not in valid]
    rows = []
    for it in items:
        opts, lab, gate = OUTCOME[it]
        for name, a, b in COMP:
            k1, n1 = kn(gp, it, a, opts)
            k2, n2 = kn(gp, it, b, opts)
            d, z, p, ci, me = ztest(k1, n1, k2, n2)
            rows.append({"combo_id": f"IS03:{it}", "item": it, "item_label": lc.item_text(it), "outcome": lab, "gate": gate, "comparison": name,
                         "it_k": k1, "it_n": n1, "bus_k": k2, "bus_n": n2, "it_share": round(k1 / n1, 4), "bus_share": round(k2 / n2, 4),
                         "it_minus_bus": round(d, 4), "ci_lo": round(ci[0], 4), "ci_hi": round(ci[1], 4), "z": round(z, 4), "p": round(p, 6),
                         "min_expected": round(me, 2), "expected_ok": bool(me >= 5)})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p.to_numpy()), 6)
    T["holds_after_bh"] = T.p_bh < 0.05
    T["direction"] = np.where(T.it_minus_bus > 0, "IT higher", "business higher")
    lc.write_csv(T, f"{OID}_tests.csv")
    F = T[T.comparison == "Function"]
    hold = T[T.holds_after_bh]
    raw = T[(T.p < 0.05)]
    bus_higher_fn = F[F.it_minus_bus < 0]
    lc.write_summary(OID, [
        ["tests", len(T), f"{len(items)} items × 3 comparisons; BH over all (IS06)"],
        ["skipped_no_engine_entry", len(skipped), "; ".join(skipped) or "none"],
        ["holding_after_bh", len(hold), "; ".join(f"{r.comparison} {r.item} ({r.outcome}) IT {r.it_share:.3f} / business {r.bus_share:.3f}, BH p {r.p_bh:.4f}" for r in hold.itertuples()) or "none"],
        ["raw_p_below_05", len(raw), "; ".join(f"{r.comparison} {r.item} {r.it_minus_bus:+.3f}" for r in raw.itertuples()) or "none"],
        ["function_business_higher", f"{len(bus_higher_fn)} of {len(F)}", "items where the business decision-makers' share is higher (direction only)"],
        ["function_largest", "; ".join(f"{r.item} {r.it_minus_bus:+.3f} ({r.ci_lo:+.3f} to {r.ci_hi:+.3f}; p {r.p:.4f})" for r in F.reindex(F.it_minus_bus.abs().sort_values(ascending=False).index).head(5).itertuples()),
         "ITDM minus BDM, 95% Wald interval"],
        ["function_q13_3", "; ".join(f"{r.it_minus_bus:+.3f} (p {r.p:.4f}; BH {r.p_bh:.4f})" for r in F[F.item == "Q13_3"].itertuples()), "the item PT36 rests on, re-tested here under today's correction"],
        ["function_vision_case_q12_q14_q16_q17_q18_q19_q20",
         "; ".join(f"{r.item} {r.it_minus_bus:+.3f}" for r in F[~F.item.str.startswith("Q13")].itertuples()), "material, agenda, choice, case, plan help, limit"],
        ["expected_below_5", int((~T.expected_ok).sum()), "tests with a smallest expected count below 5 (reported, read with care)"],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(15, 11), sharey=True)
    order = items[::-1]
    for ax, (name, a, b) in zip(axes, COMP):
        m = T[T.comparison == name].set_index("item").reindex(order)
        y = np.arange(len(order))
        for yi, r in zip(y, m.itertuples()):
            filled = r.holds_after_bh
            mk = "D" if r.p < 0.05 else "o"
            ax.plot([r.ci_lo, r.ci_hi], [yi, yi], color=lc.C1 if r.it_minus_bus > 0 else lc.C2, lw=1.4)
            ax.plot(r.it_minus_bus, yi, mk, ms=7, color=lc.C1 if r.it_minus_bus > 0 else lc.C2, mfc=None if filled else "white", mec=lc.INK)
        ax.axvline(0, color=lc.MUTED, lw=0.8)
        ax.set_title(f"{name}: IT minus business\n({'ITDM 160 vs BDM 159' if name == 'Function' else 'IT vs business ' + name.lower()})", loc="left", fontsize=9.5)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_xlabel("difference in share (IT − business), 95% interval")
    axes[0].set_yticks(np.arange(len(order)))
    axes[0].set_yticklabels([f"{i} · {lc.short(lc.item_text(i), 38)} [{OUTCOME[i][1][:22]}]" for i in order], fontsize=7.2)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    fig.suptitle(f"From the meeting to the case: IT vs business decision-makers on {len(items)} Vision and Case items — {s['holding_after_bh']} of {s['tests']} "
                 f"differences hold after BH; business higher on {s['function_business_higher']}", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · IS03 two-proportion tests under IS06 (Benjamini–Hochberg over {len(T)}) · filled marker = holds after BH; diamond = raw p < 0.05; "
              "circle = neither · right of zero (blue) = IT higher; left (orange) = business higher · groups below n = 25 not compared (R05) · "
              f"counts = round(share × base) · data: outputs/{OID}_tests.csv")
    lc.save(fig, f"{OID}_forest.svg")


if __name__ == "__main__":
    main()
