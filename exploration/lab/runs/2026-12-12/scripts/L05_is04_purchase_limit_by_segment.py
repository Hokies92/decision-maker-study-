#!/usr/bin/env python3
"""L20261212-05 — IS04 Chi-square test of homogeneity: the vendor's qualification taken at its word. A salesperson qualifies on
authority — find the economic buyer, the one who can sign — and a persona map says authority rises with level and company size.
Does having a purchase limit (and keeping it back) differ by level, function, company size, revenue, region, country, industry,
contact with salespeople or the company's own customers?

Method: IS04 (method_register.csv; Agresti 2013, §3.2) on Q20 'Do you have a purchase limit? If so, what is it?' — engine combination
IS04:Q20_PurchaseLimit (valid.csv, valid_with_condition R06). Two tests per dimension, fixed in advance:
  A  limit (options 2 + 3) vs no limit (option 1), 'Don't know/Not applicable' (option 4) set aside;
  B  among those with a limit: willing to share (option 2) vs not (option 3).
Counts reconstructed as round(share × n). Groups with n < 25 are set aside (R05); a test is reported only if every expected count is
>= 5 (R15); otherwise it is listed as not testable. Benjamini–Hochberg across all reported tests; Cramér's V and the smallest effect
detectable with 80% power (Cohen 1988) are given beside each, so a null reads as 'no difference of at least this size'.
The study holds no money data: the amounts (Q20_2, 23 answers) are not used (R09). No respondent is given a level or stakeholder type.
Writes outputs/L20261212-05_tests.csv, _shares.csv, _limits.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-05"
ITEM = "Q20_PurchaseLimit"


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    rows, tests = [], []
    for d in lc.exclusive_dims():
        gs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
        if len(gs) < 2:
            continue
        cnt = {}
        for g in gs:
            n = int(coh.loc[g, "n_i"])
            c = lc.counts(gp, ITEM, g, n, options=[1.0, 2.0, 3.0, 4.0])
            cnt[g] = c
            s = gp[(gp["item"] == ITEM) & (gp.cohort == g)].dropna(subset=["o"]).set_index("o").share_f
            rows.append({"dimension": d, "dimension_name": dims.loc[d, "name"], "cohort": g, "group": lc.label(g, coh, short=True), "n": n,
                         "no_limit": round(float(s.get(1.0, 0)), 4), "limit_will_share": round(float(s.get(2.0, 0)), 4),
                         "limit_will_not_share": round(float(s.get(3.0, 0)), 4), "dont_know": round(float(s.get(4.0, 0)), 4),
                         "has_limit": round(float(s.get(2.0, 0) + s.get(3.0, 0)), 4),
                         "not_willing_given_limit": round(float(s.get(3.0, 0) / (s.get(2.0, 0) + s.get(3.0, 0))), 4) if (s.get(2.0, 0) + s.get(3.0, 0)) else ""})
        for test, cols in [("A limit vs no limit", lambda c: [c[1] + c[2], c[0]]), ("B willing vs not willing to share (given a limit)", lambda c: [c[1], c[2]])]:
            T = [cols(cnt[g]) for g in gs]
            r = lc.chi_test(T)
            if r is None:
                continue
            tests.append({"dimension": d, "dimension_name": dims.loc[d, "name"], "test": test, "groups": len(gs), "n": r["n"], "chi2": round(r["chi2"], 4),
                          "df": r["df"], "p": r["p"], "min_expected": round(r["min_expected"], 3), "expected_ok_R15": r["expected_ok"],
                          "cramers_v": round(r["cramers_v"], 4), "detectable_w_80pct": round(lc.detectable_w(r["n"], r["df"]), 4),
                          "combo_id": f"IS04:{ITEM}"})
    Sh = pd.DataFrame(rows)
    T = pd.DataFrame(tests)
    ok = T.expected_ok_R15
    pb = np.full(len(T), np.nan)
    pb[ok.to_numpy()] = np.round(lc.bh(T.loc[ok, "p"].to_numpy()), 5)
    T["p_bh"] = pb
    T["p"] = T.p.round(5)
    T["status"] = np.where(~ok, "not testable (R15)", np.where(pd.to_numeric(T.p_bh, errors="coerce") < 0.05, "differs after BH", "no difference shown"))
    lc.write_csv(Sh, f"{OID}_shares.csv")
    lc.write_csv(T, f"{OID}_tests.csv")
    a = gp[(gp["item"] == ITEM) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).set_index("o").share_f
    lev = Sh[Sh.dimension == "D-LEVEL"].set_index("group")
    A = T[T.test.str.startswith("A")]
    Bt = T[T.test.str.startswith("B")]
    lc.write_summary(OID, [
        ["all_319", f"no limit {a[1.0]:.3f}; limit, will share {a[2.0]:.3f}; limit, will not share {a[3.0]:.3f}; don't know {a[4.0]:.3f}", "Q20, all 319"],
        ["all_not_willing_given_limit", round(a[3.0] / (a[2.0] + a[3.0]), 4), "share of those with a limit who will not say what it is"],
        ["tests_A", f"{len(A)} dimensions; testable {int(A.expected_ok_R15.sum())}; differ after BH {int((A.status == 'differs after BH').sum())}",
         "; ".join(f"{r.dimension_name}: V {r.cramers_v:.2f} (detectable {r.detectable_w_80pct:.2f}; {r.status})" for r in A.itertuples())],
        ["tests_B", f"{len(Bt)} dimensions; testable {int(Bt.expected_ok_R15.sum())}; differ after BH {int((Bt.status == 'differs after BH').sum())}",
         "; ".join(f"{r.dimension_name}: {r.status}" for r in Bt.itertuples())],
        ["level_has_limit", "; ".join(f"{g} {lev.loc[g, 'has_limit']:.3f}" for g in lev.index), "Level — combined: share with a purchase limit"],
        ["level_not_willing", "; ".join(f"{g} {lev.loc[g, 'not_willing_given_limit']:.3f}" for g in lev.index), "Level — combined: will not share, of those with a limit"],
        ["has_limit_range", f"{Sh.has_limit.min():.3f} to {Sh.has_limit.max():.3f}",
         f"min {Sh.loc[Sh.has_limit.idxmin(), 'group']} ({Sh.loc[Sh.has_limit.idxmin(), 'dimension_name']}); max {Sh.loc[Sh.has_limit.idxmax(), 'group']} ({Sh.loc[Sh.has_limit.idxmax(), 'dimension_name']})"],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.5, 10.6))
    Sh2 = Sh.reset_index(drop=True)
    y, yt, yl = 0, [], []
    for d in dict.fromkeys(Sh2.dimension):
        m = Sh2[Sh2.dimension == d]
        st = A[A.dimension == d].status.iloc[0] if (A.dimension == d).any() else ""
        ax.text(0.0, y, f"{m.dimension_name.iloc[0]} — test A: {st}", fontsize=8, fontweight="bold", ha="left", va="center", transform=ax.get_yaxis_transform())
        y += 1.0
        for r in m.itertuples():
            left = 0
            for val, fc, h in [(r.no_limit, "white", ""), (r.limit_will_share, lc.C3, "..."), (r.limit_will_not_share, lc.C2, "///"), (r.dont_know, lc.GRID, "")]:
                ax.barh(y, val, left=left, color=fc, edgecolor=lc.INK, lw=0.4, hatch=h, height=0.8)
                left += val
            ax.text(1.01, y, f"{r.has_limit:.0%} have a limit; {r.not_willing_given_limit:.0%} of them will not say", va="center", fontsize=7, transform=ax.get_yaxis_transform())
            yt.append(y)
            yl.append(f"{r.group} (n {r.n})")
            y += 1
        y += 0.5
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of decision-makers: no limit (white) · limit, will share (dotted) · limit, will not share (hatched) · don't know (grey)")
    ax.set_title("Purchase limits by segment: does the persona map predict who has signing authority — or who will tell a salesperson?", loc="left", fontsize=10.5, pad=24)
    lc.footer(fig, f"{OID} · IS04 chi-square homogeneity (R06 non-overlapping groups; n >= 25, R05; every expected count >= 5, R15; BH) · Q20 only; amounts not used (R09) "
              f"· data: outputs/{OID}_shares.csv, outputs/{OID}_tests.csv", y=0.0)
    lc.save(fig, f"{OID}_limits.svg")


if __name__ == "__main__":
    main()
