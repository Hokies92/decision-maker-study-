#!/usr/bin/env python3
"""L20261205-01 — DS02 Share selecting an option: what makes a vendor strategic, seen by IT and by business decision-makers.

Question: at the Baseline gate (no earlier lab run has looked at it), which qualities do decision-makers say make a vendor a
strategic, value-added provider (Q1, several answers) — and does the order hold for IT and for business decision-makers?
Method: DS02 share selecting an option (Agresti 2013) with Wilson 95% intervals (Wilson 1927). Several-answer shares are
never summed (R03). Neighbouring ranks are called separated only if their difference exceeds 1.96 × the worst-case standard
error for two answers of the same people (bound_check, the standard adopted at the 2026-12-03 review). The two functions
are independent groups (R06), each n >= 25 (R05); each option is compared with a two-proportion z-test, Benjamini–Hochberg
across the ten options.
Operation: identity (the decision-maker's own list) and rotation (the stakeholder line: IT vs business). Vendor terms for the
same concept come from the asymmetry lexicon (01_instrument_reconstruction/asymmetry_lexicon.csv, entry L03; INFERRED there).
Combinations: DS02:Q1_1 … DS02:Q1_11 (valid.csv).
Writes outputs/L20261205-01_q1_shares.csv, outputs/L20261205-01_q1_shares.svg, outputs/L20261205-01_summary.csv.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261205-01"
ITEMS = [f"Q1_{i}" for i in range(1, 12)]
GROUPS = [(lc.ALL, "All respondents"), ("C-FUNCTION-ITDM", "IT decision-makers"), ("C-FUNCTION-BDM", "Business decision-makers")]


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv").set_index("entry_id")
    rows = []
    for it in ITEMS:
        r = {"item": it, "option_VERBATIM": lc.item_text(it, qm)}
        for cid, nm in GROUPS:
            n = int(coh.loc[cid, "n_i"])
            s = float(gp[(gp["item"] == it) & (gp.cohort == cid)].share_f.iloc[0])
            lo, hi = lc.wilson(s, n)
            key = {"All respondents": "all", "IT decision-makers": "itdm", "Business decision-makers": "bdm"}[nm]
            r.update({f"{key}_n": n, f"{key}_share": round(s, 4), f"{key}_lo": round(lo, 4), f"{key}_hi": round(hi, 4)})
        rows.append(r)
    D = pd.DataFrame(rows)
    sub = D[D["item"] != "Q1_11"].copy()  # 'Other' kept in the file, not ranked
    sub = sub.sort_values("all_share", ascending=False).reset_index(drop=True)
    sub["rank_all"] = range(1, len(sub) + 1)
    # separation from the next-ranked option (same people: worst-case bound)
    sep = []
    for i in range(len(sub)):
        if i == len(sub) - 1:
            sep.append("")
            continue
        d, se, ok = lc.bound_check(sub.all_share[i], sub.all_share[i + 1], 319)
        sep.append("separated" if ok else "not separated")
    sub["vs_next_rank"] = sep
    sub["vs_top"] = [""] + ["separated" if lc.bound_check(sub.all_share[0], x, 319)[2] else "not separated" for x in sub.all_share[1:]]
    # stakeholder line: two-proportion z, BH over the ten options
    p = []
    for r in sub.itertuples():
        a, b, na, nb = r.itdm_share, r.bdm_share, r.itdm_n, r.bdm_n
        pp = (a * na + b * nb) / (na + nb)
        se = math.sqrt(pp * (1 - pp) * (1 / na + 1 / nb))
        z = (a - b) / se if se > 0 else 0.0
        p.append(2 * norm.sf(abs(z)))
    sub["itdm_minus_bdm_pts"] = ((sub.itdm_share - sub.bdm_share) * 100).round(1)
    sub["p_two_proportion"] = [round(x, 5) for x in p]
    sub["p_bh"] = [round(x, 5) for x in lc.bh(p)]
    sub["differs_bh"] = sub.p_bh < 0.05
    sub["rank_itdm"] = sub.itdm_share.rank(ascending=False, method="min").astype(int)
    sub["rank_bdm"] = sub.bdm_share.rank(ascending=False, method="min").astype(int)
    # lexicon: vendor term for the concept when the option is cited by the lexicon
    vt = {}
    for e in lex.index:
        for it in ITEMS:
            if f"{it} (" in lex.loc[e, "decision_maker_cites"]:
                vt[it] = f"{e}: {lex.loc[e, 'vendor_term']}"
    sub["lexicon_vendor_term_INFERRED"] = sub["item"].map(vt).fillna("")
    other = D[D["item"] == "Q1_11"]
    out = pd.concat([sub, other], ignore_index=True)
    for c in ["rank_all", "rank_itdm", "rank_bdm"]:
        out[c] = out[c].astype("Int64")
    lc.write_csv(out, f"{OID}_q1_shares.csv")

    from scipy.stats import kendalltau
    tau, ptau = kendalltau(sub.itdm_share, sub.bdm_share)
    top = sub.iloc[0]
    lc.write_summary(OID, [
        ["options_ranked", len(sub), "Q1_1–Q1_10; Q1_11 'Other' kept in file, not ranked"],
        ["top_option", top["item"], top.option_VERBATIM],
        ["top_share", top.all_share, "all respondents"],
        ["second_option", sub.iloc[1]["item"], sub.iloc[1].option_VERBATIM],
        ["second_share", sub.iloc[1].all_share, ""],
        ["top_vs_second", sub.vs_next_rank[0], "worst-case bound for two answers of the same people"],
        ["bottom_option", sub.iloc[-1]["item"], sub.iloc[-1].option_VERBATIM],
        ["bottom_share", sub.iloc[-1].all_share, ""],
        ["not_separated_from_top", "; ".join(sub[sub.vs_top == "not separated"]["item"]), "options within the worst-case bound of the top option"],
        ["separated_steps", int((sub.vs_next_rank == "separated").sum()), "of 9 neighbouring pairs"],
        ["function_differs_bh", int(sub.differs_bh.sum()), "; ".join(sub[sub.differs_bh]["item"]) or "none"],
        ["largest_function_gap_item", sub.iloc[sub.itdm_minus_bdm_pts.abs().idxmax()]["item"], f"{sub.itdm_minus_bdm_pts.abs().max():.1f} pts"],
        ["kendall_tau_itdm_bdm", round(tau, 3), f"order agreement of the ten shares (p {ptau:.3g})"],
        ["other_share", float(other.all_share.iloc[0]), "Q1_11"],
    ])

    # ---- visual: dot plot with Wilson intervals; markers by group (shape + fill, not colour alone)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(10.5, 6.6))
    y = list(range(len(sub)))
    sty = [("all", "All respondents (n 319)", "o", lc.INK, 0.0), ("itdm", "IT decision-makers (n 160)", "s", lc.C1, -0.22),
           ("bdm", "Business decision-makers (n 159)", "^", lc.C2, 0.22)]
    for key, lab, mk, colr, off in sty:
        xs = sub[f"{key}_share"] * 100
        ax.errorbar(xs, [v + off for v in y], xerr=[xs - sub[f"{key}_lo"] * 100, sub[f"{key}_hi"] * 100 - xs], fmt=mk, color=colr,
                    mfc=colr if key != "bdm" else "white", ms=6 if key == "all" else 5, lw=0.9, capsize=2, label=lab)
    for i, r in sub.iterrows():
        ax.text(101, i, f"{r.all_share * 100:.0f}%" + ("  *" if r.differs_bh else ""), va="center", fontsize=8.5)
        if r.vs_next_rank == "separated":
            ax.axhline(i + 0.5, color=lc.MUTED, lw=0.8, ls="--")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['item']}  {lc.short(r.option_VERBATIM, 62)}" for _, r in sub.iterrows()], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 108)
    ax.set_xlabel("Share choosing the quality (several answers allowed; Wilson 95% interval)")
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    ax.legend(loc="center right", bbox_to_anchor=(0.92, 0.5), fontsize=8, frameon=False)
    ax.set_title("Q1 'What qualities make a vendor a strategic, value-added provider?' (VERBATIM)\n"
                 f"Top: {lc.short(top.option_VERBATIM, 60)} ({top.all_share * 100:.0f}%) · IT and business order agree (Kendall τ {tau:.2f})",
                 loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · DS02 share selecting an option (Agresti 2013), Wilson (1927) intervals · dashed line = neighbouring ranks separated beyond the "
              "worst-case bound for answers of the same people · * = IT vs business differ after Benjamini–Hochberg (two-proportion test; groups do not overlap, "
              "R06) · shares never summed (R03) · group-level data; no role level or stakeholder type on any respondent")
    lc.save(fig, f"{OID}_q1_shares.svg")
    print(sub[["item", "all_share", "itdm_share", "bdm_share", "vs_next_rank", "p_bh"]].to_string())


if __name__ == "__main__":
    main()
