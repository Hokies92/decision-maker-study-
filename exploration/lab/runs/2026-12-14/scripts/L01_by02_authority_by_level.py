#!/usr/bin/env python3
"""L20261214-01 — BY02 probability one group's share exceeds another's: who takes part in which decision, up the org chart.

Question (Target gate, never read by the lab before): the vendor goes high to find the 'economic buyer' with 'signing authority'
(asymmetry lexicon L22). In this study's decision-makers, how does involvement in each decision stage (S5: setting or managing
budgets, requirements definition, choosing or recommending vendors, authorizing purchases, RFP management) change from manager to
C-level — and of those who authorize purchases, how many sit at the top?

Method: BY02 (method register) — independent Beta(1 + k, 1 + n − k) posteriors per group; P(share of the higher level > share of the
lower level) by numerical integration (lab_common.beta_gt). Threshold stated before results: P >= 0.975 or <= 0.025 is 'credible'.
Groups: role level combined (C-level 52, vice president 42, director 151, manager 74), and within IT and business decision-makers;
IT vice presidents (12) and business C-level (18) are shown, never compared (R05). Groups within one dimension do not overlap (R06).
Composition (one item, one base): of the 207 who authorize purchases (S5_4), the share in each level = level count ÷ 207, where the
level counts are reconstructed as round(share × n) and sum to the published 207 (checked) — arithmetic within one item, not across
questions (R01). Beta(1, 1) posterior for that share.
Caution carried from routing R10 (MISSING): the S5 stem pipes a word into 'hS5Piping'; the inserted text is not in the source and may
have differed for IT and business respondents. Screen-out R03: 'Don't know/Not applicable' terminated, so S5_6 is 0 by design.
No respondent is given a role level or stakeholder type: every number is a group share from the gate profile.
Writes outputs/L20261214-01_pairs.csv, _shares.csv, _authority.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261214-01"
ITEMS = ["S5_1", "S5_2", "S5_3", "S5_4", "S5_5"]
DIMS = {"D-LEVEL": ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"],
        "D-LEVEL-IT": ["C-LEVEL-IT-C-LEVEL", "C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-MANAGER"],
        "D-LEVEL-BUS": ["C-LEVEL-BUS-C-LEVEL", "C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-MANAGER"]}
STAGE_AUTH = "C-STAGE-AUTHORIZING-PURCHASES"


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    share = {}
    rows = []
    for d, groups in DIMS.items():
        for c in groups:
            n = int(coh.loc[c, "n_i"])
            for it in ITEMS:
                s = float(gp[(gp["item"] == it) & (gp.cohort == c)].share_f.iloc[0])
                k = int(round(s * n))
                share[(c, it)] = (k, n)
                post = lc.beta_post(k, n)
                rows.append({"dimension": d, "cohort": c, "group": lc.label(c, coh, short=True), "n": n, "usable": n >= lc.MIN_N, "item": it,
                             "item_text_VERBATIM": lc.item_text(it, qm), "share": round(s, 4), "k_reconstructed": k,
                             "post_mean": round(post["mean"], 4), "post_lo95": round(post["lo"], 4), "post_hi95": round(post["hi"], 4)})
    S = pd.DataFrame(rows)
    lc.write_csv(S, f"{OID}_shares.csv")

    pairs = []
    for d, groups in DIMS.items():
        use = [c for c in groups if lc.usable(c, coh)]
        for i, hi in enumerate(use):
            for lo in use[i + 1:]:
                for it in ITEMS:
                    k1, n1 = share[(hi, it)]
                    k2, n2 = share[(lo, it)]
                    p = lc.beta_gt(k1, n1, k2, n2)
                    pairs.append({"combo_id": f"BY02:{it}", "dimension": d, "higher_level": lc.label(hi, coh, short=True), "lower_level": lc.label(lo, coh, short=True),
                                  "item": it, "share_higher_level": round(k1 / n1, 4), "share_lower_level": round(k2 / n2, 4),
                                  "p_higher_level_greater": round(p, 4),
                                  "credible": "higher level more" if p >= 0.975 else ("lower level more" if p <= 0.025 else "unsettled")})
    P = pd.DataFrame(pairs)
    lc.write_csv(P, f"{OID}_pairs.csv")

    # composition of those who authorize purchases (one item, one base)
    n_auth = int(coh.loc[STAGE_AUTH, "n_i"])
    comp = {c: share[(c, "S5_4")][0] for c in DIMS["D-LEVEL"]}
    total = sum(comp.values())
    cpost = lc.beta_post(comp["C-LEVEL-C-LEVEL"], total)
    below = total - comp["C-LEVEL-C-LEVEL"]
    comb = P[P.dimension == "D-LEVEL"]
    cred = P[P.credible != "unsettled"]
    by_item = {it: "; ".join(f"{lc.label(c, coh, short=True)} {share[(c, it)][0] / share[(c, it)][1]:.3f}" for c in DIMS["D-LEVEL"]) for it in ITEMS}

    def pair(it, a, b, d="D-LEVEL"):
        r = P[(P.dimension == d) & (P["item"] == it) & (P.higher_level == a) & (P.lower_level == b)].iloc[0]
        return f"{a} {r.share_higher_level:.3f} vs {b} {r.share_lower_level:.3f}: P(higher) {r.p_higher_level_greater:.3f}"

    lc.write_summary(OID, [
        ["pairs", len(P), "level pairs × 5 stages within combined, IT and business levels (usable groups only)"],
        ["credible_pairs", len(cred), "; ".join(f"{r.dimension} {r.item} {r.higher_level}>{r.lower_level} {r.p_higher_level_greater:.3f}" if r.credible == "higher level more"
                                                  else f"{r.dimension} {r.item} {r.lower_level}>{r.higher_level} {1 - r.p_higher_level_greater:.3f}" for r in cred.itertuples())],
        ["credible_pairs_combined", int((comb.credible != "unsettled").sum()), f"of {len(comb)} in the combined level dimension"],
        ["authorizers", n_auth, f"published base of 'Authorizing purchases'; level counts reconstructed sum to {total}"],
        ["authorizers_by_level", "; ".join(f"{lc.label(c, coh, short=True)} {v}" for c, v in comp.items()), "counts reconstructed as round(share × n)"],
        ["authorizers_c_level_share", round(comp["C-LEVEL-C-LEVEL"] / total, 4), f"Beta(1,1) posterior 95%: {cpost['lo']:.3f} to {cpost['hi']:.3f}"],
        ["authorizers_below_c_level", below, f"of {total}: {below / total:.3f}"],
        ["authorizing_by_level", by_item["S5_4"], "S5_4 'Authorizing purchases'"],
        ["budgets_by_level", by_item["S5_1"], "S5_1 'Setting or managing budgets'"],
        ["choosing_by_level", by_item["S5_3"], "S5_3 'Choosing/recommending vendors'"],
        ["requirements_by_level", by_item["S5_2"], "S5_2 'Requirements definition'"],
        ["rfp_by_level", by_item["S5_5"], "S5_5 'RFP management'"],
        ["c_vs_director_authorizing", pair("S5_4", "C-level", "Director"), ""],
        ["director_vs_manager_authorizing", pair("S5_4", "Director", "Manager"), ""],
        ["c_vs_director_budgets", pair("S5_1", "C-level", "Director"), ""],
        ["c_vs_director_choosing", pair("S5_3", "C-level", "Director"), ""],
        ["not_compared", "IT Vice president (12); business C-level (18)", "shown, never compared (R05)"],
    ])

    # ---- visual: one panel per stage; levels top to bottom; combined (circle), IT (triangle), business (square)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 5, figsize=(15, 4.4), sharey=True)
    lv = ["C-level", "Vice president", "Director", "Manager"]
    mk = {"D-LEVEL": ("o", lc.C1, "combined", 0.0), "D-LEVEL-IT": ("^", lc.C2, "IT", -0.22), "D-LEVEL-BUS": ("s", lc.C3, "business", 0.22)}
    for ax, it in zip(axes, ITEMS):
        for d, (m, col, lab, off) in mk.items():
            q = S[(S.dimension == d) & (S["item"] == it)]
            for r in q.itertuples():
                y = lv.index(r.group) + off
                face = col if r.usable else "white"
                ax.plot([r.post_lo95, r.post_hi95], [y, y], color=col, lw=1.2, alpha=0.9 if r.usable else 0.5, ls="-" if r.usable else ":")
                ax.plot(r.share, y, marker=m, ms=6.5, mfc=face, mec=col, ls="none", label=lab if (it == ITEMS[0] and r.group == "Director") else None)
                if d == "D-LEVEL":
                    ax.text(r.share, y - 0.3, f"{r.share * 100:.0f}%", ha="center", va="bottom", fontsize=7.5)
        ax.set_title(lc.short(lc.item_text(it, qm), 32), fontsize=9, loc="left")
        ax.set_xlim(0, 1.05)
        ax.set_xticks([0, 0.5, 1])
        ax.set_xticklabels(["0", "50%", "100%"])
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    axes[0].set_yticks(range(4))
    axes[0].set_yticklabels(lv)
    axes[0].set_ylim(3.6, -0.6)
    axes[0].legend(loc="lower left", fontsize=7.5, frameon=False, title="level within", title_fontsize=7.5)
    fig.suptitle(f"Who takes part in which decision (S5), up the org chart — of {total} who authorize purchases, {comp['C-LEVEL-C-LEVEL']} are C-level "
                 f"({comp['C-LEVEL-C-LEVEL'] / total * 100:.0f}%)", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · BY02 Beta(1,1) posteriors, 95% intervals; hollow marker and dotted line = group below n = 25, shown, never compared (R05) · "
              "counts reconstructed from published shares · S5 stem pipes a word that is missing from the source (routing R10): read as one question with caution · "
              "group shares, no respondent given a level", y=0.0)
    lc.save(fig, f"{OID}_authority.svg")
    print(P[P.dimension == "D-LEVEL"].to_string())


if __name__ == "__main__":
    main()
