#!/usr/bin/env python3
"""L20261215-08 — CM01 correspondence analysis of Q13 'How important and differentiating are the following for a meeting with a vendor
sales person?': one map of the 39 kinds of decision-maker and the nine meeting qualities, each answered 'Not important' / 'Important, but
not a differentiator' / 'Important, and a differentiator'.

Holistic, topology. Five candidate or emerging patterns rest partly on Q13 (PT11 teaching is table stakes, focus and the business problem set a
vendor apart; PT26 the form of the meeting does not; PT31 teaching from the decision-maker's problem; PT35 what is common stops differentiating;
PT36 business decision-makers hold the meeting to their business) — each read item by item or group by group. The lab has never drawn Q13 as
a whole map. Question: along which axis do the groups separate in what sets a meeting apart, and is there more spread than sampling alone gives?
CM01 (engine combination CM02/CM01:Q13_1+…+Q13_9 in valid.csv, checked; one question, one scale, one base — R01, R11 not engaged): the
39 groups (n >= 25, 11 non-overlapping dimensions) × 27 columns (nine items × three answers), counts reconstructed as round(share × base),
analysed as a concatenated table (Greenacre 2017, ch. 18). Null (stated before results): every group's answers to every item redrawn from the
all-319 answer shares with the group's base (multinomial), 999 seeded draws; p = share of draws with total inertia >= observed. The null
treats the 39 groups as independent samples and the items as independent within a group; neither holds (groups share people; one person
answers all nine items), so the p is descriptive. Groups, not people (R07).
Writes outputs/L20261215-08_coords.csv, _inertia.csv, _map.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-08"
ITEMS = [f"Q13_{i}" for i in range(1, 10)]
ANS = {1: "not important", 2: "important, not a differentiator", 3: "a differentiator"}
DRAWS = 999
SHORTQ = {"Q13_1": "a conversation, not a PowerPoint", "Q13_2": "well structured, to the point", "Q13_3": "my business problems too",
          "Q13_4": "new knowledge of my industry", "Q13_5": "a new way of approaching my problems", "Q13_6": "insights beyond their products",
          "Q13_7": "what I was looking for then", "Q13_8": "changes my mind or teaches me", "Q13_9": "a new or better way to my problem"}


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
    cols = [(it, o) for it in ITEMS for o in (1, 2, 3)]
    base = {g: int(round(float(gp[(gp["item"] == "Q13_1") & (gp.cohort == g)].base.iloc[0]))) for g in groups + [lc.ALL]}
    T = gp[gp["item"].isin(ITEMS)].dropna(subset=["o"]).set_index(["cohort", "item", "o"]).share_f
    N = np.array([[round(float(T.get((g, it, float(o)), 0.0)) * base[g]) for it, o in cols] for g in groups], float)
    res = ca(N)
    # sign convention: axis 1 positive toward the 'a differentiator' answers on average (fixed, so re-runs and readers agree)
    for ax_i in range(2):
        dcols = [j for j, (it, o) in enumerate(cols) if o == 3]
        if res["G"][dcols, ax_i].mean() < 0:
            res["F"][:, ax_i] *= -1
            res["G"][:, ax_i] *= -1
    allp = {it: np.array([float(T.get((lc.ALL, it, float(o)), 0.0)) for o in (1, 2, 3)]) for it in ITEMS}
    rng = np.random.default_rng(20261215)
    null = np.empty(DRAWS)
    for t in range(DRAWS):
        M = np.hstack([np.array([rng.multinomial(base[g], allp[it] / allp[it].sum()) for g in groups]) for it in ITEMS]).astype(float)
        null[t] = ca(M)["inertia"]
    p = (1 + int((null >= res["inertia"]).sum())) / (DRAWS + 1)
    # added after the first run (stated in the report): the multinomial null ignores that every group is drawn from the same 319, so a
    # group that is half of the sample cannot stray as far as an independent sample of its size. The subsample null carried from 2026-12-13
    # (proposal for Scott) redraws each group's answers to each item WITHOUT replacement from the 319 answers (multivariate hypergeometric).
    allc = {it: np.array([round(float(T.get((lc.ALL, it, float(o)), 0.0)) * base[lc.ALL]) for o in (1, 2, 3)], dtype=np.int64) for it in ITEMS}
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
        ["total_inertia_subsample_null", f"{null_sub.mean():.5f}", f"95th pct {np.quantile(null_sub, 0.95):.5f}; ratio {res['inertia'] / null_sub.mean():.3f}; p {p_sub:.4f} (descriptive; added after the first run)"],
        ["axis_shares", "; ".join(f"axis {i + 1} {s:.3f}" for i, s in enumerate(share[:4])), "share of total inertia"],
        ["axis1_answers", "; ".join(f"{r.id} {r.label.split(' — ')[0].split(' ', 1)[1]} — {r.answer} ({r.contrib1:.3f}, {'+' if r.dim1 > 0 else '−'})" for r in top_c1.itertuples()), "largest contributions to axis 1 (sign = side of the axis)"],
        ["axis2_answers", "; ".join(f"{r.id} {r.label.split(' — ')[0].split(' ', 1)[1]} — {r.answer} ({r.contrib2:.3f}, {'+' if r.dim2 > 0 else '−'})" for r in top_c2.itertuples()), ""],
        ["axis1_groups", "; ".join(f"{r.label} ({r.contrib1:.3f}, {r.dim1:+.3f})" for r in top_r1.itertuples()), "largest contributions to axis 1"],
        ["axis1_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c.items()), "sum of group contributions to axis 1, by dimension"],
        ["differentiator_side", "; ".join(f"{r.label} {r.dim1:+.2f}" for r in g_.sort_values('dim1', ascending=False).head(4).itertuples()), "groups furthest toward 'a differentiator' on axis 1"],
        ["not_important_side", "; ".join(f"{r.label} {r.dim1:+.2f}" for r in g_.sort_values('dim1').head(4).itertuples()), "groups furthest the other way"],
    ])

    # ---- visual: symmetric map; groups as markers by dimension family (labels for the 12 largest contributors); 'differentiator' answers as
    # labelled stars; 'not important' answers as grey crosses — points beyond the frame (set by groups and differentiator answers) drawn at the edge
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 9))
    mk = {"D-FUNCTION": "o", "D-LEVEL": "s", "D-LEVEL-IT": "s", "D-LEVEL-BUS": "s", "D-REVENUE": "^", "D-EMPLOYEES": "^", "D-COUNTRY": "D", "D-REGION": "D",
          "D-CONTACTFREQ": "v", "D-SELLSTO": "P", "D-INDUSTRY7": "X"}
    dif = a_[a_.id.str.endswith("=3")]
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
    for k, r in enumerate(a_[a_.id.str.endswith("=1")].sort_values("dim1").itertuples()):
        x, y = float(np.clip(r.dim1, -lim1 * 0.97, lim1 * 0.97)), float(np.clip(r.dim2, -lim2 * 0.97, lim2 * 0.97))
        off = (x != r.dim1) or (y != r.dim2)
        if off:
            offs.append(r.id.split("=")[0])
        ax.scatter(x, y, marker="x", s=24, color=lc.MUTED, zorder=2)
        ax.annotate(r.id.split("=")[0] + ("" if off else " not important"), (x, y), xytext=(4, -9 if k % 2 else 4), textcoords="offset points", fontsize=6.3, color=lc.MUTED)
    if offs:
        ax.text(0.99, 0.99, "'not important' beyond the frame, drawn at the edge: " + ", ".join(offs) + " (coordinates in the data file)", transform=ax.transAxes,
                ha="right", va="top", fontsize=6.8, color=lc.MUTED)
    ax.axhline(0, color=lc.GRID, lw=0.8)
    ax.axvline(0, color=lc.GRID, lw=0.8)
    ax.set_xlim(-lim1, lim1)
    ax.set_ylim(-lim2, lim2)
    ax.set_xlabel(f"axis 1 ({share[0] * 100:.0f}% of inertia) → toward 'a differentiator' answers on average")
    ax.set_ylabel(f"axis 2 ({share[1] * 100:.0f}% of inertia)")
    ax.set_title(f"What sets a meeting apart, as one map: 39 kinds of decision-maker × nine qualities × three answers\n(total inertia {res['inertia']:.4f}; "
                 f"independent draws {null.mean():.4f}; subsamples of the 319 {null_sub.mean():.4f})", loc="left", fontsize=10)
    key = "   ".join(f"{q}: {SHORTQ[q]}" for q in ITEMS)
    fig.subplots_adjust(bottom=0.16)
    fig.text(0.01, 0.06, "★ 'Important, and a differentiator' (orange, item code)   × 'Not important' (grey)   ○ function  □ level  △ size/revenue  ◇ country/region  ▽ contact  "
             "+ own customers  ✕ industry (blue; 12 largest contributors labelled)", fontsize=8)
    fig.text(0.01, 0.035, lc.short(key, 400), fontsize=7.2, color=lc.MUTED, wrap=True)
    lc.footer(fig, f"{OID} · CM01 correspondence analysis of the concatenated Q13 table (Greenacre 2017), symmetric map · counts round(share × base) · null: 999 multinomial redraws "
              "from the all-319 shares, and 999 subsamples without replacement from the 319 (added after the first run) — items treated as independent; descriptive · groups, not people (R07)", y=-0.01)
    lc.save(fig, f"{OID}_map.svg")
    print(I.head(4).to_string())
    print(top_c1[["id", "label", "dim1", "contrib1"]].to_string())


if __name__ == "__main__":
    main()
