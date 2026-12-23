#!/usr/bin/env python3
"""L20261222-03 — IS04 chi-square test of homogeneity: as the decision-maker's company gets bigger, does the agenda of the typical
sales meeting (Q14, Vision) change — presented to, shown the product, helped?

Question (analytical; lead named on 2026-12-21: PT78, the bigger the company, the more often the salesperson arrives knowing their own
company and products and no more often the decision-maker's business). Rotated one gate on, from what the salesperson arrives with
(Q8, Agree) to the agenda in the room (Q14, Vision): along company size (employees) and revenue, is the larger customer presented to
more often?
Method: IS04 chi-square test of homogeneity (register; Agresti, A. (2013). Categorical Data Analysis (3rd ed.), ch. 3). Combination
IS04:Q14 (valid.csv, valid_with_condition: groups must not overlap; expected counts >= 5). Q14's five options are read as the three
classes fixed on 2026-12-21 from the asymmetry lexicon (presented to = options 1–2, L12; shown the product = option 3; helped =
options 4–5, L14) — options of one question merged, nothing across questions (R01). The full five-option table is tested too and
reported only if every expected count >= 5 (R15). Lines: D-EMPLOYEES (three bands, all n >= 25) and D-REVENUE (the four bands with
n >= 25; the four below are shown only, R05) — each line one test on non-overlapping groups (R06); BH across the tests run.
Counts reconstructed as round(share × n). A null result is read only as 'no difference of at least w' at 80% power (Cohen 1988,
lab_common.detectable_w). Shares with Wilson 95% intervals per class and group.
Writes outputs/L20261222-03_classes.csv, _tests.csv, _agenda_by_size.svg, _summary.csv. No respondent is given a role level or
stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L03_is04_agenda_by_company_size.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261222-03"
CLASSES = {"presented_to": [1, 2], "shown_product": [3], "helped": [4, 5]}
LINES = {"D-EMPLOYEES": "company size (employees)", "D-REVENUE": "company revenue"}


def main():
    assert "IS04:Q14" in set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    gp, coh = lc.gate_profile(), lc.cohorts()
    rows, tests = [], []
    for dim, dname in LINES.items():
        gs = lc.ORDERED[dim]
        for g in gs:
            n = int(coh.loc[g, "n_i"])
            sh = {k: lc.top_share(gp, "Q14", g, v) for k, v in CLASSES.items()}
            r = {"line": dname, "dimension": dim, "cohort": g, "group": coh.loc[g, "label"], "n": n, "usable": lc.usable(g, coh), "combo_id": "IS04:Q14"}
            for k in CLASSES:
                lo, hi = lc.wilson(sh[k], n)
                r.update({k: round(sh[k], 4), f"{k}_lo": round(lo, 4), f"{k}_hi": round(hi, 4)})
            r["options_1to5"] = "; ".join(f"{v:.4f}" for v in [lc.top_share(gp, "Q14", g, [o]) for o in range(1, 6)])
            r["counts_classes"] = "; ".join(str(int(round(sh[k] * n))) for k in CLASSES)
            rows.append(r)
        use = [g for g in gs if lc.usable(g, coh)]
        T3 = [[int(round(lc.top_share(gp, "Q14", g, v) * int(coh.loc[g, "n_i"]))) for v in CLASSES.values()] for g in use]
        T5 = [lc.counts(gp, "Q14", g, int(coh.loc[g, "n_i"])) for g in use]
        for name, T in (("three classes", T3), ("five options", T5)):
            t = lc.chi_test(T)
            tests.append({"line": dname, "dimension": dim, "table": name, "groups": len(use), "n": t["n"], "chi2": round(t["chi2"], 3), "df": t["df"],
                          "p": round(t["p"], 4), "min_expected": round(t["min_expected"], 2), "expected_ok_R15": t["expected_ok"], "cramers_v": round(t["cramers_v"], 4),
                          "detectable_w_80": round(lc.detectable_w(t["n"], t["df"]), 4), "groups_in_test": "; ".join(coh.loc[g, "label"] for g in use)})
    D = pd.DataFrame(rows)
    T = pd.DataFrame(tests)
    run = T.expected_ok_R15
    T["p_bh"] = np.nan
    T.loc[run, "p_bh"] = np.round(lc.bh(T.loc[run, "p"].values), 4)
    T["reported"] = np.where(run, "tested", "not reported (R15: an expected count below 5)")
    lc.write_csv(D, f"{OID}_classes.csv")
    lc.write_csv(T, f"{OID}_tests.csv")
    a = {k: lc.top_share(gp, "Q14", lc.ALL, v) for k, v in CLASSES.items()}

    def line(dim):
        x = D[(D.dimension == dim) & D.usable]
        return "; ".join(f"{lc.short(r.group, 28)} {r.presented_to:.2f}/{r.shown_product:.2f}/{r.helped:.2f}" for r in x.itertuples())

    def test(dim, table):
        t = T[(T.dimension == dim) & (T.table == table)].iloc[0]
        if not t.expected_ok_R15:
            return f"not reported (min expected {t.min_expected:.1f} < 5, R15)"
        return f"chi2 {t.chi2:.2f}, df {t.df}, p {t.p:.3f} (BH {t.p_bh:.3f}); V {t.cramers_v:.3f}; detectable w {t.detectable_w_80:.3f}"
    E = D[(D.dimension == "D-EMPLOYEES")]
    R = D[(D.dimension == "D-REVENUE") & D.usable]
    lc.write_summary(OID, [
        ["all_319", f"presented to {a['presented_to']:.3f}; shown the product {a['shown_product']:.3f}; helped {a['helped']:.3f}", "Q14 classes (lexicon L12, L14)"],
        ["employees", line("D-EMPLOYEES"), "presented to / shown the product / helped, smallest → largest"],
        ["revenue", line("D-REVENUE"), "presented to / shown the product / helped, the four bands with n >= 25, low → high"],
        ["test_employees_classes", test("D-EMPLOYEES", "three classes"), "IS04 on the three classes"],
        ["test_revenue_classes", test("D-REVENUE", "three classes"), "IS04 on the three classes"],
        ["test_employees_options", test("D-EMPLOYEES", "five options"), "IS04 on the five options"],
        ["test_revenue_options", test("D-REVENUE", "five options"), "IS04 on the five options"],
        ["presented_range_employees", f"{E.presented_to.min():.3f}–{E.presented_to.max():.3f}", "across the three size bands"],
        ["helped_range_revenue", f"{R.helped.min():.3f}–{R.helped.max():.3f}", "across the four revenue bands with n >= 25"],
        ["shown_only", "; ".join(f"{r.group} (n {r.n}) {r.presented_to:.2f}/{r.helped:.2f}" for r in D[~D.usable].itertuples()), "below 25: shown, not compared (R05)"],
    ])

    # ---- visual: two panels (size, revenue), stacked class bars per band with Wilson ticks on 'presented to'
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 7), gridspec_kw={"width_ratios": [4.4, 8]}, sharey=True)
    sty = [("presented_to", lc.C2, "//", "Presented to (options 1–2, L12)"), ("shown_product", "#e0e0e0", "", "Shown the product (option 3)"),
           ("helped", lc.C1, "..", "Helped (options 4–5, L14)")]
    for ax, dim in zip(axes, LINES):
        x = D[D.dimension == dim].reset_index(drop=True)
        bottom = np.zeros(len(x))
        for k, col, hat, lab in sty:
            ax.bar(range(len(x)), x[k], bottom=bottom, color=col, hatch=hat, edgecolor=lc.INK, lw=0.4, label=lab)
            for i, (b, v) in enumerate(zip(bottom, x[k])):
                if v >= 0.06:
                    ax.text(i, b + v / 2, f"{v:.2f}", ha="center", va="center", fontsize=7.4, color="white" if k == "helped" else lc.INK,
                            bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.85) if k == "presented_to" else None)
            bottom = bottom + x[k].values
        ax.errorbar(range(len(x)), x.presented_to, yerr=[x.presented_to - x.presented_to_lo, x.presented_to_hi - x.presented_to], fmt="none", ecolor=lc.INK, lw=0.9, capsize=3)
        ax.set_xticks(range(len(x)))
        ax.set_xticklabels([f"{lc.short(g, 22 if dim == 'D-REVENUE' else 14)}\n(n {n}{'' if u else ', shown only'})" for g, n, u in zip(x.group, x.n, x.usable)], fontsize=7.2, rotation=0 if dim == "D-EMPLOYEES" else 30,
                           ha="center" if dim == "D-EMPLOYEES" else "right")
        ax.axhline(0.5, color=lc.INK, lw=0.7, ls="--")
        ax.set_ylim(0, 1)
        t = T[(T.dimension == dim) & (T.table == "three classes")].iloc[0]
        head = (f"{LINES[dim]}:\nchi2 {t.chi2:.2f}, df {t.df}, p {t.p:.3f}, V {t.cramers_v:.2f}\n(a difference of w {t.detectable_w_80:.2f} or more\nwould be found at 80% power)"
                if t.expected_ok_R15 else f"{LINES[dim]}:\ntest not reported — an expected count {t.min_expected:.1f} < 5 (R15);\nshares shown only; bands below n 25 shown only (R05)")
        ax.set_title(head, loc="left", fontsize=8.6)
    axes[0].set_ylabel("Share of the band (Q14, one answer)")
    axes[1].legend(loc="upper left", bbox_to_anchor=(0.0, -0.3), ncol=3, fontsize=7.8, frameon=False)
    fig.suptitle("Does the bigger customer get a different agenda? Q14 'how would you characterize their agenda' (VERBATIM) by company size and revenue",
                 x=0.01, ha="left", fontsize=10)
    lc.footer(fig, f"{OID} · IS04 chi-square test of homogeneity (Agresti 2013), IS04:Q14 · classes fixed on 2026-12-21 from the asymmetry lexicon · counts = round(share × n) · "
                   "one test per line on non-overlapping groups (R06), groups below 25 labelled 'shown only' (R05) · bars Wilson 95% on 'presented to' · hatch per class, "
                   "values printed, not colour alone · groups, not people (R07)", y=0.0)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.save(fig, f"{OID}_agenda_by_size.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
