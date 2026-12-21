#!/usr/bin/env python3
"""L20261220-02 — DS07 differences between two items of the same question, read inside each headquarters country: what salespeople
frequently arrive with (Q8, Agree), item against item, within France, Germany, the United Kingdom and the United States — and the
order of the seven arrivals in each country beside the order in all 319.

Question (lead of 2026-12-19, PT70). Germany departs from all decision-makers most at Agree, where five of the seven Q8 items were below
0.05 (L20261219-03). Divergence says Germany is different; it does not say how. Rotated inside the country: in Germany, which arrival leads
and which trails — and is the gap between the vendor's side (products) and the decision-maker's side (their business, their issues) the
same as elsewhere?

Method: DS07 (register; difference between two items of the same question): every pair of the seven Q8 items (21 pairs), cut at
'Frequently' (option 4, the engine's __topbox headline), inside one group at a time. A difference counts as robust only beyond 1.96 × the
worst-case standard error for two shares of the same people (bound_check: Cauchy–Schwarz; the standard adopted at Scott's review of
2026-12-03), so no assumption about within-person correlation is needed (R04 not engaged). Order agreement between a country's ranking of
the seven items and all 319's: Kendall's tau (descriptive; the ranks are of shares, not of people). Countries are never compared with one
another by a test (R06 not engaged): each is read inside itself, beside all 319. Canada (7) is below n = 25 and left out (R05).
Engine combinations (valid.csv, checked): DS07:Q8_i__topbox+Q8_j__topbox for all 21 pairs.
Writes outputs/L20261220-02_pairs.csv, _order.csv, _dots.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L02_ds07_q8_inside_country.py
"""
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import kendalltau  # noqa: E402

OID = "L20261220-02"
ITEMS = [f"Q8_{k}" for k in range(1, 8)]
SHORT = {"Q8_1": "their company and products", "Q8_2": "my industry", "Q8_3": "my specific business", "Q8_4": "my role and responsibilities",
         "Q8_5": "my issues and where they can help", "Q8_6": "prepared for my questions", "Q8_7": "examples or case studies"}
SIDE = {"Q8_1": "vendor", "Q8_7": "vendor", "Q8_2": "customer", "Q8_3": "customer", "Q8_4": "customer", "Q8_5": "customer", "Q8_6": "meeting"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    countries = [c for c in coh.index if coh.loc[c, "dimension_id"] == "D-COUNTRY" and lc.usable(c, coh)]
    groups = [lc.ALL] + countries
    share = {(g, i): lc.top_share(gp, i, g, [4]) for g in groups for i in ITEMS}
    rows = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        for a, b in combinations(ITEMS, 2):
            c1, c2 = f"DS07:{a}__topbox+{b}__topbox", f"DS07:{b}__topbox+{a}__topbox"
            combo = c1 if c1 in valid else c2
            assert combo in valid, combo
            d, se, robust = lc.bound_check(share[(g, a)], share[(g, b)], n)
            rows.append({"cohort": g, "group": lc.label(g, coh, short=True), "n": n, "item_a": a, "item_b": b, "share_a": round(share[(g, a)], 4),
                         "share_b": round(share[(g, b)], 4), "diff_a_minus_b": round(share[(g, a)] - share[(g, b)], 4), "worst_case_se": round(se, 4),
                         "robust": bool(robust), "leader": (a if share[(g, a)] > share[(g, b)] else b) if robust else "", "combo_id": combo})
    Pp = pd.DataFrame(rows)
    lc.write_csv(Pp, f"{OID}_pairs.csv")
    ref = [share[(lc.ALL, i)] for i in ITEMS]
    orows = []
    for g in groups:
        s = pd.Series({i: share[(g, i)] for i in ITEMS})
        rk = s.rank(ascending=False, method="min").astype(int)
        tau = kendalltau([share[(g, i)] for i in ITEMS], ref).statistic if g != lc.ALL else 1.0
        wins = Pp[(Pp.cohort == g) & Pp.robust].leader.value_counts()
        losses = {i: int(((Pp.cohort == g) & Pp.robust & ((Pp.item_a == i) | (Pp.item_b == i)) & (Pp.leader != i)).sum()) for i in ITEMS}
        for i in ITEMS:
            orows.append({"cohort": g, "group": lc.label(g, coh, short=True), "n": int(coh.loc[g, "n_i"]), "item": i, "item_text_VERBATIM": lc.item_text(i, qm),
                          "side_INFERRED": SIDE[i], "frequently": round(s[i], 4), "rank": int(rk[i]), "robust_wins": int(wins.get(i, 0)), "robust_losses": losses[i],
                          "kendall_tau_vs_all_319": round(float(tau), 4)})
    O = pd.DataFrame(orows)
    lc.write_csv(O, f"{OID}_order.csv")

    def order_txt(g):
        o = O[O.cohort == g].sort_values(["rank", "item"])
        return "; ".join(f"{r.rank}. {SHORT[r.item]} {r.frequently:.2f}" for r in o.itertuples())

    out = [["groups", len(countries), "headquarters countries with n >= 25 (Canada 7 left out, R05); all 319 as reference"],
           ["order_all_319", order_txt(lc.ALL), "rank by share 'frequently'"]]
    for g in countries:
        nm = coh.loc[g, "label"].replace(" ", "_")
        pg = Pp[Pp.cohort == g]
        o = O[O.cohort == g]
        gap = pg[(pg.item_a == "Q8_1") & (pg.item_b == "Q8_3")].iloc[0]
        out += [[f"order_{nm}", order_txt(g), f"n {int(coh.loc[g, 'n_i'])}; Kendall tau with all 319 {o.kendall_tau_vs_all_319.iloc[0]:.2f}"],
                [f"robust_{nm}", int(pg.robust.sum()), "of 21 pairs beyond the worst-case bound: " + ("; ".join(f"{SHORT[r.leader]} > {SHORT[r.item_b if r.leader == r.item_a else r.item_a]} ({abs(r.diff_a_minus_b):.2f})"
                                                                                                         for r in pg[pg.robust].sort_values('diff_a_minus_b', key=abs, ascending=False).itertuples()) or "none")],
                [f"products_vs_business_{nm}", round(float(gap.diff_a_minus_b), 4), f"Q8_1 − Q8_3 = {gap.share_a:.2f} − {gap.share_b:.2f}; worst-case SE {gap.worst_case_se:.3f}; robust {gap.robust}"]]
    a3 = Pp[(Pp.cohort == lc.ALL)]
    g3 = a3[(a3.item_a == "Q8_1") & (a3.item_b == "Q8_3")].iloc[0]
    out += [["robust_all_319", int(a3.robust.sum()), "of 21 pairs beyond the worst-case bound"],
            ["products_vs_business_all_319", round(float(g3.diff_a_minus_b), 4), f"Q8_1 − Q8_3 = {g3.share_a:.2f} − {g3.share_b:.2f}; robust {g3.robust}"],
            ["products_first", "; ".join(f"{coh.loc[g, 'label'] if g != lc.ALL else 'All 319'} {'yes' if O[(O.cohort == g) & (O.item == 'Q8_1')].iloc[0]['rank'] == 1 else 'no'}" for g in groups),
             "is 'their company and products' the most frequent arrival?"]]
    lc.write_summary(OID, out)

    # ---- visual: one row per item (all-319 order), one column per group; share printed in every cell; rank in brackets; robust leaders
    #      marked by a filled marker, items never ahead beyond the bound by an open marker (shape, not colour alone)
    lc.setup_plot()
    order = sorted(ITEMS, key=lambda i: -share[(lc.ALL, i)])
    fig, axes = plt.subplots(1, len(groups), figsize=(3.2 * len(groups) + 2.5, 6.2), sharey=True)
    for ax, g in zip(axes, groups):
        o = O[O.cohort == g].set_index("item").loc[order]
        for y, (i, r) in enumerate(o.iterrows()):
            col = lc.C2 if SIDE[i] == "vendor" else (lc.C1 if SIDE[i] == "customer" else lc.C3)
            mk = "s" if SIDE[i] == "vendor" else ("o" if SIDE[i] == "customer" else "D")
            ax.plot([0, r.frequently], [y, y], color=lc.GRID, lw=3)
            ax.plot(r.frequently, y, marker=mk, ms=8, mfc=col if r.robust_wins > 0 else "white", mec=lc.INK, ls="none")
            ax.text(r.frequently + 0.03, y, f"{r.frequently:.2f} (#{r['rank']})", va="center", fontsize=8)
        ax.set_xlim(0, 0.95)
        tau = o.kendall_tau_vs_all_319.iloc[0]
        ax.set_title(f"{'All 319' if g == lc.ALL else coh.loc[g, 'label']} (n {int(coh.loc[g, 'n_i'])})" + ("" if g == lc.ALL else f"\nKendall tau with all 319: {tau:.2f}"),
                     loc="left", fontsize=9.5)
        ax.set_xlabel("Share 'frequently'")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    axes[0].set_yticks(range(len(order)))
    axes[0].set_yticklabels([f"{i} {SHORT[i]}" for i in order], fontsize=8.4)
    axes[0].set_ylim(len(order) - 0.5, -0.5)
    for lab_, mk, col in (("vendor's side (INFERRED)", "s", lc.C2), ("decision-maker's side (INFERRED)", "o", lc.C1), ("the meeting itself", "D", lc.C3)):
        axes[-1].plot([], [], marker=mk, mfc=col, mec=lc.INK, ls="none", label=lab_)
    axes[-1].plot([], [], marker="o", mfc="white", mec=lc.INK, ls="none", label="open: ahead of no item beyond the worst-case bound")
    axes[-1].legend(fontsize=7.4, frameon=True, framealpha=0.95, loc="lower right")
    fig.suptitle("What salespeople frequently arrive with (Q8, Agree), read inside each headquarters country: item against item, same people", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · DS07 within one question and one group (register) · robust = beyond 1.96 × worst-case SE for two shares of the same people · "
                   "countries never tested against each other (R06 not engaged) · Canada (7) left out (R05) · rank and share printed on every marker", y=0.0)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    lc.save(fig, f"{OID}_dots.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
