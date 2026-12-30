#!/usr/bin/env python3
"""L20261229-07 — LM30 partial order (Hasse diagram technique), used again unchanged on the reading FIXED IN ADVANCE on 2026-12-28 after
PT99's failed replication: reachability travelled across answering (Q3) and accepting appointments (Q6) but not across referrals (Q4) or
screening (Q5). Is the split between the doors the decision-maker holds (whether they answer, whether they accept) and the doors others hold
(a referrer, their staff)?

Design (named on 2026-12-28, 'Where to look next', before today's results; code carried unchanged from L20261228-03, commit 74d4277, with the
door orders replaced): DECISION-MAKER'S DOORS = Q3_1 … Q3_6 'Frequently' likely to respond to phone, voicemail, email, LinkedIn, Twitter,
letter/mail, and Q6 share accepting two or more appointments a week (the cut of L20261227-06) — 7 indicators; OTHERS' DOORS = Q4_1 … Q4_4
'Frequently' initiates a meeting after a referral from a colleague inside, a colleague outside, a subordinate, a superior, and Q5 staff screen
out 40% or fewer of requests — 5 indicators (orientation INFERRED: higher = easier to reach). LATER order unchanged (Agree Q8_3 'Frequently',
Agree Q9 'Frequently', Vision Q12_5 agree, Vision Q14 options 4–5, Case Q18 options 1–3; orientation INFERRED, carried). Objects: the 39
groups. Statistic: among pairs ordered by both orders, concordant − discordant; null = the door indicators permuted within each dimension
(restricted; the other order fixed), 9,999 seeded draws (seed 20261229), one-sided p for 'more concordant than chance'; BH across the 13
readings. Readings and predictions fixed before results: (S1, primary) DECISION-MAKER'S DOORS × LATER concordant beyond BH; (S2) OTHERS' DOORS ×
LATER not beyond BH; (S3) DECISION-MAKER'S DOORS × OTHERS' DOORS not beyond BH (the two kinds of door do not order the groups alike). Each later
indicator is also read on its own.
The answers are those behind PT99 (Q3, Q6) and behind its failed replication (Q4, Q5): what is new is the split as one reading, so a result
for PT99 is robustness, not new support.
Rules: one share per indicator, never combined across indicators (R01); groups n >= 25 (R05); groups, not people (R07). No respondent is given
a role level or stakeholder type. The study date is not used.
Writes outputs/L20261229-07_groups.csv, _readings.csv, _doors.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L07_lm30_doors_the_decision_maker_holds.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261229-07"
SEED, PERMS = 20261229, 9999
OWN = [(f"Q3_{i}", [4], f"responds to {c}") for i, c in enumerate(["phone", "voicemail", "email", "LinkedIn", "Twitter", "letter/mail"], start=1)] + \
      [("Q6", list(range(3, 15)), "accepts 2+ appointments a week")]
OTHERS = [(f"Q4_{i}", [4], f"meets after referral from {c}") for i, c in enumerate(["a colleague inside", "a colleague outside", "a subordinate", "a superior"], start=1)] + \
         [("Q5", [1, 2], "staff screen out 40% or fewer")]
LATER = [("Q8_3", [4], "knows my business (Agree)"), ("Q9", [4], "meetings valuable (Agree)"), ("Q12_5", [3, 4], "material relevant (Vision)"),
         ("Q14", [4, 5], "agenda about our challenges (Vision)"), ("Q18", [1, 2, 3], "material lets me quantify (Case)")]


def agree(GD, GL):
    """Carried unchanged from L20261228-03."""
    iu = np.triu_indices(GD.shape[0], 1)
    d = np.where(GD[iu], 1, np.where(GD.T[iu], -1, 0))
    l_ = np.where(GL[iu], 1, np.where(GL.T[iu], -1, 0))
    both = (d != 0) & (l_ != 0)
    con = int((both & (d == l_)).sum())
    dis = int((both & (d != l_)).sum())
    return con, dis, int(both.sum())


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    q6 = gp[(gp["item"] == "Q6") & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
    assert [float(x) for x in q6[q6.o.isin([3.0, 14.0])].option_label] == [2.0, 80.0]  # option 3 is '2' appointments, option 14 is '80'
    groups = lc.groups39(coh)
    X = {k: np.array([[lc.top_share(gp, it, g, o) for it, o, _ in ind] for g in groups]) for k, ind in [("OWN", OWN), ("OTHERS", OTHERS), ("LATER", LATER)]}
    dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
    rng = np.random.default_rng(SEED)
    G = {k: lc.dominance(v) for k, v in X.items()}
    GLi = {it: lc.dominance(X["LATER"][:, [j]]) for j, (it, _, _) in enumerate(LATER)}
    readings = ([("S1", "OWN", "LATER (5)", "LATER")] + [("S1", "OWN", f"{it} {d}", it) for it, _, d in LATER] +
                [("S2", "OTHERS", "LATER (5)", "LATER")] + [("S2", "OTHERS", f"{it} {d}", it) for it, _, d in LATER] + [("S3", "OWN", "OTHERS' DOORS", "OTHERS")])

    def target(t, Gx):
        return Gx["LATER"] if t == "LATER" else (Gx["OTHERS"] if t == "OTHERS" else GLi[t])
    obs = [agree(G[door], target(t, G)) for _, door, _, t in readings]
    null = np.empty((PERMS, len(readings)))
    for p in range(PERMS):
        Y = {}
        for door in ("OWN", "OTHERS"):
            Z = X[door].copy()
            for c in range(Z.shape[1]):
                for b in blocks:
                    Z[b, c] = X[door][rng.permutation(b), c]
            Y[door] = lc.dominance(Z)
        for r, (fam, door, _, t) in enumerate(readings):
            other = G["OTHERS"] if t == "OTHERS" else target(t, G)  # S3: OWN shuffled against the observed OTHERS order
            c, d, _ = agree(Y[door], other)
            null[p, r] = c - d
    ids = {"OWN": [it for it, _, _ in OWN], "OTHERS": [it for it, _, _ in OTHERS], "LATER": [it for it, _, _ in LATER]}
    rows = []
    for r, ((fam, door, later, t), (c, d, both)) in enumerate(zip(readings, obs)):
        tgt = ids["LATER"] if t == "LATER" else (ids["OTHERS"] if t == "OTHERS" else [t])
        rows.append({"family": fam, "door_order": "decision-maker's doors" if door == "OWN" else "others' doors", "against": later, "ordered_in_both": both, "concordant": c,
                     "discordant": d, "con_minus_dis": c - d, "null_mean": round(float(null[:, r].mean()), 2), "null_hi95": float(np.quantile(null[:, r], 0.95)),
                     "p_more": round(float((1 + (null[:, r] >= c - d).sum()) / (PERMS + 1)), 5),
                     "combo_id": "; ".join(f"IS03:{it}" for it in ids[door] + tgt)})
    R = pd.DataFrame(rows)
    R["p_bh"] = np.round(lc.bh(R.p_more.values), 5)
    lc.write_csv(R, f"{OID}_readings.csv")
    sc = {k: G[k].sum(1) - G[k].sum(0) for k in G}
    T = pd.DataFrame([{"cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": int(coh.loc[g, "n_i"]),
                       **{f"{it}_share": round(X['OWN'][i, j], 4) for j, (it, _, _) in enumerate(OWN)},
                       **{f"{it}_share": round(X['OTHERS'][i, j], 4) for j, (it, _, _) in enumerate(OTHERS)},
                       **{f"{it}_share": round(X['LATER'][i, j], 4) for j, (it, _, _) in enumerate(LATER)},
                       "own_doors_score": int(sc["OWN"][i]), "others_doors_score": int(sc["OTHERS"][i]), "later_score": int(sc["LATER"][i])} for i, g in enumerate(groups)])
    lc.write_csv(T, f"{OID}_groups.csv")
    s1, s2, s3 = R.iloc[0], R.iloc[6], R.iloc[12]

    def verdict(r, want):
        hit = r.p_bh < 0.05
        return "held" if hit == want else "not held"

    def fmt(df):
        return "; ".join(f"{r.against.split(' (')[0] if r.against.startswith('LATER') else r.against.split(' ')[0]} {r.concordant}/{r.discordant} of {r.ordered_in_both} (p {r.p_more:.4f}, BH {r.p_bh:.4f})" for r in df.itertuples())
    comp = {k: int(sum(1 for i in range(len(groups)) for j in range(i + 1, len(groups)) if G[k][i, j] or G[k][j, i])) for k in G}
    lc.write_summary(OID, [
        ["s1_primary", f"decision-maker's doors × later: concordant {s1.concordant}, discordant {s1.discordant} of {s1.ordered_in_both} ordered in both",
         f"null mean {s1.null_mean:.1f}; p {s1.p_more:.4f}; BH {s1.p_bh:.4f} — prediction (beyond BH) {verdict(s1, True)}"],
        ["s2_others", f"others' doors × later: concordant {s2.concordant}, discordant {s2.discordant} of {s2.ordered_in_both}", f"p {s2.p_more:.4f}; BH {s2.p_bh:.4f} — prediction (not beyond BH) {verdict(s2, False)}"],
        ["s3_split", f"decision-maker's doors × others' doors: concordant {s3.concordant}, discordant {s3.discordant} of {s3.ordered_in_both}", f"p {s3.p_more:.4f}; BH {s3.p_bh:.4f} — prediction (not beyond BH) {verdict(s3, False)}"],
        ["own_each", fmt(R[R.family == "S1"]), "decision-maker's doors against the later order and each later indicator"],
        ["others_each", fmt(R[R.family == "S2"]), "others' doors against the later order and each later indicator"],
        ["comparable_pairs", "; ".join(f"{k} {comp[k]} of 741" for k in ("OWN", "OTHERS", "LATER")), "pairs of the 39 groups ordered by each product order"],
        ["beyond_bh", int((R.p_bh < 0.05).sum()), "; ".join(f"{r.door_order} × {r.against}" for r in R[R.p_bh < 0.05].itertuples()) or "none"],
        ["top_own", "; ".join(f"{r.label} {r.own_doors_score:+d}" for r in T.sort_values(['own_doors_score', 'cohort'], ascending=[False, True]).head(4).itertuples()), "groups above most others on the decision-maker's doors (above − below)"],
        ["bottom_own", "; ".join(f"{r.label} {r.own_doors_score:+d}" for r in T.sort_values(['own_doors_score', 'cohort'], ascending=[True, True]).head(4).itertuples()), "groups below most others"],
    ])

    # ---- visual: (left) every reading against its null band; (right) groups: own-doors score against later score, others' score as label
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 7.6), gridspec_kw={"width_ratios": [1.15, 1]})
    for y, r in R.iterrows():
        nl = null[:, y]
        ax.plot([np.quantile(nl, 0.025), np.quantile(nl, 0.975)], [y, y], color=lc.GRID, lw=8, solid_capstyle="butt")
        ax.scatter(r.con_minus_dis, y, marker="D" if r.p_bh < 0.05 else "o", s=60, facecolor=lc.C1 if r.p_bh < 0.05 else "white", edgecolor=lc.INK, zorder=3)
        ax.text(max(r.con_minus_dis, np.quantile(nl, 0.975)) + 3, y, f"{r.concordant}/{r.discordant} of {r.ordered_in_both} · p {r.p_more:.4f}", va="center", fontsize=7.4)
    for yy in (5.5, 11.5):
        ax.axhline(yy, color=lc.INK, lw=0.6, ls=":")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([f"{'own' if r.door_order.startswith('decision') else 'others'} × {lc.short(r.against, 34)}" for r in R.itertuples()], fontsize=7.6)
    ax.set_ylim(len(R) - 0.5, -0.6)
    ax.set_xlabel("concordant − discordant pairs (band: 95% of within-dimension shuffles of the door)")
    ax.set_title("Readings fixed in advance (filled = beyond BH across 13)", loc="left", fontsize=9)
    dmark = {d: m for d, m in zip(dict.fromkeys(dims), ["o", "s", "D", "^", "v", "P", "X", "<", ">", "*", "d"])}
    for _, r in T.iterrows():
        bx.scatter(r.own_doors_score, r.later_score, marker=dmark[r.dimension], s=50, facecolor="white", edgecolor=lc.INK, lw=0.8)
        bx.text(r.own_doors_score + 0.3, r.later_score + 0.25, f"{r.label} [{r.others_doors_score:+d}]", fontsize=5.8)
    bx.axhline(0, color=lc.MUTED, lw=0.5)
    bx.axvline(0, color=lc.MUTED, lw=0.5)
    bx.set_xlabel("decision-maker's doors: groups below minus groups above (7 indicators)")
    bx.set_ylabel("meeting to case: groups below minus groups above (5 indicators)")
    hd = [plt.Line2D([], [], marker=dmark[d], ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=lc.DIM_TAG.get(d, d)) for d in dmark]
    bx.legend(handles=hd, fontsize=6.8, frameon=False, loc="lower right", ncol=2, title="dimension", title_fontsize=7)
    bx.set_title("Groups: own-doors score against later score [others'-doors score]", loc="left", fontsize=9)
    fig.suptitle("Doors the decision-maker holds (answering, accepting) and doors others hold (a referrer, staff): which order the groups as the meeting-to-case answers do?", x=0.01, ha="left", fontsize=11.2)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · LM30 Hasse diagram technique / product order (Brüggemann & Patil 2011), used again unchanged on the split fixed on 2026-12-28 · 13 readings, BH · restricted "
              "permutation null of the door indicators, 9,999 draws · orientation INFERRED · no value combined across indicators (R01) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_doors.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
