#!/usr/bin/env python3
"""L20261231-01 — LM18 merging p-values under arbitrary dependence, used again unchanged: one pooled test of PT107 ('where industries
differ at all, the public sector is served worse') across every reading in which the industries spread beyond sampling, at three gates.

Lead named on 2026-12-30 ('Where to look next', fixed before today's results): "one pooled test of 'public sector below the mean'
across every reading with tau > 0 from all three gates (Fisher's combination or a sign test across the 29 readings), fixed now — it
would give PT107 its first corrected cell or send it back to candidate."
Why this vantage: the vendor's vertical key (identity) has been read reading by reading; PT107 grew one narrow, uncorrected reading
at a time. Read as one question across the room (Agree → Case, L20261228-05), the door (Access, L20261229-01) and the starting point
(Baseline, L20261230-01): is the public sector on the worse side more often than chance — after accounting for the fact that the
readings share the same 26 public-sector respondents?
Design (stated before results):
  - readings: every row of the three BY03 pooling files with tau > 0 (16 + 9 + 4 = 29), read unchanged from inputs/ (checksums in
    inputs/inputs_manifest.csv). In all three files a higher share is the better (or easier) side: L20261228-05 oriented every
    reading so ('raw on the better side'; items against the material read as disagreement), L20261229-01 reads reachability
    (responds, meets, screens out 40% or fewer) and L20261230-01 reads the Baseline qualities and spending as 'below the mean'.
  - per reading: the public sector (n 26) against the other five industries n >= 25 pooled within the one item and cut (R01; media,
    14, left out as in the source runs, R05); one-sided Fisher exact p for 'public sector lower'.
  - decision (fixed now): the readings share respondents, so independence cannot be assumed. The pooled p is Vovk & Wang's twice
    the arithmetic mean (valid under any dependence; LM18). P1: pooled p < 0.05 -> PT107 gains its first corrected cell; otherwise
    it is not shown beyond chance when pooled. Fisher's combination and the sign test (both named on 2026-12-30) assume independent
    readings and are reported as sensitivities, not as the decision.
  - robustness (stated before results): the same test over every reading of the three files (tau > 0 or not), so the choice of
    readings by spread cannot drive the result.
Rules: one item and cut per test (R01); industries do not overlap (R06); public sector n 26 >= 25 (R05); groups, not people (R07).
No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261231-01_readings.csv, _merged.csv, _pooled.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L01_lm18_pt107_pooled_across_gates.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import binomtest, chi2, fisher_exact  # noqa: E402

OID = "L20261231-01"
PUB = "C-INDUSTRY7-PUBLIC-SECTOR"
SRC = [("2026-12-28", "L20261228-05", "room (Agree → Case)"), ("2026-12-29", "L20261229-01", "door (Access)"), ("2026-12-30", "L20261230-01", "Baseline")]


def readings():
    rows = []
    for d, oid, gate_label in SRC:
        P = lc.rd(f"exploration/lab/runs/2026-12-31/inputs/from_{d}/{oid}_pooling.csv")
        C = lc.rd(f"exploration/lab/runs/2026-12-31/inputs/from_{d}/{oid}_cells.csv")
        for r in P.itertuples():
            c = C[(C["item"] == r.item) & (C.cut == r.cut)]
            pub = c[c.cohort == PUB].iloc[0]
            oth = c[(c.cohort != PUB) & (c.compared == "True")]
            k1, n1 = int(pub.x_reconstructed), int(pub.n)
            k2, n2 = int(oth.x_reconstructed.astype(int).sum()), int(oth.n.astype(int).sum())
            p_low = float(fisher_exact([[k1, n1 - k1], [k2, n2 - k2]], alternative="less")[1])
            side_src = getattr(r, "public_side", "") if hasattr(r, "public_side") else ("below the mean" if pub.below_mean == "True" else ("above the mean" if pub.above_mean == "True" else "at the mean (tau 0)"))
            rows.append({"source_output": oid, "gate": gate_label, "item": r.item, "cut": r.cut, "tau": float(r.tau), "tau_positive": float(r.tau) > 0,
                         "public_k": k1, "public_n": n1, "public_share": round(k1 / n1, 4), "others_k": k2, "others_n": n2,
                         "others_share": round(k2 / n2, 4), "difference": round(k1 / n1 - k2 / n2, 4), "public_lower": k1 / n1 < k2 / n2,
                         "p_public_lower": round(p_low, 6), "public_side_in_source": side_src, "combo_id": r.combo_id})
    return pd.DataFrame(rows)


def fisher_comb(p):
    p = np.clip(np.asarray(p, float), 1e-300, 1)
    x = -2 * np.log(p).sum()
    return float(chi2.sf(x, 2 * len(p)))


def main():
    R = readings()
    lc.write_csv(R, f"{OID}_readings.csv")
    sets = {"tau > 0 (29 named)": R[R.tau_positive], "every reading (robustness)": R}
    out = []
    for name, S in sets.items():
        m = lc.merge_p(S.p_public_lower.values)
        lower = int(S.public_lower.sum())
        nonzero = int((S.difference != 0).sum())
        sign = binomtest(lower, nonzero, 0.5, alternative="greater").pvalue if nonzero else float("nan")
        out.append({"set": name, "readings": len(S), "public_lower": lower, "nonzero": nonzero, "vovk_wang_arith2": round(m["arith2"], 6),
                    "vovk_wang_geom_e": round(m["geom_e"], 6), "bonferroni": round(m["bonferroni"], 6), "cauchy_sensitivity": round(m["cauchy"], 6),
                    "fisher_independence": round(fisher_comb(S.p_public_lower.values), 6), "sign_test_independence": round(float(sign), 6),
                    "share_p_below_05": round(m["share_below_05"], 4), "median_difference": round(float(S.difference.median()), 4)})
    M = pd.DataFrame(out)
    lc.write_csv(M, f"{OID}_merged.csv")
    a, b = M.iloc[0], M.iloc[1]
    T = R[R.tau_positive]
    by_gate = "; ".join(f"{g}: lower in {int(s.public_lower.sum())} of {len(s)} (median difference {s.difference.median():+.3f})" for g, s in T.groupby("gate", sort=False))
    held = a.vovk_wang_arith2 < 0.05
    strongest = T.sort_values("p_public_lower").head(3)
    lc.write_summary(OID, [
        ["readings", int(a.readings), "readings with tau > 0 in L20261228-05 (16), L20261229-01 (9), L20261230-01 (4)"],
        ["public_lower", f"{int(a.public_lower)} of {int(a.readings)}", "readings in which the public sector's raw share is below the other five industries pooled"],
        ["by_gate", by_gate, "tau > 0 readings, by gate"],
        ["pooled_p", f"{a.vovk_wang_arith2:.4f}", "Vovk–Wang twice the arithmetic mean of 29 one-sided Fisher p (valid under any dependence) — the decision"],
        ["p1_pooled", "held" if held else "not held", f"P1 (fixed 2026-12-30): pooled p < 0.05 -> PT107 gains its first corrected cell; pooled p {a.vovk_wang_arith2:.4f} (e×GM {a.vovk_wang_geom_e:.4f}; Bonferroni {a.bonferroni:.4f})"],
        ["sensitivities", f"Fisher {a.fisher_independence:.4f}; sign test {a.sign_test_independence:.4f}; Cauchy {a.cauchy_sensitivity:.4f}", "Fisher's combination and the sign test assume independent readings (they share the same 26 respondents) — not the decision"],
        ["robustness_all", f"lower in {int(b.public_lower)} of {int(b.readings)}; pooled p {b.vovk_wang_arith2:.4f}; sign test {b.sign_test_independence:.4f}", "every reading of the three files, tau > 0 or not"],
        ["strongest", "; ".join(f"{r.item} {lc.short(r.cut, 22)} ({r.gate}): {r.public_share:.2f} vs {r.others_share:.2f}, p {r.p_public_lower:.3f}" for r in strongest.itertuples()), "three smallest one-sided p among the 29"],
        ["below_05", f"{int((T.p_public_lower < 0.05).sum())} of {len(T)}", "readings with one-sided p < 0.05 before any correction"],
    ])

    # ---- visual: one row per reading, public sector against the other industries, grouped by gate; merged p in the title
    lc.setup_plot()
    T = T.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10.5, 0.33 * len(T) + 2.4))
    for i, r in T.iterrows():
        ax.plot([r.others_share, r.public_share], [i, i], color=lc.MUTED, lw=1, zorder=1)
        ax.scatter(r.others_share, i, marker="o", s=34, facecolor="white", edgecolor=lc.INK, zorder=2)
        ax.scatter(r.public_share, i, marker="D" if r.public_lower else "^", s=34, color=lc.C2 if r.public_lower else lc.C1, zorder=3)
        ax.text(1.02, i, f"{r.difference:+.2f}  p {r.p_public_lower:.3f}", va="center", fontsize=7.5, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(len(T)))
    ax.set_yticklabels([f"{r.gate.split(' ')[0]} · {r.item} {lc.short(r.cut, 26)}" for r in T.itertuples()], fontsize=7.6)
    ax.invert_yaxis()
    ax.set_xlim(-0.02, 1.02)
    ax.set_xlabel("share (higher = the better or easier side in every reading)")
    for k, g in enumerate(T.gate.unique()[:-1]):
        y = T.index[T.gate == g].max() + 0.5
        ax.axhline(y, color=lc.GRID, lw=0.8)
    ax.scatter([], [], marker="o", facecolor="white", edgecolor=lc.INK, label="other five industries, pooled (n 279)")
    ax.scatter([], [], marker="D", color=lc.C2, label="public sector (n 26), lower")
    ax.scatter([], [], marker="^", color=lc.C1, label="public sector, not lower")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=8)
    ax.set_title(f"PT107 pooled across three gates: public sector lower in {int(a.public_lower)} of {int(a.readings)} readings; "
                 f"pooled p {a.vovk_wang_arith2:.3f} (valid under dependence)", loc="left", fontsize=10.5, pad=26)
    lc.footer(fig, f"{OID} · LM18 Vovk–Wang merging (twice the mean of one-sided Fisher exact p) · readings with tau > 0 from L20261228-05, L20261229-01, "
              f"L20261230-01 (inputs/, checksummed) · media (14) left out (R05) · Fisher's combination {a.fisher_independence:.4f} and sign test "
              f"{a.sign_test_independence:.4f} assume independent readings · groups, not people (R07) · readings INFERRED")
    lc.save(fig, f"{OID}_pooled.svg")


if __name__ == "__main__":
    main()
