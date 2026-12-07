#!/usr/bin/env python3
"""L20261206-01 — DS01 Distribution of answer shares: after the first meeting, how often do decision-makers accept the next
one — and does the level the lab found least seen (vice presidents, PT13) also give fewest follow-on meetings?

Question: a vendor's funnel treats the first meeting as a discovery call that leads to the next step (lexicon L10, vendor terms
'discovery call; first call', INFERRED). How often do decision-makers say they accept a follow-on meeting, and is the answer
the same across role levels and between IT and business decision-makers?
Method: DS01 distribution of answer shares (Agresti 2013): every option of Q10 ('Only thinking about your initial meeting with
a vendor sales person, in general how often do you accept follow-on meetings?') in all respondents and in the groups of two
non-overlapping lines (level — combined; function). Q9 ('How often would you say that your meetings with sales people are
valuable and live up to your expectations of the meeting?') is shown beside it for all respondents only, on its own row:
same scale, different question — side by side, never subtracted (R01). No test is run here: the 2026-12-04 difference map
(L20261204-08, snapshotted in inputs/) already tested Q10 on every non-overlapping line; its result is read and printed.
Operation: translation (first meeting -> next meeting, inside Agree); rotation (role level; function).
Combinations: DS01:Q10, DS01:Q9, IS01:Q10 (one Wilson interval, all respondents) (valid.csv). Every group n >= 42 (R05).
Writes outputs/L20261206-01_q10_distribution.csv, outputs/L20261206-01_q10_follow_on.svg, outputs/L20261206-01_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-01"
GROUPS = [lc.ALL, "C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER", "C-FUNCTION-ITDM", "C-FUNCTION-BDM"]
DIFFMAP = "exploration/lab/runs/2026-12-06/inputs/from_2026-12-04/L20261204-08_difference_map.csv"
OPTS = [1, 2, 3, 4]


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    rows = []
    for item, groups in [("Q10", GROUPS), ("Q9", [lc.ALL])]:
        for cid in groups:
            n = int(coh.loc[cid, "n_i"])
            q = gp[(gp["item"] == item) & (gp.cohort == cid)].dropna(subset=["o"]).sort_values("o")
            for r in q.itertuples():
                rows.append({"item": item, "stem_VERBATIM": lc.stem(item), "cohort": cid, "group": lc.label(cid, coh), "n": n,
                             "option": int(r.o), "option_label_VERBATIM": r.option_label, "share": round(r.share_f, 4),
                             "count_reconstructed": int(round(r.share_f * n)), "cite": r.cite})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q10_distribution.csv")

    def sh(item, cid, opts):
        return float(D[(D["item"] == item) & (D.cohort == cid) & D.option.isin(opts)].share.sum())

    dm = lc.rd(DIFFMAP)
    dm = dm[dm["item"] == "Q10"].drop_duplicates(["dimension"])
    t_level = dm[dm.dimension == "D-LEVEL"].iloc[0]
    t_func = dm[dm.dimension == "D-FUNCTION"].iloc[0]
    differs = dm[dm.result == "differs (BH)"]
    freq = {cid: sh("Q10", cid, [4]) for cid in GROUPS}
    low = {cid: sh("Q10", cid, [1, 2]) for cid in GROUPS}
    lvl = ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"]
    vp_rank = sorted(lvl, key=lambda c: freq[c]).index("C-LEVEL-VICE-PRESIDENT") + 1
    lo, hi = lc.wilson(freq[lc.ALL], 319)
    lc.write_summary(OID, [
        ["all_q10_frequently", freq[lc.ALL], f"Wilson {lo:.4f}–{hi:.4f} (IS01:Q10, valid)"],
        ["all_q10_occasionally", sh("Q10", lc.ALL, [3]), ""],
        ["all_q10_never_or_rarely", low[lc.ALL], ""],
        ["all_q9_frequently", sh("Q9", lc.ALL, [4]), "Q9 — meetings valuable; side by side only (R01)"],
        ["all_q9_occasionally", sh("Q9", lc.ALL, [3]), ""],
        ["all_q9_never_or_rarely", sh("Q9", lc.ALL, [1, 2]), ""],
        ["level_q10_frequently", "; ".join(f"{lc.label(c, coh, short=True)} {freq[c]:.4f}" for c in lvl), "shares, not compared here"],
        ["level_q10_never_or_rarely", "; ".join(f"{lc.label(c, coh, short=True)} {low[c]:.4f}" for c in lvl), ""],
        ["vp_rank_frequently_low_to_high", vp_rank, "1 = lowest of 4 levels"],
        ["function_q10_frequently", f"ITDM {freq['C-FUNCTION-ITDM']:.4f}; BDM {freq['C-FUNCTION-BDM']:.4f}", ""],
        ["test_level_from_L20261204-08", t_level.result, f"chi2 {t_level.chi2}, df {t_level.df}, p {t_level.p}, p_bh {t_level.p_bh}, V {t_level.cramers_v}"],
        ["test_function_from_L20261204-08", t_func.result, f"p {t_func.p}, p_bh {t_func.p_bh}"],
        ["lines_differing_bh_from_L20261204-08", len(differs), "; ".join(differs.line) or "none of 11 lines"],
    ])

    # ---- visual: 100% bars, one row per group; categories carry text and hatching, not colour alone
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.4, 5.6))
    rows_plot = [("Q9", lc.ALL)] + [("Q10", c) for c in GROUPS]
    labels = [f"Q9 meetings valuable — All respondents (n 319)"] + [f"Q10 — {lc.label(c, coh, short=True) if c != lc.ALL else 'All respondents'} (n {int(coh.loc[c, 'n_i'])})" for c in GROUPS]
    col = {1: "#4d4d4d", 2: "#bdbdbd", 3: lc.C6, 4: lc.C1}
    hat = {1: "xx", 2: "//", 3: "", 4: ".."}
    names = {o: D[(D["item"] == "Q10") & (D.option == o)].option_label_VERBATIM.iloc[0] for o in OPTS}
    for yi, (item, cid) in enumerate(rows_plot[::-1]):
        left = 0.0
        for o in OPTS:
            s = sh(item, cid, [o]) * 100
            ax.barh(yi, s, left=left, color=col[o], hatch=hat[o], edgecolor="white", lw=0.6, label=names[o] if yi == 0 else None)
            if s >= 4:
                ax.text(left + s / 2, yi, f"{s:.0f}%", ha="center", va="center", fontsize=8, color="white" if o in (1, 4) else lc.INK,
                        bbox=dict(boxstyle="round,pad=0.1", fc=col[o], ec="none") if o == 4 else None)
            left += s
    ax.axhline(len(rows_plot) - 1.5, color=lc.INK, lw=0.8)
    ax.axhline(len(rows_plot) - 2.5, color=lc.MUTED, lw=0.5, ls=":")
    ax.axhline(1.5, color=lc.MUTED, lw=0.5, ls=":")
    ax.set_yticks(range(len(rows_plot)))
    ax.set_yticklabels(labels[::-1], fontsize=8.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of the group answering each option (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.3), ncol=4, fontsize=8.5, frameon=False)
    ax.set_title(f"After a first meeting, {freq[lc.ALL] * 100:.0f}% of decision-makers frequently accept a follow-on meeting; "
                 f"{sh('Q10', lc.ALL, [3]) * 100:.0f}% do so occasionally", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS01 distribution of answer shares (Agresti 2013) · Q9 on its own row: same scale, different question, never subtracted (R01) · "
              f"groups: level (combined) and function, non-overlapping, each n >= 42 · no test here: L20261204-08 tested Q10 on 11 lines, "
              f"{len(differs)} differ after BH (level p_bh {t_level.p_bh}; function p_bh {t_func.p_bh}) · group-level data; no role level or stakeholder type on any respondent",
              y=-0.06)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.save(fig, f"{OID}_q10_follow_on.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
