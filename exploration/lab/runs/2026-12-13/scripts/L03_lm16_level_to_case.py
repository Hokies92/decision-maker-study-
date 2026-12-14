#!/usr/bin/env python3
"""L20261213-03 — LM16 Ordinal dominance between groups, translated from the meeting to the case: do vice presidents keep answering lower
than other levels (PT13; L20261212-03) when the questions move to the material (Q12), the agenda (Q14), building the case (Q17, Q18)
and help with the plan (Q19)?

Lead from 2026-12-12 (report, 'Where to look next'): LM16 on Q12, Q17 and Q18 by level, to see whether it reaches Case.
Method: LM16 (method candidate; Agresti 1980; Cliff 1993; Brunner & Munzel 2000), used again unchanged from L20261212-03. Engine proxy:
IS04:<item> valid for every item (checked, with one-answer and an ordered level in the data register). Orientation (stated before
results): Q12 higher = more agreement (items 1, 2, 4, 8, 9 are negative statements about the material); Q14 higher = an agenda more about
the decision-maker (1 'only want to tell me about their products' → 5 'genuinely interested in partnering'); Q17 higher = harder (1 'very
easy' → 5 'no capability'; 'Don't know' excluded); Q18 higher = more of the case built by the decision-maker (1 'simple task' → 5 'all of
the business justification ourselves'; 'Other' and 'Don't know' excluded); Q19 reversed so higher = more important.
Groups: Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within IT (C-level 34, Director 70, Manager 44) and
business (Vice president 30, Director 81, Manager 30); IT Vice president (12) and business C-level (18) excluded (R05). BH over all tests.
Counts reconstructed as round(share × base). No respondent is given a role level or stakeholder type.
Writes outputs/L20261213-03_pairs.csv, _dominance.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261213-03"
ITEMS = ([(f"Q12_{i}", "Vision", [1, 2, 3, 4]) for i in range(1, 10)] + [("Q14", "Vision", [1, 2, 3, 4, 5]), ("Q17", "Vision", [1, 2, 3, 4, 5]),
                                                                            ("Q18", "Case", [1, 2, 3, 4, 5])]
         + [(f"Q19_{i}", "Case", [4, 3, 2, 1]) for i in (1, 2, 3, 5, 6)])
LEV = ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"]
IT = ["C-LEVEL-IT-C-LEVEL", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-MANAGER"]
BUS = ["C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-MANAGER"]
SHORT = {"C-LEVEL-C-LEVEL": "C-level", "C-LEVEL-VICE-PRESIDENT": "VP", "C-LEVEL-DIRECTOR": "Director", "C-LEVEL-MANAGER": "Manager",
         "C-LEVEL-IT-C-LEVEL": "IT C-level", "C-LEVEL-IT-DIRECTOR": "IT Director", "C-LEVEL-IT-MANAGER": "IT Manager",
         "C-LEVEL-BUS-VICE-PRESIDENT": "Bus. VP", "C-LEVEL-BUS-DIRECTOR": "Bus. Director", "C-LEVEL-BUS-MANAGER": "Bus. Manager"}
NEG = {"Q12_1", "Q12_2", "Q12_4", "Q12_8", "Q12_9"}


def check_engine():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    out = {}
    for it, _, _ in ITEMS:
        out[it] = (f"IS04:{it}" in valid, reg.loc[it, "answer_format"], reg.loc[it, "level"])
        assert out[it][0] and out[it][1] in ("one", "grid") and out[it][2] in ("ordinal", "binned_numeric", "numeric"), (it, out[it])
    return out


def cnts(gp, it, g, order):
    q = gp[(gp["item"] == it) & (gp.cohort == g)].dropna(subset=["o"])
    base = int(round(float(q.base.astype(float).iloc[0])))
    sh = {int(o): float(s) for o, s in zip(q.o, q.share_f)}
    return [int(round(sh.get(o, 0.0) * base)) for o in order]


def main():
    eng = check_engine()
    gp = lc.gate_profile()
    rows = []
    for fam, gs in [("Level — combined", LEV), ("Level — IT decision-makers", IT), ("Level — business decision-makers", BUS)]:
        for it, gate, order in ITEMS:
            cnt = {g: cnts(gp, it, g, order) for g in gs}
            for i in range(len(gs)):
                for j in range(i + 1, len(gs)):
                    a, b = gs[i], gs[j]
                    od = lc.ordinal_dominance(cnt[a], cnt[b])
                    rows.append({"family": fam, "item": it, "gate": gate, "item_label_VERBATIM": lc.item_text(it), "orientation": "higher = " + (
                        "more agreement (negative statement)" if it in NEG else "more agreement" if it.startswith("Q12") else "about the decision-maker" if it == "Q14"
                        else "harder" if it == "Q17" else "more built by the decision-maker" if it == "Q18" else "more important"),
                        "group_a": SHORT[a], "group_b": SHORT[b], "n_a": int(sum(cnt[a])), "n_b": int(sum(cnt[b])), "delta_a_vs_b": round(od["delta"], 4),
                        "p_a_gt_b": round(od["p_x_gt_y"], 4), "p_b_gt_a": round(od["p_y_gt_x"], 4), "p_tie": round(od["p_tie"], 4),
                        "brunner_munzel": round(od["bm_stat"], 4), "p": od["p"], "engine_proxy": f"IS04:{it} valid; {eng[it][1]}; {eng[it][2]}"})
    P = pd.DataFrame(rows)
    P["p_bh"] = lc.bh(P.p.to_numpy())
    P["p"] = P.p.round(5)
    P["p_bh"] = P.p_bh.round(5)
    P["holds_after_bh"] = P.p_bh < 0.05
    lc.write_csv(P, f"{OID}_pairs.csv")
    L = P[P.family == "Level — combined"]
    sig = P[P.holds_after_bh]
    raw = P[P.p < 0.05]
    vp = L[(L.group_a == "VP") | (L.group_b == "VP")].copy()
    vp["vp_delta"] = np.where(vp.group_a == "VP", vp.delta_a_vs_b, -vp.delta_a_vs_b)
    worse_sign = vp["item"].map(lambda i: 0 if i.startswith("Q19") else (1 if (i in NEG or i in ("Q17", "Q18")) else -1))
    vw = vp[worse_sign != 0]
    vp_worse = int(((vw.vp_delta * worse_sign[worse_sign != 0]) > 0).sum())
    big = L.loc[L.delta_a_vs_b.abs().idxmax()]
    gates = {}
    for g in ("Vision", "Case"):
        v = vp[vp.gate == g]
        gates[g] = f"{int((v.vp_delta < 0).sum())} of {len(v)}"
    lc.write_summary(OID, [
        ["tests", len(P), f"{len(ITEMS)} items × (6 level pairs + 3 IT pairs + 3 business pairs); BH over all"],
        ["holding_after_bh", len(sig), "; ".join(f"{r.item} {r.group_a} vs {r.group_b} δ {r.delta_a_vs_b:+.2f} (BH p {r.p_bh:.3f})" for r in sig.itertuples()) or "none"],
        ["raw_p_below_05", len(raw), "; ".join(f"{r.item} {r.group_a} vs {r.group_b} {r.delta_a_vs_b:+.2f}" for r in raw.itertuples()) or "none"],
        ["largest_level_delta", f"{big['item']} {big.group_a} vs {big.group_b} {big.delta_a_vs_b:+.3f}", f"raw p {big.p:.4f}; BH p {big.p_bh:.4f}"],
        ["vp_lower_in", f"{int((vp.vp_delta < 0).sum())} of {len(vp)}", "level pairs involving the vice presidents where they answer lower on the stated orientation (sign only)"],
        ["vp_worse_experience", f"{vp_worse} of {len(vw)}", "level pairs (Q12, Q14, Q17, Q18; Q19 is importance, not experience) where the vice presidents' answers lean to the worse "
         "experience: less agreement with positive and more with negative statements about material, a more vendor-centred agenda, harder case-building, more built alone (sign only)"],
        ["vp_lower_by_gate", "; ".join(f"{g} {v}" for g, v in gates.items()), "vice presidents lower (sign only), by gate"],
        ["vp_mean_delta", round(float(vp.vp_delta.mean()), 4), f"mean δ from the vice presidents' side; 2026-12-12 Access–Vision items: 13 of 15 lower"],
        ["vp_largest", "; ".join(f"{r.item} vs {r.group_b if r.group_a == 'VP' else r.group_a} {r.vp_delta:+.2f} (p {r.p:.4f})" for r in vp.reindex(vp.vp_delta.abs().sort_values(ascending=False).index).head(5).itertuples()),
         "largest from the vice presidents' side"],
        ["q18_level", "; ".join(f"{r.group_a} vs {r.group_b} {r.delta_a_vs_b:+.2f}" for r in L[L.item == "Q18"].itertuples()), "Q18: positive = first group built more of the case itself"],
        ["q14_level", "; ".join(f"{r.group_a} vs {r.group_b} {r.delta_a_vs_b:+.2f}" for r in L[L.item == "Q14"].itertuples()), "Q14: positive = first group meets an agenda more about them"],
        ["within_function_holding", int(sig.family.ne("Level — combined").sum()), "tests within IT or within business holding after BH"],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(3, 1, figsize=(16, 13), gridspec_kw={"height_ratios": [6, 3, 3]})
    fig.subplots_adjust(hspace=0.55)
    for ax, fam in zip(axes, ["Level — combined", "Level — IT decision-makers", "Level — business decision-makers"]):
        m = P[P.family == fam]
        pairs = list(dict.fromkeys(f"{r.group_a} vs {r.group_b}" for r in m.itertuples()))
        M = np.array([[m[(m["item"] == it) & (m.group_a + " vs " + m.group_b == pr)].delta_a_vs_b.iloc[0] for it, _, _ in ITEMS] for pr in pairs])
        H = np.array([[bool(m[(m["item"] == it) & (m.group_a + " vs " + m.group_b == pr)].holds_after_bh.iloc[0]) for it, _, _ in ITEMS] for pr in pairs])
        ax.imshow(M, cmap="PuOr_r", vmin=-0.4, vmax=0.4, aspect="auto")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                ax.text(j, i, f"{M[i, j]:+.2f}" + ("*" if H[i, j] else ""), ha="center", va="center", fontsize=7.8,
                        color="white" if abs(M[i, j]) >= 0.3 else lc.INK, fontweight="bold" if H[i, j] else "normal")
        ax.set_xticks(range(len(ITEMS)))
        ax.set_xticklabels([f"{it}{'(−)' if it in NEG else ''}\n{g}" for it, g, _ in ITEMS], fontsize=7.5)
        ax.set_yticks(range(len(pairs)))
        ax.set_yticklabels(pairs, fontsize=8)
        ax.set_title(fam, loc="left", fontsize=9.5)
        for sp in ax.spines.values():
            sp.set_visible(False)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    fig.suptitle(f"Level along Vision → Case: ordinal dominance δ = P(first answers higher) − P(second higher); {s['holding_after_bh']} of {s['tests']} hold after BH; "
                 f"vice presidents lean to the worse experience in {s['vp_worse_experience']} comparisons (sign only)", x=0.01, y=0.94, ha="left", fontsize=11)
    fig.text(0.01, 0.06, "Q12 higher = more agreement ((−) = a negative statement about the material) · Q14 higher = agenda more about the decision-maker · Q17 higher = "
             "harder · Q18 higher = more of the case built by the decision-maker · Q19 higher = more important · * and bold = holds after BH · the number is the reading; "
             "colour repeats it", fontsize=8)
    lc.footer(fig, f"{OID} · LM16 (method candidate) Agresti 1980 / Cliff 1993; Brunner–Munzel 2000 · counts round(share × base) · non-overlapping groups, n >= 25 "
              f"(R05, R06) · data: outputs/{OID}_pairs.csv", y=0.045)
    lc.save(fig, f"{OID}_dominance.svg")


if __name__ == "__main__":
    main()
