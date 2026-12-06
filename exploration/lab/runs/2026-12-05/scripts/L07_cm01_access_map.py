#!/usr/bin/env python3
"""L20261205-07 — CM01 Correspondence analysis: the shape of Access — how the published groups and the answers to 'How likely
are you to respond to each method of being contacted by a vendor sales person?' map together.

Question: the 2026-12-04 runs found that Access is the gate where groups differ (PT02) and that C-level groups form the one
cluster beyond noise (PT10). Seen as a map rather than as tests, what is the main axis along which groups separate at Access —
which channels and which answers pull groups apart, and which groups sit at either end?
Method: CM01 correspondence analysis (Greenacre 2007) of the concatenated table: rows are the 39 usable groups (n >= 25) of
the 11 non-overlapping dimensions; columns are the 6 channels of Q3 × 4 answers (Never, Rarely, Occasionally, Frequently),
counts reconstructed as round(share × n). Concatenating the six channel tables of one question (one stem, one scale, one base)
gives the average of their inertias (Greenacre 2007, ch. 16); nothing is combined across questions (R01). Symmetric map,
principal coordinates; contributions read the axes. Groups of different dimensions share respondents, so the map describes
groups, not people (R07); no test is run.
Operation: rotation (every non-overlapping dimension at once) — correspondence / topology. Line: groups × answers at Access.
Combination: CM01:Q3_1+Q3_2+Q3_3+Q3_4+Q3_5+Q3_6 (valid_with_condition: R07, R05).
Writes outputs/L20261205-07_rows.csv, outputs/L20261205-07_columns.csv, outputs/L20261205-07_inertia.csv,
outputs/L20261205-07_access_map.svg, outputs/L20261205-07_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-07"
ITEMS = [f"Q3_{i}" for i in range(1, 7)]
ANS = {1: "Never", 2: "Rarely", 3: "Occasionally", 4: "Frequently"}


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    qm = lc.question_map()
    groups = [c for c in coh.index if coh.loc[c, "dimension_id"] in lc.exclusive_dims() and lc.usable(c, coh)]
    cols = [(it, o) for it in ITEMS for o in ANS]
    N = np.array([[lc.counts(gp, it, g, int(coh.loc[g, "n_i"]), options=[float(o)])[0] for it, o in cols] for g in groups], float)
    P = N / N.sum()
    r = P.sum(1)
    c = P.sum(0)
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    # deterministic signs: largest absolute column loading positive
    for k in range(len(sv)):
        if Vt[k, np.argmax(np.abs(Vt[k]))] < 0:
            Vt[k] *= -1
            U[:, k] *= -1
    eig = sv ** 2
    F = (U * sv) / np.sqrt(r)[:, None]
    G = (Vt.T * sv) / np.sqrt(c)[:, None]
    ctr_r = (r[:, None] * F ** 2) / eig
    ctr_c = (c[:, None] * G ** 2) / eig
    inertia = pd.DataFrame({"axis": range(1, len(eig) + 1), "eigenvalue": eig.round(6), "share": (eig / eig.sum()).round(4),
                            "cumulative": (np.cumsum(eig) / eig.sum()).round(4)})
    inertia = inertia[inertia.eigenvalue > 1e-12]
    lc.write_csv(inertia, f"{OID}_inertia.csv")
    R = pd.DataFrame({"cohort": groups, "group": [lc.label(g, coh) for g in groups], "dimension": [dims.loc[coh.loc[g, "dimension_id"], "name"] for g in groups],
                      "n": [int(coh.loc[g, "n_i"]) for g in groups], "mass": r.round(5), "dim1": F[:, 0].round(4), "dim2": F[:, 1].round(4),
                      "ctr1": ctr_r[:, 0].round(4), "ctr2": ctr_r[:, 1].round(4)})
    C = pd.DataFrame({"item": [it for it, _ in cols], "channel_VERBATIM": [lc.item_text(it, qm) for it, _ in cols], "answer": [ANS[o] for _, o in cols],
                      "mass": c.round(5), "dim1": G[:, 0].round(4), "dim2": G[:, 1].round(4), "ctr1": ctr_c[:, 0].round(4), "ctr2": ctr_c[:, 1].round(4)})
    lc.write_csv(R, f"{OID}_rows.csv")
    lc.write_csv(C, f"{OID}_columns.csv")

    def top(df, k, sign, lab):
        d = df[np.sign(df[f"dim{k}"]) == sign].sort_values(f"ctr{k}", ascending=False).head(3)
        return "; ".join(lab(x) for x in d.itertuples())
    cl = lambda x: f"{x.channel_VERBATIM}: {x.answer}"  # noqa: E731
    gl = lambda x: x.group  # noqa: E731
    lc.write_summary(OID, [
        ["groups", len(groups), "usable groups of 11 non-overlapping dimensions"],
        ["columns", len(cols), "6 channels × 4 answers"],
        ["total_inertia", round(float(eig.sum()), 6), "mean of the six channel tables' inertias"],
        ["axis1_share", float(inertia.share.iloc[0]), ""],
        ["axis2_share", float(inertia.share.iloc[1]), ""],
        ["axis1_positive_answers", top(C, 1, 1, cl), "largest contributions"],
        ["axis1_negative_answers", top(C, 1, -1, cl), ""],
        ["axis1_positive_groups", top(R, 1, 1, gl), ""],
        ["axis1_negative_groups", top(R, 1, -1, gl), ""],
        ["axis2_positive_answers", top(C, 2, 1, cl), ""],
        ["axis2_negative_answers", top(C, 2, -1, cl), ""],
        ["axis2_positive_groups", top(R, 2, 1, gl), ""],
        ["axis2_negative_groups", top(R, 2, -1, gl), ""],
        ["clevel_groups_axis1", "; ".join(f"{x.group} {x.dim1:+.3f}" for x in R[R.group.str.startswith("C-level")].itertuples()), ""],
    ])

    # ---- visual: symmetric biplot, groups as markers by layer, answers as text; strongest columns only
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.6, 8.2))
    layer_mk = {"person": ("o", lc.C1), "company": ("s", lc.C2), "engagement": ("^", lc.C3)}
    for x in R.itertuples():
        lay = dims.loc[coh.loc[x.cohort, "dimension_id"], "layer"]
        mk, col = layer_mk.get(lay, ("D", lc.MUTED))
        ax.plot(x.dim1, x.dim2, mk, color=col, ms=4 + 10 * x.mass ** 0.5, mfc="white" if lay == "company" else col, alpha=0.9)
        if x.ctr1 > 1.5 / len(R) or x.ctr2 > 1.5 / len(R):
            ax.annotate(lc.short(x.group, 46), (x.dim1, x.dim2), xytext=(4, 3), textcoords="offset points", fontsize=7.2, color=lc.INK)
    strong = C[(C.ctr1 > 1.5 / len(C)) | (C.ctr2 > 1.5 / len(C))]
    scale = np.abs(R[["dim1", "dim2"]].values).max() / max(np.abs(strong[["dim1", "dim2"]].values).max(), 1e-9)
    for x in strong.itertuples():
        ax.annotate("", (x.dim1 * scale, x.dim2 * scale), (0, 0), arrowprops=dict(arrowstyle="-|>", color=lc.MUTED, lw=0.7))
        ax.text(x.dim1 * scale, x.dim2 * scale, f" {x.channel_VERBATIM}: {x.answer}", fontsize=7.6, color=lc.C4, fontweight="bold")
    for lay, (mk, col) in layer_mk.items():
        ax.plot([], [], mk, color=col, mfc="white" if lay == "company" else col, label=f"group — {lay} dimension")
    ax.axhline(0, color=lc.GRID, lw=0.8)
    ax.axvline(0, color=lc.GRID, lw=0.8)
    ax.set_xlabel(f"Axis 1 ({inertia.share.iloc[0] * 100:.0f}% of inertia)")
    ax.set_ylabel(f"Axis 2 ({inertia.share.iloc[1] * 100:.0f}% of inertia)")
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.set_title("Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' — groups × answers\n"
                 f"Axis 1 ({inertia.share.iloc[0] * 100:.0f}%): {lc.short(top(C, 1, 1, cl), 70)}  ↔  {lc.short(top(C, 1, -1, cl), 70)}", loc="left", fontsize=9.6)
    lc.footer(fig, f"{OID} · CM01 correspondence analysis (Greenacre 2007), concatenated table of the six Q3 channels (one question, one scale) × 39 usable groups; "
              "symmetric map, principal coordinates; answer arrows rescaled to the group cloud (direction only); labelled: contribution above 1.5 × the average to axis 1 or 2 · groups of "
              "different dimensions share respondents: the map describes groups, not people (R07); no test · counts round(share × n)")
    lc.save(fig, f"{OID}_access_map.svg")
    print(inertia.head(4).to_string())
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
