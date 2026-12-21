#!/usr/bin/env python3
"""L20261220-06 — CM01 correspondence analysis of Q8 'When you meet with a vendor sales person, in general how often are they prepared for
the meeting with you in the following ways?': one map of the 39 kinds of decision-maker and the seven arrivals, each answered Never /
Rarely / Occasionally / Frequently.

Holistic, topology (lead of 2026-12-19, PT70). Germany departs most at Agree (L20261219-03); inside Germany the products-first order of
all 319 does not hold (L20261220-02). Q8 has been read item by item (DS03, BY01, IS04) and clustered (CM02, 2026-12-04) but never drawn as
one map. Question: along which axis do the 39 groups separate in what salespeople arrive with — the vendor's side against the
decision-maker's side, or simply more against less preparation — which segment keys carry the axis, and where does Germany sit?
CM01 (engine combination CM01:Q8_1+…+Q8_7 in valid.csv, checked; one question, one scale, one base — R01, R11 not engaged): 39 groups
(n >= 25, 11 non-overlapping dimensions) × 28 columns (seven items × four answers), counts reconstructed as round(share × base), analysed as
a concatenated table (Greenacre 2017, ch. 18). Null (the subsample null, the lab's default since 2026-12-15, stated before results): every
group's answers to every item redrawn without replacement from the 319 answers (multivariate hypergeometric), 999 seeded draws; p = share
of draws with total inertia >= observed. Items are treated as independent within a group (one person answers all seven; R04), so p is
descriptive. Axis orientation fixed before results: axis 1 positive toward the 'Frequently' answers on average. Groups, not people (R07).
Writes outputs/L20261220-06_coords.csv, _inertia.csv, _map.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L06_cm01_arrival_map.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261220-06"
ITEMS = [f"Q8_{i}" for i in range(1, 8)]
ANS = {1: "never", 2: "rarely", 3: "occasionally", 4: "frequently"}
DRAWS = 999
SHORTQ = {"Q8_1": "their company and products", "Q8_2": "my industry", "Q8_3": "my specific business", "Q8_4": "my role",
          "Q8_5": "my issues", "Q8_6": "prepared for my questions", "Q8_7": "examples or case studies"}


def ca(N):
    P = N / N.sum()
    r = P.sum(1)
    c = P.sum(0)
    keep = c > 0
    P, c = P[:, keep], c[keep]
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    return {"sv": sv, "inertia": float((sv ** 2).sum()), "F": (U * sv) / np.sqrt(r)[:, None], "G": (Vt.T * sv) / np.sqrt(c)[:, None], "r": r, "c": c, "keep": keep}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "CM01:" + "+".join(ITEMS) in valid
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    cols = [(it, o) for it in ITEMS for o in (1, 2, 3, 4)]
    base = {g: int(round(float(gp[(gp["item"] == "Q8_1") & (gp.cohort == g)].base.iloc[0]))) for g in groups + [lc.ALL]}
    T = gp[gp["item"].isin(ITEMS)].dropna(subset=["o"]).set_index(["cohort", "item", "o"]).share_f
    N = np.array([[round(float(T.get((g, it, float(o)), 0.0)) * base[g]) for it, o in cols] for g in groups], float)
    res = ca(N)
    for ax_i in range(2):
        fcols = [j for j, (it, o) in enumerate([c for c, k in zip(cols, res["keep"]) if k]) if o == 4]
        if res["G"][fcols, ax_i].mean() < 0:
            res["F"][:, ax_i] *= -1
            res["G"][:, ax_i] *= -1
    rng = np.random.default_rng(20261220)
    allc = {it: np.array([round(float(T.get((lc.ALL, it, float(o)), 0.0)) * base[lc.ALL]) for o in (1, 2, 3, 4)], dtype=np.int64) for it in ITEMS}
    null_sub = np.empty(DRAWS)
    for t in range(DRAWS):
        M = np.hstack([np.array([rng.multivariate_hypergeometric(allc[it], min(base[g], int(allc[it].sum()))) for g in groups]) for it in ITEMS]).astype(float)
        null_sub[t] = ca(M)["inertia"]
    p_sub = (1 + int((null_sub >= res["inertia"]).sum())) / (DRAWS + 1)
    sv2 = res["sv"] ** 2
    share = sv2 / sv2.sum()
    rc = (res["r"][:, None] * res["F"][:, :2] ** 2) / sv2[:2]
    cc = (res["c"][:, None] * res["G"][:, :2] ** 2) / sv2[:2]
    rows = [{"kind": "group", "id": g, "label": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": base[g], "dim1": round(res["F"][i, 0], 4),
             "dim2": round(res["F"][i, 1], 4), "contrib1": round(rc[i, 0], 4), "contrib2": round(rc[i, 1], 4)} for i, g in enumerate(groups)]
    kc = [c for c, k in zip(cols, res["keep"]) if k]
    rows += [{"kind": "answer", "id": f"{it}={o}", "label": f"{it} {SHORTQ[it]} — {ANS[o]}", "item_label_VERBATIM": lc.item_text(it, qm), "answer": ANS[o],
              "dim1": round(res["G"][j, 0], 4), "dim2": round(res["G"][j, 1], 4), "contrib1": round(cc[j, 0], 4), "contrib2": round(cc[j, 1], 4)} for j, (it, o) in enumerate(kc)]
    C = pd.DataFrame(rows)
    lc.write_csv(C, f"{OID}_coords.csv")
    I = pd.DataFrame({"axis": np.arange(1, len(sv2) + 1), "principal_inertia": np.round(sv2, 6), "share": np.round(share, 4)})
    I["total_inertia"] = round(res["inertia"], 6)
    I["subsample_null_mean"] = round(float(null_sub.mean()), 6)
    I["subsample_null_p95"] = round(float(np.quantile(null_sub, 0.95)), 6)
    I["p_total_inertia_subsample"] = round(p_sub, 4)
    lc.write_csv(I, f"{OID}_inertia.csv")

    g_ = C[C.kind == "group"]
    a_ = C[C.kind == "answer"]
    top_c1 = a_.sort_values("contrib1", ascending=False).head(6)
    top_c2 = a_.sort_values("contrib2", ascending=False).head(5)
    top_r1 = g_.sort_values("contrib1", ascending=False).head(5)
    top_r2 = g_.sort_values("contrib2", ascending=False).head(5)
    dim_c1 = g_.groupby("dimension").contrib1.sum().sort_values(ascending=False)
    dim_c2 = g_.groupby("dimension").contrib2.sum().sort_values(ascending=False)
    ger = g_[g_.id == "C-COUNTRY-GERMANY"].iloc[0]
    freq = a_[a_.id.str.endswith("=4")].sort_values("dim2")
    lc.write_summary(OID, [
        ["total_inertia", round(res["inertia"], 5), f"subsample null mean {null_sub.mean():.5f} (95th pct {np.quantile(null_sub, 0.95):.5f}); ratio {res['inertia'] / null_sub.mean():.3f}; "
         f"p {p_sub:.4f} (descriptive)"],
        ["axis_shares", "; ".join(f"axis {i + 1} {s:.3f}" for i, s in enumerate(share[:4])), "share of total inertia"],
        ["axis1_answers", "; ".join(f"{r.id} {SHORTQ[r.id.split('=')[0]]} — {r.answer} ({r.contrib1:.3f}, {'+' if r.dim1 > 0 else '−'})" for r in top_c1.itertuples()),
         "largest contributions to axis 1 (sign = side)"],
        ["axis2_answers", "; ".join(f"{r.id} {SHORTQ[r.id.split('=')[0]]} — {r.answer} ({r.contrib2:.3f}, {'+' if r.dim2 > 0 else '−'})" for r in top_c2.itertuples()), ""],
        ["axis2_frequently_order", "; ".join(f"{r.id.split('=')[0]} {r.dim2:+.2f}" for r in freq.itertuples()), "'frequently' answers along axis 2, low to high"],
        ["axis1_groups", "; ".join(f"{lc.tagged(r.id, coh)} ({r.contrib1:.3f}, {r.dim1:+.3f})" for r in top_r1.itertuples()), "largest contributions to axis 1"],
        ["axis2_groups", "; ".join(f"{lc.tagged(r.id, coh)} ({r.contrib2:.3f}, {r.dim2:+.3f})" for r in top_r2.itertuples()), "largest contributions to axis 2"],
        ["axis1_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c1.head(5).items()), "sum of group contributions to axis 1, by dimension"],
        ["axis2_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c2.head(5).items()), "sum of group contributions to axis 2, by dimension"],
        ["germany", f"axis 1 {ger.dim1:+.3f}; axis 2 {ger.dim2:+.3f}", f"contributions {ger.contrib1:.3f} / {ger.contrib2:.3f}; rank by axis-2 contribution "
         f"{int((g_.contrib2 > ger.contrib2).sum()) + 1} of {len(g_)}"],
        ["frequently_side", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim1:+.2f}" for r in g_.sort_values('dim1', ascending=False).head(4).itertuples()), "groups furthest toward 'frequently' on axis 1"],
        ["seldom_side", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim1:+.2f}" for r in g_.sort_values('dim1').head(4).itertuples()), "groups furthest the other way"],
    ])

    # ---- visual: symmetric map; groups by dimension-family marker (12 largest contributors labelled); 'frequently' answers as labelled
    #      stars, 'never/rarely' as grey crosses drawn at the edge when beyond the frame
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 9))
    mk = {"D-FUNCTION": "o", "D-LEVEL": "s", "D-LEVEL-IT": "s", "D-LEVEL-BUS": "s", "D-REVENUE": "^", "D-EMPLOYEES": "^", "D-COUNTRY": "D", "D-REGION": "D",
          "D-CONTACTFREQ": "v", "D-SELLSTO": "P", "D-INDUSTRY7": "X"}
    fr = a_[a_.id.str.endswith("=4")]
    frame = pd.concat([g_[["dim1", "dim2"]], fr[["dim1", "dim2"]]])
    lim1 = float(frame.dim1.abs().max()) * 1.25
    lim2 = float(frame.dim2.abs().max()) * 1.35
    lab_g = set(g_.assign(c=g_.contrib1 + g_.contrib2).nlargest(12, "c").id) | {"C-COUNTRY-GERMANY"}
    for r in g_.itertuples():
        ax.scatter(r.dim1, r.dim2, marker=mk.get(r.dimension, "o"), s=36, facecolor="white", edgecolor=lc.C1, lw=1.1, zorder=3)
        if r.id in lab_g:
            ax.annotate(lc.tagged(r.id, coh, 28), (r.dim1, r.dim2), xytext=(4, 4), textcoords="offset points", fontsize=7, color=lc.C1,
                        fontweight="bold" if r.id == "C-COUNTRY-GERMANY" else "normal")
    for k, r in enumerate(fr.sort_values("dim1").itertuples()):
        q = r.id.split("=")[0]
        ax.scatter(r.dim1, r.dim2, marker="*", s=130, color=lc.C2, edgecolor=lc.INK, lw=0.4, zorder=4)
        ax.annotate(q, (r.dim1, r.dim2), xytext=[(6, 6), (6, -11), (-30, 6), (-30, -11)][k % 4], textcoords="offset points", fontsize=7.6, color=lc.C2, fontweight="bold")
    offs = []
    for k, r in enumerate(a_[a_.id.str.endswith("=1") | a_.id.str.endswith("=2")].sort_values("dim1").itertuples()):
        x, y = float(np.clip(r.dim1, -lim1 * 0.97, lim1 * 0.97)), float(np.clip(r.dim2, -lim2 * 0.97, lim2 * 0.97))
        off = (x != r.dim1) or (y != r.dim2)
        if off:
            offs.append(r.id)
        ax.scatter(x, y, marker="x", s=22, color=lc.MUTED, zorder=2)
        ax.annotate(r.id.replace("=1", " never").replace("=2", " rarely"), (x, y), xytext=(4, -9 if k % 2 else 4), textcoords="offset points", fontsize=6.2, color=lc.MUTED)
    if offs:
        ax.text(0.99, 0.99, "beyond the frame, drawn at the edge: " + ", ".join(offs) + " (coordinates in the data file)", transform=ax.transAxes, ha="right", va="top",
                fontsize=6.8, color=lc.MUTED)
    ax.axhline(0, color=lc.GRID, lw=0.8)
    ax.axvline(0, color=lc.GRID, lw=0.8)
    ax.set_xlim(-lim1, lim1)
    ax.set_ylim(-lim2, lim2)
    ax.set_xlabel(f"axis 1 ({share[0] * 100:.0f}% of inertia) → toward 'frequently' answers on average")
    ax.set_ylabel(f"axis 2 ({share[1] * 100:.0f}% of inertia)")
    ax.set_title(f"What salespeople arrive with, as one map: 39 kinds of decision-maker × seven arrivals × four answers (Q8, Agree)\n(total inertia {res['inertia']:.4f}; "
                 f"subsamples of the 319: mean {null_sub.mean():.4f}, 95th pct {np.quantile(null_sub, 0.95):.4f})", loc="left", fontsize=10)
    fig.subplots_adjust(bottom=0.15)
    fig.text(0.01, 0.05, "★ 'Frequently' (orange, item and short label)   × 'Never' / 'Rarely' (grey)   ○ function  □ level  △ size/revenue  ◇ country/region  ▽ contact  "
             "+ own customers  ✕ industry (blue; 12 largest contributors and Germany labelled)", fontsize=8)
    fig.text(0.01, 0.028, "   ".join(f"{q}: {SHORTQ[q]}" for q in ITEMS), fontsize=7.4, color=lc.MUTED)
    lc.footer(fig, f"{OID} · CM01 correspondence analysis of the concatenated Q8 table (Greenacre 2017), symmetric map · counts round(share × base) · null: 999 subsamples "
                   "without replacement from the 319, items treated as independent — descriptive · groups, not people (R07) · markers by shape, not colour alone", y=0.0)
    lc.save(fig, f"{OID}_map.svg")
    print(I.head(4).to_string())
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
