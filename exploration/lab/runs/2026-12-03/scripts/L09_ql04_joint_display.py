#!/usr/bin/env python3
"""L20261203-09 — QL04 joint display of survey and written results, one row per concept, four vantages side by side.

Combinations (valid.csv, all valid_with_condition — R12 interpretation only):
    QL04:CODE:behaviour+CODE:lexicon+Q11_3 / Q11_5 / Q13_3__differentiator / Q11_1 / Q11_6 / Q13_7__differentiator / Q19_6__top2
    QL04:CODE:behaviour+Q8_4__topbox / Q8_3__topbox / Q8_5__topbox / Q12_7__top2 / Q18__self_built
Lane: holistic (across sources). Operation: ROTATION — the same concept turned through five vantages: the vendor's word for
it (asymmetry lexicon, VERBATIM vendor term, INFERRED link), valued (structured), received (structured), named when a
relationship goes well (written, best accounts) and named when it goes badly (written, worst accounts).
Concept rows and their item and code links come from committed, INFERRED files: 04_analytics_library/pairs.csv and
05_open_ended/t04_concept_links.csv. Join by concept only, never by respondent (R04). Each vantage has its own panel,
axis and unit; nothing is differenced, ratioed or put on one axis across sources or questions (R01, R08).
Received measures that the engine cannot express as a QL04 field (Q14 option sets for P04, P05) are left blank and
listed as proposal_only in the report.
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L09_ql04_joint_display.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261203-09"
ROWS = ["P01", "P02", "P03", "P04", "P05", "P06", "P07"]
LEX = {"P01": "L11", "P02": "L11", "P03": "L11", "P04": "L14", "P05": "L12", "P06": "L16", "P07": "L20"}  # INFERRED, from t04_concept_links / lexicon
RECEIVED_OVERRIDE = {"P07": "Q18__self_built"}  # the engine's Case measure (definition: 02_data_inventory/variable_dictionary.csv)
NOT_EXPRESSIBLE = {"P04", "P05"}  # received side is a Q14 option set: no QL04 field in the engine


def measure(gp, m):
    """Share for all respondents of a registered measure name."""
    a = gp[gp.cohort == lc.ALL]
    if m.endswith("__topbox"):
        return float(a[(a["item"] == m[:-8]) & (a.o == 4.0)].share_f.sum())
    if m.endswith("__top2") and m.startswith("Q19"):
        return float(a[(a["item"] == m[:-6]) & a.o.isin([1.0, 2.0])].share_f.sum())
    if m.endswith("__top2"):
        return float(a[(a["item"] == m[:-6]) & a.o.isin([3.0, 4.0])].share_f.sum())
    if m.endswith("__differentiator"):
        return float(a[(a["item"] == m[:-16]) & (a.o == 3.0)].share_f.sum())
    if m == "Q18__self_built":
        return float(a[(a["item"] == "Q18") & a.o.isin([4.0, 5.0])].share_f.sum())
    return float(a[a["item"] == m].share_f.iloc[0])


def main():
    gp = lc.gate_profile()
    pairs = lc.rd("04_analytics_library/pairs.csv").set_index("pair_id")
    links = lc.rd("05_open_ended/t04_concept_links.csv").set_index("pair_id")
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv").set_index("entry_id")
    codes = lc.rd("05_open_ended/codes.csv")
    rows = []
    for pid in ROWS:
        cl = links.loc[pid, "codes"].split(";")
        beh = [x for x in cl if x.startswith("B-")]
        best = codes[codes["item"].isin(["Q22", "Q24"]) & codes.code.isin(beh) & (codes.polarity == "+")].answer_id.nunique()
        worst = codes[codes["item"].isin(["Q23", "Q25"]) & codes.code.isin(beh) & (codes.polarity == "-")].answer_id.nunique()
        q21 = codes[(codes["item"] == "Q21") & codes.code.isin(cl)].answer_id.nunique()
        rec_m = RECEIVED_OVERRIDE.get(pid, pairs.loc[pid, "b_measures"])
        rows.append({"concept_id": pid, "concept": pairs.loc[pid, "concept"], "gate": pairs.loc[pid, "gate"],
                     "vendor_term_VERBATIM": lex.loc[LEX[pid], "vendor_term"], "lexicon_entry": LEX[pid],
                     "valued_measure": pairs.loc[pid, "a_measures"], "valued_share_all": round(measure(gp, pairs.loc[pid, "a_measures"]), 4),
                     "received_measure": "" if pid in NOT_EXPRESSIBLE else rec_m,
                     "received_share_all": "" if pid in NOT_EXPRESSIBLE else round(measure(gp, rec_m), 4),
                     "linked_codes": ";".join(cl), "written_best_answers": best, "written_worst_answers": worst, "written_q21_answers": q21,
                     "link_provenance": "INFERRED (pairs.csv; t04_concept_links.csv)"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_joint_display.csv")

    lc.setup_plot()
    fig, axes = plt.subplots(1, 4, figsize=(14, 5.6), sharey=True, gridspec_kw={"width_ratios": [1, 1, 1, 1]})
    y = list(range(len(D)))[::-1]
    lab = [f"{r.concept}\nvendor word: {r.vendor_term_VERBATIM[:38]}" for r in D.itertuples()]
    specs = [("valued_share_all", "VALUED (survey)\n% of all 319", lc.C1, None, 100, "%"),
             ("received_share_all", "RECEIVED (survey)\n% of all 319", lc.C3, "..", 100, "%"),
             ("written_best_answers", "NAMED WHEN IT GOES WELL\nwritten best accounts, answers", lc.C1, "//", None, ""),
             ("written_worst_answers", "NAMED WHEN IT GOES BADLY\nwritten worst accounts, answers", lc.C2, "xx", None, "")]
    for ax, (col, title, colr, hatch, xmax, unit) in zip(axes, specs):
        vals = pd.to_numeric(D[col], errors="coerce")
        for yi, v, r in zip(y, vals, D.itertuples()):
            if pd.isna(v):
                ax.text(0.5 if xmax else 0.5, yi, "not expressible\n(Q14 option set)", va="center", fontsize=7, color=lc.MUTED)
                continue
            ax.barh(yi, v * (100 if unit == "%" else 1), color=colr, hatch=hatch, edgecolor=lc.INK, linewidth=0.5)
            note = " — did most or all of the case themselves" if (col == "received_share_all" and r.concept_id == "P07") else ""
            ax.text(v * (100 if unit == "%" else 1), yi, (f" {v:.0%}" if unit == "%" else f" {int(v)}") + note, va="center", fontsize=8 if not note else 6.5)
        ax.set_title(title, fontsize=8.5, loc="left")
        ax.set_xlim(0, xmax if xmax else max(pd.to_numeric(D[col])) * 1.3)
        ax.tick_params(axis="x", labelsize=7.5)
    axes[0].set_yticks(y, lab, fontsize=7.5)
    rm = D.set_index("concept_id").received_measure
    axes[1].set_xlabel("measure: " + "; ".join(f"{k} {v}" for k, v in rm.items() if v), fontsize=6.5)
    fig.suptitle("One concept, five vantages — each with its own axis and unit (joint display, never one axis)", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · QL04 joint display (Fetters, Curry & Creswell 2013) · data: 04_analytics_library/outputs/T01/gate_profile.csv; 05_open_ended/codes.csv; "
              "concept links INFERRED (04_analytics_library/pairs.csv; 05_open_ended/t04_concept_links.csv); vendor words VERBATIM from 01_instrument_reconstruction/asymmetry_lexicon.csv · "
              "joined by concept only, never by respondent (R04, R08) · survey % and written answer counts are different units and are not compared", y=0.0)
    lc.save(fig, f"{OID}_joint_display.svg")
    print(OID); print(D.drop(columns=["linked_codes", "link_provenance"]).to_string())


if __name__ == "__main__":
    main()
