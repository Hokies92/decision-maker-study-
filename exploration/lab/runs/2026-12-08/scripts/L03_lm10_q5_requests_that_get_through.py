#!/usr/bin/env python3
"""L20261208-03 — LM10 (new method candidate) weighted distribution with a banded weight and bound sensitivity, rotated from
meetings (Q6, L20261207-02) to screening (Q5): if a vendor sends the
same number of meeting requests to every decision-maker, whose requests reach the decision-maker — compared with who the
decision-makers are?

Question: Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or
administrative staff member?' (VERBATIM; five bands, 0%-20% … 81%-100%).
Method: LM10 (new method candidate, exploration/lab/method_candidates.csv) — a weighted distribution f_w(x) = w(x)·f(x) / E[w]
(Patil & Rao 1978), here with a weight known only to a band, so every result is computed at the band midpoint and at both band
bounds and a direction is reported only where all three agree (partial identification: Manski 2003). LM07 (size-biased, 2026-12-07)
does not apply: its first prerequisite is a count field with a DS05 combination, and Q5 is a banded percentage (DS01, IS04 in
valid.csv). Here w is the pass-through rate, 1 − the screened share. Model assumption (INFERRED,
stated on the visual): every decision-maker receives the same number of requests, and a request reaches them unless screened,
at the midpoint of their band (0.9, 0.7, 0.5, 0.3, 0.1). Sensitivity: the same with every band at its lower and at its upper
screened bound (pass-through 1.0 … 0.2 and 0.8 … 0.0). Inversion operation: the vendor's view through the requests that get
through, set against the decision-makers' population (the 319 asked). Rotation of PT19 (candidate, one question so far: Q6) to
a second question; Q5 is weighted by itself only — never combined with Q6 or any other question (R01).
Within each non-overlapping dimension: each group's share of decision-makers (n_g / N) and of requests reaching a decision-maker
(Σ n_g·E_g[w] / Σ n·E[w]), with a 95% percentile bootstrap interval (groups resampled independently, 10,000 times, fixed seed).
Groups below n = 25 enter the totals, are shown, never described (R05). Group-level (R07). No respondent is given a role level or
stakeholder type. Counts reconstructed as round(share × n).
Combinations: method candidate LM10 on Q5 (not in the engine); DS01:Q5 and IS04:Q5 in valid.csv.
'More' or 'less reached' requires the bootstrap interval to exclude the group's share of decision-makers AND the same direction at
the midpoint and both bounds.
Writes outputs/L20261208-03_reach_by_band.csv, outputs/L20261208-03_group_mix.csv, outputs/L20261208-03_reach.svg,
outputs/L20261208-03_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L03_lm07_q5_requests_that_get_through.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-03"
B = 10000
BANDS = {1.0: "0%-20%", 2.0: "21%-40%", 3.0: "41%-60%", 4.0: "61%-80%", 5.0: "81%-100%"}
PASS = {"midpoint": {1.0: 0.9, 2.0: 0.7, 3.0: 0.5, 4.0: 0.3, 5.0: 0.1},
        "lower screened bound": {1.0: 1.0, 2.0: 0.79, 3.0: 0.59, 4.0: 0.39, 5.0: 0.19},
        "upper screened bound": {1.0: 0.8, 2.0: 0.6, 3.0: 0.4, 4.0: 0.2, 5.0: 0.0}}
SHOW_DIMS = ["D-LEVEL", "D-FUNCTION", "D-REGION", "D-CONTACTFREQ", "D-EMPLOYEES"]


def bands(gp, cid, n):
    q = gp[(gp["item"] == "Q5") & (gp.cohort == cid)].dropna(subset=["o"]).sort_values("o")
    return np.repeat(q.o.to_numpy(), [int(round(float(s) * n)) for s in q.share_f])


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    rng = np.random.default_rng(20261208)
    N = int(coh.loc[lc.ALL, "n_i"])
    x = bands(gp, lc.ALL, N)
    rows = []
    for basis, wmap in PASS.items():
        w = np.vectorize(wmap.get)(x)
        for b, lab in BANDS.items():
            m = x == b
            rows.append({"basis": basis, "screened_band_VERBATIM": lab, "pass_through": wmap[b], "decision_makers": int(m.sum()),
                         "share_of_decision_makers": round(m.mean(), 4), "share_of_requests_reaching": round(w[m].sum() / w.sum(), 4)})
    W = pd.DataFrame(rows)
    lc.write_csv(W, f"{OID}_reach_by_band.csv")

    grows = []
    for d in lc.exclusive_dims():
        cids = [c for c in coh.index[coh.dimension_id == d]]
        xs = {c: bands(gp, c, int(coh.loc[c, "n_i"])) for c in cids}
        xs = {c: v for c, v in xs.items() if len(v)}
        if len(xs) < 2:
            continue
        tot_n = sum(len(v) for v in xs.values())
        res = {}
        for basis, wmap in PASS.items():
            ws = {c: np.vectorize(wmap.get)(v) for c, v in xs.items()}
            tot_w = sum(v.sum() for v in ws.values())
            res[basis] = {c: ws[c].sum() / tot_w for c in xs}
            if basis == "midpoint":
                boots = {c: rng.choice(v, size=(B, len(v)), replace=True).sum(axis=1) for c, v in ws.items()}
                bt = sum(boots.values())
                ci = {c: (np.percentile(boots[c] / bt, 2.5), np.percentile(boots[c] / bt, 97.5)) for c in xs}
                mean_pass = {c: ws[c].mean() for c in xs}
        for c, v in xs.items():
            sd = len(v) / tot_n
            grows.append({"dimension": d, "dimension_name": dims.loc[d, "name"], "cohort": c, "group": lc.label(c, coh, dims, short=True), "n": len(v),
                          "usable": len(v) >= lc.MIN_N, "share_screened_over_60": round(float((v >= 4).mean()), 4), "mean_pass_through": round(float(mean_pass[c]), 4),
                          "share_of_decision_makers": round(sd, 4), "share_of_requests_reaching": round(res["midpoint"][c], 4),
                          "reach_lo": round(float(ci[c][0]), 4), "reach_hi": round(float(ci[c][1]), 4),
                          "reach_lower_bound_basis": round(res["lower screened bound"][c], 4), "reach_upper_bound_basis": round(res["upper screened bound"][c], 4),
                          "representation_index": round(res["midpoint"][c] / sd, 4),
                          "direction_same_all_bases": bool(np.sign(res["midpoint"][c] - sd) == np.sign(res["lower screened bound"][c] - sd) == np.sign(res["upper screened bound"][c] - sd))})
    G = pd.DataFrame(grows)
    lc.write_csv(G, f"{OID}_group_mix.csv")

    Gu = G[G.usable]
    over = Gu[(Gu.reach_lo > Gu.share_of_decision_makers) & Gu.direction_same_all_bases]
    under = Gu[(Gu.reach_hi < Gu.share_of_decision_makers) & Gu.direction_same_all_bases]
    w = W[W.basis == "midpoint"].set_index("screened_band_VERBATIM")
    lv = G[G.dimension == "D-LEVEL"].set_index("group")
    rg = G[G.dimension == "D-REGION"].set_index("group")
    wall = np.vectorize(PASS["midpoint"].get)(x)
    lc.write_summary(OID, [
        ["mean_pass_through_all", round(float(wall.mean()), 4), "average share of a vendor's requests that reach the decision-maker (midpoint model)"],
        ["share_screened_over_60", round(float((x >= 4).mean()), 4), "decision-makers whose staff screen out more than 60% of requests"],
        ["heavily_screened_share_of_reach", round(float(w.loc[["61%-80%", "81%-100%"], "share_of_requests_reaching"].sum()), 4),
         f"their share of requests that get through; lower / upper bound basis {W[(W.basis == 'lower screened bound') & W.screened_band_VERBATIM.isin(['61%-80%', '81%-100%'])].share_of_requests_reaching.sum():.4f} / "
         f"{W[(W.basis == 'upper screened bound') & W.screened_band_VERBATIM.isin(['61%-80%', '81%-100%'])].share_of_requests_reaching.sum():.4f}"],
        ["lightly_screened_share_of_dm", round(float(w.loc["0%-20%", "share_of_decision_makers"]), 4), f"screen out 20% or less; share of requests reaching: {w.loc['0%-20%', 'share_of_requests_reaching']:.4f}"],
        ["level_mix", "; ".join(f"{g} {lv.loc[g, 'share_of_decision_makers']:.3f}→{lv.loc[g, 'share_of_requests_reaching']:.3f} ({lv.loc[g, 'reach_lo']:.3f}–{lv.loc[g, 'reach_hi']:.3f})"
                                for g in ["Manager", "Director", "Vice president", "C-level"]), "share of decision-makers → share of requests reaching; 95% bootstrap"],
        ["level_pass_through", "; ".join(f"{g} {lv.loc[g, 'mean_pass_through']:.2f}" for g in ["Manager", "Director", "Vice president", "C-level"]), "mean pass-through by level"],
        ["region_mix", "; ".join(f"{g} {rg.loc[g, 'share_of_decision_makers']:.3f}→{rg.loc[g, 'share_of_requests_reaching']:.3f}" for g in rg.index), ""],
        ["groups_usable", len(Gu), ""],
        ["groups_over_represented", len(over), "; ".join(f"{r.group} ({r.dimension_name})" for r in over.itertuples()) or "none"],
        ["groups_under_represented", len(under), "; ".join(f"{r.group} ({r.dimension_name})" for r in under.itertuples()) or "none"],
        ["direction_stable_all_bases", int(Gu.direction_same_all_bases.sum()), f"of {len(Gu)} usable groups: over/under in the same direction on midpoint, lower and upper bound"],
        ["max_representation_gap_pp", round(float((Gu.share_of_requests_reaching - Gu.share_of_decision_makers).abs().max() * 100), 2),
         "largest difference between a group's share of reach and of decision-makers, percentage points"],
    ])

    # ---- visual: (a) by band; (b) group mix for five dimensions, people vs reach with intervals
    lc.setup_plot()
    fig = plt.figure(figsize=(12.8, 7.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.35], wspace=0.6)
    ax = fig.add_subplot(gs[0])
    labs = list(BANDS.values())
    yy = np.arange(len(labs))
    ax.barh(yy - 0.2, w.loc[labs, "share_of_decision_makers"] * 100, height=0.38, color=lc.C1, label="share of decision-makers")
    ax.barh(yy + 0.2, w.loc[labs, "share_of_requests_reaching"] * 100, height=0.38, color="white", ec=lc.C2, hatch="////", label="share of requests that get through")
    for i, lab in enumerate(labs):
        ax.text(w.loc[lab, "share_of_decision_makers"] * 100 + 0.8, i - 0.2, f"{w.loc[lab, 'share_of_decision_makers'] * 100:.0f}%", va="center", fontsize=8)
        ax.text(w.loc[lab, "share_of_requests_reaching"] * 100 + 0.8, i + 0.2, f"{w.loc[lab, 'share_of_requests_reaching'] * 100:.0f}%", va="center", fontsize=8, color=lc.C2)
    ax.set_yticks(yy)
    ax.set_yticklabels([f"{l} screened" for l in labs])
    ax.invert_yaxis()
    ax.set_xlabel("% (all 319)")
    ax.set_xlim(0, 52)
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title("Q5 share of meeting requests screened out by staff", loc="left", fontsize=9.5)
    ax2 = fig.add_subplot(gs[1])
    S = G[G.dimension.isin(SHOW_DIMS) & G.usable].copy()
    S["o"] = S.dimension.map({d: i for i, d in enumerate(SHOW_DIMS)})
    S = S.sort_values(["o", "share_of_decision_makers"]).reset_index(drop=True)
    yy = np.arange(len(S))
    for i, r in S.iterrows():
        ax2.plot([r.reach_lo * 100, r.reach_hi * 100], [i, i], color=lc.C2, lw=2.2, alpha=0.8)
        ax2.plot(r.share_of_requests_reaching * 100, i, "D", color="white", mec=lc.C2, mew=1.6, ms=6)
        ax2.plot(r.share_of_decision_makers * 100, i, "o", color=lc.C1, ms=6)
        flag = ("more reached" if r.reach_lo > r.share_of_decision_makers else ("less reached" if r.reach_hi < r.share_of_decision_makers else "")) if r.direction_same_all_bases else ""
        if flag:
            ax2.text(max(r.reach_hi, r.share_of_decision_makers) * 100 + 1.5, i, flag, va="center", fontsize=7.5, fontweight="bold")
    ax2.set_yticks(yy)
    ax2.set_yticklabels([f"{lc.short(r.group, 26)} · {lc.short(r.dimension_name, 24)}" for r in S.itertuples()], fontsize=7.8)
    ax2.invert_yaxis()
    ax2.set_xlabel("% within the dimension (● decision-makers; ◇ requests that get through, 95% bootstrap)")
    ax2.grid(axis="x", color=lc.GRID, lw=0.5)
    ax2.set_title("Groups: who the decision-makers are vs whom a vendor's requests reach", loc="left", fontsize=9.5)
    fig.suptitle(f"Staff screening tilts who a vendor reaches only slightly: {len(under)} of {len(Gu)} groups are less reached and {len(over)} more reached beyond the interval "
                 f"(largest gap {Gu.share_of_requests_reaching.sub(Gu.share_of_decision_makers).abs().max() * 100:.1f} points)", x=0.01, ha="left", fontsize=10.3)
    lc.footer(fig, f"{OID} · LM10 weighted distribution with a banded weight (Patil & Rao 1978; bounds after Manski 2003) · MODEL (INFERRED): every decision-maker receives the same number of requests; a request "
              "gets through at 1 − the band midpoint screened; 'more / less reached' only where midpoint and both band bounds agree · Q5 weighted by itself only, never combined with Q6 "
              "(R01) · groups, not people (R07) · groups n < 25 enter totals, not shown · counts reconstructed as round(share × n)", y=0.0)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    lc.save(fig, f"{OID}_reach.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
