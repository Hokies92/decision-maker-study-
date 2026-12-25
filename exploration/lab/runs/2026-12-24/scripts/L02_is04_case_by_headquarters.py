#!/usr/bin/env python3
"""L20261224-02 — IS04 chi-square test of homogeneity: does headquarters geography — the line along which groups differ most at the door
(PT07) — separate how decision-makers build the business case (Q17, Vision) and what vendor material lets them do (Q18, Case)?

Question (analytical; rotation). PT07 (emerging) reads geography as the line along which kinds of decision-maker differ most, chiefly at
Access; on 2026-12-23 (L20261223-06) Europe and North America gave the same reasons for a stalled purchase (a limit to PT07: 'geography
stops at the door'). The lead named that day: rotate the region line through Case.
Design (stated before results): Q17 and Q18 one-answer ordinal; substantive options only ('Other' and 'Don't know/Not applicable' left
out and their shares reported). Three readings per question fixed in advance: (a) all substantive options; (b) Q17 'very easy' or
'sometimes challenging' against the three harder answers; Q18 'can quantify' (options 1–3) against 'had to do most or all of the
justification ourselves' (options 4–5); (c) the single best answer (Q17 'Very easy, we do it all the time'; Q18 'It would be a simple
task…'). Lines: region (Europe 162 / North America 157) and country (France, Germany, United Kingdom, United States, each n >= 25;
Canada n 7 shown only). Chi-square reported only when every expected count >= 5 (R15); Cramér's V and the smallest effect w detectable
at 80% power; BH across every test reported.
Rules: one question per test (R01); non-overlapping groups of one dimension per test (R06); n >= 25 (R05); groups, not people (R07). No
respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261224-02_shares.csv, _tests.csv, _case_by_hq.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L02_is04_case_by_headquarters.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-02"
REG = ["C-REGION-EUROPE", "C-REGION-NORTH-AMERICA"]
CTY = ["C-COUNTRY-FRANCE", "C-COUNTRY-GERMANY", "C-COUNTRY-UNITED-KINGDOM", "C-COUNTRY-UNITED-STATES"]
SHOWN = ["C-COUNTRY-CANADA"]
READ = {"Q17": {"b": [[1, 2], [3, 4, 5]], "c": [[1], [2, 3, 4, 5]]}, "Q18": {"b": [[1, 2, 3], [4, 5]], "c": [[1], [2, 3, 4, 5]]}}


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    share_rows, tests = [], []
    for q in ["Q17", "Q18"]:
        for g in [lc.ALL] + REG + CTY + SHOWN:
            n = int(coh.loc[g, "n_i"]) if g != lc.ALL else 319
            s = gp[(gp["item"] == q) & (gp.cohort == g)].dropna(subset=["o"]).sort_values("o")
            for r in s.itertuples():
                share_rows.append({"item": q, "cohort": g, "label": lc.label(g, coh), "n": n, "option": int(r.o), "option_label_VERBATIM": r.option_label,
                                   "share": round(r.share_f, 4), "count_reconstructed": int(round(r.share_f * n)), "shown_only": g in SHOWN})
        for line, groups in [("region", REG), ("country", CTY)]:
            T = np.array([lc.counts(gp, q, g, int(coh.loc[g, "n_i"]), options=[1.0, 2.0, 3.0, 4.0, 5.0]) for g in groups], float)
            readings = {"a_substantive": T}
            for key, (left, right) in READ[q].items():
                readings[f"{key}_{'easy_or_sometimes' if (q == 'Q17' and key == 'b') else 'can_quantify' if key == 'b' else 'best_answer'}"] = np.column_stack(
                    [T[:, [o - 1 for o in left]].sum(1), T[:, [o - 1 for o in right]].sum(1)])
            for rk, M in readings.items():
                t = lc.chi_test(M)
                ok = t["expected_ok"]
                tests.append({"item": q, "line": line, "reading": rk, "groups": "; ".join(lc.label(g, coh, short=True) for g in groups), "n": t["n"],
                              "chi2": round(t["chi2"], 3) if ok else "", "df": t["df"], "p": round(t["p"], 4) if ok else "", "cramers_v": round(t["cramers_v"], 4) if ok else "",
                              "min_expected": round(t["min_expected"], 2), "reported": ok, "detectable_w": round(lc.detectable_w(t["n"], t["df"]), 4),
                              "combo_id": f"IS04:{q}"})
    S = pd.DataFrame(share_rows)
    D = pd.DataFrame(tests)
    rep = D.reported
    D["p_bh"] = ""
    D.loc[rep, "p_bh"] = [str(x) for x in np.round(lc.bh(D.loc[rep, "p"].astype(float).values), 4)]
    lc.write_csv(S, f"{OID}_shares.csv")
    lc.write_csv(D, f"{OID}_tests.csv")

    def sh(q, g, opts):
        x = S[(S["item"] == q) & (S.cohort == g) & (S.option.isin(opts))]
        return float(x.share.sum())
    R = D[rep]
    out = [["bases", "Europe 162; North America 157; France 54; Germany 54; United Kingdom 54; United States 150", "Canada 7 shown only (R05)"],
           ["tests_reported", int(rep.sum()), f"of {len(D)} (R15: every expected count >= 5); not reported: " + ("; ".join(f"{r.item} {r.line} {r.reading} (min exp {r.min_expected})" for r in D[~rep].itertuples()) or "none")],
           ["p_below_05", int((R.p.astype(float) < 0.05).sum()), "; ".join(f"{r.item} {r.line} {r.reading} p {float(r.p):.3f} V {float(r.cramers_v):.3f}" for r in R[R.p.astype(float) < 0.05].itertuples()) or "none"],
           ["bh_below_05", int((R.p_bh.astype(float) < 0.05).sum()), "; ".join(f"{r.item} {r.line} {r.reading} (BH {float(r.p_bh):.3f})" for r in R[R.p_bh.astype(float) < 0.05].itertuples()) or "none"]]
    for q, easy, hard, lab_e, lab_h in [("Q17", [1, 2], [3, 4, 5], "easy or sometimes", "always or extremely challenging / need help"),
                                        ("Q18", [1, 2, 3], [4, 5], "can quantify", "most or all ourselves")]:
        out.append([f"{q.lower()}_by_group", "; ".join(f"{lc.label(g, coh, short=True)} {sh(q, g, easy):.2f}/{sh(q, g, hard):.2f}" for g in [lc.ALL] + REG + CTY),
                    f"{lab_e} / {lab_h}"])
        out.append([f"{q.lower()}_best_answer", "; ".join(f"{lc.label(g, coh, short=True)} {sh(q, g, [1]):.2f}" for g in [lc.ALL] + REG + CTY), "share of the single best answer"])
        t = D[(D["item"] == q) & (D.line == "region") & (D.reading == "a_substantive")].iloc[0]
        out.append([f"{q.lower()}_region_test", f"chi2 {t.chi2}, df {t.df}, p {t.p}, V {t.cramers_v}" if t.reported else "not reported (R15)", f"detectable w {t.detectable_w}"])
        t = D[(D["item"] == q) & (D.line == "country") & (D.reading.str.startswith("b_"))].iloc[0]
        out.append([f"{q.lower()}_country_test_b", f"chi2 {t.chi2}, df {t.df}, p {t.p}, V {t.cramers_v}" if t.reported else "not reported (R15)", f"detectable w {t.detectable_w}"])
    out.append(["shown_only", "; ".join(f"Canada (n 7) {q} {sh(q, 'C-COUNTRY-CANADA', e):.2f}/{sh(q, 'C-COUNTRY-CANADA', h):.2f}" for q, e, h in [("Q17", [1, 2], [3, 4, 5]), ("Q18", [1, 2, 3], [4, 5])]), "not compared (R05)"])
    out.append(["nonsubstantive", "; ".join(f"{q} DK/other all 319 {sh(q, lc.ALL, [6, 7]):.3f}" for q in ["Q17", "Q18"]), "left out of every test"])
    lc.write_summary(OID, out)

    # ---- visual: two panels, 100% stacked horizontal bars per group, hatch per option, numbers in segments
    lc.setup_plot()
    fig, axes = plt.subplots(2, 1, figsize=(13, 8.4))
    hatches = ["", "..", "//", "xx", "\\\\"]
    cols = [lc.C3, lc.C6, lc.C5, lc.C2, lc.C4]
    groups = [lc.ALL] + REG + CTY + SHOWN
    for ax, q, ttl in [(axes[0], "Q17", "Q17 Which of the following best describes the process of developing a business case… (Vision)"),
                       (axes[1], "Q18", "Q18 …how well those materials helps you develop convincing reasons to invest? (Case)")]:
        labels = {int(r.option): r.option_label_VERBATIM for r in S[(S["item"] == q) & (S.cohort == lc.ALL)].itertuples()}
        for yi, g in enumerate(groups[::-1]):
            left = 0.0
            for o in range(1, 6):
                v = float(S[(S["item"] == q) & (S.cohort == g) & (S.option == o)].share.sum())
                ax.barh(yi, v, left=left, color=cols[o - 1], hatch=hatches[o - 1], edgecolor=lc.INK, lw=0.4, alpha=0.55 if g in SHOWN else 1.0,
                        label=f"{o} {lc.short(labels[o], 70)}" if yi == 0 else None)
                if v >= 0.06:
                    ax.text(left + v / 2, yi, f"{v:.2f}", ha="center", va="center", fontsize=7, color=lc.INK)
                left += v
        ax.set_yticks(range(len(groups)))
        ax.set_yticklabels([lc.label(g, coh, short=True) + (" (n 7, shown only)" if g in SHOWN else f" (n {319 if g == lc.ALL else int(coh.loc[g, 'n_i'])})") for g in groups[::-1]], fontsize=8)
        ax.set_xlim(0, 1)
        ax.set_title(ttl, loc="left", fontsize=9)
        ax.legend(fontsize=6.8, frameon=False, loc="upper left", bbox_to_anchor=(1.0, 1.0))
        t = D[(D["item"] == q) & (D.line == "region") & (D.reading == "a_substantive")].iloc[0]
        c = D[(D["item"] == q) & (D.line == "country") & (D.reading.str.startswith("b_"))].iloc[0]
        ax.set_xlabel(f"share of the group (substantive answers; DK and other omitted) · region test: " + (f"p {t.p}, BH {t.p_bh}" if t.reported else "not reported (R15)")
                      + " · country test (two classes): " + (f"p {c.p}, BH {c.p_bh}" if c.reported else "not reported (R15)"), fontsize=8)
    fig.suptitle("Does headquarters geography separate how decision-makers build the business case?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    lc.footer(fig, f"{OID} · IS04 chi-square test of homogeneity (Agresti 2013), three readings per question fixed in advance, reported only when every expected count >= 5 (R15), "
              "BH across reported tests · counts reconstructed as round(share × base) · Canada (n 7) shown only (R05) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_case_by_hq.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
