#!/usr/bin/env python3
"""L20261225-06 — LM30 partial order (Hasse diagram technique), unchanged from L20261224-08, with the door added: does the order of
who is better served from the meeting to the case already hold at the door (Access) — and does it survive once the door is part of it?

Lead (2026-12-24, PT92): from the meeting to the case one kind of decision-maker is at least as well served as another at every
indicator in about one pair in four — four times chance. PT77 reads that who differs at the door is not who differs later. Translation
along the gates, Access → Case.
Design (stated before results): objects = the 39 groups (n >= 25, 11 exclusive dimensions), as on 2026-12-24. Later indicators unchanged
(Agree Q8_3 'Frequently', Agree Q9 'Frequently', Vision Q12_5 agree, Vision Q14 options 4–5, Case Q18 options 1–3). Door indicators,
oriented so that higher = the door more open to a salesperson (orientation INFERRED, fixed before reading): Access Q3_3 'Email' —
'Frequently' likely to respond; Access Q4_1 referral from a colleague in the company — 'Frequently' initiate a meeting; Access Q5 share
of requests screened out by staff 0–40% (options 1–2). Three orders: DOOR (3 indicators), LATER (5; reproduces L20261224-08), ALL (8).
Statistics per order: comparable pairs, maximal and minimal groups; null = each indicator permuted independently across groups within
its own dimension (restricted; groups of different dimensions share respondents), 9,999 seeded draws (seed 20261225), one-sided p for
'more comparable than chance'. Agreement between DOOR and LATER: among pairs comparable in both, concordant (same group above in both) and
discordant (opposite); null = door indicators permuted within dimension, later fixed; one-sided p for concordant − discordant.
Rules: one share per indicator, never added across (R01, R03); groups, not people (R07); n >= 25 (R05). No respondent is given a role
level or stakeholder type. The study date is not used.
Writes outputs/L20261225-06_groups.csv, _orders.csv, _door.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L06_lm30_hasse_from_the_door.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261225-06"
SEED = 20261225
PERMS = 9999
DOOR = [("Q3_3", "Access", [4], "responds to email — frequently"), ("Q4_1", "Access", [4], "acts on a referral from inside — frequently"),
        ("Q5", "Access", [1, 2], "staff screen out 40% or less")]
LATER = [("Q8_3", "Agree", [4], "knows my specific business — frequently"), ("Q9", "Agree", [4], "meetings valuable — frequently"),
         ("Q12_5", "Vision", [3, 4], "material relevant and useful — agree"), ("Q14", "Vision", [4, 5], "agenda about our challenges / partnering"),
         ("Q18", "Case", [1, 2, 3], "material lets me quantify impacts")]


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    XD = np.array([[lc.top_share(gp, it, g, o) for it, _, o, _ in DOOR] for g in groups])
    XL = np.array([[lc.top_share(gp, it, g, o) for it, _, o, _ in LATER] for g in groups])
    XA = np.hstack([XD, XL])
    dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
    rng = np.random.default_rng(SEED)

    def comp(G):
        return int(np.triu(G | G.T, 1).sum())

    def perm_cols(X):
        Y = X.copy()
        for c in range(X.shape[1]):
            for b in blocks:
                Y[b, c] = X[rng.permutation(b), c]
        return Y

    def agree(GD, GL):
        n = GD.shape[0]
        con = dis = both = 0
        for i in range(n):
            for j in range(i + 1, n):
                d = 1 if GD[i, j] else (-1 if GD[j, i] else 0)
                l_ = 1 if GL[i, j] else (-1 if GL[j, i] else 0)
                if d and l_:
                    both += 1
                    con += d == l_
                    dis += d != l_
        return con, dis, both
    st = {k: lc.poset_stats(X) for k, X in [("DOOR", XD), ("LATER", XL), ("ALL", XA)]}
    GD, GL = st["DOOR"]["G"], st["LATER"]["G"]
    con, dis, both = agree(GD, GL)
    null = {k: np.empty(PERMS) for k in st}
    null_ag = np.empty(PERMS)
    for p in range(PERMS):
        YD, YL = perm_cols(XD), perm_cols(XL)
        null["DOOR"][p] = comp(lc.dominance(YD))
        null["LATER"][p] = comp(lc.dominance(YL))
        null["ALL"][p] = comp(lc.dominance(np.hstack([YD, YL])))
        c2, d2, _ = agree(lc.dominance(YD), GL)
        null_ag[p] = c2 - d2
    pv = {k: float((1 + (null[k] >= st[k]["comparable"]).sum()) / (PERMS + 1)) for k in st}
    p_ag = float((1 + (null_ag >= con - dis).sum()) / (PERMS + 1))
    rows = []
    for i, g in enumerate(groups):
        rows.append({"cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": int(coh.loc[g, "n_i"]),
                     **{f"{it}_share": round(XA[i, k], 4) for k, (it, _, _, _) in enumerate(DOOR + LATER)},
                     **{f"{o}_dominates": int(st[o]["G"][i].sum()) for o in st}, **{f"{o}_dominated_by": int(st[o]["G"][:, i].sum()) for o in st},
                     **{f"{o}_maximal": i in st[o]["maximal"] for o in st}, **{f"{o}_minimal": i in st[o]["minimal"] for o in st}})
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_groups.csv")
    O = pd.DataFrame([{"order": k, "indicators": len(DOOR) if k == "DOOR" else (len(LATER) if k == "LATER" else len(DOOR) + len(LATER)),
                       "comparable": st[k]["comparable"], "pairs": st[k]["pairs"], "share": round(st[k]["comparable"] / st[k]["pairs"], 4),
                       "null_mean": round(null[k].mean(), 2), "null_lo": float(np.quantile(null[k], 0.025)), "null_hi": float(np.quantile(null[k], 0.975)),
                       "p_more": round(pv[k], 4), "ratio_to_null": round(st[k]["comparable"] / null[k].mean(), 3) if null[k].mean() else float("nan"),
                       "maximal": len(st[k]["maximal"]), "minimal": len(st[k]["minimal"]), "height": st[k]["height"],
                       "combo_id": "; ".join(f"IS03:{it}" for it, _, _, _ in (DOOR if k == "DOOR" else LATER if k == "LATER" else DOOR + LATER))} for k in st])
    lc.write_csv(O, f"{OID}_orders.csv")
    Oi = O.set_index("order")
    allx = np.array([lc.top_share(gp, it, lc.ALL, o) for it, _, o, _ in DOOR + LATER])

    def names(o, key):
        return "; ".join(T[T[f"{o}_{key}"]].label) or "none"
    lc.write_summary(OID, [
        ["groups", len(groups), "39 groups; door: " + "; ".join(f"{it}" for it, _, _, _ in DOOR) + "; later: " + "; ".join(f"{it}" for it, _, _, _ in LATER)],
        ["all_319", "; ".join(f"{it} {allx[k]:.3f}" for k, (it, _, _, _) in enumerate(DOOR + LATER)), "share on each indicator, all respondents"],
        ["door", f"{Oi.loc['DOOR', 'comparable']} of {Oi.loc['DOOR', 'pairs']} comparable (share {Oi.loc['DOOR', 'share']:.3f})", f"null mean {Oi.loc['DOOR', 'null_mean']:.1f}; p(more) {Oi.loc['DOOR', 'p_more']:.4f}; ratio {Oi.loc['DOOR', 'ratio_to_null']}"],
        ["later", f"{Oi.loc['LATER', 'comparable']} of {Oi.loc['LATER', 'pairs']} comparable (share {Oi.loc['LATER', 'share']:.3f})", f"null mean {Oi.loc['LATER', 'null_mean']:.1f}; p(more) {Oi.loc['LATER', 'p_more']:.4f}; ratio {Oi.loc['LATER', 'ratio_to_null']} (reproduces L20261224-08)"],
        ["all_eight", f"{Oi.loc['ALL', 'comparable']} of {Oi.loc['ALL', 'pairs']} comparable (share {Oi.loc['ALL', 'share']:.3f})", f"null mean {Oi.loc['ALL', 'null_mean']:.1f}; p(more) {Oi.loc['ALL', 'p_more']:.4f}; ratio {Oi.loc['ALL', 'ratio_to_null']}"],
        ["door_vs_later", f"comparable in both {both}; concordant {con}; discordant {dis}", f"null mean (concordant − discordant) {null_ag.mean():.2f}; p {p_ag:.4f}"],
        ["maximal_door", int(T.DOOR_maximal.sum()), names("DOOR", "maximal")],
        ["maximal_later", int(T.LATER_maximal.sum()), names("LATER", "maximal")],
        ["maximal_all", int(T.ALL_maximal.sum()), names("ALL", "maximal")],
        ["minimal_all", int(T.ALL_minimal.sum()), names("ALL", "minimal")],
        ["most_dominating_all", "; ".join(f"{r.label} {r.ALL_dominates}" for r in T.sort_values(['ALL_dominates', 'cohort'], ascending=[False, True]).head(4).itertuples()), "groups below it at all eight indicators"],
        ["level_door", "; ".join(f"{r.label.split(' ·')[0]} {r.DOOR_dominates}/{r.DOOR_dominated_by}" for r in T[T.dimension == 'D-LEVEL'].itertuples()), "combined level: dominates / dominated by, door only"],
        ["level_all", "; ".join(f"{r.label.split(' ·')[0]} {r.ALL_dominates}/{r.ALL_dominated_by}" for r in T[T.dimension == 'D-LEVEL'].itertuples()), "combined level, all eight"],
    ])

    # ---- visual: (left) for each order observed comparable vs null band; (right) groups placed by door rank vs later rank (dominates − dominated)
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 7.4), gridspec_kw={"width_ratios": [1, 1.5]})
    for k, r in enumerate(O.itertuples()):
        ax.plot([r.null_lo, r.null_hi], [k, k], color=lc.GRID, lw=10, solid_capstyle="butt")
        ax.scatter(r.null_mean, k, marker="|", s=200, color=lc.INK)
        ax.scatter(r.comparable, k, marker="D", s=70, color=lc.C1, edgecolor=lc.INK, zorder=3)
        ax.text(max(r.comparable, r.null_hi) + 8, k, f"{r.comparable} of {r.pairs} · null {r.null_mean:.0f} · p {r.p_more:.4f}", va="center", fontsize=8)
    ax.set_yticks(range(len(O)))
    ax.set_yticklabels([f"{r.order}\n({r.indicators} indicators)" for r in O.itertuples()], fontsize=8.5)
    ax.set_ylim(len(O) - 0.5, -0.6)
    ax.set_xlim(0, max(O.comparable.max(), O.null_hi.max()) + 200)
    ax.set_xlabel("pairs of groups where one is at least as well placed on every indicator")
    ax.set_title("Comparable pairs against chance (band: 95% of within-dimension shuffles)", loc="left", fontsize=9)
    sd = T.DOOR_dominates - T.DOOR_dominated_by
    sl = T.LATER_dominates - T.LATER_dominated_by
    dmark = {d: m for d, m in zip(dict.fromkeys(dims), ["o", "s", "D", "^", "v", "P", "X", "<", ">", "h", "*"])}
    for i, r in T.iterrows():
        bx.scatter(sd[i], sl[i], marker=dmark[r.dimension], s=55, facecolor="white", edgecolor=lc.INK, lw=0.8)
        bx.text(sd[i] + 0.25, sl[i] + 0.25, r.label, fontsize=6.2)
    bx.axhline(0, color=lc.MUTED, lw=0.5)
    bx.axvline(0, color=lc.MUTED, lw=0.5)
    bx.set_xlabel("at the door: groups below minus groups above (3 door indicators)")
    bx.set_ylabel("meeting to case: groups below minus groups above (5 indicators)")
    bx.set_title(f"Same group, two orders: comparable in both {both} pairs — concordant {con}, discordant {dis} (p {p_ag:.3f})", loc="left", fontsize=9)
    hd = [plt.Line2D([], [], marker=dmark[d], ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=lc.DIM_TAG.get(d, d)) for d in dmark]
    bx.legend(handles=hd, fontsize=7, frameon=False, loc="lower right", ncol=2, title="dimension", title_fontsize=7)
    fig.suptitle("Does the order of who is better served from the meeting to the case already hold at the door?", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    lc.footer(fig, f"{OID} · LM30 Hasse diagram technique / product order (Brüggemann & Patil 2011), unchanged from L20261224-08, door indicators added · door: "
              + "; ".join(f"{it} {d}" for it, _, _, d in DOOR) + " · orientation INFERRED · restricted permutation null, 9,999 draws · no value combined across indicators (R01) · groups, not people (R07)",
              y=0.015)
    lc.save(fig, f"{OID}_door.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
