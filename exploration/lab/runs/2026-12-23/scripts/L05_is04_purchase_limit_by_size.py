#!/usr/bin/env python3
"""L20261223-05 — IS04 chi-square test of homogeneity: as the decision-maker's company gets bigger, does their answer on the purchase limit
(Q20, Case) change — more limits, more limits kept back?

Question (analytical; rotation onto company size). The vendor qualifies on authority: find the economic buyer, learn the signing limit
(lexicon L22). Earlier runs read Q20 by level (L20261215-03), by industry (L20261216-05) and by function (L20261213-02); the limit is
mostly held back (PT16). Rotated onto company size and revenue: does the bigger company bring more limits, and more of them kept back?
Design (stated before results): engine combination IS04:Q20_PurchaseLimit (valid.csv). Groups of one non-overlapping dimension per test
(R06): employees (3 bands); revenue (the 4 bands with n >= 25; 4 bands below shown only, R05). Counts reconstructed as round(share × base).
Three readings fixed before results, all of one question (R01): (a) the four options; (b) three substantive options (no limit / limit
shared / limit kept back; 'Don't know' dropped); (c) two classes (no limit / a limit, options 2 + 3). A test is reported only when every
expected count >= 5 (R15). BH across the tests run; Cramér's V; the smallest effect w detectable at 80% power (Cohen 1988) so a null
reads as 'no difference of at least w'. Within one question only: the share keeping the limit back among those with a limit (3 / (2 + 3)).
No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261223-05_shares.csv, _tests.csv, _limit_by_size.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L05_is04_purchase_limit_by_size.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-05"
IT = "Q20_PurchaseLimit"
LINES = {"D-EMPLOYEES": "Company employees", "D-REVENUE": "Company revenue"}
READ = {"a_four_options": [[1], [2], [3], [4]], "b_three_substantive": [[1], [2], [3]], "c_limit_or_not": [[1], [2, 3]]}


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    labels = gp[(gp["item"] == IT) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o").option_label.tolist()
    srows, trows = [], []
    for g in [lc.ALL] + [g for d in LINES for g in lc.ORDERED[d]]:
        n = int(coh.loc[g, "n_i"])
        c = lc.counts(gp, IT, g, n)
        sh = gp[(gp["item"] == IT) & (gp.cohort == g)].dropna(subset=["o"]).sort_values("o").share_f.tolist()
        lim = sh[1] + sh[2]
        srows.append({"cohort": g, "label": lc.label(g, coh), "dimension": "ALL" if g == lc.ALL else coh.loc[g, "dimension_id"], "n": n, "usable": lc.usable(g, coh),
                      **{f"share_{i + 1}": round(s, 4) for i, s in enumerate(sh)}, **{f"count_{i + 1}": v for i, v in enumerate(c)},
                      "has_limit": round(lim, 4), "kept_back_of_limit": round(sh[2] / lim, 4) if lim else "", "combo_id": f"IS04:{IT}"})
    S = pd.DataFrame(srows)
    S.attrs["labels"] = labels
    lc.write_csv(S, f"{OID}_shares.csv")
    for d, dname in LINES.items():
        gs = [g for g in lc.ORDERED[d] if lc.usable(g, coh)]
        for rname, cls in READ.items():
            tab = [[sum(S.set_index("cohort").loc[g, f"count_{o}"] for o in cl) for cl in cls] for g in gs]
            t = lc.chi_test(tab)
            trows.append({"line": d, "line_name": dname, "reading": rname, "groups": len(gs), "n": t["n"], "chi2": round(t["chi2"], 4), "df": t["df"],
                          "p": round(t["p"], 6), "min_expected": round(t["min_expected"], 2), "expected_ok": t["expected_ok"],
                          "cramers_v": round(t["cramers_v"], 4), "detectable_w": round(lc.detectable_w(t["n"], t["df"]), 4), "combo_id": f"IS04:{IT}"})
    T = pd.DataFrame(trows)
    ok = T.expected_ok.values
    adj = iter(np.round(lc.bh(T.loc[ok, "p"].values), 6))
    T["p_bh"] = [str(next(adj)) if o else "" for o in ok]
    lc.write_csv(T, f"{OID}_tests.csv")

    A = S[S.cohort == lc.ALL].iloc[0]
    U = S[(S.cohort != lc.ALL) & S.usable]

    def band(d):
        return "; ".join(f"{lc.short(r.label.split(' (')[0], 22)} {r.share_1:.2f}/{r.share_2:.2f}/{r.share_3:.2f}/{r.share_4:.2f} (kept back of limit {r.kept_back_of_limit:.2f})"
                         for r in U[U.dimension == d].itertuples())

    def tests(d):
        return "; ".join((f"{r.reading}: chi2 {r.chi2:.2f}, df {r.df}, p {r.p:.3f} (BH {float(r.p_bh):.3f}), V {r.cramers_v:.3f}, detectable w {r.detectable_w:.3f}" if r.expected_ok
                          else f"{r.reading}: not reported (min expected {r.min_expected} < 5, R15)") for r in T[T.line == d].itertuples())
    run = T[T.expected_ok]
    lc.write_summary(OID, [
        ["all_319", f"no limit {A.share_1:.3f}; limit shared {A.share_2:.3f}; limit kept back {A.share_3:.3f}; don't know {A.share_4:.3f}", "Q20 shares, all 319"],
        ["kept_back_of_limit_all", round(float(A.kept_back_of_limit), 4), "within Q20: limit kept back / any limit (options 3 / (2 + 3))"],
        ["employees", band("D-EMPLOYEES"), "no limit / shared / kept back / don't know"],
        ["revenue", band("D-REVENUE"), "bands with n >= 25"],
        ["tests_employees", tests("D-EMPLOYEES"), ""],
        ["tests_revenue", tests("D-REVENUE"), ""],
        ["tests_run", len(run), f"of {len(T)}"],
        ["bh_below_05", int((run.p_bh.astype(float) < 0.05).sum()), "; ".join(f"{r.line} {r.reading}" for r in run[run.p_bh.astype(float) < 0.05].itertuples()) or "none"],
        ["has_limit_range", f"{U.has_limit.min():.3f}–{U.has_limit.max():.3f}", "options 2 + 3 across size and revenue bands"],
        ["kept_back_range", f"{U.kept_back_of_limit.astype(float).min():.3f}–{U.kept_back_of_limit.astype(float).max():.3f}", "within Q20 across size and revenue bands"],
        ["shown_only", "; ".join(f"{lc.short(r.label.split(' (')[0], 24)} (n {r.n}) {r.share_1:.2f}/{r.share_2:.2f}/{r.share_3:.2f}" for r in S[~S.usable].itertuples()), "n < 25, never compared (R05)"],
    ])

    # ---- visual: stacked bars per band, hatching per option (not colour alone), test line per panel
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw={"width_ratios": [4, 9]})
    cols = [lc.C3, lc.C5, lc.C2, lc.GRID]
    hat = ["", "..", "//", "xx"]
    short_lab = ["no limit", "limit, shared", "limit, kept back", "don't know"]
    for ax, (d, dname) in zip(axes, LINES.items()):
        gs = [lc.ALL] + lc.ORDERED[d]
        D = S.set_index("cohort").loc[gs]
        left = np.zeros(len(gs))
        for k in range(4):
            v = D[f"share_{k + 1}"].values.astype(float)
            ax.barh(range(len(gs)), v, left=left, color=cols[k], hatch=hat[k], edgecolor=lc.INK, lw=0.4, label=short_lab[k])
            for y, (l, w) in enumerate(zip(left, v)):
                if w >= 0.06:
                    ax.text(l + w / 2, y, f"{w:.2f}", ha="center", va="center", fontsize=7, color=lc.INK,
                            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
            left += v
        ax.set_yticks(range(len(gs)))
        ax.set_yticklabels([("All 319" if g == lc.ALL else lc.short(coh.loc[g, "label"], 26)) + ("" if g == lc.ALL or lc.usable(g, coh) else f" (n {coh.loc[g, 'n_i']}, shown only)")
                            for g in gs], fontsize=7.6)
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        tt = T[(T.line == d) & (T.reading == "b_three_substantive")].iloc[0]
        ax.set_title(f"{dname}\n" + (f"three substantive options: chi2 {tt.chi2:.2f}, p {tt.p:.3f}, V {tt.cramers_v:.2f}" if tt.expected_ok else "three options: not tested (R15)"),
                     loc="left", fontsize=9)
    axes[1].legend(loc="lower right", fontsize=7.5, frameon=True)
    fig.suptitle("Do you have a purchase limit? (Q20, Case) — along company size and revenue", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    lc.footer(fig, f"{OID} · IS04 chi-square test of homogeneity (Agresti 2013), BH across tests run, R15 · counts = round(share × base) · revenue bands below n = 25 "
              "shown, never compared (R05) · groups, not people (R07)", y=0.015)
    lc.save(fig, f"{OID}_limit_by_size.svg")
    print(T.to_string())
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
