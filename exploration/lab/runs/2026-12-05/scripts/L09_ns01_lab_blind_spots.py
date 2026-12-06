#!/usr/bin/env python3
"""L20261205-09 — NS01 Thread network centrality, overlaid with the lab's own coverage: which questions hold the instrument
together, and which of them has the lab not yet looked at?

Question: the lab exists to show vendors that a fixed vantage point hides things. The lab has a vantage point too. Which
questions are central in the instrument's own design (the thread graph) and how often has the lab — the P6.S10 inventory
run and the three daily runs — focused on each? Central but unexamined threads are the lab's blind spots.
Method: NS01 thread network centrality (Newman 2018): degree and betweenness on the questions-only thread graph published by
Phase 4 (04_analytics_library/outputs/T06/thread_network_questions.graphml; links defined by the instrument), re-computed
here and checked against T06's thread_metrics.csv. Coverage is counted from each run's catalogue (analyses.csv) by a rule
fixed before counting: question numbers named in the combination, the items compared and the question text, with ranges
expanded; the five written questions Q21–Q25 count as one unit (they are always read as one corpus); an output that reads 5
or more units is a SWEEP, fewer is FOCUSED; outputs that read other outputs (pattern syntheses) count for no question.
Written-answer analyses with no question number read Q21–Q25.
Operation: inversion (the lab's own vantage point, examined). Line: design centrality vs lab attention. Cross-run.
Combination: NS01:THREAD-GRAPH (valid.csv). No survey numbers enter this analysis.
Writes outputs/L20261205-09_thread_coverage.csv, outputs/L20261205-09_lab_blind_spots.svg, outputs/L20261205-09_summary.csv.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-09"
INP = "exploration/lab/runs/2026-12-05/inputs/"
SWEEP_AT = 5
SYNTHESES = {"L20261203-10", "L20261204-10", "L20261205-10", "L20261205-09"}
WRITTEN = {"L20261203-07", "L20261204-07"}  # written-answer analyses whose catalogue names no question number


def units(qs):
    """Q21–Q25 are one unit (one corpus of written answers)."""
    return len({q if q < 21 else 21 for q in qs})


def questions_in(text):
    qs = {int(x) for x in re.findall(r"Q(\d+)", text)}
    for a, b in re.findall(r"Q(\d+)\s*(?:–|-|to)\s*Q(\d+)", text):
        qs |= set(range(int(a), int(b) + 1))
    return qs


def first_stem(qm, q):
    """VERBATIM stem of the question: the first item of thread T-Qnn with a stem."""
    r = qm[qm.item_id.str.match(rf"^Q{q}(_|$)") & (qm.stem != "")]
    return r.stem.iloc[0] if len(r) else ""


def main():
    qm = lc.question_map()
    G = nx.read_graphml(lc.ROOT / "04_analytics_library/outputs/T06/thread_network_questions.graphml")
    G = nx.Graph(G)
    deg = dict(G.degree())
    btw = nx.betweenness_centrality(G, normalized=True)
    t06 = lc.rd("04_analytics_library/outputs/T06/thread_metrics.csv")
    t06 = t06[t06.view == "questions"].set_index("thread")
    agree = sum(1 for t in t06.index if t in btw and abs(float(t06.loc[t, "betweenness"]) - btw[t]) < 5e-4 and int(t06.loc[t, "neighbours"]) == deg.get(t, 0))

    cat = pd.concat([lc.rd(INP + "from_2026-12-03/analyses.csv"), lc.rd(INP + "from_2026-12-04/analyses.csv"), lc.rd("exploration/lab/runs/2026-12-05/analyses.csv")])
    cat = cat[cat.status == "run"]
    d08 = lc.rd(INP + "from_2026-12-04/L20261204-08_difference_map.csv")
    reads = {}
    for r in cat.itertuples():
        if r.output_id in SYNTHESES:
            continue
        if r.output_id == "L20261204-08":
            qs = {int(re.match(r"Q(\d+)", i).group(1)) for i in d08["item"]}
        elif r.output_id in WRITTEN:
            qs = set(range(21, 26))
        else:
            qs = questions_in(" ".join([r.combo_id, r.items_compared, r.question]))
        reads[r.output_id] = qs
    # P6.S10 inventory run (06_visualization/inventory/run_log.csv): one question per combination
    for r in lc.rd("06_visualization/inventory/run_log.csv").itertuples():
        reads[f"S10 {r.combo_id}"] = questions_in(r.combo_id)
    rows = []
    for t in sorted(G.nodes(), key=lambda x: (x[2], int(x[3:]))):
        if not t.startswith("T-Q"):
            continue
        q = int(t[3:])
        foc = sorted(o for o, qs in reads.items() if q in qs and units(qs) < SWEEP_AT)
        swp = sorted(o for o, qs in reads.items() if q in qs and units(qs) >= SWEEP_AT)
        rows.append({"thread": t, "question": f"Q{q}", "gate": G.nodes[t].get("gate", ""), "degree": deg[t], "betweenness": round(btw[t], 4),
                     "stem_VERBATIM": first_stem(qm, q), "lab_outputs_focused": len(foc), "lab_outputs_sweep": len(swp),
                     "focused_ids": "; ".join(foc), "sweep_ids": "; ".join(swp)})
    D = pd.DataFrame(rows)
    med_b = D.betweenness.median()
    D["blind_spot"] = (D.lab_outputs_focused == 0)
    D["central_and_unfocused"] = (D.lab_outputs_focused == 0) & ((D.betweenness > med_b) | (D.degree >= D.degree.median()))
    lc.write_csv(D, f"{OID}_thread_coverage.csv")
    lc.write_summary(OID, [
        ["question_threads", len(D), "T-Q01 … T-Q25 in the questions-only thread graph"],
        ["t06_agreement", agree, f"threads whose recomputed degree and betweenness equal T06 (of {len(t06)})"],
        ["lab_outputs_counted", len(reads), "P6.S10 run + three daily runs (pattern syntheses excluded)"],
        ["never_focused", int(D.blind_spot.sum()), "; ".join(D[D.blind_spot].question)],
        ["central_and_unfocused", int(D.central_and_unfocused.sum()), "; ".join(D[D.central_and_unfocused].question)],
        ["most_focused", D.sort_values("lab_outputs_focused", ascending=False).question.iloc[0], f"{int(D.lab_outputs_focused.max())} focused outputs"],
        ["highest_betweenness", D.sort_values("betweenness", ascending=False).question.iloc[0], f"{D.betweenness.max():.4f}"],
        ["highest_betweenness_focused_outputs", int(D.sort_values("betweenness", ascending=False).lab_outputs_focused.iloc[0]), ""],
        ["focused_by_gate", "; ".join(f"{g} {int(v)}" for g, v in D.groupby("gate").lab_outputs_focused.sum().items()), "sum of focused outputs per gate"],
    ])

    # ---- visual: one row per question (instrument order), focused (solid) and sweep (hatched) bars; centrality as text
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.0, 8.4))
    for yi, r in enumerate(D.itertuples()):
        ax.barh(yi, r.lab_outputs_focused, color=lc.C1, edgecolor=lc.INK, lw=0.6)
        ax.barh(yi, r.lab_outputs_sweep, left=r.lab_outputs_focused, color="white", edgecolor=lc.INK, hatch="///", lw=0.6)
        tot = r.lab_outputs_focused + r.lab_outputs_sweep
        ax.text(tot + 0.15, yi, f"{r.lab_outputs_focused} focused · {r.lab_outputs_sweep} sweep" + ("   NEVER FOCUSED" if r.blind_spot else ""),
                va="center", fontsize=7.8, color=lc.C2 if r.blind_spot else lc.MUTED, fontweight="bold" if r.blind_spot else "normal")
        ax.text(-0.25, yi, f"deg {r.degree} · btw {r.betweenness:.3f}", va="center", ha="right", fontsize=7.4,
                color=lc.INK if r.central_and_unfocused else lc.MUTED, fontweight="bold" if r.central_and_unfocused else "normal")
    ax.set_yticks(range(len(D)))
    ax.set_yticklabels([f"{r.question} {r.gate.capitalize() if r.gate != 'crossGate' else 'Cross-gate'}: {lc.short(r.stem_VERBATIM, 40)}" for r in D.itertuples()], fontsize=7.6)
    ax.tick_params(axis="y", pad=118)
    ax.invert_yaxis()
    ax.set_xlim(0, (D.lab_outputs_focused + D.lab_outputs_sweep).max() + 5)
    ax.set_xlabel("Lab outputs reading the question: focused (solid) and sweep (hatched) — P6.S10 run and the three daily runs")
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=lc.C1, edgecolor=lc.INK, label="focused (reads fewer than 5 questions)"),
                       Patch(facecolor="white", hatch="///", edgecolor=lc.INK, label="sweep (part of a whole-instrument scan)")],
              loc="lower right", fontsize=8, frameon=False)
    ax.set_title(f"The lab's own blind spots: {int(D.blind_spot.sum())} questions never had a focused analysis ({', '.join(D[D.blind_spot].question)}); "
                 f"{', '.join(D[D.central_and_unfocused].question) or 'none'} is also central in the design\n(left: degree and betweenness in the instrument's thread graph; bold = central and never focused)",
                 loc="left", fontsize=9.8)
    lc.footer(fig, f"{OID} · NS01 thread network centrality (Newman 2018) on 04_analytics_library/outputs/T06/thread_network_questions.graphml (recomputed; equals T06) · "
              f"coverage counted from each run's analyses.csv by a stated rule (an output reading >= {SWEEP_AT} questions is a sweep; Q21–Q25 count as one written corpus) · no survey numbers")
    lc.save(fig, f"{OID}_lab_blind_spots.svg")
    print(D[["question", "gate", "degree", "betweenness", "lab_outputs_focused", "lab_outputs_sweep", "blind_spot"]].to_string())


if __name__ == "__main__":
    main()
