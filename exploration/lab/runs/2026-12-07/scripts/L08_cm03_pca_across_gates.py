#!/usr/bin/env python3
"""L20261207-08 — CM03 principal components of group profiles, gate by gate: on each question, along which line of demarcation
do the published groups of decision-makers spread out most — and does that line change from Baseline to Case?

Method: CM03 principal components of cohort profiles (Jolliffe 2002). Holistic lane: translation along the gates and rotation
across every non-overlapping dimension at once. For each of ten question sets that valid.csv passes for CM03 (one question at a
time, never pooled across questions — R01), the rows are the 39 groups with n >= 25 from the 11 non-overlapping tabulated
dimensions (R05) and the columns are the question's items as shares (top-two or 'differentiator' cuts as defined in
02_data_inventory/variable_dictionary.csv; several-answer options as the share choosing them). Columns are centred, not scaled
(all are shares on one scale); PCA by singular value decomposition. Reported per question: the spread of groups (root mean
square distance of a group profile from the centroid, in percentage points), the share of that spread on the first component,
the two items loading most on it, and the dimension whose groups lie furthest apart on it (range of component scores).
Groups from different dimensions share respondents, so nothing here is a test: the map describes groups, not people (R07).
No respondent is given a role level or stakeholder type.
Writes outputs/L20261207-08_pca_by_question.csv, outputs/L20261207-08_scores.csv, outputs/L20261207-08_pca_strips.svg,
outputs/L20261207-08_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L08_cm03_pca_across_gates.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-08"
# question, gate, items, cut (options summed; None = several-answer option share), suffix for the combo id
SETS = [("Q1", "Baseline", [f"Q1_{i}" for i in range(1, 12)], None, ""),
        ("Q3", "Access", [f"Q3_{i}" for i in range(1, 7)], [3, 4], "__top2"),
        ("Q4", "Access", [f"Q4_{i}" for i in range(1, 5)], [3, 4], "__top2"),
        ("Q7", "Access", [f"Q7_{i}" for i in range(1, 9)], None, ""),
        ("Q8", "Agree", [f"Q8_{i}" for i in range(1, 8)], [3, 4], "__top2"),
        ("Q11", "Agree", [f"Q11_{i}" for i in range(1, 8)], None, ""),
        ("Q12", "Vision", [f"Q12_{i}" for i in range(1, 10)], [3, 4], "__top2"),
        ("Q13", "Vision", [f"Q13_{i}" for i in range(1, 10)], [3], "__differentiator"),
        ("Q15", "Vision", [f"Q15_{i}" for i in range(1, 9)], None, ""),
        ("Q19", "Case", ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], [1, 2], "__top2")]
ABBR = {"D-FUNCTION": "F", "D-LEVEL-IT": "i", "D-LEVEL-BUS": "b", "D-LEVEL": "L", "D-REVENUE": "V", "D-EMPLOYEES": "E", "D-COUNTRY": "C",
        "D-REGION": "R", "D-CONTACTFREQ": "K", "D-SELLSTO": "S", "D-INDUSTRY7": "I"}


def combo_ids():
    return [f"CM03:{'+'.join(i + suf for i in items)}" for q, g, items, cut, suf in SETS]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    dims = lc.dimensions()
    groups = [c for d in lc.exclusive_dims() for c in coh.index[coh.dimension_id == d] if lc.usable(c, coh)]
    res, scores = [], []
    for q, gate, items, cut, suf in SETS:
        X = np.zeros((len(groups), len(items)))
        for j, it in enumerate(items):
            s = gp[gp["item"] == it]
            for i, c in enumerate(groups):
                r = s[s.cohort == c]
                X[i, j] = r[r.o.isin(cut)].share_f.sum() if cut else r.share_f.sum()
        Xc = X - X.mean(axis=0)
        U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
        if Vt[0][np.argmax(np.abs(Vt[0]))] < 0:  # sign convention: the largest loading is positive
            Vt[0] *= -1
            U[:, 0] *= -1
        var = S ** 2 / len(groups)
        pc1 = Xc @ Vt[0]
        spread = np.sqrt((Xc ** 2).sum(axis=1).mean())
        load = sorted(zip(items, Vt[0]), key=lambda t: -abs(t[1]))
        by_dim = {}
        for c, sc in zip(groups, pc1):
            by_dim.setdefault(coh.loc[c, "dimension_id"], []).append(sc)
        rng = {d: max(v) - min(v) for d, v in by_dim.items()}
        # noise-adjusted separation (approximate): n-weighted spread of a dimension's PC1 scores relative to the spread that sampling
        # alone would give if the items were answered independently: ratio = [Σ n_g (s_g − s̄)² / σ²] / (G − 1), σ² = Σ_j v_j² p_j(1 − p_j)
        pall = []
        for it in items:
            r = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)]
            pall.append(r[r.o.isin(cut)].share_f.sum() if cut else r.share_f.sum())
        pall = np.array(pall)
        sig2 = float((Vt[0] ** 2 * pall * (1 - pall)).sum())
        ratio = {}
        for d in by_dim:
            cs = [c for c in groups if coh.loc[c, "dimension_id"] == d]
            if len(cs) < 2:
                continue
            nn = np.array([coh.loc[c, "n_i"] for c in cs], float)
            ss = np.array([pc1[groups.index(c)] for c in cs])
            sb = (nn * ss).sum() / nn.sum()
            ratio[d] = float((nn * (ss - sb) ** 2).sum() / sig2 / (len(cs) - 1))
        dmax = max(rng, key=rng.get)
        dsep = max(ratio, key=ratio.get)
        res.append({"question": q, "gate": gate, "items": len(items), "groups": len(groups), "spread_pp": round(spread * 100, 2),
                    "pc1_share": round(var[0] / var.sum(), 4), "pc2_share": round(var[1] / var.sum(), 4),
                    "top_loading_1": f"{load[0][0]} {load[0][1]:+.2f} '{lc.short(lc.item_text(load[0][0], qm), 60)}'",
                    "top_loading_2": f"{load[1][0]} {load[1][1]:+.2f} '{lc.short(lc.item_text(load[1][0], qm), 60)}'",
                    "widest_dimension": dmax, "widest_dimension_name": dims.loc[dmax, "name"], "widest_range_pp": round(rng[dmax] * 100, 2),
                    "second_dimension": sorted(rng, key=rng.get)[-2], "second_range_pp": round(sorted(rng.values())[-2] * 100, 2),
                    "most_separated_dimension": dsep, "most_separated_name": dims.loc[dsep, "name"], "separation_ratio": round(ratio[dsep], 2),
                    "separation_ratios": "; ".join(f"{ABBR[d]} {v:.1f}" for d, v in sorted(ratio.items(), key=lambda t: -t[1])),
                    "combo_id": f"CM03:{'+'.join(i + suf for i in items)}"})
        for c, sc in zip(groups, pc1):
            scores.append({"question": q, "gate": gate, "cohort": c, "group": lc.label(c, coh, dims, short=True), "dimension": coh.loc[c, "dimension_id"],
                           "n": int(coh.loc[c, "n_i"]), "pc1_score_pp": round(sc * 100, 3)})
    R = pd.DataFrame(res)
    SC = pd.DataFrame(scores)
    lc.write_csv(R, f"{OID}_pca_by_question.csv")
    lc.write_csv(SC, f"{OID}_scores.csv")
    geo = R[R.most_separated_dimension.isin(["D-COUNTRY", "D-REGION"])]
    lc.write_summary(OID, [
        ["questions", len(R), "; ".join(R.question)],
        ["groups", len(groups), "n >= 25, 11 non-overlapping dimensions (groups of different dimensions share people)"],
        ["widest_dimension_by_question", "; ".join(f"{r.question} {ABBR[r.widest_dimension]}" for r in R.itertuples()) + " (raw range; favours dimensions with more and smaller groups)",
         "F function, i/b level within IT/business, L level, V revenue, E employees, C country, R region, K contact frequency, S sells to, I industry"],
        ["most_separated_by_question", "; ".join(f"{r.question} {ABBR[r.most_separated_dimension]} {r.separation_ratio:.1f}" for r in R.itertuples()),
         "noise-adjusted (approximate): n-weighted spread on PC1 relative to sampling spread if items were independent; 1 = no more than noise"],
        ["questions_led_by_geography", len(geo), "; ".join(geo.question) + " (noise-adjusted)"],
        ["questions_ratio_above_2", int((R.separation_ratio > 2).sum()), "; ".join(R[R.separation_ratio > 2].question)],
        ["spread_pp_by_question", "; ".join(f"{r.question} {r.spread_pp:.1f}" for r in R.itertuples()), "RMS distance of a group from the centroid, percentage points"],
        ["pc1_share_by_question", "; ".join(f"{r.question} {r.pc1_share:.2f}" for r in R.itertuples()), ""],
        ["largest_spread", R.spread_pp.max(), R.loc[R.spread_pp.idxmax(), "question"]],
        ["smallest_spread", R.spread_pp.min(), R.loc[R.spread_pp.idxmin(), "question"]],
    ])

    # ---- visual: one strip per question; each group a letter at its PC1 score; the widest dimension's groups drawn bold in colour
    lead = R.most_separated_name.value_counts()
    TITLE = (f"Question by question, the line along which groups separate most changes: {lead.index[0]} leads on {lead.iloc[0]} of {len(R)}"
             + (f", {lead.index[1]} on {lead.iloc[1]}" if len(lead) > 1 else ""))
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12, 8.2))
    for k, r in R.iterrows():
        s = SC[SC.question == r.question]
        ax.axhline(k, color=lc.GRID, lw=0.6, zorder=0)
        for t in s.itertuples():
            hot = t.dimension == r.most_separated_dimension
            ax.text(t.pc1_score_pp, k + (0.18 if hot else 0), ABBR[t.dimension], ha="center", va="center", fontsize=9 if hot else 7,
                    color=lc.C2 if hot else lc.MUTED, fontweight="bold" if hot else "normal", zorder=3 if hot else 2)
        hs = s[s.dimension == r.most_separated_dimension].sort_values("pc1_score_pp")
        ax.text(hs.pc1_score_pp.iloc[0], k - 0.3, lc.short(hs.group.iloc[0], 18), ha="center", fontsize=6.5, color=lc.C2)
        ax.text(hs.pc1_score_pp.iloc[-1], k - 0.3, lc.short(hs.group.iloc[-1], 18), ha="center", fontsize=6.5, color=lc.C2)
        ax.text(31, k, f"spread {r.spread_pp:.1f} pp · PC1 {r.pc1_share * 100:.0f}% · most separated: {r.most_separated_name} (×{r.separation_ratio:.1f} noise)\n"
                       f"loads: {lc.short(r.top_loading_1, 62)}", fontsize=6.8, va="center")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([f"{r.question} · {r.gate}" for r in R.itertuples()])
    ax.set_ylim(len(R) - 0.4, -0.7)
    ax.set_xlim(-30, 30)
    ax.axvline(0, color=lc.INK, lw=0.6, ls=":")
    ax.set_xlabel("first principal component score (percentage points from the centroid of the 39 groups)")
    ax.set_title(TITLE,
                 loc="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · CM03 principal components of group profiles (Jolliffe 2002), one question at a time (never pooled, R01) · 39 groups, n >= 25 (R05) · letters: "
              "F function · i, b level within IT, business · L level · V revenue · E employees · C country · R region · K contact frequency · S sells to · I industry · "
              "orange bold = the dimension most separated on PC1 relative to sampling noise (approximate: items treated as independent; ×1 = noise) · groups share people: a description, not a test (R07)", y=0.0)
    fig.subplots_adjust(right=0.62)
    lc.save(fig, f"{OID}_pca_strips.svg")
    print(R.drop(columns=["combo_id"]).to_string())


if __name__ == "__main__":
    main()
