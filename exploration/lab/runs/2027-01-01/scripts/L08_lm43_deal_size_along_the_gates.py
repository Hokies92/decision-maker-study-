#!/usr/bin/env python3
"""L20270101-08 — LM43 Jonckheere–Terpstra test for an ordered alternative (new method candidate), translated along the gates on the vendor's
deal-size key: as the decision-maker's company gets larger by revenue, does the whole answer shift in one direction — at the door, in the
room, at the case — or does the account tier a vendor sells by leave the answers where they are?

Why (identity, then translation): vendors tier accounts by revenue (enterprise, mid-market) and staff and script each tier differently,
assuming bigger companies are harder to reach and buy differently (lexicon L01 target account). Earlier runs read revenue through top-box
shares and chi-square tests (which ignore the order of the groups) or proportional odds on a few items. Jonckheere–Terpstra uses the order of
the groups and the order of the answer together, and needs no model: it asks whether answers further along the revenue line tend to sit higher
on the scale. Read item by item along the gates Baseline → Access → Agree → Vision → Case.
Design (stated before results): groups = the four revenue bands with n >= 25, in order ($750 million to $999.9 million 31; $1 billion to $4.9
billion 79; $5 billion to $9.9 billion 37; $10 billion or greater 117); the four smaller bands (8, 8, 15, 24) shown in the data file, never
tested (R05). Items: every one-answer or grid item with an ordinal or binned scale and an IS04 combination (Q2; Q3_1–6, Q4_1–4, Q5; Q8_1–7,
Q9, Q10; Q12_1–9, Q13_1–9, Q14, Q16, Q17; Q18, Q19_1, _2, _3, _5, _6), substantive options only, in the source's option order; counts
reconstructed round(share × base). JT with mid-ranks and the tie-corrected variance (normal approximation); z > 0 = answers further along
the source's option order in larger companies (what 'further along' means is printed per item: the last option label). BH across all items.
Prediction (fixed today, before results; a prediction of difference): P1 Q5 — the share of requests staff screen out rises with revenue
(JT z > 0, p < 0.05).
Rules: one item at a time (R01); revenue bands do not overlap (R06); bands n >= 25 only (R05); groups, not people (R07). No respondent is given
a role level or stakeholder type. The study date is not used.
Writes outputs/L20270101-08_items.csv, _gates.csv, _revenue.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L08_lm43_deal_size_along_the_gates.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-08"
ITEMS = (["Q2"] + [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + ["Q5"] + [f"Q8_{i}" for i in range(1, 8)] + ["Q9", "Q10"]
         + [f"Q12_{i}" for i in range(1, 10)] + [f"Q13_{i}" for i in range(1, 10)] + ["Q14", "Q16", "Q17", "Q18"] + [f"Q19_{i}" for i in (1, 2, 3, 5, 6)])
GATE_ORDER = ["Baseline", "Access", "Agree", "Vision", "Case"]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    bands = lc.ORDERED["D-REVENUE"]
    use = [g for g in bands if lc.usable(g, coh)]
    small = [g for g in bands if not lc.usable(g, coh)]
    assert len(use) == 4
    rows = []
    for it in ITEMS:
        assert f"IS04:{it}" in valid, it
        sid = reg.loc[it, "scale_id"]
        k = int(sc.loc[sid, "n_substantive"])
        labels = json.loads(sc.loc[sid, "labels"])[:k]
        opts = [float(o) for o in range(1, k + 1)]
        Tb = np.array([lc.counts(gp, it, g, lc.base_n(gp, it, g), options=opts) for g in use], float)
        r = lc.jonckheere(Tb)
        meanpos = [(Tb[i] * np.arange(1, k + 1)).sum() / Tb[i].sum() for i in range(len(use))]
        rows.append({"item": it, "gate": reg.loc[it, "gate"], "label": lc.item_text(it, qm), "scale": sid, "direction": sc.loc[sid, "direction"], "k": k,
                     "first_option": labels[0], "last_option": labels[-1], "n": int(Tb.sum()), "mean_position": " → ".join(f"{m:.2f}" for m in meanpos),
                     "J": round(r["J"], 1), "E": round(r["E"], 1), "z": round(r["z"], 4), "tau": round(r["tau"], 4), "p": round(r["p"], 6),
                     "small_bands_n": "; ".join(f"{coh.loc[g, 'label']} {lc.base_n(gp, it, g)}" for g in small), "combo_id": f"IS04:{it}"})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p.values), 6)
    T["beyond_bh"] = T.p_bh < 0.05
    lc.write_csv(T, f"{OID}_items.csv")
    G = (T.groupby("gate").agg(items=("item", "size"), z_positive=("z", lambda s: int((s > 0).sum())), below_05=("p", lambda s: int((s < 0.05).sum())),
                               beyond_bh=("beyond_bh", "sum"), median_abs_tau=("tau", lambda s: round(float(s.abs().median()), 4))).reindex(GATE_ORDER).reset_index())
    lc.write_csv(G, f"{OID}_gates.csv")
    q5 = T[T["item"] == "Q5"].iloc[0]
    p1 = "held" if (q5.z > 0 and q5.p < 0.05) else ("direction only" if q5.z > 0 else "not held")
    bb = T[T.beyond_bh].sort_values("p_bh")
    lo = T[T.p < 0.05].sort_values("p")
    lc.write_summary(OID, [
        ["groups", "; ".join(f"{coh.loc[g, 'label']} {coh.loc[g, 'n_i']}" for g in use), "revenue bands n >= 25, in order; smaller bands shown in the data file, never tested (R05)"],
        ["items", len(T), "ordinal or binned one-answer and grid items, Baseline → Case"],
        ["p1_q5_rises", p1, f"P1 (fixed today): Q5 screened-out share rises with revenue — z {q5.z:+.2f}, p {q5.p:.4f}, BH {q5.p_bh:.4f}; mean position {q5.mean_position}"],
        ["beyond_bh", f"{len(bb)} of {len(T)}", "; ".join(f"{r.item} z {r.z:+.2f} (BH {r.p_bh:.4f})" for r in bb.itertuples()) or "none"],
        ["below_05", f"{len(lo)} of {len(T)}", "; ".join(f"{r.item} z {r.z:+.2f} (p {r.p:.4f}; toward '{lc.short(r.last_option if r.z > 0 else r.first_option, 28)}')" for r in lo.itertuples()) or "none"],
        ["by_gate", "; ".join(f"{r.gate}: z > 0 {r.z_positive}/{r.items}, p < 0.05 {r.below_05}, beyond BH {r.beyond_bh} (median |tau| {r.median_abs_tau:.3f})" for r in G.itertuples()),
         "translation along the gates"],
        ["z_positive", f"{int((T.z > 0).sum())} of {len(T)}", "items whose answers sit further along the option order in larger companies"],
        ["median_abs_tau", f"{T.tau.abs().median():.3f}", "median |tau| (J rescaled to −1..+1): how far apart the bands' answers are"],
    ])

    # ---- visual: z per item, grouped by gate, with BH marks; shape by gate
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12, 10.5))
    y = 0
    yt, yl = [], []
    mk = dict(zip(GATE_ORDER, ["o", "s", "^", "D", "v"]))
    for g in GATE_ORDER:
        s = T[T.gate == g]
        for r in s.itertuples():
            ax.barh(y, r.z, color=lc.C2 if r.z > 0 else lc.C1, alpha=0.9 if r.beyond_bh else 0.4, edgecolor=lc.INK if r.beyond_bh else "none", height=0.7)
            ax.scatter(r.z, y, marker=mk[g], color=lc.INK, s=16, zorder=3)
            ax.text(4.05, y, f"z {r.z:+.2f} · p {r.p:.3f}" + (" · BH *" if r.beyond_bh else ""), va="center", fontsize=6.8,
                    fontweight="bold" if r.beyond_bh else "normal")
            yt.append(y)
            yl.append(f"{g[:6]} · {r.item} {lc.short(r.label, 30)} (→ {lc.short(r.last_option, 18)})")
            y += 1
        y += 0.6
    ax.axvline(0, color=lc.INK, lw=0.8)
    for v in (-1.96, 1.96):
        ax.axvline(v, color=lc.MUTED, lw=0.6, ls=":")
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=6.8)
    ax.set_ylim(y, -1)
    ax.set_xlim(-4, 5.6)
    ax.set_xlabel("Jonckheere–Terpstra z along revenue ($750m–$1bn → $10bn+); > 0 = answers further along the option order in larger companies")
    fig.suptitle(f"Does the vendor's deal-size key move the answer? {len(bb)} of {len(T)} items beyond BH; {int((T.z > 0).sum())} of {len(T)} lean toward later options",
                 x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM43 Jonckheere–Terpstra (mid-ranks, tie-corrected variance) across four revenue bands n >= 25 · dotted lines at z = ±1.96 · "
              "filled with outline and * = beyond BH across all items; orange = later options in larger companies, blue = earlier (sign printed) · counts "
              "reconstructed as share × base · groups, not people (R07) · readings INFERRED", y=0.0)
    lc.save(fig, f"{OID}_revenue.svg")


if __name__ == "__main__":
    main()
