#!/usr/bin/env python3
"""L20261216-07 — CM01 correspondence analysis of Q19 'How important are the following attributes for shaping a vision into a clear
program plan?': one map of the 39 kinds of decision-maker and the five kinds of help, each answered 'Very important' / 'Somewhat important'
/ 'Somewhat unimportant' / 'Not at all important'.

Holistic, topology; translation along the gates. Yesterday the lab drew Q13 (what sets a meeting apart, Vision) as one map and found the
groups barely separate beyond what subsamples of the 319 give (L20261215-08). Translated to the Case gate: Q19 has never been drawn whole.
Do the kinds of decision-maker want different help to turn a vision into a plan — and along which axis do they separate?
CM01 (engine combination CM01:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6 in valid.csv, checked; one question, one scale, one base — R01, R11 not
engaged; Q19_4 is the questionnaire's quality-control item, excluded): the 39 groups (n >= 25, 11 non-overlapping dimensions) × 20 columns
(five items × four answers), counts reconstructed as round(share × base), concatenated table (Greenacre 2017, ch. 18). Two nulls fixed before
results (both carried from L20261215-08): every group's answers redrawn from the all-319 shares (multinomial), and redrawn WITHOUT replacement
from the 319 answers (multivariate hypergeometric; the subsample null, now the stated default for groups against the whole), 999 seeded draws
each; items treated as independent within a group, so both p values are descriptive. Groups, not people (R07).
Carried from L20261215-08 (commit 3019015) with the item set, answers and labels changed.
Writes outputs/L20261216-07_coords.csv, _inertia.csv, _map.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261216-07"
ITEMS = [f"Q19_{i}" for i in (1, 2, 3, 5, 6)]
ANS = {1: "very important", 2: "somewhat important", 3: "somewhat unimportant", 4: "not at all important"}
OPTS = (1, 2, 3, 4)
DRAWS = 999
SHORTQ = {"Q19_1": "a conceptual model of how the pieces fit", "Q19_2": "a process map of what our people must do", "Q19_3": "recommended skills to execute",
          "Q19_5": "a technical schematic of how the pieces fit", "Q19_6": "a way to keep proving value"}


def ca(N):
    P = N / N.sum()
    r = P.sum(1)
    c = P.sum(0)
    keep = c > 0
    P, c = P[:, keep], c[keep]
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    return {"sv": sv, "inertia": float((sv ** 2).sum()), "F": (U * sv) / np.sqrt(r)[:, None], "G": (Vt.T * sv) / np.sqrt(c)[:, None], "r": r, "c": c, "keep": keep, "U": U, "V": Vt.T}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "CM01:" + "+".join(ITEMS) in valid
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    cols = [(it, o) for it in ITEMS for o in OPTS]
    base = {g: int(round(float(gp[(gp["item"] == "Q19_1") & (gp.cohort == g)].base.iloc[0]))) for g in groups + [lc.ALL]}
    T = gp[gp["item"].isin(ITEMS)].dropna(subset=["o"]).set_index(["cohort", "item", "o"]).share_f
    N = np.array([[round(float(T.get((g, it, float(o)), 0.0)) * base[g]) for it, o in cols] for g in groups], float)
    res = ca(N)
    # sign convention: axis 1 positive toward the 'very important' answers on average (fixed, so re-runs and readers agree)
    for ax_i in range(2):
        dcols = [j for j, (it, o) in enumerate(cols) if o == 1]
        if res["G"][dcols, ax_i].mean() < 0:
            res["F"][:, ax_i] *= -1
            res["G"][:, ax_i] *= -1
    allp = {it: np.array([float(T.get((lc.ALL, it, float(o)), 0.0)) for o in OPTS]) for it in ITEMS}
    rng = np.random.default_rng(20261216)
    null = np.empty(DRAWS)
    for t in range(DRAWS):
        M = np.hstack([np.array([rng.multinomial(base[g], allp[it] / allp[it].sum()) for g in groups]) for it in ITEMS]).astype(float)
        null[t] = ca(M)["inertia"]
    p = (1 + int((null >= res["inertia"]).sum())) / (DRAWS + 1)
    # subsample null (fixed before results today; added after the first run on 2026-12-15): each group's answers to each item redrawn
    # WITHOUT replacement from the 319 answers (multivariate hypergeometric), because every group is part of the same 319.
    allc = {it: np.array([round(float(T.get((lc.ALL, it, float(o)), 0.0)) * base[lc.ALL]) for o in OPTS], dtype=np.int64) for it in ITEMS}
    null_sub = np.empty(DRAWS)
    for t in range(DRAWS):
        M = np.hstack([np.array([rng.multivariate_hypergeometric(allc[it], min(base[g], int(allc[it].sum()))) for g in groups]) for it in ITEMS]).astype(float)
        null_sub[t] = ca(M)["inertia"]
    p_sub = (1 + int((null_sub >= res["inertia"]).sum())) / (DRAWS + 1)
    sv2 = res["sv"] ** 2
    share = sv2 / sv2.sum()
    # contributions (Greenacre): rows r_i F_ik^2 / λ_k ; columns c_j G_jk^2 / λ_k
    rc = (res["r"][:, None] * res["F"][:, :2] ** 2) / sv2[:2]
    cc = (res["c"][:, None] * res["G"][:, :2] ** 2) / sv2[:2]
    rows = [{"kind": "group", "id": g, "label": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": base[g], "dim1": round(res["F"][i, 0], 4), "dim2": round(res["F"][i, 1], 4),
             "contrib1": round(rc[i, 0], 4), "contrib2": round(rc[i, 1], 4)} for i, g in enumerate(groups)]
    kc = [c for c, k in zip(cols, res["keep"]) if k]
    rows += [{"kind": "answer", "id": f"{it}={o}", "label": f"{it} {SHORTQ[it]} — {ANS[o]}", "item_label_VERBATIM": lc.item_text(it, qm), "answer": ANS[o],
              "dim1": round(res["G"][j, 0], 4), "dim2": round(res["G"][j, 1], 4), "contrib1": round(cc[j, 0], 4), "contrib2": round(cc[j, 1], 4)} for j, (it, o) in enumerate(kc)]
    C = pd.DataFrame(rows)
    lc.write_csv(C, f"{OID}_coords.csv")
    I = pd.DataFrame({"axis": np.arange(1, len(sv2) + 1), "principal_inertia": np.round(sv2, 6), "share": np.round(share, 4)})
    I["total_inertia"] = round(res["inertia"], 6)
    I["null_mean"] = round(float(null.mean()), 6)
    I["null_p95"] = round(float(np.quantile(null, 0.95)), 6)
    I["p_total_inertia"] = p
    I["subsample_null_mean"] = round(float(null_sub.mean()), 6)
    I["subsample_null_p95"] = round(float(np.quantile(null_sub, 0.95)), 6)
    I["p_total_inertia_subsample"] = p_sub
    lc.write_csv(I, f"{OID}_inertia.csv")

    g_ = C[C.kind == "group"]
    a_ = C[C.kind == "answer"]
    top_c1 = a_.sort_values("contrib1", ascending=False).head(5)
    top_c2 = a_.sort_values("contrib2", ascending=False).head(4)
    top_r1 = g_.sort_values("contrib1", ascending=False).head(5)
    dim_c = g_.groupby("dimension").contrib1.sum().sort_values(ascending=False)
    lc.write_summary(OID, [
        ["total_inertia", round(res["inertia"], 5), f"null mean {null.mean():.5f} (95th pct {np.quantile(null, 0.95):.5f}); ratio {res['inertia'] / null.mean():.3f}; p {p:.4f} (descriptive)"],
        ["total_inertia_subsample_null", f"{null_sub.mean():.5f}", f"95th pct {np.quantile(null_sub, 0.95):.5f}; ratio {res['inertia'] / null_sub.mean():.3f}; p {p_sub:.4f} (descriptive; fixed before results)"],
        ["axis_shares", "; ".join(f"axis {i + 1} {s:.3f}" for i, s in enumerate(share[:4])), "share of total inertia"],
        ["axis1_answers", "; ".join(f"{r.id} {r.label.split(' — ')[0].split(' ', 1)[1]} — {r.answer} ({r.contrib1:.3f}, {'+' if r.dim1 > 0 else '−'})" for r in top_c1.itertuples()), "largest contributions to axis 1 (sign = side of the axis)"],
        ["axis2_answers", "; ".join(f"{r.id} {r.label.split(' — ')[0].split(' ', 1)[1]} — {r.answer} ({r.contrib2:.3f}, {'+' if r.dim2 > 0 else '−'})" for r in top_c2.itertuples()), ""],
        ["axis1_groups", "; ".join(f"{r.label} ({r.contrib1:.3f}, {r.dim1:+.3f})" for r in top_r1.itertuples()), "largest contributions to axis 1"],
        ["axis1_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c.items()), "sum of group contributions to axis 1, by dimension"],
        ["very_important_side", "; ".join(f"{r.label} {r.dim1:+.2f}" for r in g_.sort_values('dim1', ascending=False).head(4).itertuples()), "groups furthest toward 'very important' on axis 1"],
        ["not_important_side", "; ".join(f"{r.label} {r.dim1:+.2f}" for r in g_.sort_values('dim1').head(4).itertuples()), "groups furthest the other way"],
    ])

    # ---- visual: symmetric map; groups as markers by dimension family (labels for the 12 largest contributors); 'very important' answers as
    # labelled stars; 'unimportant' answers as grey crosses — points beyond the frame (set by groups and 'very important' answers) drawn at the edge
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 9))
    mk = {"D-FUNCTION": "o", "D-LEVEL": "s", "D-LEVEL-IT": "s", "D-LEVEL-BUS": "s", "D-REVENUE": "^", "D-EMPLOYEES": "^", "D-COUNTRY": "D", "D-REGION": "D",
          "D-CONTACTFREQ": "v", "D-SELLSTO": "P", "D-INDUSTRY7": "X"}
    dif = a_[a_.id.str.endswith("=1")]
    frame = pd.concat([g_[["dim1", "dim2"]], dif[["dim1", "dim2"]]])
    lim1 = float(frame.dim1.abs().max()) * 1.25
    lim2 = float(frame.dim2.abs().max()) * 1.35
    lab_g = set(g_.assign(c=g_.contrib1 + g_.contrib2).nlargest(12, "c").id)
    for r in g_.itertuples():
        ax.scatter(r.dim1, r.dim2, marker=mk.get(r.dimension, "o"), s=36, facecolor="white", edgecolor=lc.C1, lw=1.1, zorder=3)
        if r.id in lab_g:
            ax.annotate(lc.tagged(r.id, coh, 28), (r.dim1, r.dim2), xytext=(4, 4), textcoords="offset points", fontsize=7, color=lc.C1)
    for k, r in enumerate(dif.sort_values("dim1").itertuples()):
        q = r.id.split("=")[0]
        ax.scatter(r.dim1, r.dim2, marker="*", s=120, color=lc.C2, edgecolor=lc.INK, lw=0.4, zorder=4)
        ax.annotate(q, (r.dim1, r.dim2), xytext=(5, -10 if k % 2 else 6), textcoords="offset points", fontsize=7.5, color=lc.C2, fontweight="bold")
    offs = []
    for k, r in enumerate(a_[a_.id.str.endswith("=3") | a_.id.str.endswith("=4")].sort_values("dim1").itertuples()):
        x, y = float(np.clip(r.dim1, -lim1 * 0.97, lim1 * 0.97)), float(np.clip(r.dim2, -lim2 * 0.97, lim2 * 0.97))
        off = (x != r.dim1) or (y != r.dim2)
        if off:
            offs.append(r.id.split("=")[0])
        ax.scatter(x, y, marker="x", s=24, color=lc.MUTED, zorder=2)
        ax.annotate(r.id.split("=")[0] + ("" if off else (" unimportant" if r.id.endswith("=3") else " not at all")), (x, y), xytext=(4, -9 if k % 2 else 4), textcoords="offset points", fontsize=6.3, color=lc.MUTED)
    if offs:
        ax.text(0.99, 0.99, "'unimportant' answers beyond the frame, drawn at the edge: " + ", ".join(offs) + " (coordinates in the data file)", transform=ax.transAxes,
                ha="right", va="top", fontsize=6.8, color=lc.MUTED)
    ax.axhline(0, color=lc.GRID, lw=0.8)
    ax.axvline(0, color=lc.GRID, lw=0.8)
    ax.set_xlim(-lim1, lim1)
    ax.set_ylim(-lim2, lim2)
    ax.set_xlabel(f"axis 1 ({share[0] * 100:.0f}% of inertia) → toward 'very important' answers on average")
    ax.set_ylabel(f"axis 2 ({share[1] * 100:.0f}% of inertia)")
    ax.set_title(f"What help turns a vision into a plan, as one map: 39 kinds of decision-maker × five kinds of help × four answers\n(total inertia {res['inertia']:.4f}; "
                 f"independent draws {null.mean():.4f}; subsamples of the 319 {null_sub.mean():.4f})", loc="left", fontsize=10)
    key = "   ".join(f"{q}: {SHORTQ[q]}" for q in ITEMS)
    fig.subplots_adjust(bottom=0.16)
    fig.text(0.01, 0.06, "★ 'Very important' (orange, item code)   × 'Somewhat unimportant' / 'Not at all important' (grey)   ○ function  □ level  △ size/revenue  ◇ country/region  ▽ contact  "
             "+ own customers  ✕ industry (blue; 12 largest contributors labelled)", fontsize=8)
    fig.text(0.01, 0.035, lc.short(key, 400), fontsize=7.2, color=lc.MUTED, wrap=True)
    lc.footer(fig, f"{OID} · CM01 correspondence analysis of the concatenated Q19 table (Q19_4 quality-control item excluded) (Greenacre 2017), symmetric map · counts round(share × base) · null: 999 multinomial redraws "
              "from the all-319 shares, and 999 subsamples without replacement from the 319 — items treated as independent; descriptive · groups, not people (R07)", y=-0.01)
    lc.save(fig, f"{OID}_map.svg")
    print(I.head(4).to_string())
    print(top_c1[["id", "label", "dim1", "contrib1"]].to_string())


if __name__ == "__main__":
    main()
