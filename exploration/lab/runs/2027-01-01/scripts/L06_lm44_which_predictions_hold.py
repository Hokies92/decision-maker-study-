#!/usr/bin/env python3
"""L20270101-06 — LM44 audit of predictions fixed before results (new method candidate): across the last four runs, which of the lab's own
predictions held — and do predictions that decision-makers are alike hold more easily than predictions that they differ?

Why (holistic; the lab turned on itself): since 2026-12-28 most analyses fix a prediction before results and report it as held / not held /
direction only; the 2026-12-31 run noted that 'across the last four runs the named leads now hold less often than they fail'. A lab that
reads 'no difference' as a finding (PT28, PT62, PT76) should check whether its 'held' predictions lean on tests that cannot fail: a prediction
of sameness 'holds' whenever a test fails to reject, which small groups make easy (see L20261224-04 and L20261231-09: 'no difference' rarely
amounts to equivalence).
Data: the summary files of every earlier run analysis with a prediction verdict (2026-12-28 to 2026-12-31: 26 files, 45 verdict rows),
snapshotted unchanged in inputs/ with source commit and SHA-256 (inputs/inputs_manifest.csv). Today's own predictions are not included.
Design (authored today; the verdict rows were seen while the snapshot was built, so this is an exploratory audit, not a blind test):
  - one unit = one verdict row (value 'held', 'not held' or 'direction only ...'); held = 1, otherwise 0 ('direction only' reported apart);
  - excluded: readings labelled as taken after results (L20261229-09 p_levels_axis2);
  - timing (mechanical): 'day before' when the note names a fixing date earlier than the run, else 'same day';
  - kind (authored per row below, INFERRED): 'sameness' = the prediction says groups, frames or items do not differ / show no structure /
    agree; 'difference' = it says they differ in a stated direction or amount. For sameness, a second flag: 'non-rejection' (held when a test
    fails to reject) or 'threshold or equivalence' (held only when a stated amount of agreement is shown).
  - held share with a Jeffreys 95% interval (Beta(k + ½, n − k + ½); Brown, Cai & DasGupta 2001); Fisher's exact test (two-sided) for kind
    × held and timing × held. Rows share runs, data and authors: the tests describe the lab's record and are not independent replications.
Prediction (fixed today, after seeing the rows — stated): P1 sameness predictions hold more often than difference predictions.
No respondent is given a role level or stakeholder type; this reads the lab's own files, not decision-makers. The study date is not used.
Writes outputs/L20270101-06_predictions.csv, _table.csv, _audit.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L06_lm44_which_predictions_hold.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-06"
EXCLUDE = {("L20261229-09", "p_levels_axis2"): "reading labelled 'after results' in its own note"}
NR, TH = "non-rejection", "threshold or equivalence"
# kind per verdict row (authored today, INFERRED); sameness rows carry the second flag
KIND = {
    ("L20261228-05", "prediction"): ("difference", ""), ("L20261229-01", "p1_door_vs_room"): ("difference", ""),
    ("L20261229-01", "p2_public_sector"): ("difference", ""), ("L20261229-03", "p1_alike"): ("sameness", TH),
    ("L20261229-03", "p2_contact_largest"): ("difference", ""), ("L20261229-04", "prediction_pt04"): ("sameness", NR),
    ("L20261229-05", "p1_alike"): ("sameness", NR), ("L20261229-05", "p2_c_level"): ("difference", ""),
    ("L20261229-06", "p1_assurance_credited_only"): ("difference", ""), ("L20261229-06", "p2_said_only"): ("difference", ""),
    ("L20261229-08", "prediction"): ("sameness", NR), ("L20261229-09", "p_levels"): ("difference", ""), ("L20261229-09", "p_countries"): ("difference", ""),
    ("L20261230-01", "p1_public_sector"): ("difference", ""), ("L20261230-02", "p1_knows_business_all_three"): ("difference", ""),
    ("L20261230-02", "p2_no_coherent_type"): ("sameness", NR), ("L20261230-03", "p1_exclusively_businesses"): ("difference", ""),
    ("L20261230-03", "p2_alike"): ("sameness", NR), ("L20261230-04", "p1_no_two_camps"): ("sameness", TH),
    ("L20261230-04", "p2_access_lowest"): ("difference", ""), ("L20261230-04", "p3_alike"): ("sameness", NR),
    ("L20261230-05", "p1_diagonal_lift"): ("difference", ""), ("L20261230-05", "p2_diagonal_bh"): ("difference", ""),
    ("L20261230-06", "p1_others_doors_unrelated"): ("sameness", NR), ("L20261230-07", "p1_no_trend"): ("sameness", NR),
    ("L20261230-07", "p2_measurement_first"): ("difference", ""), ("L20261230-08", "p1_no_structure"): ("sameness", NR),
    ("L20261230-08", "p2_vendor_vs_inside"): ("difference", ""), ("L20261230-09", "p1_same_first"): ("sameness", TH),
    ("L20261230-09", "p2_median_tau"): ("sameness", TH), ("L20261231-01", "p1_pooled"): ("difference", ""),
    ("L20261231-02", "p1_servqual"): ("difference", ""), ("L20261231-02", "p2_lexicon"): ("difference", ""),
    ("L20261231-03", "p1_superior_lower_levels"): ("difference", ""), ("L20261231-04", "p1_q8"): ("difference", ""),
    ("L20261231-04", "p2_q12"): ("difference", ""), ("L20261231-05", "p1_q5_inside"): ("sameness", TH),
    ("L20261231-05", "p2_mostly_inside"): ("sameness", TH), ("L20261231-06", "p1_worst_sale_first"): ("difference", ""),
    ("L20261231-06", "p2_best_knows_business"): ("difference", ""), ("L20261231-07", "p1_structured_sooner"): ("difference", ""),
    ("L20261231-08", "p1_order_holds"): ("sameness", NR), ("L20261231-08", "p2_weekly_broader"): ("difference", ""),
    ("L20261231-09", "p1_insiders_alike"): ("sameness", TH),
}


def jeffreys(k, n):
    b = lc.beta_post(k, n, 0.5, 0.5)
    return b["lo"], b["hi"]


def main():
    from scipy.stats import fisher_exact
    man = lc.rd("exploration/lab/runs/2027-01-01/inputs/inputs_manifest.csv")
    files = [p for p in man.path if p.endswith("_summary.csv")]
    rows = []
    for p in files:
        run = re.search(r"from_(\d{4}-\d{2}-\d{2})", p).group(1)
        s = lc.rd(p)
        for r in s.itertuples():
            v = r.value.strip().lower()
            if not (v in ("held", "not held") or v.startswith("direction only")):
                continue
            key = (r.output_id, r.metric)
            if key in EXCLUDE:
                rows.append({"run": run, "output_id": r.output_id, "metric": r.metric, "verdict": r.value, "included": False, "exclude_reason": EXCLUDE[key],
                             "timing": "", "kind": "", "sameness_test": "", "held": np.nan, "note": r.note})
                continue
            m = re.search(r"fixed (\d{4}-\d{2}-\d{2})", r.note)
            timing = "day before" if (m and m.group(1) < run) else "same day"
            kind, flag = KIND[key]
            rows.append({"run": run, "output_id": r.output_id, "metric": r.metric, "verdict": r.value, "included": True, "exclude_reason": "",
                         "timing": timing, "kind": kind, "sameness_test": flag, "held": 1 if v == "held" else 0, "note": r.note})
    D = pd.DataFrame(rows).sort_values(["run", "output_id", "metric"]).reset_index(drop=True)
    assert set(KIND) == {(r.output_id, r.metric) for r in D[D.included].itertuples()}
    lc.write_csv(D, f"{OID}_predictions.csv")
    I = D[D.included].copy()
    I["direction_only"] = I.verdict.str.lower().str.startswith("direction only")
    tab = []
    for dim, groups in [("all", [("all", I)]), ("kind", list(I.groupby("kind"))), ("timing", list(I.groupby("timing"))),
                        ("sameness test", list(I[I.kind == "sameness"].groupby("sameness_test"))),
                        ("difference × timing", list(I[I.kind == "difference"].groupby("timing"))), ("run", list(I.groupby("run")))]:
        for g, s in groups:
            k, n = int(s.held.sum()), len(s)
            lo, hi = jeffreys(k, n)
            tab.append({"dimension": dim, "group": g, "n": n, "held": k, "direction_only": int(s.direction_only.sum()), "not_held": n - k - int(s.direction_only.sum()),
                        "held_share": round(k / n, 4), "jeffreys_lo": round(lo, 4), "jeffreys_hi": round(hi, 4)})
    T = pd.DataFrame(tab)
    lc.write_csv(T, f"{OID}_table.csv")

    def fx(col, a, b, sub=I):
        t = [[int(sub[sub[col] == a].held.sum()), int((sub[col] == a).sum() - sub[sub[col] == a].held.sum())],
             [int(sub[sub[col] == b].held.sum()), int((sub[col] == b).sum() - sub[sub[col] == b].held.sum())]]
        o, p = fisher_exact(t)
        return o, p, t
    o_k, p_k, t_k = fx("kind", "sameness", "difference")
    o_t, p_t, t_t = fx("timing", "day before", "same day")
    o_d, p_d, t_d = fx("timing", "day before", "same day", I[I.kind == "difference"])
    t = T.set_index(["dimension", "group"])
    sh, df_ = t.loc[("kind", "sameness")], t.loc[("kind", "difference")]
    p1 = "held" if sh.held_share > df_.held_share and p_k < 0.05 else ("direction only" if sh.held_share > df_.held_share else "not held")
    nr, th = t.loc[("sameness test", NR)], t.loc[("sameness test", TH)]
    lc.write_summary(OID, [
        ["verdicts", f"{len(I)} included of {len(D)}", f"{len(files)} summary files, 2026-12-28 to 2026-12-31; excluded: " + "; ".join(f"{a} {b}" for a, b in EXCLUDE)],
        ["held_all", f"{int(t.loc[('all', 'all'), 'held'])} of {len(I)} ({t.loc[('all', 'all'), 'held_share']:.2f}; Jeffreys {t.loc[('all', 'all'), 'jeffreys_lo']:.2f}–{t.loc[('all', 'all'), 'jeffreys_hi']:.2f})",
         f"direction only {int(I.direction_only.sum())}; not held {len(I) - int(I.held.sum()) - int(I.direction_only.sum())}"],
        ["p1_sameness_holds_more", p1, f"P1 (fixed today, after seeing the rows): sameness {int(sh.held)}/{int(sh.n)} ({sh.held_share:.2f}) vs difference {int(df_.held)}/{int(df_.n)} "
                                       f"({df_.held_share:.2f}); Fisher p {p_k:.4f}, OR {o_k:.2f}"],
        ["sameness_by_test", f"non-rejection {int(nr.held)}/{int(nr.n)} ({nr.held_share:.2f}); threshold or equivalence {int(th.held)}/{int(th.n)} ({th.held_share:.2f})",
         "sameness predictions by how they could hold"],
        ["timing", f"day before {int(t.loc[('timing', 'day before'), 'held'])}/{int(t.loc[('timing', 'day before'), 'n'])} ({t.loc[('timing', 'day before'), 'held_share']:.2f}); "
                   f"same day {int(t.loc[('timing', 'same day'), 'held'])}/{int(t.loc[('timing', 'same day'), 'n'])} ({t.loc[('timing', 'same day'), 'held_share']:.2f})", f"Fisher p {p_t:.4f}"],
        ["difference_by_timing", f"day before {t_d[0][0]}/{sum(t_d[0])}; same day {t_d[1][0]}/{sum(t_d[1])}", f"difference predictions only; Fisher p {p_d:.4f}"],
        ["by_run", "; ".join(f"{g}: {int(r.held)}/{int(r.n)}" for (d, g), r in t.iterrows() if d == "run"), "held per run"],
    ])

    # ---- visual: held share with Jeffreys interval per group; n printed; markers differ by dimension
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    show = T[T.dimension.isin(["all", "kind", "sameness test", "timing", "difference × timing"])].reset_index(drop=True)
    mk = {"all": "D", "kind": "o", "sameness test": "s", "timing": "^", "difference × timing": "v"}
    for j, r in show.iterrows():
        ax.errorbar(r.held_share, j, xerr=[[r.held_share - r.jeffreys_lo], [r.jeffreys_hi - r.held_share]], fmt=mk[r.dimension], color=lc.INK if r.dimension != "kind" else lc.C2,
                    capsize=3, ms=7, mfc="white" if r.dimension in ("timing", "difference × timing") else None)
        ax.text(1.02, j, f"{r.held}/{r.n} held · {r.direction_only} direction only", va="center", fontsize=8)
    ax.set_yticks(range(len(show)))
    ax.set_yticklabels([f"{r.dimension}: {r.group}" if r.dimension != "all" else "all verdicts" for r in show.itertuples()], fontsize=8.5)
    ax.set_ylim(len(show) - 0.5, -0.5)
    ax.set_xlim(0, 1.0)
    ax.axvline(0.5, color=lc.MUTED, lw=0.6, ls=":")
    ax.set_xlabel("share of predictions that held (Jeffreys 95% interval)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    fig.suptitle(f"Which of the lab's predictions hold? Sameness {sh.held_share:.2f} vs difference {df_.held_share:.2f} (Fisher p {p_k:.3f}) — {len(I)} verdicts, four runs",
                 x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM44 prediction audit (new method candidate) · verdict rows of the 2026-12-28 to -31 summary files, snapshotted in inputs/ · kinds authored "
              "(INFERRED) · rows share runs and data: descriptive of the lab's record, not independent replications · about the lab, not about decision-makers", y=0.0)
    lc.save(fig, f"{OID}_audit.svg")


if __name__ == "__main__":
    main()
