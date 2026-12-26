#!/usr/bin/env python3
"""L20261225-07 — LM32 (new) specification curve (multiverse analysis): does 'vice presidents receive the worse experience past the
meeting' (PT39) hold across every reasonable way of reading it — and does any other level show the same curve?

Question (holistic; rotation across every reading). PT39 rests on comparisons that lean the same way while none survives correction. A
reading built from many weak comparisons can be an artefact of which items, cut-points and comparators were picked. A specification curve
lays out every defensible specification at once (Simonsohn, Simmons & Nelson 2020; Steegen, Tuerlinckx, Gelman & Vanpaemel 2016) and
asks how many lean which way. Rotation: the same curve with each level as the focal group, so the vice president's curve is read against
the curves the other levels would show.
Specifications (fixed before results): every receiving item from Agree to Case, each with two cut-points, oriented so that higher =
the better experience (orientation INFERRED): Agree — Q8_1 … Q8_7 'Frequently' / 'Frequently or occasionally'; Q9 and Q10 the same two;
Vision — Q12_3, Q12_5, Q12_6, Q12_7 'Agree or strongly agree' / 'Strongly agree'; Q12_1, Q12_2, Q12_4, Q12_8, Q12_9 (statements against
the material) 'Disagree or strongly disagree' / 'Strongly disagree'; Q14 options 3–5 / 4–5; Q16 'Frequently' / 'Frequently or
occasionally'; Case — Q18 options 1–3 / 1–2. 42 readings × 4 comparators (each other level, and the other three summed within one item
only, R01) = 168 specifications per focal level. Q17 (building a business case) is not something a vendor does to the decision-maker and
is left out. Statistic per specification: difference of shares focal − comparator, two-sided z test; BH within each focal level's 168.
Summary per focal level: share of specifications on the worse side, median difference, counts below p 0.05 and beyond BH.
No joint test: the specifications share respondents and items correlate within people; group tables cannot give the joint null that
Simonsohn et al. build by resampling respondents (R04). The curves are compared across levels descriptively.
Rules: one binary share of one item per specification (R01); levels of one non-overlapping dimension (R06); every level n >= 42 (R05);
groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261225-07_specs.csv, _curves.csv, _curve.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L07_lm32_specification_curve_vice_presidents.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261225-07"
LEVELS = ["C-LEVEL-MANAGER", "C-LEVEL-DIRECTOR", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-C-LEVEL"]
SHORT = {"C-LEVEL-MANAGER": "Manager", "C-LEVEL-DIRECTOR": "Director", "C-LEVEL-VICE-PRESIDENT": "Vice president", "C-LEVEL-C-LEVEL": "C-level"}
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


def main():
    gp = lc.gate_profile()
    rows = []
    for f in LEVELS:
        comps = [(SHORT[c], [c]) for c in LEVELS if c != f] + [("other three levels", [c for c in LEVELS if c != f])]
        for it, gate, opts, cut in READ:
            k1, n1 = lc.k_of(gp, it, f, opts)
            for cname, cs in comps:
                k2, n2 = lc.k_pooled(gp, it, cs, opts)
                p1, p2, pp = k1 / n1, k2 / n2, (k1 + k2) / (n1 + n2)
                se0 = (pp * (1 - pp) * (1 / n1 + 1 / n2)) ** 0.5
                se = (p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2) ** 0.5
                p = float(2 * norm.sf(abs(p1 - p2) / se0)) if se0 > 0 else 1.0
                rows.append({"focal": SHORT[f], "comparator": cname, "item": it, "gate": gate, "cut": cut, "n_focal": n1, "n_comparator": n2,
                             "share_focal": round(p1, 4), "share_comparator": round(p2, 4), "difference": round(p1 - p2, 4),
                             "ci_lo": round(p1 - p2 - 1.96 * se, 4), "ci_hi": round(p1 - p2 + 1.96 * se, 4), "p": round(p, 5),
                             "combo_id": f"IS03:{it}"})
    S = pd.DataFrame(rows)
    S["p_bh_within_focal"] = 0.0
    for f in S.focal.unique():
        m = S.focal == f
        S.loc[m, "p_bh_within_focal"] = np.round(lc.bh(S.loc[m, "p"].values), 5)
    lc.write_csv(S, f"{OID}_specs.csv")
    C = []
    for f in [SHORT[c] for c in LEVELS]:
        s = S[S.focal == f]
        for scope, ss in [("all 168", s), ("vs other three summed (42)", s[s.comparator == "other three levels"])]:
            C.append({"focal": f, "scope": scope, "specifications": len(ss), "share_worse": round((ss.difference < 0).mean(), 4), "share_better": round((ss.difference > 0).mean(), 4),
                      "median_difference": round(ss.difference.median(), 4), "p_below_05_worse": int(((ss.p < 0.05) & (ss.difference < 0)).sum()),
                      "p_below_05_better": int(((ss.p < 0.05) & (ss.difference > 0)).sum()), "bh_worse": int(((ss.p_bh_within_focal < 0.05) & (ss.difference < 0)).sum()),
                      "bh_better": int(((ss.p_bh_within_focal < 0.05) & (ss.difference > 0)).sum())})
    Cu = pd.DataFrame(C)
    lc.write_csv(Cu, f"{OID}_curves.csv")
    vp = S[(S.focal == "Vice president") & (S.comparator == "other three levels")]
    vpg = vp.groupby("gate").difference.apply(lambda d: f"{(d < 0).mean():.2f} worse of {len(d)}")
    vpa = S[S.focal == "Vice president"]
    by_comp = vpa.groupby("comparator").difference.apply(lambda d: f"{(d < 0).mean():.2f}").to_dict()
    c42 = Cu[Cu.scope.str.startswith("vs")].set_index("focal")
    c168 = Cu[Cu.scope == "all 168"].set_index("focal")
    lc.write_summary(OID, [
        ["specifications", len(S), f"{len(READ)} readings × 4 comparators × 4 focal levels"],
        ["vp_vs_rest", f"worse {c42.loc['Vice president', 'share_worse']:.3f}; median {c42.loc['Vice president', 'median_difference']:+.3f}",
         f"p < 0.05 worse {c42.loc['Vice president', 'p_below_05_worse']} / better {c42.loc['Vice president', 'p_below_05_better']}; beyond BH worse {c42.loc['Vice president', 'bh_worse']}"],
        ["vp_all168", f"worse {c168.loc['Vice president', 'share_worse']:.3f}; median {c168.loc['Vice president', 'median_difference']:+.3f}",
         f"p < 0.05 worse {c168.loc['Vice president', 'p_below_05_worse']} / better {c168.loc['Vice president', 'p_below_05_better']}; beyond BH worse {c168.loc['Vice president', 'bh_worse']} / better {c168.loc['Vice president', 'bh_better']}"],
        ["vp_by_gate", "; ".join(f"{g} {v}" for g, v in vpg.items()), "vice presidents vs the other three, share of readings on the worse side"],
        ["vp_by_comparator", "; ".join(f"vs {k} {v}" for k, v in by_comp.items()), "share worse, 42 readings each"],
        ["curves_vs_rest", "; ".join(f"{f} worse {r.share_worse:.2f} (median {r.median_difference:+.3f}; BH worse {r.bh_worse} / better {r.bh_better})" for f, r in c42.iterrows()),
         "each level against the other three summed, 42 readings"],
        ["curves_all168", "; ".join(f"{f} worse {r.share_worse:.2f} (BH worse {r.bh_worse} / better {r.bh_better})" for f, r in c168.iterrows()), "each level against every comparator"],
        ["vp_rank_among_levels", int(c42.share_worse.rank(ascending=False)["Vice president"]), "rank of vice presidents' share of worse readings among the four levels (1 = most often worse)"],
        ["vp_worst_readings", "; ".join(f"{r.item} {r.cut[:20]} {r.difference:+.2f}" for r in vp.sort_values('difference').head(4).itertuples()), "largest gaps on the worse side, vs other three"],
        ["vp_best_readings", "; ".join(f"{r.item} {r.cut[:20]} {r.difference:+.2f}" for r in vp.sort_values('difference', ascending=False).head(3).itertuples()), "largest gaps on the better side"],
    ])

    # ---- visual: (top-left) VP vs other three, 42 readings sorted by difference with 95% CI; (bottom-left) indicator of gate; (right) share worse per focal level
    lc.setup_plot()
    fig = plt.figure(figsize=(16, 8))
    gs = fig.add_gridspec(2, 2, width_ratios=[2.2, 1], height_ratios=[3, 1], hspace=0.08, wspace=0.25)
    ax = fig.add_subplot(gs[0, 0])
    gx = fig.add_subplot(gs[1, 0], sharex=ax)
    bx = fig.add_subplot(gs[:, 1])
    v = vp.sort_values("difference").reset_index(drop=True)
    for i, r in v.iterrows():
        ax.plot([i, i], [r.ci_lo, r.ci_hi], color=lc.GRID, lw=2)
        ax.scatter(i, r.difference, marker="v" if r.difference < 0 else "^", s=34, color=lc.C2 if r.difference < 0 else lc.C1, edgecolor=lc.INK, lw=0.4, zorder=3)
    ax.axhline(0, color=lc.INK, lw=0.7)
    ax.set_ylabel("vice presidents minus the other three levels\n(share with the better experience; 95% CI)")
    ax.set_title(f"Vice presidents against the other three levels: {len(v)} readings, sorted — {int((v.difference < 0).sum())} on the worse side (▼), {int((v.difference > 0).sum())} on the better side (▲)",
                 loc="left", fontsize=9)
    plt.setp(ax.get_xticklabels(), visible=False)
    gates = ["Agree", "Vision", "Case"]
    for i, r in v.iterrows():
        gx.scatter(i, gates.index(r.gate), marker="s", s=22, color=lc.INK)
    gx.set_yticks(range(3))
    gx.set_yticklabels(gates, fontsize=8)
    gx.set_ylim(2.6, -0.6)
    gx.set_xticks(range(len(v)))
    nopt = {}
    for it, _, opts, cut in READ:
        nopt.setdefault(it, []).append(len(opts))
    strict = {(it, cut): len(opts) == min(nopt[it]) for it, _, opts, cut in READ}
    gx.set_xticklabels([f"{r['item']}{'*' if strict[(r['item'], r.cut)] else ''}" for _, r in v.iterrows()],
                       rotation=90, fontsize=6.3)
    gx.set_xlabel("reading (item; * = the stricter cut-point)")
    yy = np.arange(4)
    lv = [SHORT[c] for c in LEVELS]
    w = 0.38
    a = [c42.loc[f, "share_worse"] for f in lv]
    b = [c168.loc[f, "share_worse"] for f in lv]
    bx.barh(yy - w / 2, a, w, color=lc.C2, edgecolor=lc.INK, lw=0.5, label="against the other three summed (42)")
    bx.barh(yy + w / 2, b, w, color="white", hatch="///", edgecolor=lc.INK, lw=0.5, label="against every comparator (168)")
    for y_, x1, x2 in zip(yy, a, b):
        bx.text(x1 + 0.01, y_ - w / 2, f"{x1:.2f}", va="center", fontsize=8)
        bx.text(x2 + 0.01, y_ + w / 2, f"{x2:.2f}", va="center", fontsize=8)
    bx.axvline(0.5, color=lc.INK, lw=0.6, ls="--")
    bx.set_yticks(yy)
    bx.set_yticklabels(lv)
    bx.set_ylim(3.6, -0.6)
    bx.set_xlim(0, 1.05)
    bx.set_xlabel("share of readings on the worse side")
    bx.legend(fontsize=7.5, frameon=False, loc="lower right")
    bx.set_title("The same curve for every level", loc="left", fontsize=9)
    fig.suptitle("Every way of reading it at once: do vice presidents receive the worse experience past the meeting?", x=0.01, ha="left", fontsize=11.5)
    lc.footer(fig, f"{OID} · LM32 specification curve / multiverse (Simonsohn, Simmons & Nelson 2020; Steegen et al. 2016) — method candidate, new today · 42 readings fixed before results, orientation INFERRED · "
              "no joint test (specifications share respondents; R04) · counts reconstructed from rounded shares; levels summed within one item only (R01) · groups, not people (R07)", y=0.03)
    lc.save(fig, f"{OID}_curve.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
