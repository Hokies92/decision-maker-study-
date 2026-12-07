#!/usr/bin/env python3
"""L20261206-09 — IN01 Entropy of the answer distribution, translated along the gates: at each gate, is there a 'typical'
decision-maker answer — and if there is, what is it?

Question: a persona or an 'ideal customer profile' (lexicon L01, vendor terms, INFERRED) assumes that decision-makers answer
alike, so one typical answer can stand for them. Along the gates Baseline → Access → Agree → Vision → Case, how concentrated
are their answers, and where one answer dominates, which is it?
Method: IN01 Shannon entropy (Shannon 1948) of every one-answer and grid item the engine passes for IN01 (questions only; the
screeners define the groups and are left out), for all 319 respondents: evenness = H / log2(k) (0 = everyone gives the same
answer, 1 = answers spread evenly over the k options), the modal option and its share. Same formula as the P6.S10 run of
IN01:Q14 (scripts/p6_run_inventory.py), so Q14 must reproduce its evenness (checked below). Items are compared side by side
by gate, never subtracted (R01): evenness is a property of one question's own distribution.
Operation: translation (Baseline → Case); identity (the vendor's 'typical customer').
Combinations: IN01:Q2 … IN01:Q20_PurchaseLimit (every IN01 question combination in valid.csv).
Writes outputs/L20261206-09_evenness_by_item.csv, outputs/L20261206-09_typical_answer.svg, outputs/L20261206-09_summary.csv.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-09"
GATES = ["Baseline", "Access", "Agree", "Vision", "Case"]
S10_Q14 = "06_visualization/inventory/runs/in01_q14_entropy.csv"


def main():
    gp = lc.gate_profile()
    qm = lc.question_map()
    dr = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    valid = lc.rd("06_visualization/inventory/valid.csv")
    items = [f for f in valid[valid.method_id == "IN01"].fields if f.startswith("Q")]
    rows = []
    for it in items:
        q = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
        p = q.share_f.values / q.share_f.sum()
        k = len(p)
        h = -sum(v * math.log2(v) for v in p if v > 0)
        m = q.iloc[int(p.argmax())]
        rows.append({"item": it, "gate": dr.loc[it, "gate"], "scale_id": dr.loc[it, "scale_id"], "stem_VERBATIM": lc.stem(it, qm),
                     "item_text_VERBATIM": lc.item_text(it, qm), "options": k, "entropy_bits": round(h, 4), "evenness": round(h / math.log2(k), 4),
                     "modal_option_VERBATIM": m.option_label, "modal_share": round(float(p.max()), 4)})
    D = pd.DataFrame(rows)
    D["gate_rank"] = D.gate.map({g: i for i, g in enumerate(GATES)})
    D = D.sort_values(["gate_rank", "item"], key=lambda s: s if s.name == "gate_rank" else s.str.replace("Q", "").str.split("_").map(lambda x: tuple(int(v) if v.isdigit() else 0 for v in x)))
    D = D.drop(columns="gate_rank")
    lc.write_csv(D, f"{OID}_evenness_by_item.csv")

    s10 = lc.rd(S10_Q14)
    s10_all = float(s10[s10.cohort == lc.ALL].evenness.iloc[0])
    q14 = float(D[D["item"] == "Q14"].evenness.iloc[0])
    freq = D[D.scale_id == "SC-FREQ4"]
    occ = freq[freq.modal_option_VERBATIM == "Occasionally"]
    maj = D[D.modal_share >= 0.5]
    lc.write_summary(OID, [
        ["items", len(D), "IN01 question combinations in valid.csv"],
        ["q14_reproduces_s10", abs(q14 - s10_all) < 1e-4, f"Q14 evenness {q14} vs P6.S10 {s10_all}"],
        ["median_evenness_by_gate", "; ".join(f"{g} {D[D.gate == g].evenness.median():.3f} ({len(D[D.gate == g])} item{'s' if len(D[D.gate == g]) != 1 else ''})" for g in GATES if len(D[D.gate == g])), ""],
        ["items_with_majority_answer", len(maj), "modal option chosen by >= 50%: " + "; ".join(f"{r.item} '{lc.short(r.modal_option_VERBATIM, 40)}' {r.modal_share:.2f}" for r in maj.itertuples())],
        ["frequency_items_modal_occasionally", len(occ), f"of {len(freq)} items on the Never–Frequently scale"],
        ["frequency_items_modal_other", "; ".join(f"{r.item} {r.modal_option_VERBATIM} {r.modal_share:.2f}" for r in freq[freq.modal_option_VERBATIM != 'Occasionally'].itertuples()), ""],
        ["least_even", D.evenness.min(), f"{D.loc[D.evenness.idxmin(), 'item']} '{lc.short(D.loc[D.evenness.idxmin(), 'modal_option_VERBATIM'], 40)}'"],
        ["most_even", D.evenness.max(), f"{D.loc[D.evenness.idxmax(), 'item']}"],
        ["items_evenness_above_0_8", int((D.evenness > 0.8).sum()), f"of {len(D)}: answers spread with no clear typical answer"],
    ])

    # ---- visual: one column per gate, items as labelled points; evenness on y; marker = whether one answer has a majority
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.6, 6.2))
    for gi, g in enumerate(GATES):
        x = D[D.gate == g].reset_index(drop=True)
        for j, r in x.iterrows():
            xx = gi + (j - (len(x) - 1) / 2) * min(0.07, 0.8 / max(len(x), 1))
            mj = r.modal_share >= 0.5
            ax.plot(xx, r.evenness, "o" if not mj else "D", color=lc.C1 if not mj else lc.C2, mfc="white" if not mj else lc.C2, ms=6.5)
            if r.modal_share >= 0.6 or r.evenness == x.evenness.min():
                ax.annotate(f"{r['item']}: '{lc.short(r.modal_option_VERBATIM, 26)}' {r.modal_share * 100:.0f}%", (xx, r.evenness), xytext=(6, -2),
                            textcoords="offset points", fontsize=6.8, color=lc.INK)
        ax.plot([gi - 0.38, gi + 0.38], [x.evenness.median()] * 2, color=lc.INK, lw=1.4)
        ax.text(gi, 1.015, f"{g}\n{len(x)} item{'s' if len(x) != 1 else ''} · median {x.evenness.median():.2f}", ha="center", va="bottom", fontsize=8.5)
    ax.set_xlim(-0.6, len(GATES) - 0.4)
    ax.set_ylim(0.3, 1.0)
    ax.set_xticks([])
    ax.set_ylabel("Evenness of the answers (0 = all give one answer, 1 = spread evenly)")
    ax.grid(axis="y", color=lc.GRID, lw=0.6)
    ax.plot([], [], "o", color=lc.C1, mfc="white", label="no answer chosen by half or more")
    ax.plot([], [], "D", color=lc.C2, label="one answer chosen by half or more (labelled when 60% or more)")
    ax.plot([], [], "-", color=lc.INK, label="median of the gate")
    ax.legend(loc="lower left", fontsize=8, frameon=True, framealpha=0.95)
    ax.set_title(f"A 'typical' answer exists on {len(maj)} of {len(D)} questions; on {len(occ)} of {len(freq)} frequency questions it is 'Occasionally'",
                 loc="left", fontsize=10.2, pad=44)
    lc.footer(fig, f"{OID} · IN01 Shannon entropy (Shannon 1948), evenness = H / log2(k), all 319 respondents · same formula as P6.S10 IN01:Q14 (reproduced: "
              f"{q14} vs {s10_all}) · evenness depends on k, the number of options (Q6 has 14) · items side by side by gate, never subtracted (R01) · group-level data", y=0.0)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.save(fig, f"{OID}_typical_answer.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
