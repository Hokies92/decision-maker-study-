#!/usr/bin/env python3
"""L20261220-04 — Cochran–Armitage trend (method candidate LM06, unchanged from L20261210-02) along how often decision-makers meet
salespeople (once a quarter to once a month → once a month to once a week → once a week or more), translated along the gates: for every
yes/no measure from Baseline to Case, does the experience get better, worse or stay the same as contact grows?

Question. The vendor's view (identity): more touches build the relationship — the more often a decision-maker meets salespeople, the more
familiar, prepared and valuable the meetings become (lexicon L05: cadence; touches). From the decision-maker's side, translated along the
gates: on which answers does the share rise or fall with contact, and at which gate?

Method: LM06 (method candidate; Cochran 1954; Armitage 1955): trend chi-square on 1 df with equally spaced scores, and the departure from
trend on 1 df (three groups), counts reconstructed as round(share × n). Groups: the three contact-frequency groups (148, 115, 56) — one
ordered, non-overlapping dimension (R06), all n >= 25 (R05). Measures (fixed before results): every engine headline yes/no measure on the
whole base (Q3, Q4, Q8 top box; Q12, Q19 top two; Q13 'important and a differentiator'; Q18 self-built) and every several-answer option
(Q1, Q7, Q11, Q15), leaving out 'Other' and 'Don't know' options; one-answer questions without a yes/no measure (Q2, Q5, Q6, Q9, Q10, Q14,
Q16, Q17, Q20) are left out. Each measure is tested on its own; nothing is added or differenced across questions (R01). A test is reported
only when every expected count is >= 5 (R15). All tests corrected together (Benjamini–Hochberg). Engine reference: IS03:<item> (valid.csv)
for between-group comparisons of each item; LM06 has no engine entry (candidate). Direction is read, not judged: 'better' and 'worse' are
authored per measure (INFERRED) only for the summary by gate, and shown on the visual by symbol.
Writes outputs/L20261220-04_trends.csv, _by_gate.csv, _trend.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L04_lm06_contact_trend_gates.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261220-04"
DIM = "D-CONTACTFREQ"
CUT = {"__topbox": [4], "__top2": None, "__differentiator": [3], "__self_built": None}
# direction authored before results (INFERRED): +1 when a higher share is the better experience for the decision-maker, -1 when worse, 0 neutral
NEG_Q12 = {"Q12_1", "Q12_2", "Q12_3", "Q12_4", "Q12_8", "Q12_9"}
NEG_Q15 = {f"Q15_{k}" for k in range(1, 7)}


def measures(dr):
    out = []
    for r in dr.itertuples():
        f = r.field
        if r.kind == "measure" and r.role == "headline" and r.base_all == "319" and f.startswith("Q"):
            out.append((f, f.split("__")[0], "__" + f.split("__")[1], r.gate))
        elif r.kind == "item" and r.answer_format == "several" and r.base_all == "319" and f.startswith("Q"):
            if f in ("Q1_11", "Q7_8", "Q11_7", "Q15_7", "Q15_8"):
                continue
            out.append((f, f, "", r.gate))
    return out


def direction(field, item):
    q = item.split("_")[0]
    if q in ("Q3", "Q4", "Q8", "Q13", "Q19"):
        return 1
    if q == "Q12":
        return -1 if item in NEG_Q12 else 1
    if q == "Q15":
        return -1 if item in NEG_Q15 else 0
    if field == "Q18__self_built":
        return -1
    return 0


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    dr = lc.rd("06_visualization/inventory/data_register.csv")
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    cids = [c for c in lc.ORDERED[DIM] if lc.usable(c, coh)]
    n = np.array([int(coh.loc[c, "n_i"]) for c in cids])
    rows = []
    for field, item, cut, gate in measures(dr):
        if cut == "":
            p = np.array([float(gp[(gp["item"] == item) & (gp.cohort == c)].share_f.iloc[0]) for c in cids])
        elif cut == "__top2":
            # Q12 agreement: options 3–4 (agree, strongly agree); Q19 importance: options 1–2 (very, somewhat important) — the engine's __top2
            p = np.array([lc.top_share(gp, item, c, [1, 2] if item.startswith("Q19") else [3, 4]) for c in cids])
        elif cut == "__self_built":
            # the engine's derived measure: options 4–5 ('We had to do most / all of the business justification ourselves'), as in L20261208-06
            p = np.array([lc.top_share(gp, item, c, [4, 5]) for c in cids])
        else:
            p = np.array([lc.top_share(gp, item, c, CUT[cut]) for c in cids])
        x = np.round(p * n).astype(int)
        t = lc.cochran_armitage(x, n)
        combo = f"IS03:{item}"
        assert combo in valid, combo
        rows.append({"field": field, "item": item, "gate": gate.upper(), "item_text_VERBATIM": lc.item_text(item, qm), "cut": cut or "selected",
                     "groups_low_to_high": "; ".join(coh.loc[c, "label"] for c in cids), "n": "; ".join(map(str, n)), "shares": "; ".join(f"{v:.4f}" for v in p),
                     "counts_reconstructed": "; ".join(map(str, x)), "slope_low_to_high": round(float(p[-1] - p[0]), 4), "z_trend": round(t["z"], 4), "p_trend": t["p_trend"],
                     "chi2_departure": round(t["chi2_departure"], 4), "p_departure": t["p_departure"], "min_expected": round(t["min_expected"], 2),
                     "expected_ok_R15": t["expected_ok"], "direction_better_INFERRED": direction(field, item), "combo_id": combo})
    T = pd.DataFrame(rows)
    ok = T.expected_ok_R15
    T["p_bh"] = np.nan
    T.loc[ok, "p_bh"] = lc.bh(T.loc[ok, "p_trend"].values)
    T["p_bh"] = T.p_bh.round(4)
    T["p_trend"] = T.p_trend.round(4)
    T["p_departure"] = T.p_departure.round(4)
    T["reading"] = np.where(~ok, "not tested (R15)", np.where(T.p_bh < 0.05, np.where(T.z_trend > 0, "rises with contact", "falls with contact"),
                                                               np.where(T.p_trend < 0.05, "direction only (not after BH)", "no trend")))
    T["experience_INFERRED"] = [("better with contact" if d * z > 0 else "worse with contact") if (r != "no trend" and r != "not tested (R15)" and d != 0) else ("neutral item" if d == 0 and r not in ("no trend", "not tested (R15)") else "")
                                for d, z, r in zip(T.direction_better_INFERRED, T.z_trend, T.reading)]
    T = T.sort_values(["gate", "field"], key=lambda s: s.map({g: i for i, g in enumerate(lc.GATE_ORDER)}) if s.name == "gate" else s).reset_index(drop=True)
    lc.write_csv(T, f"{OID}_trends.csv")
    G = []
    for g in lc.GATE_ORDER:
        t = T[T.gate == g]
        if not len(t):
            continue
        G.append({"gate": g, "measures": len(t), "tested_R15": int(t.expected_ok_R15.sum()), "p_below_05": int((t.p_trend < 0.05).sum()),
                  "bh_below_05": int((t.p_bh < 0.05).sum()), "rises_bh": int((t.reading == "rises with contact").sum()), "falls_bh": int((t.reading == "falls with contact").sum()),
                  "better_INFERRED": int(((t.experience_INFERRED == "better with contact") & (t.p_bh < 0.05)).sum()),
                  "worse_INFERRED": int(((t.experience_INFERRED == "worse with contact") & (t.p_bh < 0.05)).sum()),
                  "direction_only_better": int(((t.experience_INFERRED == "better with contact") & (t.reading == "direction only (not after BH)")).sum()),
                  "direction_only_worse": int(((t.experience_INFERRED == "worse with contact") & (t.reading == "direction only (not after BH)")).sum())})
    Gd = pd.DataFrame(G)
    lc.write_csv(Gd, f"{OID}_by_gate.csv")
    sig = T[T.p_bh < 0.05].sort_values("p_bh")
    dirn = T[T.reading == "direction only (not after BH)"].sort_values("p_trend")

    def lst(d):
        return "; ".join(f"{r.field} {r.shares.replace('; ', '→')} (z {r.z_trend:+.2f}{'' if np.isnan(r.p_bh) else f', BH {r.p_bh:.3f}'})" for r in d.itertuples()) or "none"

    lc.write_summary(OID, [
        ["groups", " → ".join(f"{coh.loc[c, 'label']} ({int(coh.loc[c, 'n_i'])})" for c in cids), "ordered contact frequency, low to high"],
        ["measures", len(T), f"yes/no measures Baseline → Case; tested (every expected count >= 5, R15) {int(ok.sum())}"],
        ["p_below_05", int((T.p_trend < 0.05).sum()), f"trend p < 0.05 before correction (chance about {0.05 * int(ok.sum()):.1f})"],
        ["bh_below_05", int((T.p_bh < 0.05).sum()), lst(sig)],
        ["direction_only", len(dirn), lst(dirn)],
        ["by_gate", "; ".join(f"{r.gate.title()} {r.bh_below_05}/{r.measures} (rises {r.rises_bh}, falls {r.falls_bh})" for r in Gd.itertuples()), "measures with a trend after BH, by gate"],
        ["experience_after_bh_INFERRED", f"better {int(Gd.better_INFERRED.sum())}; worse {int(Gd.worse_INFERRED.sum())}", "direction authored per measure before results (INFERRED)"],
        ["experience_direction_only_INFERRED", f"better {int(Gd.direction_only_better.sum())}; worse {int(Gd.direction_only_worse.sum())}", "p < 0.05 before BH only"],
        ["departures", int(((T.p_departure < 0.05) & ok).sum()), "measures whose three groups depart from a straight line (1 df; p < 0.05; descriptive)"],
    ])

    # ---- visual: one row per measure, grouped by gate; three markers (low, middle, high contact) joined by a line; share printed at
    #      the high-contact end; symbol in the margin for the trend reading (▲ rises, ▼ falls after BH; △ ▽ direction only)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 0.23 * len(T) + 3))
    yt, yl = [], []
    y = 0
    last = None
    mk = ["o", "s", "D"]
    for r in T.itertuples():
        if r.gate != last:
            ax.text(-0.02, y - 0.2, r.gate.title(), fontsize=9.5, fontweight="bold", ha="right", transform=ax.get_yaxis_transform())
            y += 0.6
            last = r.gate
        p = [float(v) for v in r.shares.split("; ")]
        ax.plot(p, [y] * 3, color=lc.GRID, lw=2.2, zorder=1)
        for k, v in enumerate(p):
            ax.plot(v, y, marker=mk[k], ms=5.2, mfc=[lc.C6, lc.C1, lc.INK][k], mec=lc.INK, mew=0.5, ls="none", zorder=2)
        sym = {"rises with contact": "▲", "falls with contact": "▼"}.get(r.reading, "")
        if r.reading == "direction only (not after BH)":
            sym = "△" if r.z_trend > 0 else "▽"
        ax.text(1.02, y, f"{sym} {r.z_trend:+.1f}" if sym else f"{r.z_trend:+.1f}", va="center", fontsize=7.4, transform=ax.get_yaxis_transform(),
                fontweight="bold" if r.reading in ("rises with contact", "falls with contact") else "normal")
        yt.append(y)
        yl.append(f"{r.field.replace('__', ' ')} · {lc.short(r.item_text_VERBATIM, 44)}")
        y += 1
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=7)
    ax.set_ylim(y, -1)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Share of the group (yes / top box / top two / differentiator)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    for k, c in enumerate(cids):
        ax.plot([], [], marker=mk[k], mfc=[lc.C6, lc.C1, lc.INK][k], mec=lc.INK, ls="none", label=f"{coh.loc[c, 'label']} (n {int(coh.loc[c, 'n_i'])})")
    ax.legend(fontsize=7.6, frameon=True, framealpha=0.95, loc="upper center", bbox_to_anchor=(0.5, 1.0 + 1.6 / max(y, 1)), ncol=3)
    ax.set_title("More contact, better experience? Every yes/no answer from Baseline to Case along how often decision-makers meet salespeople\n"
                 "(margin: trend z; ▲/▼ after Benjamini–Hochberg, △/▽ before correction only)", loc="left", fontsize=10.5, pad=34)
    lc.footer(fig, f"{OID} · Cochran–Armitage trend (Cochran 1954; Armitage 1955) — method candidate LM06, unchanged · counts reconstructed from group shares · "
                   "R15: tested only when every expected count >= 5 · BH across all tests · each measure on its own (R01) · groups, not people (R07) · markers by shape, not colour alone", y=0.0)
    lc.save(fig, f"{OID}_trend.svg")
    print(Gd.to_string())
    print(T[T.p_trend < 0.05][["field", "shares", "z_trend", "p_trend", "p_bh", "reading", "experience_INFERRED"]].to_string())


if __name__ == "__main__":
    main()
