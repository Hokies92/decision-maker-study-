#!/usr/bin/env python3
"""L20261229-03 — LM07 size-biased (weighted) distribution, carried from appointments to answers: a vendor learns what customers are like
from the customers it meets, and it meets decision-makers in proportion to the appointments they accept (identity: the calendar's view;
PT19, PT108). If the vendor's picture of its customers were drawn from its meetings rather than from all 319, how far would it move at each
gate — and along which segment key would the move be largest? Inverted: the decision-makers' own picture is the unweighted one.

Method: LM07 (Patil & Rao 1978; Cox 1969; Feld 1991), used again: a unit observed with probability proportional to a size m is seen with
density m·f / E[m]. Here the size is a group's mean appointments a week (Q6, reconstructed counts × the tabulated values 0 … 80); the
meeting-weighted share of an item is Σ n_g m_g p_g / Σ n_g m_g over the groups of one partition, the unweighted share Σ n_g p_g / Σ n_g. The
shift is weighted − unweighted, inside one item (never across items or questions, R01).
Design (stated before results): partitions = the exclusive, tabulated dimensions whose groups all have n >= 25 — function (2), level (4),
employees (3), contact frequency (3), region (2), sells to (5); country, revenue and industry left out because one or more of their groups is
below 25 (R05). Weights with every Q6 answer, and again without the single answer of 80 (named in advance, as on 2026-12-28). Readings
(orientation not needed — shifts are signed): 77 binary readings from Baseline to Case — Q1_1 … Q1_10 (chosen); Q3_1 … Q3_6 and Q4_1 … Q4_4
('Frequently'); Q5 (40% or fewer screened out); Q7_1 … Q7_7 (chosen); Q8_1 … Q8_7, Q9, Q10 ('Frequently'); Q11_1 … Q11_6 (chosen); Q12_1 …
Q12_9 ('Agree' or 'Strongly agree'); Q13_1 … Q13_9 ('Important, and a differentiator'); Q14 (options 4–5); Q15_1 … Q15_6 (chosen); Q16
('Frequently'); Q17 (options 1–2, 'Very easy' or 'Sometimes challenging'); Q18 (options 1–3); Q19_1, Q19_2, Q19_3, Q19_5, Q19_6 ('Very
important'); Q20 ('No purchase limit').
Predictions fixed before results: P1 (PT62, segments answer alike): under every partition but contact frequency, the shift is below two
points on at least nine readings in ten. P2 (PT19, PT10): the largest median absolute shift comes under the contact-frequency partition.
Limits: the model carries only the part of the size bias that runs between groups; how appointments go with answers inside a group is not in
the group tables (R04), so the true shift could be larger or smaller. Groups, not people (R07). No respondent is given a role level or
stakeholder type. The study date is not used.
Writes outputs/L20261229-03_shifts.csv, _weights.csv, _calendar.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L03_lm07_the_customer_the_calendar_shows.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261229-03"
PARTS = ["D-FUNCTION", "D-LEVEL", "D-EMPLOYEES", "D-CONTACTFREQ", "D-REGION", "D-SELLSTO"]


def readings():
    R = []
    R += [(f"Q1_{i}", "Baseline", None, "chosen") for i in range(1, 11)]
    R += [(f"Q3_{i}", "Access", [4], "Frequently") for i in range(1, 7)] + [(f"Q4_{i}", "Access", [4], "Frequently") for i in range(1, 5)]
    R += [("Q5", "Access", [1, 2], "40% or fewer screened out")] + [(f"Q7_{i}", "Access", None, "chosen") for i in range(1, 8)]
    R += [(f"Q8_{i}", "Agree", [4], "Frequently") for i in range(1, 8)] + [("Q9", "Agree", [4], "Frequently"), ("Q10", "Agree", [4], "Frequently")]
    R += [(f"Q11_{i}", "Agree", None, "chosen") for i in range(1, 7)] + [(f"Q13_{i}", "Agree", [3], "Important, and a differentiator") for i in range(1, 10)]
    R += [(f"Q12_{i}", "Vision", [3, 4], "Agree or strongly agree") for i in range(1, 10)] + [("Q14", "Vision", [4, 5], "options 4–5"), ("Q16", "Vision", [4], "Frequently")]
    R += [(f"Q19_{i}", "Vision", [1], "Very important") for i in (1, 2, 3, 5, 6)]
    R += [(f"Q15_{i}", "Case", None, "chosen") for i in range(1, 7)] + [("Q17", "Case", [1, 2], "options 1–2"), ("Q18", "Case", [1, 2, 3], "options 1–3"),
                                                                         ("Q20_PurchaseLimit", "Case", [1], "No purchase limit")]
    return R


def combo(it, opts):
    if it == "Q20_PurchaseLimit":
        return "DS01:Q20_PurchaseLimit"
    return f"DS02:{it}" if opts is None else f"DS03:{it}"


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    q6 = gp[(gp["item"] == "Q6")].dropna(subset=["o"])
    W = []
    for d in PARTS:
        gs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d]
        assert all(lc.usable(c, coh) for c in gs), d
        for c in gs:
            q = q6[q6.cohort == c].sort_values("o")
            n = lc.base_n(gp, "Q6", c)
            k = np.array([int(round(s * n)) for s in q.share_f])
            v = np.array([float(x) for x in q.option_label])
            m_all = float((k * v).sum() / k.sum())
            k80 = k.copy()
            k80[v == 80] = 0
            m_no80 = float((k80 * v).sum() / k80.sum())
            W.append({"dimension": d, "cohort": c, "label": coh.loc[c, "label"], "n": int(coh.loc[c, "n_i"]), "q6_answers": int(k.sum()),
                      "mean_appts": round(m_all, 4), "mean_appts_without_80": round(m_no80, 4), "holds_the_80": bool(k[v == 80].sum() > 0), "combo_id": "DS05:Q6"})
    Wt = pd.DataFrame(W)
    lc.write_csv(Wt, f"{OID}_weights.csv")
    rows = []
    for it, gate, opts, cut in readings():
        cid = combo(it, opts)
        if cid not in valid:
            cid = f"BY01:{it}"
        assert cid in valid, (it, cid)
        for d in PARTS:
            w = Wt[Wt.dimension == d]
            p = np.array([lc.sel_share(gp, it, c) if opts is None else lc.top_share(gp, it, c, opts) for c in w.cohort])
            n = w.n.values.astype(float)
            un = float((n * p).sum() / n.sum())
            for tag, m in (("all", w.mean_appts.values), ("without_80", w.mean_appts_without_80.values)):
                wt = float((n * m * p).sum() / (n * m).sum())
                rows.append({"item": it, "gate": gate, "cut": cut, "dimension": d, "weights": tag, "unweighted": round(un, 4), "meeting_weighted": round(wt, 4),
                             "shift": round(wt - un, 4), "combo_id": cid + "; DS05:Q6"})
    S = pd.DataFrame(rows)
    S["abs_shift"] = S["shift"].abs()
    lc.write_csv(S, f"{OID}_shifts.csv")
    A = S[S.weights == "all"]
    by = A.groupby("dimension").agg(median_abs=("abs_shift", "median"), max_abs=("abs_shift", "max"), under2=("abs_shift", lambda s: float((s < 0.02).mean())),
                                    over5=("abs_shift", lambda s: int((s >= 0.05).sum()))).reindex(PARTS)
    top = A.sort_values(["abs_shift", "item"], ascending=[False, True]).head(6)
    p1 = all(by.loc[d, "under2"] >= 0.9 for d in PARTS if d != "D-CONTACTFREQ")
    p2 = by.median_abs.idxmax() == "D-CONTACTFREQ"
    B = S[S.weights == "without_80"].groupby("dimension").abs_shift.median().reindex(PARTS)
    gate_cf = A[A.dimension == "D-CONTACTFREQ"].groupby("gate").abs_shift.median()
    cf = A[A.dimension == "D-CONTACTFREQ"].sort_values(["shift", "item"])
    lc.write_summary(OID, [
        ["readings", f"{A['item'].nunique()} readings × {len(PARTS)} partitions", "binary readings Baseline → Case; weights = group mean appointments a week (Q6)"],
        ["weights", "; ".join(f"{lc.DIM_TAG.get(r.dimension, r.dimension)} {r.label} {r.mean_appts:.2f}" for r in Wt.itertuples()), "mean appointments accepted a week, per group (all answers)"],
        ["by_partition", "; ".join(f"{lc.DIM_TAG.get(d, d)}: median {by.loc[d, 'median_abs'] * 100:.1f} pts, max {by.loc[d, 'max_abs'] * 100:.1f}, under 2 pts {by.loc[d, 'under2']:.2f}, 5+ pts {int(by.loc[d, 'over5'])}" for d in PARTS),
         "absolute shift of the meeting-weighted share from the unweighted, per partition (points)"],
        ["p1_alike", "held" if p1 else "not held", "P1: every partition but contact frequency moves fewer than one reading in ten by 2 points or more"],
        ["p2_contact_largest", "held" if p2 else "not held", f"P2: largest median shift under contact frequency (largest: {lc.DIM_TAG.get(by.median_abs.idxmax())})"],
        ["largest", "; ".join(f"{r.item} ({r.gate}, {lc.DIM_TAG.get(r.dimension)}) {r.unweighted:.3f} → {r.meeting_weighted:.3f} ({r.shift * 100:+.1f} pts)" for r in top.itertuples()), "largest absolute shifts, all answers"],
        ["contact_up", "; ".join(f"{r.item} {r.shift * 100:+.1f}" for r in cf.tail(5).iloc[::-1].itertuples()), "contact-frequency partition: readings the calendar shows more of (points)"],
        ["contact_down", "; ".join(f"{r.item} {r.shift * 100:+.1f}" for r in cf.head(5).itertuples()), "contact-frequency partition: readings the calendar shows less of (points)"],
        ["contact_by_gate", "; ".join(f"{g} {gate_cf.get(g, float('nan')) * 100:.1f}" for g in ["Baseline", "Access", "Agree", "Vision", "Case"]), "contact-frequency partition: median absolute shift by gate (points)"],
        ["without_80", "; ".join(f"{lc.DIM_TAG.get(d, d)} {B.loc[d] * 100:.1f}" for d in PARTS), "median absolute shift with the single answer of 80 left out (points; named in advance)"],
    ])

    # ---- visual: strip of shifts per partition (rows), grouped by gate (marker), with the largest labelled
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13.5, 6.8))
    gm = {"Baseline": "o", "Access": "s", "Agree": "D", "Vision": "^", "Case": "v"}
    gc = {"Baseline": lc.C6, "Access": lc.C2, "Agree": lc.C1, "Vision": lc.C3, "Case": lc.C4}
    for y, d in enumerate(PARTS):
        x = A[A.dimension == d]
        for k, (g, sub) in enumerate(x.groupby("gate", sort=False)):
            jit = (np.arange(len(sub)) % 5 - 2) * 0.05 + (list(gm).index(g) - 2) * 0.11
            ax.scatter(sub["shift"] * 100, y + jit, marker=gm[g], s=26, facecolor="white", edgecolor=gc[g], lw=1.1, zorder=3)
        ax.text(A["shift"].max() * 100 + 0.6, y, f"median |shift| {by.loc[d, 'median_abs'] * 100:.1f} pts · under 2 pts {by.loc[d, 'under2']:.0%}", va="center", fontsize=8)
        big = x.sort_values("abs_shift", ascending=False).head(2)
        for r in big.itertuples():
            ax.annotate(f"{r.item}", (r.shift * 100, y), xytext=(0, 13), textcoords="offset points", ha="center", fontsize=6.8, color=lc.MUTED)
    ax.axvline(0, color=lc.INK, lw=0.8)
    for v in (-2, 2):
        ax.axvline(v, color=lc.MUTED, lw=0.6, ls=":")
    ax.set_yticks(range(len(PARTS)))
    ax.set_yticklabels([f"{lc.DIM_TAG.get(d, d)} ({(Wt.dimension == d).sum()} groups)" for d in PARTS])
    ax.set_ylim(len(PARTS) - 0.4, -0.6)
    ax.set_xlim(A["shift"].min() * 100 - 1, A["shift"].max() * 100 + 12)
    ax.set_xlabel("meeting-weighted share minus unweighted share (points); dotted lines at ±2")
    ax.legend(handles=[plt.Line2D([], [], marker=gm[g], ls="", markerfacecolor="white", markeredgecolor=gc[g], label=g) for g in gm], fontsize=8, frameon=False, ncol=5,
              loc="lower center", bbox_to_anchor=(0.4, -0.25))
    ax.set_title("The customer the calendar shows: if a vendor's picture came from the meetings it gets, how far would each answer move?", loc="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    lc.footer(fig, f"{OID} · LM07 size-biased distribution (Patil & Rao 1978; Feld 1991): groups weighted by n × mean appointments a week (Q6) · between-group part only — within-group "
              "association unknown (R04) · partitions with every group n >= 25 · shifts inside one item (R01) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_calendar.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
