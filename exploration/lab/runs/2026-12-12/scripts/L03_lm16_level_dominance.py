#!/usr/bin/env python3
"""L20261212-03 — LM16 (new method candidate) Ordinal dominance between groups (Agresti's ordinal superiority / Cliff's delta, tested
by Brunner–Munzel): walking up the org chart and along the gates, does one level of decision-maker answer higher than another — from
being screened (Q5) and accepting appointments (Q6) at Access, to meetings worth it (Q9) and follow-on meetings (Q10) at Agree, to
choosing the vendor who turned a vision into a path to value (Q16) at Vision?

Why a new method: earlier runs compared one cut-point (top box) or a mean; both throw away or assume part of an ordinal scale. The
ordinal superiority delta = P(X > Y) − P(Y > X) uses the whole order and nothing more (Agresti 1980; Cliff 1993); Brunner & Munzel
(2000) test it with ties and unequal spread. Counts are reconstructed as round(share × n) from the published group tables (the source
holds shares); each group is treated as its own sample.
Groups: the four levels of 'Level — combined' (C-level 52, Vice president 42, Director 151, Manager 74; non-overlapping, R06) — 6 pairs
× 5 questions; rotation within function: IT C-level 34, Director 70, Manager 44 and business Vice president 30, Director 81, Manager 30
(IT Vice president 12 and business C-level 18 are below n = 25: shown nowhere, compared never — R05). BH over all 60 tests.
Engine: no LM16 entry exists; the same rule check is applied — IS04 combinations for these fields are valid (valid.csv: IS04:Q5, IS04:Q6,
IS04:Q9, IS04:Q10, IS04:Q16), every field is one-answer and ordinal, binned numeric or numeric (data register; ordered in every case), groups do not overlap and have n >= 25.
Answer direction as coded: higher = more requests screened out (Q5), more appointments (Q6), more often (Q9, Q10, Q16).
Leads: PT13 (vice presidents least seen) and PT10 (C-level more reachable). No respondent is given a level or stakeholder type.
Writes outputs/L20261212-03_pairs.csv, _dominance.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-03"
ITEMS = [("Q5", "Access"), ("Q6", "Access"), ("Q9", "Agree"), ("Q10", "Agree"), ("Q16", "Vision")]
LEV = ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"]
IT = ["C-LEVEL-IT-C-LEVEL", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-MANAGER"]
BUS = ["C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-MANAGER"]
SHORT = {"C-LEVEL-C-LEVEL": "C-level", "C-LEVEL-VICE-PRESIDENT": "VP", "C-LEVEL-DIRECTOR": "Director", "C-LEVEL-MANAGER": "Manager",
         "C-LEVEL-IT-C-LEVEL": "IT C-level", "C-LEVEL-IT-DIRECTOR": "IT Director", "C-LEVEL-IT-MANAGER": "IT Manager",
         "C-LEVEL-BUS-VICE-PRESIDENT": "Bus. VP", "C-LEVEL-BUS-DIRECTOR": "Bus. Director", "C-LEVEL-BUS-MANAGER": "Bus. Manager"}


def check_engine():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    out = {}
    for it, _ in ITEMS:
        out[it] = (f"IS04:{it}" in valid, reg.loc[it, "answer_format"], reg.loc[it, "level"])
        assert out[it][0] and out[it][1] == "one" and out[it][2] in ("ordinal", "binned_numeric", "numeric"), (it, out[it])
    return out


def main():
    eng = check_engine()
    gp, coh = lc.gate_profile(), lc.cohorts()
    rows = []
    for fam, gs in [("Level — combined", LEV), ("Level — IT decision-makers", IT), ("Level — business decision-makers", BUS)]:
        for it, gate in ITEMS:
            k = int(gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].o.max())
            cnt = {g: lc.counts(gp, it, g, int(coh.loc[g, "n_i"]), options=[float(o) for o in range(1, k + 1)]) for g in gs}
            for i in range(len(gs)):
                for j in range(i + 1, len(gs)):
                    a, b = gs[i], gs[j]
                    od = lc.ordinal_dominance(cnt[a], cnt[b])
                    rows.append({"family": fam, "item": it, "gate": gate, "stem_VERBATIM": lc.stem(it), "group_a": SHORT[a], "group_b": SHORT[b],
                                 "n_a": int(sum(cnt[a])), "n_b": int(sum(cnt[b])), "delta_a_vs_b": round(od["delta"], 4), "p_a_gt_b": round(od["p_x_gt_y"], 4),
                                 "p_b_gt_a": round(od["p_y_gt_x"], 4), "p_tie": round(od["p_tie"], 4), "brunner_munzel": round(od["bm_stat"], 4), "p": od["p"],
                                 "engine_proxy": f"IS04:{it} valid; {eng[it][1]}; {eng[it][2]}"})
    P = pd.DataFrame(rows)
    P["p_bh"] = lc.bh(P.p.to_numpy())
    P["p"] = P.p.round(5)
    P["p_bh"] = P.p_bh.round(5)
    P["holds_after_bh"] = P.p_bh < 0.05
    lc.write_csv(P, f"{OID}_pairs.csv")
    L = P[P.family == "Level — combined"]
    sig = P[P.holds_after_bh]
    vp = L[(L.group_a == "VP") | (L.group_b == "VP")].copy()
    vp["vp_delta"] = np.where(vp.group_a == "VP", vp.delta_a_vs_b, -vp.delta_a_vs_b)
    vp_low = int((vp.vp_delta < 0).sum())
    big = L.loc[L.delta_a_vs_b.abs().idxmax()]
    lc.write_summary(OID, [
        ["tests", len(P), "5 questions × (6 level pairs + 3 IT pairs + 3 business pairs); BH over all"],
        ["holding_after_bh", len(sig), "; ".join(f"{r.item} {r.group_a} vs {r.group_b} δ {r.delta_a_vs_b:+.2f} (BH p {r.p_bh:.3f})" for r in sig.itertuples()) or "none"],
        ["largest_level_delta", f"{big['item']} {big.group_a} vs {big.group_b} {big.delta_a_vs_b:+.3f}", f"P(a > b) {big.p_a_gt_b:.3f}; P(b > a) {big.p_b_gt_a:.3f}; raw p {big.p:.4f}; BH p {big.p_bh:.4f}"],
        ["vp_lower_in", f"{vp_low} of {len(vp)}", "level pairs involving the vice presidents (5 questions × 3 pairs) where the vice presidents answer lower on the coded scale (on Q5 lower = fewer requests screened out)"],
        ["vp_by_item", "; ".join(f"{it}: " + ", ".join(f"vs {r.group_b if r.group_a == 'VP' else r.group_a} {r.vp_delta:+.2f}" for r in vp[vp['item'] == it].itertuples())
                                  for it, _ in ITEMS), "delta from the vice presidents' side (negative = vice presidents lower)"],
        ["clevel_q5", "; ".join(f"vs {r.group_b} {r.delta_a_vs_b:+.2f}" for r in L[(L.item == 'Q5') & (L.group_a == 'C-level')].itertuples()), "C-level vs others on Q5 (positive = more screened)"],
        ["clevel_q6", "; ".join(f"vs {r.group_b} {r.delta_a_vs_b:+.2f}" for r in L[(L.item == 'Q6') & (L.group_a == 'C-level')].itertuples()), "C-level vs others on Q6 (positive = more appointments)"],
        ["within_function_holding", int(sig.family.ne("Level — combined").sum()), "tests within IT or within business levels holding after BH"],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(18.5, 5.6), gridspec_kw={"width_ratios": [6, 3, 3]})
    fig.subplots_adjust(wspace=0.62)
    for ax, fam in zip(axes, ["Level — combined", "Level — IT decision-makers", "Level — business decision-makers"]):
        m = P[P.family == fam]
        pairs = list(dict.fromkeys(f"{r.group_a} vs {r.group_b}" for r in m.itertuples()))
        M = np.array([[m[(m["item"] == it) & (m.group_a + " vs " + m.group_b == pr)].delta_a_vs_b.iloc[0] for it, _ in ITEMS] for pr in pairs])
        H = np.array([[bool(m[(m["item"] == it) & (m.group_a + " vs " + m.group_b == pr)].holds_after_bh.iloc[0]) for it, _ in ITEMS] for pr in pairs])
        ax.imshow(M, cmap="PuOr_r", vmin=-0.4, vmax=0.4, aspect="auto")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                ax.text(j, i, f"{M[i, j]:+.2f}" + ("*" if H[i, j] else ""), ha="center", va="center", fontsize=8.5, color="white" if abs(M[i, j]) >= 0.3 else lc.INK,
                        fontweight="bold" if H[i, j] else "normal")
        ax.set_xticks(range(len(ITEMS)))
        ax.set_xticklabels([f"{it}\n{g}" for it, g in ITEMS], fontsize=8)
        ax.set_yticks(range(len(pairs)))
        ax.set_yticklabels(pairs, fontsize=8)
        ax.set_title(fam, loc="left", fontsize=9.5)
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.suptitle("Ordinal dominance δ = P(first group answers higher) − P(second answers higher), along the gates Access → Vision", x=0.01, ha="left", fontsize=11)
    fig.text(0.01, 0.02, "Q5 higher = more requests screened out · Q6 higher = more appointments accepted · Q9, Q10, Q16 higher = more often · * and bold = holds after "
             "Benjamini–Hochberg over 60 tests · the number in each cell is the reading; colour only repeats it", fontsize=8)
    lc.footer(fig, f"{OID} · LM16 (method candidate) Agresti 1980 / Cliff 1993; Brunner–Munzel 2000 · counts round(share × n) from group tables · non-overlapping "
              f"groups, n >= 25 (R05, R06) · data: outputs/{OID}_pairs.csv", y=-0.02)
    lc.save(fig, f"{OID}_dominance.svg")


if __name__ == "__main__":
    main()
