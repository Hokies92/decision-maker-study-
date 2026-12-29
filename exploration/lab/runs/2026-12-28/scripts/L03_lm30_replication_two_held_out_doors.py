#!/usr/bin/env python3
"""L20261228-03 — LM30 partial order (Hasse diagram technique), used again unchanged, as a REPLICATION NAMED IN ADVANCE on answers not yet
behind the pattern (the replication quota proposed from PT105, 2026-12-27): PT99 holds that kinds of decision-maker easier to reach at the door
are the ones better served from the meeting to the case, on Q3 (channels) and Q6 (appointments accepted). Two door indicators the pattern has
not read: initiating a meeting after a referral (Q4) and how many requests staff screen out (Q5).

Design (stated before results; code carried unchanged from L20261227-06, commit 16eae0d, with the two door orders replaced): (A) a REFERRALS
order — Q4_1 … Q4_4 'Frequently' initiates a meeting after a referral from a colleague in the company / outside the company / a subordinate /
a superior (4 indicators) — against the five-indicator LATER order and against each later indicator separately; (B) a SCREENING order — Q5
share of decision-makers whose staff screen out 40% or fewer of meeting requests (options 1–2: '0%–20%', '21%–40%'; fewer screened = easier to
reach, orientation INFERRED), one indicator, a total order with ties — against the LATER order and each later indicator. Later indicators
unchanged (Agree Q8_3 'Frequently', Agree Q9 'Frequently', Vision Q12_5 agree, Vision Q14 options 4–5, Case Q18 options 1–3; orientation
INFERRED, carried). Objects: the 39 groups. Statistic per reading: among pairs ordered by the door order and by the later order (or indicator),
concordant − discordant; null = the door indicators permuted within each dimension (restricted; later fixed), 9,999 seeded draws (seed
20261228), one-sided p for 'more concordant than chance'; BH across the 12 readings. Predictions fixed before results (from PT99): (R1, primary)
REFERRALS × LATER concordant beyond BH; (R2) SCREENING × LATER concordant beyond BH. PT10 records that C-level requests are screened out more
often although C-level respond more to every channel, so R2 may fail: that would be a contrast, recorded as such.
Rules: one share per indicator, never combined across indicators (R01); groups n >= 25 (R05); groups, not people (R07). No respondent is given
a role level or stakeholder type. The study date is not used.
Writes outputs/L20261228-03_groups.csv, _readings.csv, _reach.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L03_lm30_replication_two_held_out_doors.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261228-03"
SEED, PERMS = 20261228, 9999
REFERRALS = [(f"Q4_{i}", [4], f"meets after referral from {c}") for i, c in enumerate(["a colleague inside", "a colleague outside", "a subordinate", "a superior"], start=1)]
SCREEN = [("Q5", [1, 2], "staff screen out 40% or fewer")]
LATER = [("Q8_3", [4], "knows my business (Agree)"), ("Q9", [4], "meetings valuable (Agree)"), ("Q12_5", [3, 4], "material relevant (Vision)"),
         ("Q14", [4, 5], "agenda about our challenges (Vision)"), ("Q18", [1, 2, 3], "material lets me quantify (Case)")]


def agree(GD, GL):
    iu = np.triu_indices(GD.shape[0], 1)
    d = np.where(GD[iu], 1, np.where(GD.T[iu], -1, 0))
    l_ = np.where(GL[iu], 1, np.where(GL.T[iu], -1, 0))
    both = (d != 0) & (l_ != 0)
    con = int((both & (d == l_)).sum())
    dis = int((both & (d != l_)).sum())
    return con, dis, int(both.sum())


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    X = {k: np.array([[lc.top_share(gp, it, g, o) for it, o, _ in ind] for g in groups]) for k, ind in [("REFERRALS", REFERRALS), ("SCREENING", SCREEN), ("LATER", LATER)]}
    dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
    rng = np.random.default_rng(SEED)
    G = {k: lc.dominance(v) for k, v in X.items()}
    GLi = {it: lc.dominance(X["LATER"][:, [j]]) for j, (it, _, _) in enumerate(LATER)}
    readings = [("A", "REFERRALS", "LATER (5)", G["LATER"])] + [("A", "REFERRALS", f"{it} {d}", GLi[it]) for it, _, d in LATER] + \
               [("B", "SCREENING", "LATER (5)", G["LATER"])] + [("B", "SCREENING", f"{it} {d}", GLi[it]) for it, _, d in LATER]
    obs = [agree(G[door], gl) for _, door, _, gl in readings]
    null = np.empty((PERMS, len(readings)))
    for p in range(PERMS):
        Y = {}
        for door in ("REFERRALS", "SCREENING"):
            Z = X[door].copy()
            for c in range(Z.shape[1]):
                for b in blocks:
                    Z[b, c] = X[door][rng.permutation(b), c]
            Y[door] = lc.dominance(Z)
        for r, (_, door, _, gl) in enumerate(readings):
            c, d, _ = agree(Y[door], gl)
            null[p, r] = c - d
    rows = []
    for r, ((fam, door, later, _), (c, d, both)) in enumerate(zip(readings, obs)):
        rows.append({"family": fam, "door_order": door, "later": later, "ordered_in_both": both, "concordant": c, "discordant": d, "con_minus_dis": c - d,
                     "null_mean": round(float(null[:, r].mean()), 2), "null_hi95": float(np.quantile(null[:, r], 0.95)),
                     "p_more": round(float((1 + (null[:, r] >= c - d).sum()) / (PERMS + 1)), 5),
                     "combo_id": "; ".join(f"IS03:{it}" for it, _, _ in (REFERRALS if door == "REFERRALS" else SCREEN)) + "; " +
                                 ("; ".join(f"IS03:{it}" for it, _, _ in LATER) if later.startswith("LATER") else f"IS03:{later.split(' ')[0]}")})
    R = pd.DataFrame(rows)
    R["p_bh"] = np.round(lc.bh(R.p_more.values), 5)
    lc.write_csv(R, f"{OID}_readings.csv")
    sc = {k: G[k].sum(1) - G[k].sum(0) for k in G}
    T = pd.DataFrame([{"cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": int(coh.loc[g, "n_i"]),
                       **{f"{it}_share": round(X['REFERRALS'][i, j], 4) for j, (it, _, _) in enumerate(REFERRALS)}, "Q5_share_40_or_fewer": round(X["SCREENING"][i, 0], 4),
                       **{f"{it}_share": round(X['LATER'][i, j], 4) for j, (it, _, _) in enumerate(LATER)},
                       "referrals_score": int(sc["REFERRALS"][i]), "screening_score": int(sc["SCREENING"][i]), "later_score": int(sc["LATER"][i])} for i, g in enumerate(groups)])
    lc.write_csv(T, f"{OID}_groups.csv")
    prim = R.iloc[0]
    A, B = R[R.family == "A"], R[R.family == "B"]

    def fmt(df):
        return "; ".join(f"{r.later.split(' (')[0] if r.later.startswith('LATER') else r.later.split(' ')[0]} {r.concordant}/{r.discordant} of {r.ordered_in_both} (p {r.p_more:.4f}, BH {r.p_bh:.4f})" for r in df.itertuples())
    lc.write_summary(OID, [
        ["primary", f"referrals × later: concordant {prim.concordant}, discordant {prim.discordant} of {prim.ordered_in_both} ordered in both", f"null mean (con − dis) {prim.null_mean:.1f}; p {prim.p_more:.4f}; BH {prim.p_bh:.4f} (named in advance)"],
        ["referrals_each", fmt(A), "referrals order (Q4) against the later order and each later indicator (concordant / discordant)"],
        ["screening_each", fmt(B), "Q5 'staff screen out 40% or fewer' against the later order and each later indicator"],
        ["beyond_bh", int((R.p_bh < 0.05).sum()), "; ".join(f"{r.door_order} × {r.later}" for r in R[R.p_bh < 0.05].itertuples()) or "none"],
        ["p_below_05", int((R.p_more < 0.05).sum()), f"of {len(R)} readings named before results"],
        ["concordant_share", "; ".join(f"{r.door_order[:4]}×{r.later.split(' ')[0]} {r.concordant / max(r.ordered_in_both, 1):.2f}" for r in R.itertuples()), "share of pairs ordered in both that agree"],
        ["all_319", "; ".join(f"{it} {lc.top_share(gp, it, lc.ALL, o):.3f}" for it, o, _ in REFERRALS + SCREEN + LATER), "share on each indicator, all respondents"],
        ["screening_top", "; ".join(f"{r.label} {r.Q5_share_40_or_fewer:.2f}" for r in T.sort_values(['Q5_share_40_or_fewer', 'cohort'], ascending=[False, True]).head(4).itertuples()), "groups least screened (share with 40% or fewer screened out)"],
        ["screening_bottom", "; ".join(f"{r.label} {r.Q5_share_40_or_fewer:.2f}" for r in T.sort_values(['Q5_share_40_or_fewer', 'cohort'], ascending=[True, True]).head(4).itertuples()), "most screened"],
    ])

    # ---- visual: (left) every reading: observed con − dis against the null; (right) groups by appointments share vs later score
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 7.4), gridspec_kw={"width_ratios": [1.15, 1]})
    for y, r in R.iterrows():
        nl = null[:, y]
        ax.plot([np.quantile(nl, 0.025), np.quantile(nl, 0.975)], [y, y], color=lc.GRID, lw=8, solid_capstyle="butt")
        ax.scatter(r.con_minus_dis, y, marker="D" if r.p_bh < 0.05 else "o", s=60, facecolor=lc.C1 if r.p_bh < 0.05 else "white", edgecolor=lc.INK, zorder=3)
        ax.text(max(r.con_minus_dis, np.quantile(nl, 0.975)) + 3, y, f"{r.concordant}/{r.discordant} of {r.ordered_in_both} · p {r.p_more:.4f}", va="center", fontsize=7.4)
    ax.axhline(5.5, color=lc.INK, lw=0.6, ls=":")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([f"{'referrals (Q4)' if r.door_order == 'REFERRALS' else 'screening (Q5)'} × {lc.short(r.later, 34)}" for r in R.itertuples()], fontsize=7.6)
    ax.set_ylim(len(R) - 0.5, -0.6)
    ax.set_xlabel("concordant − discordant pairs (band: 95% of within-dimension shuffles of the door)")
    ax.set_title("Readings named before results (filled = beyond BH across 12)", loc="left", fontsize=9)
    dmark = {d: m for d, m in zip(dict.fromkeys(dims), ["o", "s", "D", "^", "v", "P", "X", "<", ">", "*", "d"])}
    for _, r in T.iterrows():
        bx.scatter(r.Q5_share_40_or_fewer, r.later_score, marker=dmark[r.dimension], s=50, facecolor="white", edgecolor=lc.INK, lw=0.8)
        bx.text(r.Q5_share_40_or_fewer + 0.004, r.later_score + 0.3, r.label, fontsize=6)
    bx.set_xlabel("share whose staff screen out 40% or fewer of meeting requests (Q5)")
    bx.set_ylabel("meeting to case: groups below minus groups above (5 indicators)")
    hd = [plt.Line2D([], [], marker=dmark[d], ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=lc.DIM_TAG.get(d, d)) for d in dmark]
    bx.legend(handles=hd, fontsize=6.8, frameon=False, loc="lower right", ncol=2, title="dimension", title_fontsize=7)
    bx.set_title("Least screened (Q5) against the meeting-to-case order", loc="left", fontsize=9)
    fig.suptitle("Replication named in advance (PT99) on two doors not yet read: referrals (Q4) and screening (Q5) — are the kinds of decision-maker easier to reach the ones better served later?", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · LM30 Hasse diagram technique / product order (Brüggemann & Patil 2011), used again unchanged (replication of PT99 on Q4 and Q5) · 12 readings named before results, BH · restricted "
              "permutation null of the door indicators, 9,999 draws · orientation INFERRED · no value combined across indicators (R01) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_reach.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
