#!/usr/bin/env python3
"""L20261207-06 — SM01 base and routing audit: at each gate, whom does the study's evidence come from?

Method: SM01 base and routing audit (Groves et al. 2009). Inversion operation: a vendor's funnel hears each later gate only from
the decision-makers it reached at the earlier ones (INFERRED vendor view; lexicon L09 'meeting set; qualified lead', L23
'stalled; closed-lost'); this audit asks whom the study heard at each gate. Translation along the gates, Target → Case.
Data: the structured fields that valid.csv passes for SM01 (asked fields only; derived measures share their item's base),
with their base and asked_of from 06_visualization/inventory/data_register.csv and, from the T01 gate profile, how many of the
58 published groups — and of the 39 groups with n >= 25 in non-overlapping tabulated dimensions (R05) — carry results for them.
Written questions (Q21–Q25) have no SM01 combination in the engine; their response audit is proposal P20261207-03, not run.
No respondent is given a role level or stakeholder type.
Writes outputs/L20261207-06_bases_by_gate.csv, outputs/L20261207-06_fields.csv, outputs/L20261207-06_who_answers.svg,
outputs/L20261207-06_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L06_sm01_who_answers_each_gate.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-06"
GATES = ["Target (input)", "Baseline", "Access", "Agree", "Vision", "Case"]


def main():
    v = lc.rd("06_visualization/inventory/valid.csv")
    sm = set(v[v.method_id == "SM01"].fields)
    d = lc.rd("06_visualization/inventory/data_register.csv")
    d = d[(d.role == "asked") & d.field.isin(sm)].copy()
    d["base_i"] = pd.to_numeric(d.base_all, errors="coerce").astype(int)
    gp, coh = lc.gate_profile(), lc.cohorts()
    usable39 = {c for dd in lc.exclusive_dims() for c in coh.index[coh.dimension_id == dd] if lc.usable(c, coh)}
    with_res = gp[gp.status == "value"].groupby("item").cohort.apply(set)
    d["groups_with_results"] = d.field.map(lambda f: len(with_res.get(f, set())))
    d["usable_groups_with_results"] = d.field.map(lambda f: len(with_res.get(f, set()) & usable39))
    F = d[["field", "gate", "thread", "answer_format", "level", "base_i", "asked_of", "groups_with_results", "usable_groups_with_results"]].rename(columns={"base_i": "base"})
    lc.write_csv(F, f"{OID}_fields.csv")
    rows = []
    for g in GATES:
        s = F[F.gate == g]
        rows.append({"gate": g, "asked_fields": len(s), "asked_of_all_319": int((s.asked_of == "all").sum()), "asked_of_a_subset": int((s.asked_of != "all").sum()),
                     "subset_fields": "; ".join(f"{r.field} ({r.base})" for r in s[s.asked_of != "all"].itertuples()) or "none",
                     "threads": s.thread.nunique(), "base_min": int(s.base.min()), "base_max": int(s.base.max()),
                     "median_groups_with_results": float(s.groups_with_results.median()), "min_usable_groups": int(s.usable_groups_with_results.min()),
                     "max_usable_groups": int(s.usable_groups_with_results.max())})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_bases_by_gate.csv")
    exp = F[F.gate != "Target (input)"]
    lc.write_summary(OID, [
        ["fields_audited", len(F), "asked structured fields with an SM01 combination in valid.csv"],
        ["experience_fields", len(exp), "Baseline to Case"],
        ["experience_asked_of_all_319", int((exp.asked_of == "all").sum()), f"of {len(exp)}"],
        ["experience_bases", f"{int(exp.base.min())}–{int(exp.base.max())}", "every experience field's base"],
        ["subset_fields", "; ".join(f"{r.gate}: {r.subset_fields}" for r in G.itertuples() if r.asked_of_a_subset), "screener splits by function"],
        ["usable_groups_by_gate", "; ".join(f"{r.gate} {r.min_usable_groups}–{r.max_usable_groups}" for r in G.itertuples()), "of 39 groups with n >= 25"],
        ["groups_with_results_median_by_gate", "; ".join(f"{r.gate} {r.median_groups_with_results:g}" for r in G.itertuples()), "of 58 published groups"],
        ["written_questions", "not audited", "no SM01 combination for Q21–Q25 in valid.csv: proposal P20261207-03"],
    ])

    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1, 1], "wspace": 0.45})
    y = np.arange(len(G))
    ax.barh(y, G.asked_of_all_319, color=lc.C1, label="asked of all 319")
    ax.barh(y, G.asked_of_a_subset, left=G.asked_of_all_319, color="white", ec=lc.C1, hatch="////", label="asked of a subset (screener split by function)")
    for i, r in G.iterrows():
        ax.text(r.asked_fields + 0.5, i, f"{r.asked_of_all_319} of {r.asked_fields} · base {r.base_min}" + ("" if r.base_min == r.base_max else f"–{r.base_max}"),
                va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(G.gate)
    ax.invert_yaxis()
    ax.set_xlim(0, G.asked_fields.max() + 14)
    ax.set_xlabel("asked structured fields")
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.45, -0.17), frameon=False)
    ax.set_title("(a) Who was asked: every experience question, all 319", loc="left", fontsize=9.5)
    for i, r in G.iterrows():
        bx.hlines(i, r.min_usable_groups, r.max_usable_groups, color=lc.C2, lw=6)
        bx.plot([r.min_usable_groups, r.max_usable_groups], [i, i], "|", color=lc.INK, ms=12)
        bx.text(max(r.max_usable_groups, 10) + 0.8, i, f"{r.min_usable_groups}" + ("" if r.min_usable_groups == r.max_usable_groups else f"–{r.max_usable_groups}"),
                va="center", fontsize=8)
    bx.set_yticks(y)
    bx.set_yticklabels(G.gate)
    bx.invert_yaxis()
    bx.set_xlim(0, 44)
    bx.axvline(39, color=lc.MUTED, ls=":", lw=0.8)
    bx.text(39, -0.7, "39 usable groups", ha="center", fontsize=7.5, color=lc.MUTED)
    bx.set_xlabel("groups with n >= 25 that carry results for the gate's fields (range across fields)")
    bx.set_title("(b) Whom it can be broken down by: the same groups at every gate", loc="left", fontsize=9.5)
    fig.suptitle("No funnel: the study hears Case from the same 319 decision-makers, and the same groups, as Access", x=0.01, ha="left", fontsize=10.5, y=1.02)
    lc.footer(fig, f"{OID} · SM01 base and routing audit (Groves et al. 2009) · asked structured fields with an SM01 combination in valid.csv; bases and asked_of from "
              "06_visualization/inventory/data_register.csv; groups with results from the T01 gate profile · written questions Q21–Q25 have no SM01 combination: "
              "proposal P20261207-03, not run", y=-0.12)
    lc.save(fig, f"{OID}_who_answers.svg")
    print(G.to_string())


if __name__ == "__main__":
    main()
