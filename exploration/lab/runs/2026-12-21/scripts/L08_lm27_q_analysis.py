#!/usr/bin/env python3
"""L20261221-08 — Q-analysis (new method candidate LM27) of the lab's readings about decision-makers as a simplicial complex over the
survey's questions: at what depth do the readings hold together, which questions form the backbone that joins them, and which readings
stand apart (eccentric) — read along the gates.

Question (holistic, topology; cross-run). The lab's 77 readings rest on evidence cells, each tied to the questions it reads. A vendor's view
treats each finding as its own fact. Atkin's Q-analysis asks the topological question instead: two readings are q-near when they share
q + 1 questions; chains of q-near readings form q-connected components. If the readings form one complex at depth 1 or 2, decision-makers'
experience is one structure seen from many sides; if they fall apart into islands, the lab holds separate observations. And the conjugate:
which questions carry the most readings, and at which gates.

Method (new candidate LM27; Atkin 1974; Atkin 1977; Freeman 1980; Johnson 1983): the incidence relation λ ⊂ readings × questions, a reading
holding a question when at least one of its SUPPORTS or ROBUSTNESS cells in the LM04 meta-matrix through 2026-12-20 (inputs/from_2026-12-20/,
read unchanged; today's cells not included) rests on that question. Rules fixed before results: columns are Q1–Q20 and the screeners S1–S12
one by one, and the written answers Q21–Q25 as one block 'W' (cells naming any of Q21–Q25); cells naming a range of more than three questions
(IN02 or network cells over 'Q2–Q20' and the like), the 'please specify' text, and the lab's evidence are left out (they would join every
reading to every question by construction). Tightened after a first run (stated in the report): a cell that lists more than three questions
one by one (e.g. a trend over 70 measures in 11 questions) is left out for the same reason — the first run, which kept them, made a few
broad readings contain nearly every other reading, so every eccentricity was zero by construction. Readings left out: the withdrawn PT06 and the readings about the lab's own evidence (PT34, PT41,
PT47, PT59, PT63, PT72). Each reading is a simplex of dimension |questions| − 1. Q-vector: for q = 0 … max, the number of q-connected
components among readings of dimension >= q. Eccentricity (Atkin 1974): ecc = (q̂ − q̌) / (q̌ + 1), q̂ the reading's dimension, q̌ the most it
shares with any one other reading less one ('isolated' when it shares nothing). Conjugate complex: questions as simplices of readings.
Null (fixed before results): 999 seeded curveball randomisations of the incidence keeping every reading's and every question's count
(Strona et al. 2014; lab_common.curveball); the observed number of 1- and 2-connected components and the size of the largest 1-component
against the null (one-sided: fewer components than chance = more joined). The roles of the cells were authored by the lab (INFERRED); the
result describes the lab's evidence about decision-makers, not decision-makers. No respondent is given a role level or stakeholder type.
Writes outputs/L20261221-08_incidence.csv, _qvector.csv, _readings.csv, _questions.csv, _qanalysis.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L08_lm27_q_analysis.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-08"
META = "exploration/lab/runs/2026-12-21/inputs/from_2026-12-20/L20261220-10_meta_matrix.csv"
PATS = "exploration/lab/runs/2026-12-21/inputs/from_2026-12-20/patterns.csv"
LAB_SELF = {"PT34", "PT41", "PT47", "PT59", "PT63", "PT72"}
MAX_Q = 3  # a cell naming more than three questions (as a range or as a list) is left out — see the report: tightened after a first run
DRAWS = 999
SEED = 20261221
GATE_ORDER = ["Target", "Baseline", "Access", "Agree", "Vision", "Case", "Written"]


def columns_of(token):
    """Map one 'questions' token of a cell to incidence columns (rule fixed before results). Returns (columns, excluded_reason)."""
    t = token.strip()
    if re.fullmatch(r"[QS]\d+", t):
        n = int(t[1:])
        if t[0] == "Q" and 21 <= n <= 25:
            return ["W"], ""
        return [t], ""
    nums = [int(x) for x in re.findall(r"Q(\d+)", t)]
    if nums and all(21 <= n <= 25 for n in nums) and "_" not in t:
        return ["W"], ""
    m = re.fullmatch(r"Q(\d+)–Q(\d+)", t)
    if m and int(m.group(2)) <= 20 and int(m.group(2)) - int(m.group(1)) < 3:
        return [f"Q{k}" for k in range(int(m.group(1)), int(m.group(2)) + 1)], ""
    return [], "range of more than three questions, 'please specify' text or lab evidence"


def components(sets, q, keep):
    """q-connected components among the simplices in keep (indices): union–find over pairs sharing >= q + 1 vertices."""
    parent = {i: i for i in keep}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a in range(len(keep)):
        for b in range(a + 1, len(keep)):
            i, j = keep[a], keep[b]
            if len(sets[i] & sets[j]) >= q + 1:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[max(ri, rj)] = min(ri, rj)
    comp = {}
    for i in keep:
        comp.setdefault(find(i), []).append(i)
    return sorted(comp.values(), key=lambda c: (-len(c), c[0]))


def qvector(sets):
    top = max(len(s) for s in sets) - 1
    out = []
    for q in range(top + 1):
        keep = [i for i, s in enumerate(sets) if len(s) - 1 >= q]
        comps = components(sets, q, keep)
        out.append((q, len(keep), len(comps), max(len(c) for c in comps) if comps else 0, comps))
    return out


def main():
    M = lc.rd(META)
    P = lc.rd(PATS).set_index("pattern_id")
    dr = lc.rd("06_visualization/inventory/data_register.csv")
    gate_of_thread = {}
    for r in dr.itertuples():
        if re.fullmatch(r"T-[QS]\d+", r.thread):
            k = ("Q" if r.thread.startswith("T-Q") else "S") + str(int(r.thread[3:]))
            gate_of_thread.setdefault(k, r.gate.split(" (")[0].title())
    E = M[M.role.isin(["SUPPORTS", "ROBUSTNESS"]) & ~M.pattern_id.isin(LAB_SELF | {"PT06"})].copy()
    inc, excl = {}, []
    broad = 0
    for r in E.itertuples():
        cell_cols, cell_excl = [], []
        for t in r.questions.split(";"):
            cols, why = columns_of(t)
            if why:
                cell_excl.append((r.pattern_id, r.output_id, t.strip()))
            cell_cols += cols
        excl += cell_excl
        if len(set(cell_cols)) > MAX_Q:
            broad += 1
            continue
        for c in cell_cols:
            inc.setdefault(r.pattern_id, set()).add(c)
    readings = sorted(inc, key=lambda p: int(p[2:]))
    allcols = sorted({c for s in inc.values() for c in s}, key=lambda c: (GATE_ORDER.index("Written") if c == "W" else GATE_ORDER.index(gate_of_thread.get(c, "Target")),
                                                                       c[0] != "S", int(c[1:]) if c != "W" else 99))
    gate = {c: ("Written" if c == "W" else gate_of_thread.get(c, "Target")) for c in allcols}
    sets = [inc[p] for p in readings]
    A = np.array([[c in inc[p] for c in allcols] for p in readings], dtype=int)
    I = pd.DataFrame(A, index=readings, columns=allcols)
    I.insert(0, "statement_INFERRED", [P.loc[p, "statement_INFERRED"] if p in P.index else "" for p in readings])
    I.insert(1, "status", [P.loc[p, "status"] if p in P.index else "" for p in readings])
    I = I.reset_index().rename(columns={"index": "pattern_id"})
    lc.write_csv(I, f"{OID}_incidence.csv")

    QV = qvector(sets)
    # null: curveball on the incidence (rows = readings), keeping row and column sums
    col_ix = {c: k for k, c in enumerate(allcols)}
    rows_ix = [set(col_ix[c] for c in s) for s in sets]
    rng = np.random.default_rng(SEED)
    null = {1: [], 2: [], "big1": []}
    for _ in range(DRAWS):
        rr = lc.curveball(rows_ix, rng, swaps=5 * len(rows_ix))
        qv = qvector(rr)
        for q in (1, 2):
            null[q].append(qv[q][2] if q < len(qv) else 0)
        null["big1"].append(qv[1][3] if len(qv) > 1 else 0)
    qrows = []
    for q, nk, nc, big, comps in QV:
        r = {"q": q, "readings_dim_ge_q": nk, "components": nc, "largest_component": big,
             "components_list": " | ".join(",".join(readings[i] for i in c) for c in comps[:8]) + (" | …" if len(comps) > 8 else "")}
        if q in (1, 2):
            arr = np.array(null[q])
            r.update({"null_mean": round(float(arr.mean()), 2), "null_p2_5": float(np.quantile(arr, 0.025)), "null_p97_5": float(np.quantile(arr, 0.975)),
                      "p_fewer_than_null": round((1 + int((arr <= nc).sum())) / (DRAWS + 1), 4)})
        if q == 1:
            arr = np.array(null["big1"])
            r.update({"largest_null_mean": round(float(arr.mean()), 2), "largest_null_p97_5": float(np.quantile(arr, 0.975)),
                      "p_largest_above_null": round((1 + int((arr >= big).sum())) / (DRAWS + 1), 4)})
        qrows.append(r)
    QD = pd.DataFrame(qrows)
    lc.write_csv(QD, f"{OID}_qvector.csv")

    # eccentricity and component membership at q = 1
    comp1 = {readings[i]: k + 1 for k, c in enumerate(QV[1][4]) for i in c} if len(QV) > 1 else {}
    rrows = []
    for i, p in enumerate(readings):
        qhat = len(sets[i]) - 1
        shared = [len(sets[i] & sets[j]) - 1 for j in range(len(sets)) if j != i]
        qchk = max(shared) if shared else -1
        partner = [readings[j] for j in range(len(sets)) if j != i and len(sets[i] & sets[j]) - 1 == qchk] if qchk >= 0 else []
        ecc = (qhat - qchk) / (qchk + 1) if qchk >= 0 else float("inf")
        gates = sorted({gate[c] for c in sets[i]}, key=GATE_ORDER.index)
        rrows.append({"pattern_id": p, "status": P.loc[p, "status"] if p in P.index else "", "questions": "; ".join(c for c in allcols if c in sets[i]),
                      "dimension_q_hat": qhat, "bottleneck_q_check": qchk, "eccentricity": round(ecc, 4) if ecc != float("inf") else "isolated",
                      "nearest_readings": "; ".join(partner[:6]), "gates": "; ".join(gates), "gate_span": len(gates),
                      "component_q1": comp1.get(p, "")})
    RD = pd.DataFrame(rrows)
    lc.write_csv(RD, f"{OID}_readings.csv")
    # conjugate: questions as simplices of readings
    crow = []
    for k, c in enumerate(allcols):
        holders = [readings[i] for i in range(len(readings)) if c in sets[i]]
        crow.append({"question": c, "gate": gate[c], "readings": len(holders), "dimension": len(holders) - 1, "holders": "; ".join(holders)})
    CD = pd.DataFrame(crow)
    pair = []
    for a in range(len(allcols)):
        for b in range(a + 1, len(allcols)):
            s = int((A[:, a] & A[:, b]).sum())
            pair.append((s, allcols[a], allcols[b]))
    pair.sort(key=lambda x: (-x[0], x[1], x[2]))
    CD["top_partner"] = [max(((int((A[:, k] & A[:, j]).sum()), allcols[j]) for j in range(len(allcols)) if j != k), key=lambda x: (x[0], x[1]))[1] for k in range(len(allcols))]
    lc.write_csv(CD, f"{OID}_questions.csv")
    q1 = QD[QD.q == 1].iloc[0]
    q2 = QD[QD.q == 2].iloc[0]
    ecc_num = RD[RD.eccentricity != "isolated"].copy()
    ecc_num["e"] = ecc_num.eccentricity.astype(float)
    em = RD[RD.status == "emerging"]
    lc.write_summary(OID, [
        ["complex", f"{len(readings)} readings × {len(allcols)} questions", f"incidences {int(A.sum())}; cells read {len(E)}; cells left out as naming more than {MAX_Q} questions {broad}; tokens left out {len(excl)} (broad ranges, 'please specify', lab evidence)"],
        ["q_vector", "; ".join(f"q{r.q}: {r.components}" for r in QD.itertuples()), "q-connected components among readings of dimension >= q (Atkin's Q-vector)"],
        ["q1", f"{q1.components} components; largest {q1.largest_component} of {q1.readings_dim_ge_q}",
         f"null components mean {q1.null_mean:.2f} (95%: {q1.null_p2_5:.0f}–{q1.null_p97_5:.0f}); p fewer {q1.p_fewer_than_null:.4f}; largest null mean {q1.largest_null_mean:.1f} (97.5th pct {q1.largest_null_p97_5:.0f}); p {q1.p_largest_above_null:.4f}"],
        ["q2", f"{q2.components} components; largest {q2.largest_component} of {q2.readings_dim_ge_q}",
         f"null components mean {q2.null_mean:.2f} (95%: {q2.null_p2_5:.0f}–{q2.null_p97_5:.0f}); p fewer {q2.p_fewer_than_null:.4f}"],
        ["top_dimension", int(RD.dimension_q_hat.max()), "; ".join(f"{r.pattern_id} ({r.dimension_q_hat})" for r in RD.sort_values(['dimension_q_hat', 'pattern_id'], ascending=[False, True]).head(5).itertuples())],
        ["backbone_questions", "; ".join(f"{r.question} ({r.gate}) {r.readings}" for r in CD.sort_values(['readings', 'question'], ascending=[False, True]).head(6).itertuples()), "questions held by the most readings"],
        ["backbone_pairs", "; ".join(f"{a}–{b} {s}" for s, a, b in pair[:6]), "question pairs held together by the most readings"],
        ["readings_by_gate", "; ".join(f"{g} {int((CD.gate == g).sum())} q / {int(CD[CD.gate == g].readings.sum())} incidences" for g in GATE_ORDER if (CD.gate == g).any()), "questions and incidences per gate"],
        ["isolated", int((RD.eccentricity == "isolated").sum()), "; ".join(RD[RD.eccentricity == "isolated"].pattern_id) or "none"],
        ["most_eccentric", "; ".join(f"{r.pattern_id} {r.e:.2f}" for r in ecc_num.sort_values(['e', 'pattern_id'], ascending=[False, True]).head(6).itertuples()), "(q̂ − q̌)/(q̌ + 1): stands apart from every other reading"],
        ["emerging_span", "; ".join(f"{r.pattern_id} {r.gate_span}" for r in em.itertuples()), "gates spanned by each emerging reading's questions"],
        ["written_holders", int(CD[CD.question == "W"].readings.iloc[0]) if (CD.question == "W").any() else 0, "readings holding the written block W"],
    ])

    # ---- visual: left, incidence (readings × questions, questions in gate order, glyph per incidence); right, Q-vector against the null
    lc.setup_plot()
    order = RD.assign(c=RD.component_q1.replace("", 999).astype(int)).sort_values(["c", "dimension_q_hat", "pattern_id"], ascending=[True, False, True])
    fig = plt.figure(figsize=(17, 18))
    gs = fig.add_gridspec(1, 2, width_ratios=[2.6, 1], wspace=0.22)
    ax, bx = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    gfill = {"Target": "#bdbdbd", "Baseline": "#969696", "Access": lc.C2, "Agree": lc.C5, "Vision": lc.C1, "Case": lc.C3, "Written": lc.C4}
    gl = {"Target": "T", "Baseline": "B", "Access": "A", "Agree": "G", "Vision": "V", "Case": "C", "Written": "W"}
    for yi, r in enumerate(order.itertuples()):
        for xi, c in enumerate(allcols):
            if c in inc[r.pattern_id]:
                ax.add_patch(plt.Rectangle((xi - 0.42, yi - 0.42), 0.84, 0.84, color=gfill[gate[c]], ec=lc.INK, lw=0.3))
                ax.text(xi, yi, gl[gate[c]], ha="center", va="center", fontsize=5.6, color="white" if gate[c] in ("Access", "Vision", "Case", "Written") else lc.INK)
        ax.text(len(allcols) - 0.2, yi, f"c{r.component_q1}" if r.component_q1 != "" else "—", va="center", fontsize=6.6, color=lc.MUTED)
    ax.set_xticks(range(len(allcols)))
    ax.set_xticklabels([f"{c} ({gl[gate[c]]})" for c in allcols], rotation=90, fontsize=7.4)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{r.pattern_id} {'●' if r.status == 'emerging' else '○'} {lc.short(P.loc[r.pattern_id, 'statement_INFERRED'], 46)}" for r in order.itertuples()], fontsize=6.6)
    ax.set_xlim(-0.6, len(allcols) + 0.6)
    ax.set_ylim(len(order) - 0.5, -0.6)
    for xi in range(len(allcols)):
        ax.axvline(xi, color=lc.GRID, lw=0.25, zorder=0)
    ax.set_title("Readings × questions (gate letter in every cell); right margin: 1-connected component\n● emerging  ○ candidate", loc="left", fontsize=9.5, pad=50)
    x = QD.q.values
    bx.plot(x, QD.components, marker="o", color=lc.C1, mec=lc.INK, lw=1.6, label="components (observed)")
    for q in (1, 2):
        r = QD[QD.q == q].iloc[0]
        bx.plot([q, q], [r.null_p2_5, r.null_p97_5], color=lc.C2, lw=7, alpha=0.4, solid_capstyle="butt")
        bx.text(q + 0.12, r.null_p97_5, f"null 95%\n{r.null_p2_5:.0f}–{r.null_p97_5:.0f}", fontsize=7.2, color=lc.INK, va="center")
    for xi, v, nk in zip(x, QD.components, QD.readings_dim_ge_q):
        bx.text(xi, v + 0.35, str(v), ha="center", fontsize=8, fontweight="bold")
        bx.text(xi, -0.9, str(nk), ha="center", fontsize=7, color=lc.MUTED)
    bx.text(-0.6, -1.6, "grey: readings with dimension >= q", fontsize=7, color=lc.MUTED)
    bx.set_ylim(-2.0, max(QD.components.max(), QD.null_p97_5.max()) + 2)
    bx.set_xlabel("q (readings joined when they share at least q + 1 questions)")
    bx.set_ylabel("count")
    bx.set_xticks(x)
    bx.grid(axis="y", color=lc.GRID, lw=0.5)
    bx.legend(fontsize=7.6, frameon=False, loc="upper right")
    bx.set_title("Atkin's Q-vector: how many separate\nclusters of readings at each depth\n(orange band: fixed-margins null, q = 1, 2)", loc="left", fontsize=9.5)
    lc.footer(fig, f"{OID} · LM27 Q-analysis (Atkin 1974; Freeman 1980), new method candidate · incidence from the SUPPORTS and ROBUSTNESS cells of the LM04 meta-matrix through 2026-12-20 "
                   f"(roles authored by the lab, INFERRED) · null: {DRAWS} curveball draws keeping every reading's and question's count (Strona et al. 2014) · gate letters, not colour alone · "
                   "a reading about the lab's evidence about decision-makers", y=0.03)
    lc.save(fig, f"{OID}_qanalysis.svg")
    print(QD.drop(columns=["components_list"]).to_string())
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
