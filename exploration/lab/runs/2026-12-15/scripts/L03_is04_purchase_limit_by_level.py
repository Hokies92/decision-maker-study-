#!/usr/bin/env python3
"""L20261215-03 — IS04 chi-square test of homogeneity: PT42 (signing authority is not at the top) rotated from the Target gate (S5) to
the Case gate (Q20, purchase limit), and to business decision-makers' part in IT decisions (S6, IS03).

Lead named on 2026-12-14: read authority beside the purchase limit (Q20) by level, and S6 by business level, so that PT42 does not rest
on S5 alone. Three readings, each within one question (R01 not engaged):
  (a) Q20_PurchaseLimit by level — 'No purchase limit' / 'Yes, purchase limit and I'm willing to share' / 'Yes, purchase limit and I'm
      not willing to share' ('Don't know/Not applicable' excluded as non-substantive). IS04 on the three answers within each level
      dimension (combined; IT; business), reported only if every expected count >= 5 (R15); if R15 fails, the test is run on 'no limit'
      vs 'a limit' (the two limit answers pooled) — fallback stated before results. Within the 'limit' answers, the share unwilling to
      say is a ratio of two answers of one question on one base (Wilson interval).
  (b) S6_1–S6_5 (business decision-makers' stages in IT decisions) by business level — IS03 two-proportion tests between business
      vice presidents (30), directors (81) and managers (30); business C-level (18) shown, never compared (R05); BH across the 15 tests.
  (c) Q20 within the decision-stage groups (those who set budgets, define requirements, choose vendors, authorize purchases, manage
      RFPs): these groups overlap (R06), so they are shown with Wilson intervals and never tested against one another.
Writes outputs/L20261215-03_q20.csv, _s6.csv, _tests.csv, _limit.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-03"
FAMS = {"Level — combined": ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"],
        "Level — IT": ["C-LEVEL-IT-C-LEVEL", "C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-MANAGER"],
        "Level — business": ["C-LEVEL-BUS-C-LEVEL", "C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-MANAGER"]}
STAGES = ["C-STAGE-SETTING-OR-MANAGING-BUDGETS", "C-STAGE-REQUIREMENTS-DEFINITION", "C-STAGE-CHOOSING-RECOMMENDING-VENDOR", "C-STAGE-AUTHORIZING-PURCHASES", "C-STAGE-RFP-MANAGEMENT"]
ANS = {1: "No purchase limit", 2: "Limit, willing to share", 3: "Limit, not willing to share"}
S6 = ["S6_1", "S6_2", "S6_3", "S6_4", "S6_5"]


def q20(gp, g):
    q = gp[(gp["item"] == "Q20_PurchaseLimit") & (gp.cohort == g)].dropna(subset=["o"]).set_index("o")
    base = int(round(float(q.base.iloc[0])))
    sh = {int(o): float(q.loc[o, "share_f"]) for o in q.index}
    return base, sh


def two_prop(k1, n1, k2, n2):
    from scipy.stats import norm
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (k1 / n1 - k2 / n2) / se if se > 0 else 0.0
    return z, float(2 * norm.sf(abs(z))), min(n1 * p, n1 * (1 - p), n2 * p, n2 * (1 - p))


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "IS04:Q20_PurchaseLimit" in valid
    for f in S6:
        assert f"IS03:{f}" in valid, f
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    stage_ids = [c for c in coh.index if coh.loc[c, "dimension_id"] == "D-STAGE"]
    # ---- (a) + (c) Q20 shares per group
    rows = []
    for fam, gs in list(FAMS.items()) + [("Decision stage (overlapping; shown only)", stage_ids), ("All", [lc.ALL])]:
        for g in gs:
            base, sh = q20(gp, g)
            cnt = {o: int(round(sh.get(o, 0.0) * base)) for o in (1, 2, 3, 4)}
            sub = cnt[1] + cnt[2] + cnt[3]
            lim = cnt[2] + cnt[3]
            rec = {"family": fam, "cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"], "base": base, "usable_n25": base >= lc.MIN_N,
                   "dont_know_na": cnt[4]}
            for o, nm in ANS.items():
                rec[f"share_{o}_{nm}"] = round(sh.get(o, 0.0), 4)
                rec[f"count_{o}"] = cnt[o]
            lo, hi = lc.wilson(cnt[1] / sub, sub) if sub else (float("nan"), float("nan"))
            rec.update({"substantive_n": sub, "no_limit_share_of_substantive": round(cnt[1] / sub, 4) if sub else "", "no_limit_wilson_lo": round(lo, 4), "no_limit_wilson_hi": round(hi, 4)})
            if lim:
                lo2, hi2 = lc.wilson(cnt[3] / lim, lim)
                rec.update({"with_limit_n": lim, "unwilling_share_of_limit": round(cnt[3] / lim, 4), "unwilling_wilson_lo": round(lo2, 4), "unwilling_wilson_hi": round(hi2, 4)})
            rows.append(rec)
    Q = pd.DataFrame(rows)
    lc.write_csv(Q, f"{OID}_q20.csv")

    tests = []
    for fam, gs in FAMS.items():
        use = Q[(Q.family == fam) & Q.usable_n25]
        T3 = use[["count_1", "count_2", "count_3"]].to_numpy(float)
        ct = lc.chi_test(T3)
        rec = {"reading": "Q20 by level", "family": fam, "groups": "; ".join(use.group), "combo_id": "IS04:Q20_PurchaseLimit"}
        if ct and ct["expected_ok"]:
            rec.update({"table": "3 answers", "chi2": round(ct["chi2"], 3), "df": ct["df"], "p": ct["p"], "min_expected": round(ct["min_expected"], 2), "cramers_v": round(ct["cramers_v"], 4)})
        else:
            T2 = np.c_[T3[:, 0], T3[:, 1] + T3[:, 2]]
            c2 = lc.chi_test(T2)
            rec.update({"table": f"no limit vs a limit (3-answer table failed R15: min expected {ct['min_expected']:.2f})", "chi2": round(c2["chi2"], 3), "df": c2["df"], "p": c2["p"],
                        "min_expected": round(c2["min_expected"], 2), "cramers_v": round(c2["cramers_v"], 4), "r15_ok": c2["expected_ok"],
                        "detectable_w_80pct": round(lc.detectable_w(c2["n"], c2["df"]), 3)})
        tests.append(rec)
    # ---- (b) S6 by business level (IS03)
    s6rows = []
    bl = FAMS["Level — business"]
    for f in S6:
        for g in bl:
            q = gp[(gp["item"] == f) & (gp.cohort == g)]
            base = int(round(float(q.base.iloc[0])))
            sh = float(q.share_f.iloc[0])
            lo, hi = lc.wilson(sh, base)
            s6rows.append({"item": f, "item_label_VERBATIM": lc.item_text(f, qm), "cohort": g, "group": coh.loc[g, "label"], "base": base, "share": round(sh, 4),
                           "count": int(round(sh * base)), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "usable_n25": base >= lc.MIN_N})
    S = pd.DataFrame(s6rows)
    lc.write_csv(S, f"{OID}_s6.csv")
    use_bl = [g for g in bl if S[(S.cohort == g)].base.iloc[0] >= lc.MIN_N]
    for f in S6:
        for i in range(len(use_bl)):
            for j in range(i + 1, len(use_bl)):
                a = S[(S["item"] == f) & (S.cohort == use_bl[i])].iloc[0]
                b = S[(S["item"] == f) & (S.cohort == use_bl[j])].iloc[0]
                z, p, me = two_prop(a["count"], a.base, b["count"], b.base)
                tests.append({"reading": "S6 by business level", "family": "Level — business", "groups": f"{a.group} vs {b.group}", "combo_id": f"IS03:{f}",
                              "item": f, "share_a": a.share, "share_b": b.share, "z": round(z, 3), "p": p, "min_expected": round(me, 2), "r15_ok": me >= 5})
    T = pd.DataFrame(tests)
    s6t = T.reading == "S6 by business level"
    T.loc[s6t, "p_bh"] = lc.bh(T.loc[s6t, "p"].values)
    T["p"] = T.p.map(lambda x: f"{x:.5g}")
    T["p_bh"] = T.p_bh.map(lambda x: "" if pd.isna(x) else f"{x:.5g}")
    lc.write_csv(T, f"{OID}_tests.csv")

    def row(fam, g):
        return Q[(Q.family == fam) & (Q.cohort == g)].iloc[0]
    comb = Q[Q.family == "Level — combined"]
    stg = Q[Q.family.str.startswith("Decision")]
    auth = row("Decision stage (overlapping; shown only)", "C-STAGE-AUTHORIZING-PURCHASES")
    allr = row("All", lc.ALL)
    q20t = T[T.reading == "Q20 by level"]
    s6x = T[s6t]
    s6lead = S.loc[S.groupby("item").share.idxmax()]
    lc.write_summary(OID, [
        ["all_no_limit", allr.no_limit_share_of_substantive, f"of {allr.substantive_n} substantive answers (Wilson {allr.no_limit_wilson_lo}–{allr.no_limit_wilson_hi}); unwilling to say among those with a limit {allr.unwilling_share_of_limit}"],
        ["no_limit_by_level", "; ".join(f"{r.group} {r.no_limit_share_of_substantive} ({r.no_limit_wilson_lo}–{r.no_limit_wilson_hi}, n {r.substantive_n})" for r in comb.itertuples()), "combined levels, share of substantive answers"],
        ["unwilling_by_level", "; ".join(f"{r.group} {r.unwilling_share_of_limit} (of {r.with_limit_n})" for r in comb.itertuples()), "share unwilling to say, among those with a limit"],
        ["q20_tests", "; ".join(f"{r.family}: chi2 {r.chi2}, df {r.df}, p {r.p} ({r.table.split(' (')[0]}; V {r.cramers_v})" for r in q20t.itertuples()), "R15 fallback where stated"],
        ["authorizers_no_limit", auth.no_limit_share_of_substantive, f"those who authorize purchases (n {auth.base}; Wilson {auth.no_limit_wilson_lo}–{auth.no_limit_wilson_hi}); unwilling to say among those with a limit {auth.unwilling_share_of_limit} (of {auth.with_limit_n})"],
        ["stage_groups_no_limit", "; ".join(f"{r.group} {r.no_limit_share_of_substantive}" for r in stg.itertuples()), "overlapping groups: shown, never tested"],
        ["s6_by_business_level", "; ".join(f"{f}: " + ", ".join(f"{r.group} {r.share}" for r in S[S['item'] == f].itertuples()) for f in S6), "business C-level (18) shown only"],
        ["s6_tests", len(s6x), f"p < 0.05: {int((s6x.p.astype(float) < 0.05).sum())}; BH < 0.05: {int((s6x.p_bh.astype(float) < 0.05).sum())}; R15 ok in {int(s6x.r15_ok.sum())}"],
        ["s6_lowest_p", "; ".join(f"{r.item} {r.groups} {float(r.p):.3g} (BH {float(r.p_bh):.3g})" for r in s6x.assign(pp=s6x.p.astype(float)).nsmallest(3, 'pp').itertuples()), ""],
    ])

    # ---- visual: (left) Q20 stacked bars per level + stage groups; (right) S6 by business level dots with intervals
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 5.8), gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.38})
    show = pd.concat([Q[Q.family == "All"], comb, Q[Q.family == "Level — IT"], Q[Q.family == "Level — business"], stg])
    y = np.arange(len(show))
    left = np.zeros(len(show))
    for o, (nm, col, hatch) in zip((1, 2, 3), [("No purchase limit", lc.C3, ""), ("Limit, willing to share", lc.C5, ".."), ("Limit, not willing to share", lc.C2, "//")]):
        v = (show[f"count_{o}"] / show.substantive_n).to_numpy(float)
        a1.barh(y, v, left=left, color=col, hatch=hatch, edgecolor=lc.INK, lw=0.4, label=nm)
        for i, (l, w) in enumerate(zip(left, v)):
            if w >= 0.08:
                a1.text(l + w / 2, i, f"{w * 100:.0f}%", ha="center", va="center", fontsize=7, color="white" if o != 2 else lc.INK)
        left += v
    labs = []
    for r in show.itertuples():
        fam = {"All": "", "Level — combined": "", "Level — IT": "IT · ", "Level — business": "Business · "}.get(r.family, "stage · ")
        labs.append(f"{fam}{lc.short(r.group, 30)} (n {r.substantive_n}){'' if r.usable_n25 else ' — shown only'}")
    a1.set_yticks(y)
    a1.set_yticklabels(labs, fontsize=7.6)
    a1.invert_yaxis()
    a1.set_xlim(0, 1)
    a1.set_xlabel("share of substantive Q20 answers ('Don't know/Not applicable' excluded)", fontsize=8.5)
    a1.legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    for yy in (0.5, 4.5, 8.5, 12.5):
        a1.axhline(yy, color=lc.MUTED, lw=0.6, ls=":")
    a1.set_title("Q20 'Do you have a purchase limit?' — by level and by decision stage", loc="left", fontsize=9.5)
    mk = {"C-LEVEL-BUS-C-LEVEL": "o", "C-LEVEL-BUS-VICE-PRESIDENT": "s", "C-LEVEL-BUS-DIRECTOR": "D", "C-LEVEL-BUS-MANAGER": "^"}
    cols = {"C-LEVEL-BUS-C-LEVEL": lc.MUTED, "C-LEVEL-BUS-VICE-PRESIDENT": lc.C1, "C-LEVEL-BUS-DIRECTOR": lc.C2, "C-LEVEL-BUS-MANAGER": lc.C3}
    for k, g in enumerate(bl):
        d = S[S.cohort == g]
        yy = np.arange(len(S6)) + (k - 1.5) * 0.17
        a2.errorbar(d.share, yy, xerr=[d.share - d.wilson_lo, d.wilson_hi - d.share], fmt=mk[g], color=cols[g], ms=5, lw=0.8, capsize=2,
                    mfc="white" if g == "C-LEVEL-BUS-C-LEVEL" else cols[g], label=f"{coh.loc[g, 'label']} (n {d.base.iloc[0]}){' — shown only' if d.base.iloc[0] < 25 else ''}")
    a2.set_yticks(range(len(S6)))
    a2.set_yticklabels([lc.short(lc.item_text(f, qm).replace("Business Decision Maker - ", ""), 26) for f in S6], fontsize=8)
    a2.invert_yaxis()
    a2.set_xlim(0, 1)
    a2.set_xlabel("share of business decision-makers involved (Wilson 95%)", fontsize=8.5)
    a2.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    a2.set_title("S6 business decision-makers' stages in IT decisions, by level", loc="left", fontsize=9.5)
    fig.suptitle("Signing authority seen at the Case gate: who has no purchase limit, and who takes part in IT decisions, by level", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IS04 chi-square of homogeneity within each level dimension (R15; fallback to 'no limit' vs 'a limit' stated before results) · IS03 two-proportion tests on S6 between "
              "business levels with n >= 25, BH · decision-stage groups overlap (R06): shown, never tested · counts reconstructed as round(share × base) · groups, not people", y=-0.06)
    lc.save(fig, f"{OID}_limit.svg")
    print(T.to_string())
    print(Q[["family", "group", "substantive_n", "no_limit_share_of_substantive", "unwilling_share_of_limit"]].to_string())


if __name__ == "__main__":
    main()
