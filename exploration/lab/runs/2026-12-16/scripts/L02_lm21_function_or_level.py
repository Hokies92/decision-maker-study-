#!/usr/bin/env python3
"""L20261216-02 — LM21 (new method candidate) Mantel–Haenszel stratified comparison: is the vendor's persona a function or a level?

Rotation and inversion of the vendor's two targeting keys. A vendor writes an 'IT buyer' persona and a 'business buyer' persona, and
separately a 'director' and a 'manager' persona. The source publishes the function × level cross (Level — IT decision-makers, Level —
business decision-makers), so each key can be read inside the other: is an IT-vs-business difference still there among decision-makers of
the same level, and a director-vs-manager difference among decision-makers of the same function? Where the crude difference and the
stratified one part, the persona is reading the other key (confounding; Simpson 1951); where strata disagree, the key works differently by
level or function (heterogeneity).

Method (fixed before results): for every field of L20261215-09 (77 fields, DS02 or DS03 combinations, one share per field — the same list),
(A) function within level: strata Director and Manager (IT director 70 / business director 81; IT manager 44 / business manager 30 — the only
levels where both function groups have n >= 25; IT vice presidents 12 and business C-level 18 are below R05 and not compared); exposed = IT.
(B) level within function: Director vs Manager in the IT stratum (70 / 44) and the business stratum (81 / 30); exposed = Director.
Crude odds ratio on the published whole groups (A: ITDM 160 vs BDM 159; B: Director 151 vs Manager 74) and on the strata pooled; the
Mantel–Haenszel common odds ratio (Mantel & Haenszel 1959) with the Robins–Breslow–Greenland interval, the MH chi-square and the
Breslow–Day test of homogeneity with Tarone's correction. Change-in-estimate flag when the MH odds ratio differs from the crude odds ratio of the same people
(strata pooled) by more than 10% on the ratio scale (Greenland 1989; Maldonado & Greenland 1993). BH across the fields within each analysis. A test
is reported only when every expected count in every stratum is >= 5 (R15). Counts reconstructed as round(share × base).
Every comparison is on ONE field between non-overlapping groups (R01, R06); groups, not people (R07). No respondent is given a level or
function: the cross is the source's own published groups.
Writes outputs/L20261216-02_strata.csv, _strata.svg, _summary.csv.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2_contingency  # noqa: E402

OID = "L20261216-02"
FIELDS = ([(f"S5_{i}", None, "DS02", "Target") for i in range(1, 6)] + [(f"Q1_{i}", None, "DS02", "Baseline") for i in range(1, 11)]
          + [(f"Q3_{i}", [4], "DS03", "Access") for i in range(1, 7)] + [(f"Q4_{i}", [4], "DS03", "Access") for i in range(1, 5)]
          + [(f"Q7_{i}", None, "DS02", "Access") for i in range(1, 8)]
          + [(f"Q8_{i}", [4], "DS03", "Agree") for i in range(1, 8)] + [("Q9", [4], "DS03", "Agree"), ("Q10", [4], "DS03", "Agree")]
          + [(f"Q11_{i}", None, "DS02", "Agree") for i in range(1, 7)]
          + [(f"Q12_{i}", [3, 4], "DS03", "Vision") for i in range(1, 10)] + [(f"Q13_{i}", [3], "DS03", "Vision") for i in range(1, 10)]
          + [(f"Q15_{i}", None, "DS02", "Vision") for i in range(1, 7)] + [("Q16", [4], "DS03", "Vision")]
          + [(f"Q19_{i}", [1], "DS03", "Case") for i in (1, 2, 3, 5, 6)])
A = {"name": "function within level", "exposed": "IT", "unexposed": "business",
     "strata": [("Director", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-BUS-DIRECTOR"), ("Manager", "C-LEVEL-IT-MANAGER", "C-LEVEL-BUS-MANAGER")],
     "crude": ("C-FUNCTION-ITDM", "C-FUNCTION-BDM")}
B = {"name": "level within function", "exposed": "Director", "unexposed": "Manager",
     "strata": [("IT", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-MANAGER"), ("business", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-MANAGER")],
     "crude": ("C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER")}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for f, _, m, _ in FIELDS:
        assert f"{m}:{f}" in valid and f"IS03:{f}" in valid, f
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    gpi = gp.set_index(["item", "cohort"]).sort_index()

    def kn(f, opts, g):
        q = gpi.loc[(f, g)]
        q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
        base = int(round(float(q.base.iloc[0])))
        if opts is None:
            s = float(q.share_f.iloc[0])
        else:
            t = q.dropna(subset=["o"]).set_index("o").share_f
            s = float(sum(float(t.get(float(o), 0.0)) for o in opts))
        return int(round(s * base)), base, s

    rows = []
    for an in (A, B):
        for f, opts, m, gate in FIELDS:
            strata, ok = [], True
            rec = {"analysis": an["name"], "field": f, "question": f.split("_")[0], "gate": gate, "answer_counted": "selected" if opts is None else "+".join(map(str, opts)),
                   "combo_id": f"IS03:{f}", "item_label_VERBATIM": lc.item_text(f, qm)}
            for sname, ge, gu in an["strata"]:
                ke, ne, se = kn(f, opts, ge)
                ku, nu, su = kn(f, opts, gu)
                strata.append((ke, ne - ke, ku, nu - ku))
                rec[f"{sname}_{an['exposed']}_share"] = round(se, 4)
                rec[f"{sname}_{an['unexposed']}_share"] = round(su, 4)
                rec[f"{sname}_n"] = f"{ne}/{nu}"
                o, lo, hi = lc.odds_ratio(ke, ne - ke, ku, nu - ku)
                rec[f"{sname}_or"] = round(o, 4)
            ce, cu = an["crude"]
            ke, ne, se = kn(f, opts, ce)
            ku, nu, su = kn(f, opts, cu)
            o, lo, hi = lc.odds_ratio(ke, ne - ke, ku, nu - ku)
            T = np.array([[ke, ne - ke], [ku, nu - ku]], float)
            if min(T.sum(0)) > 0:
                chi, p, _, ex = chi2_contingency(T, correction=False)
                emin = float(ex.min())
            else:
                p, emin = float("nan"), 0.0
            rec.update({"crude_exposed_share": round(se, 4), "crude_unexposed_share": round(su, 4), "crude_n": f"{ne}/{nu}", "crude_or": round(o, 4),
                        "crude_or_lo": round(lo, 4), "crude_or_hi": round(hi, 4), "crude_p": float(f"{p:.6g}"), "crude_r15_ok": emin >= 5})
            pooled = [sum(s[i] for s in strata) for i in range(4)]
            po, _, _ = lc.odds_ratio(*pooled)
            rec["pooled_strata_or"] = round(po, 4)
            mh = lc.mantel_haenszel(strata)
            rec.update({"mh_or": round(mh["or_mh"], 4), "mh_or_lo": round(mh["ci_lo"], 4), "mh_or_hi": round(mh["ci_hi"], 4), "mh_p": float(f"{mh['p_mh']:.6g}"),
                        "bd_chi2": round(mh["bd_chi2"], 4), "bd_p": float(f"{mh['p_bd']:.6g}"), "strata_min_expected": round(mh["min_expected"], 2),
                        "strata_r15_ok": mh["min_expected"] >= 5})
            rec["change_in_estimate"] = round(abs(math.log(mh["or_mh"]) - math.log(po)), 4) if mh["or_mh"] > 0 and math.isfinite(mh["or_mh"]) else float("nan")
            rec["whole_vs_strata_shift"] = round(abs(math.log(po) - math.log(o)), 4)
            rec["confounding_flag_10pct"] = bool(rec["change_in_estimate"] > math.log(1.1)) if math.isfinite(rec["change_in_estimate"]) else False
            rows.append(rec)
    D = pd.DataFrame(rows)
    for an in (A["name"], B["name"]):
        s = D.analysis == an
        for col, okc in (("crude_p", "crude_r15_ok"), ("mh_p", "strata_r15_ok"), ("bd_p", "strata_r15_ok")):
            m = s & D[okc]
            D.loc[m, col + "_bh"] = [float(f"{x:.6g}") for x in lc.bh(D.loc[m, col])]
    lc.write_csv(D, f"{OID}_strata.csv")

    def tally(an):
        d = D[D.analysis == an]
        c = d[d.crude_r15_ok & (d.crude_p_bh < 0.05)]
        mh = d[d.strata_r15_ok & (d.mh_p_bh < 0.05)]
        bd = d[d.strata_r15_ok & (d.bd_p_bh < 0.05)]
        bd_raw = d[d.strata_r15_ok & (d.bd_p < 0.05)]
        lost = c[~c.field.isin(mh.field)]
        gained = mh[~mh.field.isin(c.field)]
        conf = d[d.confounding_flag_10pct & d.strata_r15_ok]
        rev = d[d.strata_r15_ok & (np.sign(np.log(d.pooled_strata_or)) != np.sign(np.log(d.mh_or))) & (d.pooled_strata_or.sub(1).abs() > 0.1)]
        return d, c, mh, bd, bd_raw, lost, gained, conf, rev

    out = []
    for an, key, sn in ((A["name"], "function", ["Director", "Manager"]), (B["name"], "level", ["IT", "business"])):
        d, c, mh, bd, bd_raw, lost, gained, conf, rev = tally(an)
        fmt = lambda x: "; ".join(f"{r.field} crude OR {r.crude_or:.2f} (strata pooled {r.pooled_strata_or:.2f}) → MH {r.mh_or:.2f}" for r in x.itertuples()) or "none"
        out += [[f"{key}_fields_tested", int(d.strata_r15_ok.sum()), f"of {len(d)} fields (every stratum expected count >= 5)"],
                [f"{key}_crude_bh", len(c), fmt(c)],
                [f"{key}_mh_bh", len(mh), fmt(mh)],
                [f"{key}_lost_after_stratifying", len(lost), fmt(lost)],
                [f"{key}_gained_after_stratifying", len(gained), fmt(gained)],
                [f"{key}_heterogeneity_bh", len(bd), "; ".join(f"{r.field} BD p {r.bd_p:.3g}" for r in bd.itertuples()) or "none"],
                [f"{key}_heterogeneity_unadjusted", len(bd_raw), "; ".join(f"{r['field']} ({lc.short(r['item_label_VERBATIM'], 40)}) BD p {r['bd_p']:.3g}; stratum ORs "
                                                                            + " / ".join(f"{s} {r[s + '_or']:.2f}" for s in sn) for _, r in bd_raw.iterrows()) or "none"],
                [f"{key}_change_in_estimate_over_10pct", len(conf), f"MH vs the crude OR of the same people (strata pooled); median |log pooled − log MH| {d.change_in_estimate.median():.3f}; "
                 f"whole groups vs the stratified subset: median |log| shift {d.whole_vs_strata_shift.median():.3f}"],
                [f"{key}_direction_reversed", len(rev), fmt(rev)]]
    coh_ = lc.cohorts()
    out.append(["composition_c_level_it_share", round(34 / 52, 4), f"IT decision-makers among the C-level (34 of 52) vs among all 319 (160 of 319 = {160 / 319:.3f}); vice presidents: {12 / 42:.3f} IT"])
    lc.write_summary(OID, out)

    # ---- visual: crude log OR (whole groups) vs MH log OR, one panel per analysis; marker fill = MH BH < 0.05; × = Breslow–Day p < 0.05
    lc.setup_plot()
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.2))
    gm = {"Target": ("o", lc.C6), "Baseline": ("s", lc.C5), "Access": ("D", lc.C2), "Agree": ("^", lc.C1), "Vision": ("v", lc.C3), "Case": ("P", lc.C4)}
    for ax, (an, ttl, ex, ux) in zip(axs, ((A["name"], "IT vs business, crude and within level", "IT", "business"),
                                           (B["name"], "Director vs manager, crude and within function", "director", "manager"))):
        d = D[(D.analysis == an) & D.strata_r15_ok]
        lim = 1.6
        ax.plot([-lim, lim], [-lim, lim], color=lc.MUTED, lw=0.8, ls="--")
        ax.axhline(0, color=lc.GRID, lw=0.8)
        ax.axvline(0, color=lc.GRID, lw=0.8)
        for g, (m, c) in gm.items():
            x = d[d.gate == g]
            sig = x.mh_p_bh < 0.05
            ax.scatter(np.log(x.crude_or[~sig]), np.log(x.mh_or[~sig]), marker=m, facecolors="none", edgecolors=c, s=34, lw=1.1, label=g)
            ax.scatter(np.log(x.crude_or[sig]), np.log(x.mh_or[sig]), marker=m, color=c, edgecolors=lc.INK, s=46, lw=0.6)
            h = x[x.bd_p < 0.05]
            ax.scatter(np.log(h.crude_or), np.log(h.mh_or), marker="x", color=lc.INK, s=70, lw=1.1)
        for r in d.assign(k=np.log(d.mh_or).abs() + np.log(d.crude_or).abs()).sort_values("k", ascending=False).head(6).itertuples():
            ax.annotate(r.field, (math.log(r.crude_or), math.log(r.mh_or)), xytext=(4, 3), textcoords="offset points", fontsize=7.5)
        for r in d[d.bd_p < 0.05].itertuples():
            ax.annotate(r.field, (math.log(r.crude_or), math.log(r.mh_or)), xytext=(4, -9), textcoords="offset points", fontsize=7.5, fontweight="bold")
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_xlabel(f"crude log odds ratio, whole groups ({ex} vs {ux})")
        ax.set_ylabel(f"Mantel–Haenszel log odds ratio, within strata")
        ax.set_title(ttl, loc="left", fontsize=10.5)
        ax.text(-lim + 0.05, lim - 0.05, f"right/up: {ex} higher", va="top", fontsize=8, color=lc.MUTED)
    axs[0].legend(loc="lower right", fontsize=7.5, frameon=False, title="gate (filled = MH BH < 0.05)", title_fontsize=7.5)
    lc.footer(fig, f"{OID} · LM21 Mantel–Haenszel common odds ratio with Breslow–Day (Tarone) homogeneity (× = strata disagree, p < 0.05 unadjusted) · strata: Director and "
                   "Manager (function within level); IT and business (level within function) — the only cells of the published cross with n >= 25 on both sides · "
                   "points on the diagonal: the key reads the same inside the other; off it: the crude difference carries the other key · counts reconstructed · groups, not people (R07)")
    lc.save(fig, f"{OID}_strata.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
