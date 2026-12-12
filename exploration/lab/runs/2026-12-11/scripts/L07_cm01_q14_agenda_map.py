#!/usr/bin/env python3
"""L20261211-07 — CM01 correspondence analysis of Q14: a map of the published groups by how they characterise the salesperson's
agenda — from 'they only want to tell me about their products' to 'genuinely interested in partnering with us'. Which groups sit
toward the pitch end and which toward the partnering end, and is there more spread than sampling alone would draw?

Q14 (VERBATIM): 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your
interactions? Please pick the one that best matches your opinion of the majority of sales calls you participate in.' One answer,
scale SC-AGENDA5 (all five options substantive):
  1 'They only want to tell me about their products and services and present what they do.'
  2 'They listen for a key word or two so they can launch into a prepared pitch about how they relate to that topic.'
  3 'They are legitimately interested in trying to help us understand how their products or services would work...'
  4 'They try to understand our challenges and offer suggestions (even if they don't sell those products and services)...'
  5 'They are genuinely interested in partnering with us to make sure our initiative is successful.'
Method: CM01 correspondence analysis (Greenacre 2007), symmetric map, principal coordinates, contributions. Rows: the 39 usable
groups (n >= 25) of the 11 non-overlapping dimensions; counts round(share × n). Engine combination CM01:Q14 (valid_with_condition:
R07 describes groups, not people; R05). Groups of different dimensions share respondents: no chi-square test. Null band fixed before
computing (as in L20261209-07): total inertia when every group is redrawn from the all-319 distribution at its own n (parametric
bootstrap, 1,000 draws, seed 20261211). Added today: a second null that draws each group as a subsample of the 319 without
replacement (multivariate hypergeometric) — the null for 'group membership unrelated to the answer', which allows for groups being
large parts of the same 319 (finite-population correction); the first null alone overstates the spread sampling would give. The PT01 lens (agenda organised around the vendor) is read on the map, not tested.
Writes outputs/L20261211-07_rows.csv, _columns.csv, _inertia.csv, _agenda_map.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L07_cm01_q14_agenda_map.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261211-07"
SHORT = ["1 only our products", "2 key word → pitch", "3 how their product would work", "4 our challenges, even if not theirs", "5 partnering for our success"]


def ca(N):
    P = N / N.sum()
    r, c = P.sum(1), P.sum(0)
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    for k in range(len(sv)):
        if Vt[k, np.argmax(np.abs(Vt[k]))] < 0:
            Vt[k] *= -1
            U[:, k] *= -1
    eig = sv ** 2
    F = (U * sv) / np.sqrt(r)[:, None]
    G = (Vt.T * sv) / np.sqrt(c)[:, None]
    return r, c, eig, F, G


def main():
    rng = np.random.default_rng(20261211)
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = lc.groups39(coh)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups])
    opts = [1.0, 2.0, 3.0, 4.0, 5.0]
    labels = gp[(gp["item"] == "Q14") & (gp.cohort == lc.ALL)].dropna(subset=["o"]).set_index("o").option_label
    N = np.array([lc.counts(gp, "Q14", g, int(coh.loc[g, "n_i"]), options=opts) for g in groups], float)
    r, c, eig, F, G = ca(N)
    pa = np.array(lc.counts(gp, "Q14", lc.ALL, 319, options=opts), float)
    pa = pa / pa.sum()
    null, nullh = [], []
    ca_all = np.array(lc.counts(gp, "Q14", lc.ALL, 319, options=opts), int)
    for _ in range(1000):
        Nb = np.array([rng.multinomial(n, pa) for n in ns], float)
        Nb = Nb[:, Nb.sum(0) > 0]
        null.append(float(ca(Nb)[2].sum()))
        # each group as a subsample of the 319 without replacement (membership unrelated to the answer): the finite-population null
        Nh = np.array([rng.multivariate_hypergeometric(ca_all, n) for n in ns], float)
        Nh = Nh[:, Nh.sum(0) > 0]
        nullh.append(float(ca(Nh)[2].sum()))
    nlo, nmed, nhi = np.percentile(null, [2.5, 50, 97.5])
    hlo, hmed, hhi = np.percentile(nullh, [2.5, 50, 97.5])
    tot = float(eig.sum())
    ctr_r = (r[:, None] * F ** 2) / eig
    ctr_c = (c[:, None] * G ** 2) / eig
    keep = eig > 1e-12
    I = pd.DataFrame({"item": "Q14", "axis": np.arange(1, keep.sum() + 1), "eigenvalue": eig[keep].round(6), "share": (eig[keep] / tot).round(4),
                      "cumulative": (np.cumsum(eig[keep]) / tot).round(4)})
    shares = N / N.sum(1, keepdims=True)
    R = pd.DataFrame({"item": "Q14", "cohort": groups, "group": [lc.label(g, coh) for g in groups], "dimension": [dims.loc[coh.loc[g, "dimension_id"], "name"] for g in groups],
                      "layer": [dims.loc[coh.loc[g, "dimension_id"], "layer"] for g in groups], "n": ns, "mass": r.round(5),
                      "dim1": F[:, 0].round(4), "dim2": F[:, 1].round(4), "ctr1": ctr_r[:, 0].round(4), "ctr2": ctr_r[:, 1].round(4),
                      "share_1_2_pitch": (shares[:, 0] + shares[:, 1]).round(4), "share_4_5_customer": (shares[:, 3] + shares[:, 4]).round(4), "combo_id": "CM01:Q14"})
    C = pd.DataFrame({"item": "Q14", "option": range(1, 6), "option_VERBATIM": [labels.get(o, "") for o in opts], "short_label": SHORT, "mass": c.round(5),
                      "dim1": G[:, 0].round(4), "dim2": G[:, 1].round(4), "ctr1": ctr_c[:, 0].round(4), "ctr2": ctr_c[:, 1].round(4)})
    lc.write_csv(R, f"{OID}_rows.csv")
    lc.write_csv(C, f"{OID}_columns.csv")
    lc.write_csv(I, f"{OID}_inertia.csv")

    def top(df, kx, sign, col, k=3):
        d = df[np.sign(df[f"dim{kx}"]) == sign].sort_values(f"ctr{kx}", ascending=False).head(k)
        return "; ".join(str(getattr(x, col)) for x in d.itertuples())
    by_dim = R.groupby("dimension").ctr1.sum().sort_values(ascending=False)
    lc.write_summary(OID, [
        ["groups", len(groups), "usable groups of 11 non-overlapping dimensions"],
        ["all_q14", "; ".join(f"{s.split(' ')[0]} {p:.3f}" for s, p in zip(SHORT, pa)), "all 319 (share of each option)"],
        ["total_inertia", round(tot, 6), f"null band (groups redrawn from all 319) {nlo:.4f}–{nhi:.4f}, median {nmed:.4f}"],
        ["inertia_ratio_to_null_median", round(tot / nmed, 3), "above 1 = more spread between groups than sampling alone; overlapping groups make this approximate"],
        ["beyond_null", bool(tot > nhi), "observed total inertia above the null band's 97.5th percentile"],
        ["total_inertia_vs_subsample_null", f"{tot / hmed:.3f}", f"ratio to the median when each group is drawn from the 319 without replacement; band {hlo:.4f}–{hhi:.4f}, "
         f"median {hmed:.4f}; beyond: {bool(tot > hhi)}; below: {bool(tot < hlo)}"],
        ["axis_shares", "; ".join(f"axis {a} {s:.3f}" for a, s in zip(I.axis, I.share)), "share of total inertia"],
        ["axis1_positive_options", top(C, 1, 1, "short_label"), "largest contributions"],
        ["axis1_negative_options", top(C, 1, -1, "short_label"), "largest contributions"],
        ["axis1_positive_groups", top(R, 1, 1, "group"), "largest contributions"],
        ["axis1_negative_groups", top(R, 1, -1, "group"), "largest contributions"],
        ["axis2_positive_options", top(C, 2, 1, "short_label"), ""],
        ["axis2_negative_options", top(C, 2, -1, "short_label"), ""],
        ["axis1_contribution_by_dimension", "; ".join(f"{k} {v:.3f}" for k, v in by_dim.head(4).items()), "sum of group contributions to axis 1, top four dimensions"],
        ["pitch_1_2_range", f"{R.share_1_2_pitch.min():.3f} to {R.share_1_2_pitch.max():.3f}", f"min {R.loc[R.share_1_2_pitch.idxmin(), 'group']}; max {R.loc[R.share_1_2_pitch.idxmax(), 'group']}"],
        ["groups_pitch_majority", int((R.share_1_2_pitch > 0.5).sum()), "groups where options 1–2 (products / pitch) are more than half"],
        ["customer_4_5_range", f"{R.share_4_5_customer.min():.3f} to {R.share_4_5_customer.max():.3f}", f"min {R.loc[R.share_4_5_customer.idxmin(), 'group']}; max {R.loc[R.share_4_5_customer.idxmax(), 'group']}"],
    ])

    # ---- visual: symmetric map (left) and axis-1 strip of groups (right)
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(17, 9), gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.55})
    fig.subplots_adjust(top=0.88)
    lay_mk = {"person": ("o", lc.C1), "company": ("s", lc.C2), "engagement": ("^", lc.C3)}
    for x in R.itertuples():
        mk, col = lay_mk.get(x.layer, ("D", lc.MUTED))
        a1.plot(x.dim1, x.dim2, mk, color=col, ms=4 + 10 * x.mass ** 0.5, mfc="white" if x.layer == "company" else col, alpha=0.9)
        if x.ctr1 > 1.5 / len(R) or x.ctr2 > 1.5 / len(R):
            a1.annotate(lc.short(x.group, 34), (x.dim1, x.dim2), xytext=(4, 3), textcoords="offset points", fontsize=6.8, color=lc.INK)
    for x in C.itertuples():
        a1.plot(x.dim1, x.dim2, "*", color=lc.INK, ms=13)
        a1.annotate(x.short_label, (x.dim1, x.dim2), xytext=(6, -10), textcoords="offset points", fontsize=8.4, fontweight="bold", color=lc.INK)
    a1.axhline(0, color=lc.GRID, lw=0.8)
    a1.axvline(0, color=lc.GRID, lw=0.8)
    a1.set_xlabel(f"Axis 1 ({I.share.iloc[0] * 100:.0f}% of inertia)")
    a1.set_ylabel(f"Axis 2 ({I.share.iloc[1] * 100:.0f}% of inertia)")
    for lay, (mk, col) in lay_mk.items():
        a1.plot([], [], mk, color=col, mfc="white" if lay == "company" else col, label=f"group — {lay} dimension")
    a1.plot([], [], "*", color=lc.INK, ms=11, label="answer option (★)")
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=8, frameon=False)
    a1.set_title(f"Symmetric map, 39 groups × 5 agendas · total inertia {tot:.4f}; subsample null {hlo:.4f}–{hhi:.4f} (ratio {tot / hmed:.2f}); "
                 f"redraw null {nlo:.4f}–{nhi:.4f}",
                 loc="left", fontsize=9.2)
    # strip: groups by share at options 1–2 (pitch) with the share at 4–5 beside
    Rs = R.sort_values("share_1_2_pitch")
    y = np.arange(len(Rs))
    a2.barh(y, Rs.share_1_2_pitch, color=lc.C2, height=0.38, align="edge", hatch="//", edgecolor=lc.INK, lw=0.3, label="options 1–2: products / prepared pitch")
    a2.barh(y - 0.38, Rs.share_4_5_customer, color=lc.C3, height=0.38, align="edge", edgecolor=lc.INK, lw=0.3, label="options 4–5: our challenges / partnering")
    a2.axvline(pa[0] + pa[1], color=lc.C2, lw=1, ls="--")
    a2.axvline(pa[3] + pa[4], color=lc.C3, lw=1, ls=":")
    a2.set_yticks(y)
    a2.set_yticklabels([lc.short(g, 44) for g in Rs.group], fontsize=6.6)
    a2.set_xlim(0, 0.85)
    a2.set_xlabel("Share of the group (dashed / dotted: all 319)")
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=1, fontsize=8, frameon=False)
    a2.set_title("Each group: the pitch end and the customer end", loc="left", fontsize=10)
    a2.grid(axis="x", color=lc.GRID, lw=0.5)
    fig.text(0.01, 0.955, "Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your interactions?' — "
             "groups mapped by the agenda they meet", fontsize=10.5, ha="left")
    lc.footer(fig, f"{OID} · CM01 correspondence analysis (Greenacre 2007) · data outputs/{OID}_rows.csv, _columns.csv, _inertia.csv · groups n >= 25 of 11 "
              "non-overlapping dimensions; groups share people across dimensions, so the map describes groups, not people (R07) · nulls (1,000 draws each): groups "
              "subsampled from the 319 without replacement; groups redrawn from the all-319 shares · option labels abridged; VERBATIM wording in the data file", y=0.0)
    lc.save(fig, f"{OID}_agenda_map.svg")
    print(I)
    print(C)
    print(tot, nlo, nmed, nhi, hlo, hmed, hhi)


if __name__ == "__main__":
    main()
