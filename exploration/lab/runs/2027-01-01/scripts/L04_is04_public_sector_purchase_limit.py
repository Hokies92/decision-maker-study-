#!/usr/bin/env python3
"""L20270101-04 — IS04 chi-square test of homogeneity (2 × 2, with Fisher's exact test beside it), translated along the budget line: PT107 says
the public sector is served worse where industries differ at all; its one reading that survives a family-wise correction is money (Q2,
spending with strategic providers). Is the public sector also the industry that more often holds a purchase limit — a reading of the same
budget line, not of service?

Lead named on 2026-12-31 ('Where to look next', fixed before today's results): "PT107: the pooled test failed with the dependence respected.
The one reading that survives alone is money (Q2, spending with strategic providers). Translation named now: the same public-sector reading
on the purchase limit (Q20) — prediction: public sector more often has a limit (a reading of the same budget line, not of service)."
Design (stated before results): Q20 'Do you have a purchase limit? If so, what is it?' (VERBATIM) — options 1 'No purchase limit', 2 'Yes,
purchase limit and I'm willing to share', 3 'Yes, purchase limit and I'm not willing to share', 4 'Don't know/Not applicable' (VERBATIM labels,
typography as in the source). Focal group: public sector (26); comparison: the other five industries with n >= 25 pooled within this one item
(finance and insurance, manufacturing and high tech, retail and wholesale trade, services, utilities and telecommunications — 279); media,
entertainment and leisure (14) shown, never compared (R05). Two readings inside the one item (R01), as in L20261228-06: (A) HAS A LIMIT =
options 2–3 against option 1 (option 4 left out); (B) KEEPS IT BACK = option 3 against option 2, among those with a limit. Chi-square on the
2 × 2 reported only when every expected count >= 5 (R15); Fisher's exact test always beside it (one-sided in the predicted direction for P1,
two-sided otherwise). The six-industry 2 × 6 test was run on 2026-12-28 (L20261228-06, no industry line beyond BH) and is not repeated.
Prediction (fixed 2026-12-31): P1 reading A — the public sector more often has a limit (held = one-sided Fisher p < 0.05; direction only =
higher share without it).
Rules: one item, readings inside it (R01); public sector and the pooled five do not overlap (R06); groups n >= 25 (R05); R15; groups, not
people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20270101-04_groups.csv, _tests.csv, _limit.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L04_is04_public_sector_purchase_limit.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-04"
ITEM = "Q20_PurchaseLimit"
PUB = "C-INDUSTRY7-PUBLIC-SECTOR"


def opt_counts(gp, g):
    n = lc.base_n(gp, ITEM, g)
    return np.array(lc.counts(gp, ITEM, g, n, options=[1.0, 2.0, 3.0, 4.0]), float), n


def main():
    from scipy.stats import fisher_exact
    gp, coh = lc.gate_profile(), lc.cohorts()
    ind = [c for c in coh.index if coh.loc[c, "dimension_id"] == "D-INDUSTRY7"]
    others = sorted(c for c in ind if c != PUB and lc.usable(c, coh))
    small = sorted(c for c in ind if not lc.usable(c, coh))
    assert len(others) == 5 and lc.usable(PUB, coh)
    rows = []
    for g in [PUB] + others + small:
        c, n = opt_counts(gp, g)
        lim = c[1] + c[2]
        rows.append({"cohort": g, "industry": coh.loc[g, "label"], "n": n, "no_limit": int(c[0]), "limit_share": int(c[1]), "limit_keep_back": int(c[2]),
                     "dont_know": int(c[3]), "has_limit": round(lim / (lim + c[0]), 4) if lim + c[0] else np.nan,
                     "keeps_back": round(c[2] / lim, 4) if lim else np.nan, "role": "focal" if g == PUB else ("compared" if g in others else "shown only (n < 25)")})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_groups.csv")
    pub = G[G.cohort == PUB].iloc[0]
    oth = G[G.cohort.isin(others)][["no_limit", "limit_share", "limit_keep_back", "dont_know", "n"]].sum()
    tests = []
    # (A) has a limit: rows public / others; cols limit / no limit
    A = [[pub.limit_share + pub.limit_keep_back, pub.no_limit], [oth.limit_share + oth.limit_keep_back, oth.no_limit]]
    B = [[pub.limit_keep_back, pub.limit_share], [oth.limit_keep_back, oth.limit_share]]
    for name, tab, alt in [("A has a limit (options 2–3 vs 1)", A, "greater"), ("B keeps it back (option 3 vs 2, among those with a limit)", B, "two-sided")]:
        ch = lc.chi_test(tab)
        _, p_one = fisher_exact(tab, alternative="greater")
        _, p_two = fisher_exact(tab, alternative="two-sided")
        o, lo, hi = lc.odds_ratio(*[float(v) for v in (tab[0][0], tab[0][1], tab[1][0], tab[1][1])])
        tests.append({"reading": name, "public_yes": int(tab[0][0]), "public_no": int(tab[0][1]), "others_yes": int(tab[1][0]), "others_no": int(tab[1][1]),
                      "public_share": round(tab[0][0] / (tab[0][0] + tab[0][1]), 4), "others_share": round(tab[1][0] / (tab[1][0] + tab[1][1]), 4),
                      "chi2": round(ch["chi2"], 4), "p_chi2": round(ch["p"], 6), "min_expected": round(ch["min_expected"], 3), "expected_ok": ch["expected_ok"],
                      "p_fisher_one_sided": round(p_one, 6), "p_fisher_two_sided": round(p_two, 6), "odds_ratio": round(o, 3), "or_lo": round(lo, 3), "or_hi": round(hi, 3),
                      "combo_id": "IS04:Q20_PurchaseLimit"})
    T = pd.DataFrame(tests)
    T["p_bh_two_sided"] = np.round(lc.bh(T.p_fisher_two_sided.values), 6)
    lc.write_csv(T, f"{OID}_tests.csv")
    a, b = T.iloc[0], T.iloc[1]
    p1 = "held" if (a.public_share > a.others_share and a.p_fisher_one_sided < 0.05) else ("direction only" if a.public_share > a.others_share else "not held")
    wl = lambda k, n: lc.wilson(k / n, n)  # noqa: E731
    lc.write_summary(OID, [
        ["groups", f"public sector {pub.n}; other five industries n >= 25 {int(oth.n)}; media, entertainment and leisure {int(G[G.role.str.startswith('shown')].n.sum())} shown only",
         "industries (S12, seven groups)"],
        ["p1_public_more_limits", p1, f"P1 (fixed 2026-12-31): has a limit — public sector {a.public_share:.2f} ({int(a.public_yes)} of {int(a.public_yes + a.public_no)}) vs "
                                      f"others {a.others_share:.2f}; one-sided Fisher p {a.p_fisher_one_sided:.4f}; OR {a.odds_ratio:.2f} ({a.or_lo:.2f}–{a.or_hi:.2f})"],
        ["has_limit", f"public {a.public_share:.2f} (95% {wl(a.public_yes, a.public_yes + a.public_no)[0]:.2f}–{wl(a.public_yes, a.public_yes + a.public_no)[1]:.2f}); "
                      f"others {a.others_share:.2f}", f"chi-square {a.chi2:.2f}, p {a.p_chi2:.4f} (min expected {a.min_expected:.1f}); Fisher two-sided {a.p_fisher_two_sided:.4f}"],
        ["keeps_back", f"public {b.public_share:.2f} ({int(b.public_yes)} of {int(b.public_yes + b.public_no)}); others {b.others_share:.2f}",
         f"Fisher two-sided {b.p_fisher_two_sided:.4f}; chi-square {'reported' if b.expected_ok else 'not reported (R15: min expected ' + format(b.min_expected, '.1f') + ')'}"],
        ["dont_know", f"public {int(pub.dont_know)} of {int(pub.n)}; others {int(oth.dont_know)} of {int(oth.n)}", "option 4, left out of both readings"],
        ["industries_has_limit", "; ".join(f"{r.industry} {r.has_limit:.2f}" for r in G.sort_values('has_limit', ascending=False).itertuples()), "share with a limit among yes/no answers, every industry (media shown only)"],
    ])

    # ---- visual: stacked bars of the four answers per industry (hatched segments), public sector first; Wilson interval on 'has a limit'
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.6, 1]})
    ax = axes[0]
    D = G.copy()
    D["label"] = D.industry.map(lambda s: lc.short(s, 30)) + D.role.map(lambda r: "  (focal)" if r == "focal" else ("  (n<25, shown)" if r.startswith("shown") else ""))
    parts = [("no_limit", "No purchase limit", "white", ""), ("limit_share", "Limit, willing to share", lc.C6, ""),
             ("limit_keep_back", "Limit, not willing to share", lc.C1, "//"), ("dont_know", "Don't know / not applicable", lc.GRID, "..")]
    y = np.arange(len(D))
    left = np.zeros(len(D))
    for col, lab, fc, h in parts:
        w = D[col] / D.n
        ax.barh(y, w, left=left, color=fc, hatch=h, edgecolor=lc.INK, lw=0.5, height=0.65, label=lab)
        left += w
    ax.set_yticks(y)
    ax.set_yticklabels(D.label, fontsize=8)
    ax.set_ylim(len(D) - 0.5, -0.5)
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of the industry's decision-makers (counts reconstructed)")
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)
    ax = axes[1]
    for j, (lab, k, m) in enumerate([("Public sector", a.public_yes, a.public_yes + a.public_no), ("Other five industries", a.others_yes, a.others_yes + a.others_no)]):
        p = k / m
        lo, hi = lc.wilson(p, m)
        ax.errorbar(p, j, xerr=[[p - lo], [hi - p]], fmt="D" if j == 0 else "o", color=lc.C2 if j == 0 else lc.INK, capsize=4, ms=7)
        ax.text(p, j - 0.22, f"{p:.2f} ({int(k)} of {int(m)})", ha="center", fontsize=8)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["Public sector", "Other five"], fontsize=8.5)
    ax.set_ylim(1.6, -0.6)
    ax.set_xlim(0, 1)
    ax.set_xlabel("has a purchase limit (options 2–3 of 1–3), 95% Wilson")
    ax.set_title(f"P1 {p1}: one-sided Fisher p {a.p_fisher_one_sided:.3f}", fontsize=9, loc="left")
    fig.suptitle("Does the public sector more often hold a purchase limit? The budget line read for the industry PT107 sees served worse", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IS04 2 × 2 (chi-square where R15 allows; Fisher's exact always) · public sector against the other five industries n >= 25 pooled within Q20 · "
              "counts reconstructed as share × base · groups, not people (R07) · readings INFERRED", y=-0.16)
    lc.save(fig, f"{OID}_limit.svg")


if __name__ == "__main__":
    main()
