#!/usr/bin/env python3
"""L20261221-07 — CM01 correspondence analysis of Q12 (Vision) 'Considering the material…' (VERBATIM, abridged): one map of the 39 kinds
of decision-maker and nine statements about vendor material, each answered Strongly disagree / Disagree / Agree / Strongly agree.

Question (holistic, topology; rotation of yesterday's map of the person, L20261220-06, onto the paper). Yesterday the groups' map of what
salespeople arrive with ran along the vendor's side against the decision-maker's side, carried by geography. Q12 — what decision-makers
make of the vendor's material — has been read item by item, in bounds and posteriors (PT03, PT68) and across groups beside Q8 (PT74), but
never drawn as one map. Along which axis do the groups separate on the material: relevant and written for them against useless and style
over substance — or bypassed (other sources, scan and throw away) against used — and which segment keys carry it?

Method: CM01 (register; Greenacre 2017), engine combination CM01:Q12_1+…+Q12_9 (valid.csv; Q12_10 'Other' left out by the engine): 39
groups (n >= 25, 11 non-overlapping dimensions) × 36 columns (nine statements × four answers), counts round(share × base), concatenated
table. Null (the lab's default since 2026-12-15, stated before results): every group's answers to every statement redrawn without
replacement from the 319 (multivariate hypergeometric), 999 seeded draws; p = share of draws with total inertia >= observed; statements
treated as independent within a group (one person answers all nine; R04), so p is descriptive. Axis orientation fixed before results: axis 1
positive toward agreement (options 3–4) with Q12_5 'relevant and useful' and Q12_6 'written for people like me' on average. Groups, not
people (R07). One question, one scale, one base (R01, R11 not engaged).
Writes outputs/L20261221-07_coords.csv, _inertia.csv, _map.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L07_cm01_material_map.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-07"
ITEMS = [f"Q12_{i}" for i in range(1, 10)]
ANS = {1: "strongly disagree", 2: "disagree", 3: "agree", 4: "strongly agree"}
DRAWS = 999
SHORTQ = {"Q12_1": "much is useless", "Q12_2": "too much to sort through", "Q12_3": "easy to share inside", "Q12_4": "style over substance",
          "Q12_5": "relevant and useful", "Q12_6": "written for people like me", "Q12_7": "what I was looking for then", "Q12_8": "scan, then trash",
          "Q12_9": "other sources, not needed"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "CM01:" + "+".join(ITEMS) in valid
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    N, cols, base, allc = lc.concat_counts(gp, ITEMS, groups, (1, 2, 3, 4))
    res = lc.ca(N)
    kc = [c for c, k in zip(cols, res["keep"]) if k]
    for ax_i in range(2):
        ref = [j for j, (it, o) in enumerate(kc) if it in ("Q12_5", "Q12_6") and o in (3, 4)] if ax_i == 0 else [j for j, (it, o) in enumerate(kc) if o == 4]
        if res["G"][ref, ax_i].mean() < 0:
            res["F"][:, ax_i] *= -1
            res["G"][:, ax_i] *= -1
    rng = np.random.default_rng(20261221)
    null_sub = np.empty(DRAWS)
    for t in range(DRAWS):
        M = np.hstack([np.array([rng.multivariate_hypergeometric(allc[it], min(base[g], int(allc[it].sum()))) for g in groups]) for it in ITEMS]).astype(float)
        null_sub[t] = lc.ca(M)["inertia"]
    p_sub = (1 + int((null_sub >= res["inertia"]).sum())) / (DRAWS + 1)
    sv2 = res["sv"] ** 2
    share = sv2 / sv2.sum()
    rc = (res["r"][:, None] * res["F"][:, :2] ** 2) / sv2[:2]
    cc = (res["c"][:, None] * res["G"][:, :2] ** 2) / sv2[:2]
    rows = [{"kind": "group", "id": g, "label": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": base[g], "dim1": round(res["F"][i, 0], 4),
             "dim2": round(res["F"][i, 1], 4), "contrib1": round(rc[i, 0], 4), "contrib2": round(rc[i, 1], 4)} for i, g in enumerate(groups)]
    rows += [{"kind": "answer", "id": f"{it}={o}", "label": f"{it} {SHORTQ[it]} — {ANS[o]}", "item_label_VERBATIM": lc.item_text(it, qm), "answer": ANS[o],
              "dim1": round(res["G"][j, 0], 4), "dim2": round(res["G"][j, 1], 4), "contrib1": round(cc[j, 0], 4), "contrib2": round(cc[j, 1], 4)} for j, (it, o) in enumerate(kc)]
    C = pd.DataFrame(rows)
    C["combo_id"] = "CM01:" + "+".join(ITEMS)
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
    top_c2 = a_.sort_values("contrib2", ascending=False).head(6)
    top_r1 = g_.sort_values("contrib1", ascending=False).head(5)
    top_r2 = g_.sort_values("contrib2", ascending=False).head(5)
    dim_c1 = g_.groupby("dimension").contrib1.sum().sort_values(ascending=False)
    dim_c2 = g_.groupby("dimension").contrib2.sum().sort_values(ascending=False)
    lvl = g_[g_.dimension == "D-LEVEL"]
    lc.write_summary(OID, [
        ["total_inertia", round(res["inertia"], 5), f"subsample null mean {null_sub.mean():.5f} (95th pct {np.quantile(null_sub, 0.95):.5f}); ratio {res['inertia'] / null_sub.mean():.3f}; "
         f"p {p_sub:.4f} (descriptive)"],
        ["axis_shares", "; ".join(f"axis {i + 1} {s:.3f}" for i, s in enumerate(share[:4])), "share of total inertia"],
        ["axis1_answers", "; ".join(f"{r.id} {SHORTQ[r.id.split('=')[0]]} — {r.answer} ({r.contrib1:.3f}, {'+' if r.dim1 > 0 else '−'})" for r in top_c1.itertuples()),
         "largest contributions to axis 1 (sign = side)"],
        ["axis2_answers", "; ".join(f"{r.id} {SHORTQ[r.id.split('=')[0]]} — {r.answer} ({r.contrib2:.3f}, {'+' if r.dim2 > 0 else '−'})" for r in top_c2.itertuples()), ""],
        ["axis1_groups", "; ".join(f"{lc.tagged(r.id, coh)} ({r.contrib1:.3f}, {r.dim1:+.3f})" for r in top_r1.itertuples()), "largest contributions to axis 1"],
        ["axis2_groups", "; ".join(f"{lc.tagged(r.id, coh)} ({r.contrib2:.3f}, {r.dim2:+.3f})" for r in top_r2.itertuples()), "largest contributions to axis 2"],
        ["axis1_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c1.head(5).items()), "sum of group contributions to axis 1, by dimension"],
        ["axis2_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c2.head(5).items()), "sum of group contributions to axis 2, by dimension"],
        ["level", "; ".join(f"{coh.loc[r.id, 'label']} {r.dim1:+.3f} / {r.dim2:+.3f}" for r in lvl.itertuples()), "level groups: axis 1 / axis 2"],
        ["relevant_side", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim1:+.2f}" for r in g_.sort_values('dim1', ascending=False).head(4).itertuples()), "groups furthest toward 'relevant, written for me'"],
        ["other_side", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim1:+.2f}" for r in g_.sort_values('dim1').head(4).itertuples()), "groups furthest the other way"],
    ])

    # ---- visual: symmetric map; groups by dimension-family marker; 'agree or strongly agree' answers labelled; disagreement answers grey
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 9))
    mk = {"D-FUNCTION": "o", "D-LEVEL": "s", "D-LEVEL-IT": "s", "D-LEVEL-BUS": "s", "D-REVENUE": "^", "D-EMPLOYEES": "^", "D-COUNTRY": "D", "D-REGION": "D",
          "D-CONTACTFREQ": "v", "D-SELLSTO": "P", "D-INDUSTRY7": "X"}
    ag = a_[a_.id.str.endswith("=4") | a_.id.str.endswith("=3")]
    frame = pd.concat([g_[["dim1", "dim2"]], ag[["dim1", "dim2"]]])
    lim1 = float(frame.dim1.abs().max()) * 1.2
    lim2 = float(frame.dim2.abs().max()) * 1.3
    lab_g = set(g_.assign(c=g_.contrib1 + g_.contrib2).nlargest(12, "c").id)
    for r in g_.itertuples():
        ax.scatter(r.dim1, r.dim2, marker=mk.get(r.dimension, "o"), s=36, facecolor="white", edgecolor=lc.C1, lw=1.1, zorder=3)
        if r.id in lab_g:
            ax.annotate(lc.tagged(r.id, coh, 28), (r.dim1, r.dim2), xytext=(4, 4), textcoords="offset points", fontsize=7, color=lc.C1)
    offs = []
    for k, r in enumerate(a_.sort_values("dim1").itertuples()):
        q, o = r.id.split("=")
        x, y = float(np.clip(r.dim1, -lim1 * 0.97, lim1 * 0.97)), float(np.clip(r.dim2, -lim2 * 0.97, lim2 * 0.97))
        if (x != r.dim1) or (y != r.dim2):
            offs.append(r.id)
        if o in ("3", "4"):
            ax.scatter(x, y, marker="*" if o == "4" else "P", s=120 if o == "4" else 60, color=lc.C2, edgecolor=lc.INK, lw=0.4, zorder=4)
            ax.annotate(f"{q} {'SA' if o == '4' else 'A'}", (x, y), xytext=[(6, 6), (6, -11), (-34, 6), (-34, -11)][k % 4], textcoords="offset points", fontsize=7.2,
                        color=lc.C2, fontweight="bold" if o == "4" else "normal")
        else:
            ax.scatter(x, y, marker="x", s=20, color=lc.MUTED, zorder=2)
            ax.annotate(f"{q} {'SD' if o == '1' else 'D'}", (x, y), xytext=(4, -9 if k % 2 else 4), textcoords="offset points", fontsize=6.2, color=lc.MUTED)
    if offs:
        ax.text(0.99, 0.99, "beyond the frame, drawn at the edge: " + ", ".join(offs) + " (coordinates in the data file)", transform=ax.transAxes, ha="right", va="top",
                fontsize=6.8, color=lc.MUTED)
    ax.axhline(0, color=lc.GRID, lw=0.8)
    ax.axvline(0, color=lc.GRID, lw=0.8)
    ax.set_xlim(-lim1, lim1)
    ax.set_ylim(-lim2, lim2)
    ax.set_xlabel(f"axis 1 ({share[0] * 100:.0f}% of inertia) → toward agreeing the material is relevant (Q12_5) and written for people like me (Q12_6)")
    ax.set_ylabel(f"axis 2 ({share[1] * 100:.0f}% of inertia)")
    ax.set_title(f"What decision-makers make of vendor material, as one map: 39 kinds of decision-maker × nine statements × four answers (Q12, Vision)\n(total inertia "
                 f"{res['inertia']:.4f}; subsamples of the 319: mean {null_sub.mean():.4f}, 95th pct {np.quantile(null_sub, 0.95):.4f})", loc="left", fontsize=10)
    fig.subplots_adjust(bottom=0.15)
    fig.text(0.01, 0.05, "★ strongly agree (SA)  ✚ agree (A) — orange   × disagree (D) / strongly disagree (SD) — grey   ○ function  □ level  △ size/revenue  ◇ country/region  "
             "▽ contact  + own customers  ✕ industry (blue; 12 largest contributors labelled)", fontsize=8)
    fig.text(0.01, 0.028, "   ".join(f"{q}: {SHORTQ[q]}" for q in ITEMS), fontsize=7.2, color=lc.MUTED)
    lc.footer(fig, f"{OID} · CM01 correspondence analysis of the concatenated Q12 table (Greenacre 2017), symmetric map · counts round(share × base) · null: 999 subsamples without "
                   "replacement from the 319, statements treated as independent — descriptive · groups, not people (R07) · markers by shape, not colour alone", y=0.0)
    lc.save(fig, f"{OID}_map.svg")
    print(I.head(4).to_string())
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
