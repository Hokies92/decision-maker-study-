#!/usr/bin/env python3
"""L20261223-09 — CM01 correspondence analysis of three frequency questions stacked side by side, Agree → Vision: one map of the 39 kinds
of decision-maker by how often meetings with salespeople are valuable (Q9), how often a first meeting earns a follow-on (Q10), and how
often they choose the vendor who turned a vision into a clear path to value (Q16).

Question (holistic; correspondence topology; translation along the gates). Each question has been read alone; none has been mapped, and
never together. Translated along the gates in one picture: do the same kinds of decision-maker sit on the 'frequently' side from the
first meeting to the vendor chosen — and which question carries the differences between groups?
Design (stated before results): register CM01 (Greenacre 2017); engine combinations CM01:Q9, CM01:Q10, CM01:Q16 (valid.csv). One table:
39 groups (n >= 25, 11 non-overlapping dimensions) × 12 columns (three questions × Never / Rarely / Occasionally / Frequently), counts
round(share × base), all three on the same frequency scale and base 319 (SC-FREQ4; R11) — a stacked (concatenated) table, each question
keeping its own columns; nothing is added or subtracted across questions (R01). Null as the lab's default since 2026-12-15: each group's
answers to each question redrawn without replacement from the 319, 999 seeded draws (seed 20261223); the three questions treated as
independent within a group (R04), so p is descriptive. Share of total inertia carried by each question's columns. Level read-out ('Frequently' shares by level, axis 1 positions of the level groups) added after the first run.
Axis orientation fixed
before results: axis 1 positive toward 'Frequently' on average; axis 2 positive toward Q16 'Frequently'.
Groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261223-09_coords.csv, _inertia.csv, _map.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L09_cm01_meeting_to_vision_map.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-09"
ITEMS = ["Q9", "Q10", "Q16"]
ANS = {1: "never", 2: "rarely", 3: "occasionally", 4: "frequently"}
DRAWS = 999
SHORTQ = {"Q9": "meetings valuable", "Q10": "first meeting → follow-on", "Q16": "chose the vendor who turned vision into path"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert all(f"CM01:{it}" in valid for it in ITEMS)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    N, cols, base, allc = lc.concat_counts(gp, ITEMS, groups, (1, 2, 3, 4))
    res = lc.ca(N)
    kc = [c for c, k in zip(cols, res["keep"]) if k]
    for ax_i in range(2):
        ref = [j for j, (it, o) in enumerate(kc) if o == 4] if ax_i == 0 else [j for j, (it, o) in enumerate(kc) if (it, o) == ("Q16", 4)]
        if res["G"][ref, ax_i].mean() < 0:
            res["F"][:, ax_i] *= -1
            res["G"][:, ax_i] *= -1
    rng = np.random.default_rng(20261223)
    null_sub = np.empty(DRAWS)
    for t in range(DRAWS):
        M = np.hstack([np.array([rng.multivariate_hypergeometric(allc[it], min(base[g], int(allc[it].sum()))) for g in groups]) for it in ITEMS]).astype(float)
        null_sub[t] = lc.ca(M)["inertia"]
    p_sub = (1 + int((null_sub >= res["inertia"]).sum())) / (DRAWS + 1)
    sv2 = res["sv"] ** 2
    share = sv2 / sv2.sum()
    rc = (res["r"][:, None] * res["F"][:, :2] ** 2) / sv2[:2]
    cc = (res["c"][:, None] * res["G"][:, :2] ** 2) / sv2[:2]
    # inertia carried by each question's columns (column masses × squared distances to the centroid, summed over all axes)
    col_inert = res["c"] * (res["G"] ** 2).sum(1)
    by_q = {it: float(col_inert[[j for j, (i2, o) in enumerate(kc) if i2 == it]].sum() / col_inert.sum()) for it in ITEMS}
    rows = [{"kind": "group", "id": g, "label": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": base[g], "dim1": round(res["F"][i, 0], 4),
             "dim2": round(res["F"][i, 1], 4), "contrib1": round(rc[i, 0], 4), "contrib2": round(rc[i, 1], 4)} for i, g in enumerate(groups)]
    rows += [{"kind": "answer", "id": f"{it}={o}", "label": f"{it} {SHORTQ[it]} — {ANS[o]}", "item_label_VERBATIM": lc.stem(it, qm), "answer": ANS[o],
              "dim1": round(res["G"][j, 0], 4), "dim2": round(res["G"][j, 1], 4), "contrib1": round(cc[j, 0], 4), "contrib2": round(cc[j, 1], 4)} for j, (it, o) in enumerate(kc)]
    C = pd.DataFrame(rows)
    C["combo_id"] = "; ".join(f"CM01:{it}" for it in ITEMS)
    lc.write_csv(C, f"{OID}_coords.csv")
    I = pd.DataFrame({"axis": np.arange(1, len(sv2) + 1), "principal_inertia": np.round(sv2, 6), "share": np.round(share, 4)})
    I["total_inertia"] = round(res["inertia"], 6)
    I["subsample_null_mean"] = round(float(null_sub.mean()), 6)
    I["subsample_null_p95"] = round(float(np.quantile(null_sub, 0.95)), 6)
    I["p_total_inertia_subsample"] = round(p_sub, 4)
    for it in ITEMS:
        I[f"inertia_share_{it}"] = round(by_q[it], 4)
    lc.write_csv(I, f"{OID}_inertia.csv")

    g_ = C[C.kind == "group"]
    a_ = C[C.kind == "answer"]
    top_c1 = a_.sort_values("contrib1", ascending=False).head(5)
    top_c2 = a_.sort_values("contrib2", ascending=False).head(5)
    dim_c1 = g_.groupby("dimension").contrib1.sum().sort_values(ascending=False)
    dim_c2 = g_.groupby("dimension").contrib2.sum().sort_values(ascending=False)
    freq = {it: a_[a_.id == f"{it}=4"].iloc[0] for it in ITEMS}
    lc.write_summary(OID, [
        ["total_inertia", round(res["inertia"], 5), f"subsample null mean {null_sub.mean():.5f} (95th pct {np.quantile(null_sub, 0.95):.5f}); ratio {res['inertia'] / null_sub.mean():.3f}; "
         f"p {p_sub:.4f} (descriptive)"],
        ["axis_shares", "; ".join(f"axis {i + 1} {s:.3f}" for i, s in enumerate(share[:4])), "share of total inertia"],
        ["inertia_by_question", "; ".join(f"{it} {by_q[it]:.3f}" for it in ITEMS), "share of total inertia carried by each question's four columns"],
        ["frequently_positions", "; ".join(f"{it} ({freq[it].dim1:+.3f}, {freq[it].dim2:+.3f})" for it in ITEMS), "'Frequently' of each question on axes 1 / 2"],
        ["axis1_answers", "; ".join(f"{r.id} ({r.contrib1:.3f}, {'+' if r.dim1 > 0 else '−'})" for r in top_c1.itertuples()), "largest contributions to axis 1"],
        ["axis2_answers", "; ".join(f"{r.id} ({r.contrib2:.3f}, {'+' if r.dim2 > 0 else '−'})" for r in top_c2.itertuples()), "largest contributions to axis 2"],
        ["axis1_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c1.head(5).items()), "sum of group contributions to axis 1, by dimension"],
        ["axis2_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {v:.3f}" for d, v in dim_c2.head(5).items()), "sum of group contributions to axis 2, by dimension"],
        ["frequent_side", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim1:+.2f}" for r in g_.sort_values('dim1', ascending=False).head(4).itertuples()), "axis 1 +"],
        ["seldom_side", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim1:+.2f}" for r in g_.sort_values('dim1').head(4).itertuples()), "axis 1 −"],
        ["axis2_top", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim2:+.2f}" for r in g_.sort_values('dim2', ascending=False).head(3).itertuples()), "axis 2 + (toward Q16 'Frequently')"],
        ["level_frequently", "; ".join(f"{coh.loc[g, 'label']}: " + "/".join(f"{lc.top_share(gp, it, g, [4]):.2f}" for it in ITEMS) for g in [lc.ALL] + lc.ORDERED["D-LEVEL"]),
         "share answering 'Frequently' on Q9 / Q10 / Q16 (added after the first run: a descriptive read-out of the table already mapped; no number of the map changed)"],
        ["level_axis1", "; ".join(f"{coh.loc[r.id, 'label']} {r.dim1:+.3f}" for r in g_[g_.dimension == "D-LEVEL"].itertuples()), "combined level groups on axis 1"],
        ["axis2_bottom", "; ".join(f"{lc.tagged(r.id, coh)} {r.dim2:+.2f}" for r in g_.sort_values('dim2').head(3).itertuples()), "axis 2 −"],
    ])

    # ---- visual: symmetric map; answers labelled by question and letter; groups by dimension-family marker
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 9))
    mk = {"D-FUNCTION": "o", "D-LEVEL": "s", "D-LEVEL-IT": "s", "D-LEVEL-BUS": "s", "D-REVENUE": "^", "D-EMPLOYEES": "^", "D-COUNTRY": "D", "D-REGION": "D",
          "D-CONTACTFREQ": "v", "D-SELLSTO": "P", "D-INDUSTRY7": "X"}
    frame = pd.concat([g_[["dim1", "dim2"]], a_[["dim1", "dim2"]]])
    lim1 = float(frame.dim1.abs().max()) * 1.15
    lim2 = float(frame.dim2.abs().max()) * 1.2
    lab_g = set(g_.assign(c=g_.contrib1 + g_.contrib2).nlargest(12, "c").id)
    for r in g_.itertuples():
        ax.scatter(r.dim1, r.dim2, marker=mk.get(r.dimension, "o"), s=36, facecolor="white", edgecolor=lc.C1, lw=1.1, zorder=3)
        if r.id in lab_g:
            ax.annotate(lc.tagged(r.id, coh, 28), (r.dim1, r.dim2), xytext=(4, 4), textcoords="offset points", fontsize=7, color=lc.C1)
    qmk = {"Q9": "*", "Q10": "P", "Q16": "h"}
    letter = {1: "N", 2: "R", 3: "O", 4: "F"}
    for k, r in enumerate(a_.itertuples()):
        q, o = r.id.split("=")
        o = int(o)
        ax.scatter(r.dim1, r.dim2, marker=qmk[q], s=110 if o >= 3 else 50, color=lc.C2 if o >= 3 else lc.MUTED, edgecolor=lc.INK, lw=0.4, zorder=4)
        ax.annotate(f"{q} {letter[o]}", (r.dim1, r.dim2), xytext=[(6, 5), (6, -11), (-34, 5), (-34, -11)][k % 4], textcoords="offset points", fontsize=7.4,
                    color=lc.C2 if o >= 3 else lc.MUTED, fontweight="bold" if o == 4 else "normal")
    ax.axhline(0, color=lc.GRID, lw=0.8)
    ax.axvline(0, color=lc.GRID, lw=0.8)
    ax.set_xlim(-lim1, lim1)
    ax.set_ylim(-lim2, lim2)
    ax.set_xlabel(f"axis 1 ({share[0] * 100:.0f}% of inertia) → toward 'Frequently' on average")
    ax.set_ylabel(f"axis 2 ({share[1] * 100:.0f}% of inertia) → toward Q16 'Frequently'")
    ax.set_title(f"From the meeting to the vendor chosen, as one map: 39 kinds of decision-maker × Q9, Q10, Q16 × four answers (Agree → Vision)\n(total inertia "
                 f"{res['inertia']:.4f}; subsamples of the 319: mean {null_sub.mean():.4f}, 95th pct {np.quantile(null_sub, 0.95):.4f}; inertia by question: "
                 + ", ".join(f"{it} {by_q[it]:.2f}" for it in ITEMS) + ")", loc="left", fontsize=10)
    fig.subplots_adjust(bottom=0.15)
    fig.text(0.01, 0.05, "★ Q9 meetings valuable   ✚ Q10 first meeting → follow-on   ⬢ Q16 chose the vendor who turned a vision into a path — F frequently, O occasionally (orange), "
             "R rarely, N never (grey)   ○ function □ level △ size/revenue ◇ country/region ▽ contact + own customers ✕ industry (blue; 12 largest contributors labelled)", fontsize=7.8)
    lc.footer(fig, f"{OID} · CM01 correspondence analysis of a stacked table (Greenacre 2017), symmetric map · counts round(share × base) · null: 999 subsamples without "
                   "replacement from the 319, questions treated as independent — descriptive · nothing added across questions (R01) · groups, not people (R07)", y=0.0)
    lc.save(fig, f"{OID}_map.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
