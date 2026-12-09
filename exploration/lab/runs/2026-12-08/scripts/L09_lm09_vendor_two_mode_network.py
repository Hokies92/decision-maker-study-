#!/usr/bin/env python3
"""L20261208-09 — LM09 (new method candidate) two-mode network of decision-makers and the vendors they name, signed by frame:
does a vendor have one sales reputation, or is the same vendor one decision-maker's most effective sales team and another's
least effective?

Questions: Q22 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST effective and please
share your thoughts on why.' and Q23 '… LEAST effective …' (VERBATIM, abridged). Vendors as matched in the Phase 5 vendor index
(05_open_ended/index/vendor_mentions.csv; gazetteer matching, INFERRED; names kept and indexed by Scott's decision D5-4).
Method: LM09 two-mode (affiliation) network analysis (Borgatti & Everett 1997; Breiger 1974): decision-makers and vendors are the
two node sets; an edge joins a decision-maker to a vendor they name, signed + (most effective, Q22) or − (least effective, Q23).
Unit: one decision-maker × vendor × frame (a vendor named twice in one answer counts once). Measures: vendors named on each side
and on both; the share of all decision-maker–vendor edges that touch a 'contested' vendor (named on both sides); the
concentration of each side across vendors (Gini 1912; Lorenz curve), with a 95% percentile bootstrap interval (decision-makers
resampled, 5,000 times, fixed seed); for every vendor named by at least 10 decision-makers, the share of its edges that are
'most effective' with a Wilson interval, set beside the share across all vendors (described, not tested: one decision-maker names
several vendors). Decision-makers who name the same vendor on both sides are counted. Inversion operation: the vendor's own view
(one brand, one reputation) set against the field as decision-makers draw it. Written answers only (R08); no respondent is given a
role level or stakeholder type. Holistic lane (network across all written answers that name companies).
Writes outputs/L20261208-09_vendors.csv, outputs/L20261208-09_lorenz.csv, outputs/L20261208-09_vendor_network.svg,
outputs/L20261208-09_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L09_lm09_vendor_two_mode_network.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-09"
B = 5000
MIN_VENDOR = 10


def main():
    vm = lc.rd("05_open_ended/index/vendor_mentions.csv")
    e = vm[vm["item"].isin(["Q22", "Q23"])][["respid", "vendor", "item"]].drop_duplicates()
    e["sign"] = np.where(e["item"] == "Q22", "+", "−")
    dm_best = e[e.sign == "+"].respid.nunique()
    dm_worst = e[e.sign == "−"].respid.nunique()
    V = e.pivot_table(index="vendor", columns="sign", values="respid", aggfunc="nunique", fill_value=0).reindex(columns=["+", "−"], fill_value=0)
    V.columns = ["dm_most_effective", "dm_least_effective"]
    V["dm_total_edges"] = V.sum(axis=1)
    same = e.groupby(["respid", "vendor"]).sign.nunique()
    same = same[same == 2].reset_index().groupby("vendor").respid.nunique()
    V["dm_naming_both_sides"] = same.reindex(V.index).fillna(0).astype(int)
    V["contested"] = (V.dm_most_effective > 0) & (V.dm_least_effective > 0)
    base_share = V.dm_most_effective.sum() / V.dm_total_edges.sum()
    V["share_most_effective"] = (V.dm_most_effective / V.dm_total_edges).round(4)
    lo, hi = zip(*[lc.wilson(r.dm_most_effective / r.dm_total_edges, r.dm_total_edges) for r in V.itertuples()])
    V["wilson_lo"], V["wilson_hi"] = np.round(lo, 4), np.round(hi, 4)
    V["vs_all_vendors"] = np.where(V.dm_total_edges < MIN_VENDOR, "not described (fewer than 10)",
                                   np.where(V.wilson_lo > base_share, "above", np.where(V.wilson_hi < base_share, "below", "overlaps")))
    V = V.sort_values(["dm_total_edges", "dm_most_effective"], ascending=False).reset_index()
    lc.write_csv(V, f"{OID}_vendors.csv")

    # Lorenz curves and Gini with a bootstrap over decision-makers
    rng = np.random.default_rng(20261208)
    rows = []
    gin = {}
    for sgn, name in [("+", "most effective (Q22)"), ("−", "least effective (Q23)")]:
        s = e[e.sign == sgn]
        cnt = s.groupby("vendor").respid.nunique().sort_values().to_numpy()
        gin[sgn] = lc.gini(cnt)
        cum = np.cumsum(cnt) / cnt.sum()
        for i, c in enumerate(cum):
            rows.append({"side": name, "vendor_rank_share": round((i + 1) / len(cnt), 4), "cumulative_mention_share": round(float(c), 4)})
        people = s.respid.unique()
        by = {p: g.vendor.to_numpy() for p, g in s.groupby("respid")}
        bs = []
        for _ in range(B):
            pick = rng.choice(people, size=len(people), replace=True)
            vv = np.concatenate([by[p] for p in pick])
            _, c = np.unique(vv, return_counts=True)
            bs.append(lc.gini(c))
        gin[sgn + "ci"] = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
        top5 = np.sort(cnt)[::-1][:5].sum() / cnt.sum()
        gin[sgn + "top5"] = top5
        gin[sgn + "n"] = len(cnt)
    L = pd.DataFrame(rows)
    lc.write_csv(L, f"{OID}_lorenz.csv")

    big = V[V.dm_total_edges >= MIN_VENDOR]
    cont_edges = V[V.contested].dm_total_edges.sum() / V.dm_total_edges.sum()
    lc.write_summary(OID, [
        ["decision_makers_naming", f"most effective {dm_best}; least effective {dm_worst}", "decision-makers naming at least one vendor in Q22 / Q23"],
        ["edges", int(V.dm_total_edges.sum()), f"decision-maker–vendor edges: most effective {int(V.dm_most_effective.sum())}, least effective {int(V.dm_least_effective.sum())}"],
        ["vendors", len(V), f"most effective side {int((V.dm_most_effective > 0).sum())}; least effective side {int((V.dm_least_effective > 0).sum())}"],
        ["vendors_contested", int(V.contested.sum()), "named on both sides"],
        ["contested_share_of_edges", round(float(cont_edges), 4), "share of all edges that touch a vendor named on both sides"],
        ["base_share_most_effective", round(float(base_share), 4), "share of all edges that are 'most effective'"],
        ["gini_most_effective", round(gin["+"], 4), f"95% bootstrap {gin['+ci'][0]:.3f}–{gin['+ci'][1]:.3f}; top 5 vendors hold {gin['+top5']:.3f} of edges; {gin['+n']} vendors"],
        ["gini_least_effective", round(gin["−"], 4), f"95% bootstrap {gin['−ci'][0]:.3f}–{gin['−ci'][1]:.3f}; top 5 vendors hold {gin['−top5']:.3f} of edges; {gin['−n']} vendors"],
        ["vendors_10_plus", len(big), f"named by >= {MIN_VENDOR} decision-makers; all contested: {bool(big.contested.all())}"],
        ["vendors_10_plus_vs_all", "; ".join(f"{k} {v}" for k, v in big.vs_all_vendors.value_counts().items()), "best share's Wilson interval vs the share across all vendors"],
        ["vendors_10_plus_detail", "; ".join(f"{r.vendor} {r.dm_most_effective}+/{r.dm_least_effective}− ({r.vs_all_vendors})" for r in big.itertuples()), ""],
        ["dm_same_vendor_both_sides", int(V.dm_naming_both_sides.sum()), "decision-maker–vendor pairs named both most and least effective by the same person"],
    ])

    # ---- visual: (a) Lorenz curves; (b) vendors named by >= 10, signed counts with best share
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 6.6), gridspec_kw={"width_ratios": [1, 1.5]})
    for sgn, name, col, ls, mk in [("+", "most effective (Q22)", lc.C1, "-", "o"), ("−", "least effective (Q23)", lc.C2, "--", "v")]:
        x = L[L.side == name]
        a1.plot(np.r_[0, x.vendor_rank_share] * 100, np.r_[0, x.cumulative_mention_share] * 100, ls=ls, color=col, lw=2,
                label=f"{name}: Gini {gin[sgn]:.2f} ({gin[sgn + 'ci'][0]:.2f}–{gin[sgn + 'ci'][1]:.2f})")
    a1.plot([0, 100], [0, 100], color=lc.MUTED, lw=0.8, ls=":")
    a1.set_xlabel("% of vendors named on this side (fewest mentions first)")
    a1.set_ylabel("% of decision-maker–vendor edges")
    a1.legend(loc="upper left", fontsize=8, frameon=False)
    a1.set_title("Concentration: how few vendors hold the mentions", loc="left", fontsize=9.5)
    a1.grid(color=lc.GRID, lw=0.5)
    y = np.arange(len(big))
    a2.barh(y, big.dm_most_effective, color=lc.C1, label="named most effective (Q22)")
    a2.barh(y, -big.dm_least_effective, color="white", ec=lc.C2, hatch="////", label="named least effective (Q23)")
    for i, r in enumerate(big.itertuples()):
        a2.text(r.dm_most_effective + 1, i, f"{r.dm_most_effective}  ·  {r.share_most_effective * 100:.0f}% most effective ({r.vs_all_vendors})", va="center", fontsize=7.6)
        a2.text(-r.dm_least_effective - 1, i, str(r.dm_least_effective), va="center", ha="right", fontsize=7.6, color=lc.C2)
    a2.axvline(0, color=lc.INK, lw=0.8)
    a2.set_yticks(y)
    a2.set_yticklabels(big.vendor, fontsize=8.5)
    a2.invert_yaxis()
    a2.set_xlim(-big.dm_least_effective.max() - 8, big.dm_most_effective.max() + 75)
    a2.set_xlabel(f"decision-makers naming the vendor (share across all vendors: {base_share * 100:.0f}% most effective)")
    a2.legend(loc="lower right", fontsize=8, frameon=False)
    a2.set_title(f"Every vendor named by {MIN_VENDOR}+ decision-makers is named on both sides", loc="left", fontsize=9.5)
    fig.suptitle(f"One brand, two reputations: {int(V.contested.sum())} of {len(V)} vendors are named on both sides, and they carry {cont_edges * 100:.0f}% of all mentions",
                 x=0.01, ha="left", fontsize=10.6)
    lc.footer(fig, f"{OID} · LM09 two-mode (affiliation) network, signed by frame (Borgatti & Everett 1997; Breiger 1974); concentration by Gini / Lorenz (Gini 1912) "
              "with a bootstrap over decision-makers · vendor matching from the Phase 5 index (INFERRED) · counts are mentions, which follow how many decision-makers deal "
              "with a vendor (exposure), not effectiveness · Wilson intervals described, not tested · written answers only (R08)", y=0.0)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    lc.save(fig, f"{OID}_vendor_network.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
