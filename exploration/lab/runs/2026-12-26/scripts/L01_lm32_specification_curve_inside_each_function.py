#!/usr/bin/env python3
"""L20261226-01 — LM32 specification curve (multiverse analysis), rotated into each function: does 'the worse experience sits in the
middle of the hierarchy' (PT95) hold among business decision-makers and among IT decision-makers taken separately?

Lead (2026-12-25, 'where to look next'): PT95 rests on the combined level line, where function is mixed in. Rotation: the same curve,
same 42 readings, inside each function, so the reading cannot come from IT and business decision-makers being spread differently over
the levels. Specifications (unchanged from L20261225-07, fixed before results): every receiving item from Agree to Case, each with two
cut-points, oriented so that higher = the better experience (orientation INFERRED, carried): Agree Q8_1 … Q8_7, Q9, Q10 'Frequently' /
'Frequently or occasionally'; Vision Q12_3, Q12_5, Q12_6, Q12_7 'Agree or strongly agree' / 'Strongly agree'; Q12_1, Q12_2, Q12_4, Q12_8,
Q12_9 (statements against the material) 'Disagree or strongly disagree' / 'Strongly disagree'; Q14 options 3–5 / 4–5; Q16 'Frequently' /
'Frequently or occasionally'; Case Q18 options 1–3 / 1–2.
Groups (published cross tables, D-LEVEL-BUS and D-LEVEL-IT; R05): business — Manager 30, Director 81, Vice president 30 (C-level 18 shown
in the bases, never compared); IT — Manager 44, Director 70, C-level 34 (Vice president 12 shown, never compared). Inside each function every
usable level is focal in turn; comparators are each other usable level and the other usable levels summed within one item only (R01):
42 readings × 3 comparators × 3 focal levels × 2 functions = 756 specifications. Statistic: difference of shares focal − comparator,
two-sided z test (pooled SE), 95% Wald interval; BH within each focal level's 126. No joint test (specifications share respondents; R04).
Prediction from PT95 (stated before results): business vice presidents and directors on the worse side of business managers; IT directors on
the worse side of IT managers and IT C-level.
Rules: one binary share of one item per specification (R01); levels of one non-overlapping dimension (R06); every compared group n >= 25
(R05); groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261226-01_specs.csv, _curves.csv, _curve.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L01_lm32_specification_curve_inside_each_function.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261226-01"
FUNCS = {
    "Business": {"Manager": "C-LEVEL-BUS-MANAGER", "Director": "C-LEVEL-BUS-DIRECTOR", "Vice president": "C-LEVEL-BUS-VICE-PRESIDENT"},
    "IT": {"Manager": "C-LEVEL-IT-MANAGER", "Director": "C-LEVEL-IT-DIRECTOR", "C-level": "C-LEVEL-IT-C-LEVEL"},
}
SHOWN_ONLY = {"Business": ("C-level", "C-LEVEL-BUS-C-LEVEL"), "IT": ("Vice president", "C-LEVEL-IT-VICE-PRESIDENT")}
ORDER = ["Manager", "Director", "Vice president", "C-level"]
READ = []
for i in range(1, 8):
    READ += [(f"Q8_{i}", "Agree", [4], "Frequently"), (f"Q8_{i}", "Agree", [3, 4], "Frequently or occasionally")]
for q in ["Q9", "Q10"]:
    READ += [(q, "Agree", [4], "Frequently"), (q, "Agree", [3, 4], "Frequently or occasionally")]
for i in [3, 5, 6, 7]:
    READ += [(f"Q12_{i}", "Vision", [3, 4], "Agree or strongly agree"), (f"Q12_{i}", "Vision", [4], "Strongly agree")]
for i in [1, 2, 4, 8, 9]:
    READ += [(f"Q12_{i}", "Vision", [1, 2], "Disagree or strongly disagree (item against the material)"), (f"Q12_{i}", "Vision", [1], "Strongly disagree (item against the material)")]
READ += [("Q14", "Vision", [3, 4, 5], "options 3–5"), ("Q14", "Vision", [4, 5], "options 4–5"), ("Q16", "Vision", [4], "Frequently"),
         ("Q16", "Vision", [3, 4], "Frequently or occasionally"), ("Q18", "Case", [1, 2, 3], "options 1–3"), ("Q18", "Case", [1, 2], "options 1–2")]
PRED_WORSE = {("Business", "Vice president"), ("Business", "Director"), ("IT", "Director")}


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    rows = []
    for fn, lv in FUNCS.items():
        for f, fc in lv.items():
            others = [(k, c) for k, c in lv.items() if k != f]
            comps = [(k, [c]) for k, c in others] + [("other usable levels", [c for _, c in others])]
            for it, gate, opts, cut in READ:
                k1, n1 = lc.k_of(gp, it, fc, opts)
                for cname, cs in comps:
                    k2, n2 = lc.k_pooled(gp, it, cs, opts)
                    p1, p2, pp = k1 / n1, k2 / n2, (k1 + k2) / (n1 + n2)
                    se0 = (pp * (1 - pp) * (1 / n1 + 1 / n2)) ** 0.5
                    se = (p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2) ** 0.5
                    p = float(2 * norm.sf(abs(p1 - p2) / se0)) if se0 > 0 else 1.0
                    rows.append({"function": fn, "focal": f, "comparator": cname, "item": it, "gate": gate, "cut": cut, "n_focal": n1, "n_comparator": n2,
                                 "share_focal": round(p1, 4), "share_comparator": round(p2, 4), "difference": round(p1 - p2, 4),
                                 "ci_lo": round(p1 - p2 - 1.96 * se, 4), "ci_hi": round(p1 - p2 + 1.96 * se, 4), "p": round(p, 5), "combo_id": f"IS03:{it}"})
    S = pd.DataFrame(rows)
    S["p_bh_within_focal"] = 0.0
    for (fn, f), m in S.groupby(["function", "focal"]).groups.items():
        S.loc[m, "p_bh_within_focal"] = np.round(lc.bh(S.loc[m, "p"].values), 5)
    lc.write_csv(S, f"{OID}_specs.csv")
    C = []
    for fn, lv in FUNCS.items():
        for f in lv:
            s = S[(S.function == fn) & (S.focal == f)]
            for scope, ss in [("all 126", s), ("vs other usable levels summed (42)", s[s.comparator == "other usable levels"])]:
                C.append({"function": fn, "focal": f, "scope": scope, "n_focal": int(s.n_focal.iloc[0]), "specifications": len(ss),
                          "share_worse": round((ss.difference < 0).mean(), 4), "share_better": round((ss.difference > 0).mean(), 4),
                          "median_difference": round(ss.difference.median(), 4), "p_below_05_worse": int(((ss.p < 0.05) & (ss.difference < 0)).sum()),
                          "p_below_05_better": int(((ss.p < 0.05) & (ss.difference > 0)).sum()), "bh_worse": int(((ss.p_bh_within_focal < 0.05) & (ss.difference < 0)).sum()),
                          "bh_better": int(((ss.p_bh_within_focal < 0.05) & (ss.difference > 0)).sum()),
                          "predicted_worse": (fn, f) in PRED_WORSE})
    Cu = pd.DataFrame(C)
    lc.write_csv(Cu, f"{OID}_curves.csv")
    c42 = Cu[Cu.scope.str.startswith("vs")].set_index(["function", "focal"])
    c126 = Cu[Cu.scope == "all 126"].set_index(["function", "focal"])

    def held(fn, f):
        sw = c42.loc[(fn, f), "share_worse"]
        pred = (fn, f) in PRED_WORSE
        return (sw > 0.5) == pred
    preds = [f"{fn} {f}: predicted {'worse' if (fn, f) in PRED_WORSE else 'better'}, worse in {c42.loc[(fn, f), 'share_worse']:.2f} — {'as predicted' if held(fn, f) else 'not as predicted'}"
             for fn, lv in FUNCS.items() for f in lv]
    n_held = sum(held(fn, f) for fn, lv in FUNCS.items() for f in lv)
    bases = "; ".join(f"{fn}: " + ", ".join(f"{f} {int(coh.loc[c, 'n_i'])}" for f, c in lv.items()) + f" ({SHOWN_ONLY[fn][0]} {int(coh.loc[SHOWN_ONLY[fn][1], 'n_i'])}, shown only)"
                      for fn, lv in FUNCS.items())
    pair = {}
    for fn, lv in FUNCS.items():
        for f in lv:
            for g in lv:
                if f < g:
                    s = S[(S.function == fn) & (S.focal == f) & (S.comparator == g)]
                    pair[(fn, f, g)] = (s.difference < 0).mean()
    lc.write_summary(OID, [
        ["specifications", len(S), f"{len(READ)} readings × 3 comparators × 3 focal levels × 2 functions"],
        ["bases", bases, "published cross groups D-LEVEL-BUS and D-LEVEL-IT (R05)"],
        ["curves_business", "; ".join(f"{f} worse {c42.loc[('Business', f), 'share_worse']:.2f} (median {c42.loc[('Business', f), 'median_difference']:+.3f}; BH worse {c42.loc[('Business', f), 'bh_worse']} / better {c42.loc[('Business', f), 'bh_better']})" for f in FUNCS["Business"]),
         "each business level against the other usable business levels summed, 42 readings"],
        ["curves_it", "; ".join(f"{f} worse {c42.loc[('IT', f), 'share_worse']:.2f} (median {c42.loc[('IT', f), 'median_difference']:+.3f}; BH worse {c42.loc[('IT', f), 'bh_worse']} / better {c42.loc[('IT', f), 'bh_better']})" for f in FUNCS["IT"]),
         "each IT level against the other usable IT levels summed, 42 readings"],
        ["curves_all126", "; ".join(f"{fn} {f} worse {r.share_worse:.2f} (p<0.05 worse {r.p_below_05_worse} / better {r.p_below_05_better}; BH worse {r.bh_worse} / better {r.bh_better})" for (fn, f), r in c126.iterrows()),
         "each level against every comparator inside its function"],
        ["prediction_held", f"{n_held} of 6", "; ".join(preds)],
        ["pairwise_share_worse", "; ".join(f"{fn} {f} vs {g} {v:.2f}" for (fn, f, g), v in pair.items()), "share of the 42 readings where the first level is on the worse side"],
        ["bh_total", int((S.p_bh_within_focal < 0.05).sum()), f"of {len(S)} specifications beyond BH (within focal level)"],
    ])

    # ---- visual: per function, share of readings on the worse side for each focal level (against the others summed; against every comparator)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2), sharex=True)
    for ax, (fn, lv) in zip(axes, FUNCS.items()):
        levels = [x for x in ORDER if x in lv]
        yy = np.arange(len(levels))
        w = 0.38
        a = [c42.loc[(fn, f), "share_worse"] for f in levels]
        b = [c126.loc[(fn, f), "share_worse"] for f in levels]
        ax.barh(yy - w / 2, a, w, color=lc.C2, edgecolor=lc.INK, lw=0.5, label="against the other usable levels summed (42 readings)")
        ax.barh(yy + w / 2, b, w, color="white", hatch="///", edgecolor=lc.INK, lw=0.5, label="against every comparator (126)")
        for y_, x1, x2, f in zip(yy, a, b, levels):
            ax.text(x1 + 0.01, y_ - w / 2, f"{x1:.2f}", va="center", fontsize=8)
            ax.text(x2 + 0.01, y_ + w / 2, f"{x2:.2f}", va="center", fontsize=8)
            mark = "predicted worse ▼" if (fn, f) in PRED_WORSE else "predicted better ▲"
            ax.text(1.02, y_, mark, va="center", fontsize=7.5, color=lc.MUTED)
        ax.axvline(0.5, color=lc.INK, lw=0.6, ls="--")
        ax.set_yticks(yy)
        ax.set_yticklabels([f"{f} (n {c42.loc[(fn, f), 'n_focal']})" for f in levels])
        ax.set_ylim(len(levels) - 0.4, -0.6)
        ax.set_xlim(0, 1.32)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_xlabel("share of readings on the worse side")
        sh = SHOWN_ONLY[fn]
        ax.set_title(f"{fn} decision-makers ({sh[0]} n {int(coh.loc[sh[1], 'n_i'])}: shown in bases only, R05)", loc="left", fontsize=9.5)
    axes[0].legend(fontsize=7.5, frameon=False, loc="lower left", bbox_to_anchor=(0, -0.32), ncol=2)
    fig.suptitle("Inside each function: which levels receive the worse experience from the meeting to the case? (42 readings each)", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.08, 1, 0.94))
    lc.footer(fig, f"{OID} · LM32 specification curve / multiverse (Simonsohn, Simmons & Nelson 2020), the 42 readings of L20261225-07 unchanged, rotated into each function · "
              "orientation INFERRED · prediction from PT95 stated before results · no joint test (specifications share respondents; R04) · counts reconstructed from rounded shares; "
              "levels summed within one item only (R01) · groups below 25 shown, never compared (R05) · groups, not people (R07)", y=0.03)
    lc.save(fig, f"{OID}_curve.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
