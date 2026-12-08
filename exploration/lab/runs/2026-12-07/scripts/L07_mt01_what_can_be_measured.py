#!/usr/bin/env python3
"""L20261207-07 — MT01 level-of-measurement classification: at each gate, what does the decision-maker's answer allow a vendor
to do with it — count it, order it, or average it?

Method: MT01 level-of-measurement classification (Stevens 1946). Each asked field's level (nominal, binary, ordinal, numeric,
binned numeric, text) is read from 06_visualization/inventory/data_register.csv; the statistics each level permits follow
Stevens' table (nominal: counts, shares, mode; ordinal: adds median and ranks; interval or ratio: adds mean and standard
deviation). The fields' engine-approved combinations are counted from 06_visualization/inventory/valid.csv.
Inversion operation: a vendor reporting customers as scores and averages (INFERRED vendor habit; lexicon L01 'persona',
L26 'sales effectiveness') set against what the customer's answers, as asked, permit. Translation along the gates.
This is an audit of the instrument, not of decision-makers; it states no finding about them. No respondent is given a role
level or stakeholder type.
Only fields with an MT01 combination in valid.csv are classified: written text has none in the engine, and fields answered by
fewer than 25 people are rejected (R05); both are counted as 'not classified'.
Writes outputs/L20261207-07_levels_by_gate.csv, outputs/L20261207-07_fields.csv, outputs/L20261207-07_levels.svg,
outputs/L20261207-07_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L07_mt01_what_can_be_measured.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-07"
GATES = ["Target (input)", "Baseline", "Access", "Agree", "Vision", "Case"]
LEVELS = ["nominal", "binary", "ordinal", "binned_numeric", "numeric"]
PERMITS = {"nominal": "count, share, mode", "binary": "count, share, interval for a share", "ordinal": "+ median, percentiles, ranks (no mean)",
           "binned_numeric": "+ median class (no exact mean)", "numeric": "+ mean, standard deviation", "text": "coding, then counts of codes"}
STYLE = {"nominal": ("white", "", lc.INK), "binary": (lc.C6, "", lc.INK), "ordinal": (lc.C1, "", "white"), "binned_numeric": ("white", "xx", lc.INK),
         "numeric": (lc.C2, "", "white"), "text": ("white", "....", lc.INK)}


def main():
    d = lc.rd("06_visualization/inventory/data_register.csv")
    v = lc.rd("06_visualization/inventory/valid.csv")
    mt = set(v[v.method_id == "MT01"].fields)
    asked = d[d.role == "asked"]
    excluded = asked[~asked.field.isin(mt)]
    d = asked[asked.field.isin(mt)].copy()
    combos = v.fields.str.split("+").explode().value_counts()
    d["valid_combos"] = d.field.map(combos).fillna(0).astype(int)
    d["mean_permitted"] = d.level == "numeric"
    d["base_i"] = pd.to_numeric(d.base_all, errors="coerce")
    d["mean_usable"] = d.mean_permitted & (d.base_i >= lc.MIN_N)
    d["ds05_valid"] = d.field.map(lambda f: f"DS05:{f}" in set(v.combo_id))
    F = d[["field", "gate", "thread", "answer_format", "level", "base_all", "asked_of", "valid_combos", "mean_permitted", "mean_usable", "ds05_valid"]]
    lc.write_csv(F, f"{OID}_fields.csv")
    rows = []
    for g in GATES:
        s = d[d.gate == g]
        r = {"gate": g, "fields": len(s)}
        for lv in LEVELS:
            r[lv] = int((s.level == lv).sum())
        r["mean_permitted"] = int(s.mean_permitted.sum())
        r["mean_usable_n25"] = int(s.mean_usable.sum())
        r["median_permitted"] = int(s.level.isin(["ordinal", "binned_numeric", "numeric"]).sum())
        rows.append(r)
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_levels_by_gate.csv")
    exp = d[~d.gate.isin(["Target (input)"])]
    lc.write_summary(OID, [
        ["asked_fields", len(d), "asked fields in the data register with an MT01 combination in valid.csv"],
        ["not_classified", len(excluded), f"text fields (no MT01 combination in the engine) {int((excluded.level == 'text').sum())}; below n = 25 (R05) "
         f"{int((excluded.level != 'text').sum())}: " + "; ".join(excluded[excluded.level != "text"].field)],
        ["by_level", "; ".join(f"{lv} {int((d.level == lv).sum())}" for lv in LEVELS), ""],
        ["mean_permitted_fields", int(d.mean_permitted.sum()), "; ".join(d[d.mean_permitted].field)],
        ["mean_usable_fields", int(d.mean_usable.sum()), "; ".join(d[d.mean_usable].field) + " (n >= 25)"],
        ["ds05_valid_combinations", int(d.ds05_valid.sum()), "; ".join(d[d.ds05_valid].field)],
        ["experience_fields", len(exp), "Baseline to Case (screener excluded)"],
        ["experience_ordinal_or_lower", int(exp.level.isin(["nominal", "binary", "ordinal"]).sum()), "permit counting and ordering, not averaging"],
        ["experience_mean_usable", int(exp.mean_usable.sum()), "; ".join(exp[exp.mean_usable].field)],
        ["ordinal_by_gate", "; ".join(f"{r.gate} {r.ordinal}" for r in G.itertuples()), ""],
        ["binary_by_gate", "; ".join(f"{r.gate} {r.binary}" for r in G.itertuples()), ""],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11, 5.2))
    y = np.arange(len(G))
    left = np.zeros(len(G))
    for lv in LEVELS:
        fc, h, tc = STYLE[lv]
        ax.barh(y, G[lv], left=left, color=fc, hatch=h, ec=lc.INK, lw=0.6, height=0.62, label=f"{lv.replace('_', ' ')} — {PERMITS[lv]}")
        for i, (l0, k) in enumerate(zip(left, G[lv])):
            if k >= 2:
                ax.text(l0 + k / 2, i, str(k), ha="center", va="center", fontsize=7.8, color=tc, fontweight="bold")
        left += G[lv].to_numpy()
    for i, r in G.iterrows():
        ax.text(r.fields + 0.5, i, f"mean usable: {r.mean_usable_n25}", va="center", fontsize=7.8)
    ax.set_yticks(y)
    ax.set_yticklabels(G.gate)
    ax.invert_yaxis()
    ax.set_xlim(0, G.fields.max() + 9)
    ax.set_xlabel("asked fields (data register)")
    ax.legend(fontsize=7.4, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False)
    ax.set_title(f"Of {len(exp)} experience fields, {int(exp.mean_usable.sum())} can be averaged: the decision-maker's answers can be counted and ordered, "
                 "not scored", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · MT01 level-of-measurement classification (Stevens 1946) · levels from 06_visualization/inventory/data_register.csv; permitted statistics by "
              "Stevens' table · fields with an MT01 combination in valid.csv (written text and fields below n = 25 are not classified) · 'mean usable' = numeric and n >= 25 (R02, R05) · "
              "an audit of the instrument, not a finding about decision-makers", y=-0.2)
    lc.save(fig, f"{OID}_levels.svg")
    print(G.to_string())


if __name__ == "__main__":
    main()
