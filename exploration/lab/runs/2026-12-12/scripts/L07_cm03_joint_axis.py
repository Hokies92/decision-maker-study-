#!/usr/bin/env python3
"""L20261212-07 — CM03 Principal components of cohort profiles, all gates at once: on 2026-12-11 the groups kept their places from
gate to gate (PT30). If there is one arrangement, what is it — which line of demarcation sets it (level, function, size, geography,
contact with salespeople…), which gates carry it, and does it survive without geography?

Method: CM03 (method_register.csv; Jolliffe 2002), one map for all 17 questions with results by group (Baseline → Case). Each question
block is the CM03 profile of its engine combination (CM03:<question items> in valid.csv): each group's deviation from all 319, scaled by
sqrt(n). Blocks are weighted so that each question's first singular value is 1 before they are joined, so no question dominates by its
number of columns (the block weighting of multiple factor analysis; Escofier & Pagès 1994 — stated as a choice). Groups: the 39 with
n >= 25 in the 11 non-overlapping dimensions (R05).
Reading the axis: (1) share of variation on axes 1 and 2 against a null where each question's groups are relabelled within their own
dimension independently (999 seeded draws) — a shared axis beyond the null means the questions agree on an arrangement; (2) each
dimension's share of axis 1 (sum of its groups' squared coordinates) beside its share of groups; (3) each question's share of axis 1;
(4) the same map without the region and country groups, compared with the full map by the Procrustes r of the groups both contain.
Rules: only arrangements of groups are read — no value of one question is subtracted from or ratioed with another's (R01); groups share
respondents across dimensions and the same people answer every question, so the axis describes groups, not people (R07); it cannot
separate segment from composition or response style (stated). No respondent is given a level or stakeholder type.
Writes outputs/L20261212-07_coordinates.csv, _contributions.csv, _joint_map.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-07"
PERMS = 999
QUESTIONS = ["Q1", "Q2", "Q3", "Q4", "Q7", "Q8", "Q9", "Q10", "Q11", "Q12", "Q13", "Q14", "Q15", "Q16", "Q17", "Q18", "Q19"]
GEO = {"D-REGION", "D-COUNTRY"}
MARK = ["o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*"]


def combo_items(valid, q):
    """Carried from L20261211-08: the CM03 combination for question q, full item set (not the derived top-box variants)."""
    for c in valid:
        if not c.startswith("CM03:") or "__" in c:
            continue
        f = c[5:].split("+")
        if f == [q] or all(x.startswith(q + "_") for x in f):
            return c, f
    return None, None


def profile(gp, reg, sc, fields, g):
    """Carried from L20261211-08: substantive options for one-answer/grid; share chosen for several."""
    v = []
    for f in fields:
        r = reg.loc[f]
        q = gp[(gp["item"] == f) & (gp.cohort == g)]
        if r.answer_format == "several":
            v.append(float(q.share_f.iloc[0]))
        else:
            k = int(sc.loc[r.scale_id, "n_substantive"])
            s = q.dropna(subset=["o"]).set_index("o").share_f
            v += [float(s.get(float(o), 0.0)) for o in range(1, k + 1)]
    return np.array(v)


def joint(blocks):
    X = np.hstack(blocks)
    U, s, Vt = np.linalg.svd(X, full_matrices=False)
    return U * s, (s ** 2) / (s ** 2).sum(), Vt, s


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    valid = lc.rd("06_visualization/inventory/valid.csv").combo_id.tolist()
    groups = lc.groups39(coh)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups], float)
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    perm_blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    blocks, meta = [], []
    for q in QUESTIONS:
        combo, fields = combo_items(valid, q)
        allp = profile(gp, reg, sc, fields, lc.ALL)
        Z = np.array([profile(gp, reg, sc, fields, g) - allp for g in groups]) * np.sqrt(ns)[:, None]
        Z = Z - Z.mean(0)
        s1 = np.linalg.svd(Z, compute_uv=False)[0]
        blocks.append(Z / s1)
        meta.append({"question": q, "gate": reg.loc[fields[0], "gate"], "combo_id": combo, "columns": Z.shape[1]})
    F, var, Vt, s = joint(blocks)
    # null: each block's rows relabelled within dimension independently
    rng = np.random.default_rng(20261212)
    null1, null2 = np.empty(PERMS), np.empty(PERMS)
    for t in range(PERMS):
        bl = []
        for B in blocks:
            idx = np.arange(len(groups))
            for pb in perm_blocks:
                idx[pb] = pb[rng.permutation(len(pb))]
            bl.append(B[idx])
        _, v, _, _ = joint(bl)
        null1[t], null2[t] = v[0], v[0] + v[1]
    # contributions
    c1 = F[:, 0] ** 2 / (F[:, 0] ** 2).sum()
    c2 = F[:, 1] ** 2 / (F[:, 1] ** 2).sum()
    contrib = []
    for d in dict.fromkeys(dimv):
        m = dimv == d
        contrib.append({"kind": "dimension", "id": d, "name": dims.loc[d, "name"], "groups": int(m.sum()), "share_of_groups": round(m.mean(), 4),
                        "share_of_axis1": round(float(c1[m].sum()), 4), "share_of_axis2": round(float(c2[m].sum()), 4), "combo_id": ""})
    cols = np.cumsum([0] + [B.shape[1] for B in blocks])
    for k, mq in enumerate(meta):
        load1 = (Vt[0, cols[k]:cols[k + 1]] ** 2).sum()
        load2 = (Vt[1, cols[k]:cols[k + 1]] ** 2).sum()
        contrib.append({"kind": "question", "id": mq["question"], "name": f"{mq['question']} ({mq['gate']})", "groups": "", "share_of_groups": "",
                        "share_of_axis1": round(float(load1), 4), "share_of_axis2": round(float(load2), 4), "combo_id": mq["combo_id"]})
    C = pd.DataFrame(contrib)
    # without geography
    keep = ~np.isin(dimv, list(GEO))
    Fg, varg, _, _ = joint([B[keep] - B[keep].mean(0) for B in blocks])
    r_geo = lc.procrustes_r(F[keep, :2], Fg[:, :2])
    c1g = Fg[:, 0] ** 2 / (Fg[:, 0] ** 2).sum()
    dg = dimv[keep]
    top_nogeo = max(dict.fromkeys(dg), key=lambda d: c1g[dg == d].sum())
    coords = pd.DataFrame({"cohort": groups, "group": [lc.label(g, coh, dims) for g in groups], "dimension": dimv, "n": ns.astype(int),
                           "axis1": np.round(F[:, 0], 5), "axis2": np.round(F[:, 1], 5), "contrib_axis1": np.round(c1, 4), "contrib_axis2": np.round(c2, 4)})
    lc.write_csv(coords, f"{OID}_coordinates.csv")
    lc.write_csv(C, f"{OID}_contributions.csv")
    D = C[C.kind == "dimension"].sort_values("share_of_axis1", ascending=False)
    Q = C[C.kind == "question"].sort_values("share_of_axis1", ascending=False)
    o = coords.sort_values("axis1")
    lc.write_summary(OID, [
        ["questions", len(QUESTIONS), "; ".join(f"{m['question']} {m['gate']}" for m in meta)],
        ["axis1_share", round(float(var[0]), 4), f"null (within-dimension relabelling per question, {PERMS} draws): median {np.median(null1):.4f}, 95th {np.quantile(null1, 0.95):.4f}; p {(np.sum(null1 >= var[0]) + 1) / (PERMS + 1):.4f}"],
        ["axes12_share", round(float(var[0] + var[1]), 4), f"null median {np.median(null2):.4f}, 95th {np.quantile(null2, 0.95):.4f}; p {(np.sum(null2 >= var[0] + var[1]) + 1) / (PERMS + 1):.4f}"],
        ["axis1_by_dimension", "; ".join(f"{r.name} {r.share_of_axis1:.3f} (groups {r.share_of_groups:.3f})" for r in D.itertuples()), "share of axis 1 vs share of the 39 groups"],
        ["axis2_by_dimension_top3", "; ".join(f"{r.name} {r.share_of_axis2:.3f}" for r in C[C.kind == 'dimension'].sort_values('share_of_axis2', ascending=False).head(3).itertuples()), ""],
        ["axis1_by_question_top5", "; ".join(f"{r.name} {r.share_of_axis1:.3f}" for r in Q.head(5).itertuples()), "share of axis 1 loadings (each question weighted to first singular value 1)"],
        ["axis1_by_question_bottom3", "; ".join(f"{r.name} {r.share_of_axis1:.3f}" for r in Q.tail(3).itertuples()), ""],
        ["axis1_ends", f"low: {'; '.join(o.group.head(3))} | high: {'; '.join(o.group.tail(3))}", "groups at the two ends of axis 1"],
        ["without_geography", f"Procrustes r {r_geo:.3f}", f"full map vs map without region and country groups, on the {int(keep.sum())} groups both contain; axis 1 share without geography {varg[0]:.4f}; largest axis-1 dimension then: {dims.loc[top_nogeo, 'name']} {c1g[dg == top_nogeo].sum():.3f}"],
    ])

    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(17, 7.2), gridspec_kw={"width_ratios": [3, 2]})
    fig.subplots_adjust(wspace=0.6)
    dl = list(dict.fromkeys(dimv))
    for i, d in enumerate(dl):
        m = dimv == d
        ax.scatter(F[m, 0], F[m, 1], marker=MARK[i % len(MARK)], s=48, facecolor=lc.C1 if d in GEO else "white", edgecolor=lc.INK, lw=0.8,
                   label=dims.loc[d, "name"] + (" (geography: filled)" if d in GEO else ""), zorder=3)
    for r in pd.concat([o.head(4), o.tail(4)]).itertuples():
        ax.annotate(lc.short(r.group, 38), (r.axis1, r.axis2), fontsize=7, color=lc.MUTED, xytext=(4, 3), textcoords="offset points")
    ax.axhline(0, color=lc.GRID, lw=0.8)
    ax.axvline(0, color=lc.GRID, lw=0.8)
    ax.set_xlabel(f"axis 1 ({var[0]:.0%} of variation; null 95th percentile {np.quantile(null1, 0.95):.0%})")
    ax.set_ylabel(f"axis 2 ({var[1]:.0%})")
    ax.legend(fontsize=7, loc="best", frameon=True)
    ax.set_title("One map of the 39 groups across 17 questions, Baseline → Case", loc="left", fontsize=10)
    Dd = C[C.kind == "dimension"].sort_values("share_of_axis1")
    y = np.arange(len(Dd))
    ax2.barh(y + 0.2, Dd.share_of_axis1, height=0.4, color=lc.C2, edgecolor=lc.INK, lw=0.5, hatch="//", label="share of axis 1")
    ax2.barh(y - 0.2, Dd.share_of_groups, height=0.4, color="white", edgecolor=lc.INK, lw=0.5, label="share of the 39 groups")
    for k, r in enumerate(Dd.itertuples()):
        ax2.text(r.share_of_axis1 + 0.005, k + 0.2, f"{r.share_of_axis1:.0%}", va="center", fontsize=7.5)
    ax2.set_yticks(y)
    ax2.set_yticklabels(Dd.name, fontsize=8)
    ax2.legend(fontsize=7.5, loc="lower right")
    ax2.set_title("Which line sets axis 1?", loc="left", fontsize=10)
    ax2.grid(axis="x", color=lc.GRID, lw=0.5)
    lc.footer(fig, f"{OID} · CM03 on joined, block-weighted group profiles (Jolliffe 2002; weighting as in Escofier & Pagès 1994) · groups, not people (R07); "
              f"arrangements only, no arithmetic across questions (R01) · null: groups relabelled within dimension per question, {PERMS} draws · data: "
              f"outputs/{OID}_coordinates.csv, outputs/{OID}_contributions.csv")
    lc.save(fig, f"{OID}_joint_map.svg")


if __name__ == "__main__":
    main()
