#!/usr/bin/env python3
"""L20261209-07 — CM01 Correspondence analysis at the Case gate: how the published groups and the answers about building the
business case map together — the process (Q17) and the vendor's material for it (Q18), each on its own map.

Question: the lab has mapped groups at Access (L20261205-07) and clustered them at Access, Agree and Vision (L20261204-09); the Case
gate has not been mapped. Seen as a map rather than as tests, along which axis do groups separate when they describe building the
case — and is there more spread on the map than sampling alone would draw?
Q17 'Which of the following best describes the process of developing a business case to justify investment for you/your organization?'
Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials
helps you develop convincing reasons to invest?' (VERBATIM). Substantive options only (Q17 1–5, Q18 1–5; Don't know and Other dropped).
Method: CM01 correspondence analysis (Greenacre 2007) of the groups × options table of ONE question at a time — two maps, never one
table across questions (R01). Rows: the 39 usable groups (n >= 25) of the 11 non-overlapping dimensions; counts round(share × n).
Symmetric map, principal coordinates; contributions read the axes. Groups of different dimensions share respondents, so the map
describes groups, not people (R07); no chi-square test is run. Null band, fixed before computing: total inertia when every group is
redrawn from the all-319 distribution at its own n (parametric bootstrap, 1,000 draws, seed 20261209); the observed inertia is read
against that band (a ratio above 1 means more spread than sampling alone would give; overlapping groups make the band approximate).
Operation: rotation (every non-overlapping dimension at once) — correspondence / topology. Line: groups × answers at Case.
Combinations: CM01:Q17, CM01:Q18 (valid_with_condition: R07, R05).
Writes outputs/L20261209-07_rows.csv, outputs/L20261209-07_columns.csv, outputs/L20261209-07_inertia.csv, outputs/L20261209-07_case_maps.svg,
outputs/L20261209-07_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L07_cm01_case_maps.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261209-07"
ITEMS = {"Q17": "SC-CASEEASE6", "Q18": "SC-MATERIALS7"}
SHORTLAB = {"Q17": ["very easy", "sometimes challenging", "always challenging", "extremely challenging, done before", "no capability, need external help"],
            "Q18": ["simple task", "quantify, limited customisation", "quantify, significant customisation", "identify, not quantify — mostly ourselves",
                    "limited materials — all ourselves"]}


def ca(N):
    P = N / N.sum()
    r, c = P.sum(1), P.sum(0)
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    for k in range(len(sv)):
        if Vt[k, np.argmax(np.abs(Vt[k]))] < 0:
            Vt[k] *= -1
            U[:, k] *= -1
    eig = sv ** 2
    F = (U * sv) / np.sqrt(r)[:, None]
    G = (Vt.T * sv) / np.sqrt(c)[:, None]
    return r, c, eig, F, G


def main():
    rng = np.random.default_rng(20261209)
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    groups = [c for c in coh.index if coh.loc[c, "dimension_id"] in lc.exclusive_dims() and lc.usable(c, coh)]
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups])
    R_all, C_all, I_all, summ = [], [], [], [["groups", len(groups), "usable groups of 11 non-overlapping dimensions"]]
    res = {}
    for it, sid in ITEMS.items():
        k = int(sc.loc[sid, "n_substantive"])
        labels = json.loads(sc.loc[sid, "labels"])[:k]
        opts = [float(o) for o in range(1, k + 1)]
        N = np.array([lc.counts(gp, it, g, int(coh.loc[g, "n_i"]), options=opts) for g in groups], float)
        r, c, eig, F, G = ca(N)
        pa = np.array(lc.counts(gp, it, lc.ALL, int(coh.loc[lc.ALL, "n_i"]), options=opts), float)
        pa = pa / pa.sum()
        null = []
        for _ in range(1000):
            Nb = np.array([rng.multinomial(n, pa) for n in ns], float)
            Nb = Nb[:, Nb.sum(0) > 0]
            null.append(float(ca(Nb)[2].sum()))
        nlo, nmed, nhi = np.percentile(null, [2.5, 50, 97.5])
        tot = float(eig.sum())
        ctr_r = (r[:, None] * F ** 2) / eig
        ctr_c = (c[:, None] * G ** 2) / eig
        keep = eig > 1e-12
        I_all.append(pd.DataFrame({"item": it, "axis": np.arange(1, keep.sum() + 1), "eigenvalue": eig[keep].round(6), "share": (eig[keep] / tot).round(4),
                                   "cumulative": (np.cumsum(eig[keep]) / tot).round(4)}))
        R = pd.DataFrame({"item": it, "cohort": groups, "group": [lc.label(g, coh) for g in groups],
                          "dimension": [dims.loc[coh.loc[g, "dimension_id"], "name"] for g in groups], "n": ns, "mass": r.round(5),
                          "dim1": F[:, 0].round(4), "dim2": F[:, 1].round(4), "ctr1": ctr_r[:, 0].round(4), "ctr2": ctr_r[:, 1].round(4)})
        C = pd.DataFrame({"item": it, "option": range(1, k + 1), "option_VERBATIM": labels, "short_label": SHORTLAB[it], "mass": c.round(5),
                          "dim1": G[:, 0].round(4), "dim2": G[:, 1].round(4), "ctr1": ctr_c[:, 0].round(4), "ctr2": ctr_c[:, 1].round(4)})
        R_all.append(R)
        C_all.append(C)
        res[it] = (R, C, eig, tot, (nlo, nmed, nhi))

        def top(df, kx, sign, col):
            d = df[np.sign(df[f"dim{kx}"]) == sign].sort_values(f"ctr{kx}", ascending=False).head(3)
            return "; ".join(str(getattr(x, col)) for x in d.itertuples())
        summ += [
            [f"{it}_total_inertia", round(tot, 6), f"null band (groups redrawn from all 319) {nlo:.4f}–{nhi:.4f}, median {nmed:.4f}"],
            [f"{it}_inertia_ratio_to_null_median", round(tot / nmed, 3), "above 1 = more spread between groups than sampling alone; overlapping groups make this approximate"],
            [f"{it}_beyond_null", bool(tot > nhi), "observed total inertia above the null band's 97.5th percentile"],
            [f"{it}_axis1_share", float((eig / tot)[0]), ""],
            [f"{it}_axis1_positive_options", top(C, 1, 1, "short_label"), "largest contributions"],
            [f"{it}_axis1_negative_options", top(C, 1, -1, "short_label"), ""],
            [f"{it}_axis1_positive_groups", top(R, 1, 1, "group"), ""],
            [f"{it}_axis1_negative_groups", top(R, 1, -1, "group"), ""],
        ]
    lc.write_csv(pd.concat(R_all), f"{OID}_rows.csv")
    lc.write_csv(pd.concat(C_all), f"{OID}_columns.csv")
    lc.write_csv(pd.concat(I_all), f"{OID}_inertia.csv")
    lc.write_summary(OID, summ)

    # ---- visual: two symmetric maps side by side
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 7.6))
    layer_mk = {"person": ("o", lc.C1), "company": ("s", lc.C2), "engagement": ("^", lc.C3)}
    for ax, it in zip(axes, ITEMS):
        R, C, eig, tot, (nlo, nmed, nhi) = res[it]
        for x in R.itertuples():
            lay = dims.loc[coh.loc[x.cohort, "dimension_id"], "layer"]
            mk, col = layer_mk.get(lay, ("D", lc.MUTED))
            ax.plot(x.dim1, x.dim2, mk, color=col, ms=4 + 10 * x.mass ** 0.5, mfc="white" if lay == "company" else col, alpha=0.9)
            if x.ctr1 > 1.5 / len(R) or x.ctr2 > 1.5 / len(R):
                ax.annotate(lc.short(x.group, 40), (x.dim1, x.dim2), xytext=(4, 3), textcoords="offset points", fontsize=7)
        scale = np.abs(R[["dim1", "dim2"]].values).max() / max(np.abs(C[["dim1", "dim2"]].values).max(), 1e-9)
        for x in C.itertuples():
            ax.annotate("", (x.dim1 * scale, x.dim2 * scale), (0, 0), arrowprops=dict(arrowstyle="-|>", color=lc.MUTED, lw=0.7))
            ax.text(x.dim1 * scale, x.dim2 * scale, f" {x.option}. {x.short_label}", fontsize=7.6, color=lc.C4, fontweight="bold")
        xa = np.concatenate([R.dim1.values, C.dim1.values * scale])
        ya = np.concatenate([R.dim2.values, C.dim2.values * scale])
        padx, pady = 0.12 * (xa.max() - xa.min()), 0.08 * (ya.max() - ya.min())
        ax.set_xlim(xa.min() - padx, xa.max() + 2.2 * padx)
        ax.set_ylim(ya.min() - pady, ya.max() + pady)
        ax.axhline(0, color=lc.GRID, lw=0.8)
        ax.axvline(0, color=lc.GRID, lw=0.8)
        ax.set_xlabel(f"Axis 1 ({eig[0] / tot * 100:.0f}% of inertia)")
        ax.set_ylabel(f"Axis 2 ({eig[1] / tot * 100:.0f}% of inertia)")
        verdict = "more spread than sampling alone" if tot > nhi else "within what sampling alone draws"
        ax.set_title(f"{it} — {'the process of building the case' if it == 'Q17' else 'how the vendor’s material helps build the case'}\n"
                     f"total inertia {tot:.4f}; null band {nlo:.4f}–{nhi:.4f}: {verdict}", loc="left", fontsize=9.2)
    for lay, (mk, col) in layer_mk.items():
        axes[0].plot([], [], mk, color=col, mfc="white" if lay == "company" else col, label=f"group — {lay} dimension")
    axes[0].legend(loc="lower left", fontsize=8, frameon=False)
    fig.suptitle("The Case gate as two maps — groups × answers, one question per map (never one table across questions)", x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · CM01 correspondence analysis (Greenacre 2007), 39 usable groups × substantive options, one question per map; symmetric map, principal coordinates; "
              "option arrows rescaled to the group cloud (direction only); labelled groups: contribution above 1.5 × average to axis 1 or 2 · null band: total inertia with every "
              "group redrawn from the all-319 distribution at its own n (1,000 draws, seed 20261209) · groups of different dimensions share respondents: the map describes "
              "groups, not people (R07) · counts round(share × n)", y=-0.01)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    lc.save(fig, f"{OID}_case_maps.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value", "note"]].to_string())


if __name__ == "__main__":
    main()
