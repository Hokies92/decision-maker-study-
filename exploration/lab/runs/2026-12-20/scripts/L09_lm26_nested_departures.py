#!/usr/bin/env python3
"""L20261220-09 — Nestedness (NODF) of where kinds of decision-maker depart from all 319, read along the gates (new method candidate LM26):
are the groups that depart at later gates a subset of those that depart at Access — one ordered structure from first contact to the case —
or does each later departure belong to groups that were ordinary at Access?

Question (holistic, topology; the PT07–PT02 tension, named by L20261219-09 and again by L20261220-08). PT07: geography separates groups,
chiefly at Access. PT02: from Agree to Case the experience is largely the same whoever the decision-maker is. PT70: each country departs at
its own gate. If departures were nested — every group that departs at Vision or Case already departs at Access, and the questions with few
departing groups hold only groups that depart elsewhere too — then 'past Access it is the same' would hold for everyone but a few groups who
differ everywhere. If they are not nested, later departures belong to different groups: the experience past Access differs, but not along
the vendor's map of who differs at the door.

Method (new candidate LM26): NODF nestedness (Almeida-Neto, Guimarães, Guimarães, Loyola & Ulrich 2008; lab_common.nodf) of the incidence
matrix 39 groups × 50 questions, a cell = 1 when the group's answer distribution departs from all 319 beyond the subsample null
(p_subsample < 0.05) in L20261213-09 (IN02, 1,950 cells; read unchanged from inputs/from_2026-12-13/, checksum in inputs_manifest.csv).
Rows and columns sorted by fill (the standard NODF arrangement). Null (fixed before results): 999 seeded curveball randomisations keeping
every group's and every question's number of departures (Strona et al. 2014; lab_common.curveball) — a conservative null for nestedness
(Ulrich & Gotelli 2007); z and one-sided p. Gate reading (fixed before results): for every later gate, the share of groups that depart there
at least once that also depart at least once at Access (containment), against the same share in the null draws. Sensitivity: the same
analysis on the cells that survive Benjamini–Hochberg (bh_subsample < 0.05). The matrix holds groups, not people; groups of different
dimensions share respondents (R07); a cell is a departure of a group's answers, not of any person. No survey count is recomputed.
Writes outputs/L20261220-09_incidence.csv, _containment.csv, _nodf.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L09_lm26_nested_departures.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261220-09"
INP = "exploration/lab/runs/2026-12-20/inputs/from_2026-12-13/L20261213-09_cells.csv"
DRAWS = 999
SEED = 20261220
GATES = ["BASELINE", "ACCESS", "AGREE", "VISION", "CASE"]


def sorted_matrix(A):
    r = np.argsort(-A.sum(1), kind="stable")
    c = np.argsort(-A.sum(0), kind="stable")
    return A[np.ix_(r, c)], r, c


def containment(A, gate_of_col, groups_idx=None):
    """For each later gate: share of groups departing there (>= 1 cell) that also depart at Access (>= 1 cell)."""
    acc = A[:, gate_of_col == "ACCESS"].any(1)
    out = {}
    for g in GATES:
        if g == "ACCESS":
            continue
        dep = A[:, gate_of_col == g].any(1)
        out[g] = (int(dep.sum()), int((dep & acc).sum()), float((dep & acc).sum() / dep.sum()) if dep.sum() else float("nan"))
    return out


def analyse(C, flag, rng):
    groups = list(dict.fromkeys(C.cohort))
    items = list(dict.fromkeys(C["item"]))
    piv = C.pivot_table(index="cohort", columns="item", values=flag, aggfunc="first").reindex(index=groups, columns=items).fillna(False).astype(bool)
    A = piv.values
    gate_of_col = np.array([C[C["item"] == it].gate.iloc[0] for it in items])
    S, r, c = sorted_matrix(A)
    obs, obs_r, obs_c = lc.nodf(S)
    rows = [set(np.where(A[i])[0]) for i in range(A.shape[0])]
    nulls, cont_null = [], {g: [] for g in GATES if g != "ACCESS"}
    for _ in range(DRAWS):
        rr = lc.curveball(rows, rng, swaps=5 * len(rows))
        B = np.zeros_like(A)
        for i, s in enumerate(rr):
            B[i, sorted(s)] = True
        nulls.append(lc.nodf(sorted_matrix(B)[0])[0])
        for g, v in containment(B, gate_of_col).items():
            cont_null[g].append(v[2])
    nulls = np.array(nulls)
    z = (obs - nulls.mean()) / nulls.std(ddof=1) if nulls.std(ddof=1) > 0 else float("nan")
    p = (1 + int((nulls >= obs - 1e-12).sum())) / (DRAWS + 1)
    cont = containment(A, gate_of_col)
    crow = []
    for g, (ndep, nboth, sh) in cont.items():
        cn = np.array([x for x in cont_null[g] if not np.isnan(x)])
        crow.append({"flag": flag, "gate": g, "groups_departing": ndep, "also_at_access": nboth, "share_also_at_access": round(sh, 4) if not np.isnan(sh) else np.nan,
                     "null_mean": round(float(cn.mean()), 4) if len(cn) else np.nan, "null_p2_5": round(float(np.quantile(cn, 0.025)), 4) if len(cn) else np.nan,
                     "null_p97_5": round(float(np.quantile(cn, 0.975)), 4) if len(cn) else np.nan,
                     "p_above_null": round((1 + int((cn >= sh - 1e-12).sum())) / (len(cn) + 1), 4) if len(cn) and not np.isnan(sh) else np.nan})
    return {"A": A, "S": S, "r": r, "c": c, "groups": groups, "items": items, "gate_of_col": gate_of_col, "nodf": obs, "nodf_rows": obs_r, "nodf_cols": obs_c,
            "null_mean": float(nulls.mean()), "null_p95": float(np.quantile(nulls, 0.95)), "z": z, "p": p, "cont": pd.DataFrame(crow), "fill": float(A.mean()), "ones": int(A.sum())}


def main():
    C = lc.rd(INP)
    C["p_subsample"] = C.p_subsample.astype(float)
    C["bh_subsample"] = C.bh_subsample.astype(float)
    C["dep_p05"] = C.p_subsample < 0.05
    C["dep_bh"] = C.bh_subsample < 0.05
    coh = lc.cohorts()
    rng = np.random.default_rng(SEED)
    R = analyse(C, "dep_p05", rng)
    Rb = analyse(C, "dep_bh", rng)
    inc = pd.DataFrame(R["A"].astype(int), index=R["groups"], columns=R["items"])
    inc.insert(0, "group", [lc.label(g, coh) for g in R["groups"]])
    inc["departures"] = R["A"].sum(1)
    inc["gates_departed"] = ["; ".join(g for g in GATES if R["A"][i, R["gate_of_col"] == g].any()) for i in range(len(R["groups"]))]
    inc = inc.reset_index().rename(columns={"index": "cohort"})
    lc.write_csv(inc, f"{OID}_incidence.csv")
    cont = pd.concat([R["cont"], Rb["cont"]], ignore_index=True)
    lc.write_csv(cont, f"{OID}_containment.csv")
    acc = R["A"][:, R["gate_of_col"] == "ACCESS"].any(1)
    later = R["A"][:, np.isin(R["gate_of_col"], ["AGREE", "VISION", "CASE"])].any(1)
    only_later = [g for g, a, l in zip(R["groups"], acc, later) if l and not a]
    only_acc = [g for g, a, l in zip(R["groups"], acc, later) if a and not l]
    lc.write_summary(OID, [
        ["matrix", f"{len(R['groups'])} groups × {len(R['items'])} questions", f"departures (p_subsample < 0.05) {R['ones']} (fill {R['fill']:.3f}); BH-surviving {Rb['ones']}"],
        ["nodf", round(R["nodf"], 2), f"rows {R['nodf_rows']:.2f}; columns {R['nodf_cols']:.2f}; curveball null ({DRAWS} draws) mean {R['null_mean']:.2f}, 95th pct {R['null_p95']:.2f}; "
         f"z {R['z']:+.2f}; p {R['p']:.4f} (one-sided)"],
        ["nested_beyond_null", bool(R["nodf"] > R["null_p95"]), "rule fixed before results"],
        ["nodf_bh", round(Rb["nodf"], 2), f"BH-surviving cells only: null mean {Rb['null_mean']:.2f}, 95th pct {Rb['null_p95']:.2f}; z {Rb['z']:+.2f}; p {Rb['p']:.4f}"],
        ["containment", "; ".join(f"{r.gate.title()} {r.also_at_access}/{r.groups_departing} ({r.share_also_at_access:.2f}; null {r.null_mean:.2f}; p {r.p_above_null:.3f})"
                                  for r in R["cont"].itertuples()), "groups departing at the gate that also depart at Access (p_subsample < 0.05 cells)"],
        ["containment_bh", "; ".join(f"{r.gate.title()} {r.also_at_access}/{r.groups_departing}" for r in Rb["cont"].itertuples()), "same, BH-surviving cells only"],
        ["access_groups", int(acc.sum()), f"groups with at least one departure at Access, of {len(R['groups'])}"],
        ["later_without_access", len(only_later), "groups departing at Agree, Vision or Case but nowhere at Access: " + ("; ".join(lc.tagged(g, coh) for g in only_later) or "none")],
        ["access_only", len(only_acc), "groups departing at Access and nowhere later: " + ("; ".join(lc.tagged(g, coh) for g in only_acc) or "none")],
        ["most_departing", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.departures}" for r in inc.sort_values(['departures', 'cohort'], ascending=[False, True]).head(6).itertuples()),
         "groups with the most departures (of 50 questions)"],
    ])

    # ---- visual: the sorted incidence matrix (groups by fill, questions by fill), cells as filled squares; gate printed above each column by
    #      letter (B, A, G, V, C), so the gate pattern reads without colour; right panel: containment by gate against the null interval
    lc.setup_plot()
    fig = plt.figure(figsize=(16, 11))
    gs = fig.add_gridspec(1, 2, width_ratios=[3.4, 1], wspace=0.25)
    ax, bx = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    S, rr, cc = R["S"], R["r"], R["c"]
    gl = {"BASELINE": "B", "ACCESS": "A", "AGREE": "G", "VISION": "V", "CASE": "C"}
    gfill = {"BASELINE": "#bdbdbd", "ACCESS": lc.C2, "AGREE": lc.C5, "VISION": lc.C1, "CASE": lc.C3}
    for i in range(S.shape[0]):
        for j in range(S.shape[1]):
            g = R["gate_of_col"][cc[j]]
            if S[i, j]:
                ax.add_patch(plt.Rectangle((j - 0.45, i - 0.45), 0.9, 0.9, color=gfill[g], ec=lc.INK, lw=0.3))
                ax.text(j, i, gl[g], ha="center", va="center", fontsize=5.2, color="white" if g in ("ACCESS", "VISION", "CASE") else lc.INK)
    ax.set_xlim(-0.6, S.shape[1] - 0.4)
    ax.set_ylim(S.shape[0] - 0.4, -0.6)
    ax.set_xticks(range(S.shape[1]))
    ax.set_xticklabels([f"{R['items'][k]} ({gl[R['gate_of_col'][k]]})" for k in cc], rotation=90, fontsize=6.2)
    ax.set_yticks(range(S.shape[0]))
    ax.set_yticklabels([lc.tagged(R["groups"][k], coh, 28) for k in rr], fontsize=7)
    for x in range(S.shape[1]):
        ax.axvline(x, color=lc.GRID, lw=0.25, zorder=0)
    ax.set_title(f"Where each kind of decision-maker departs from all 319 (p_subsample < 0.05), rows and columns sorted by fill\n"
                 f"NODF {R['nodf']:.1f} (fixed-margins null mean {R['null_mean']:.1f}, 95th pct {R['null_p95']:.1f})", loc="left", fontsize=10)
    cont = R["cont"]
    for k, r in enumerate(cont.itertuples()):
        bx.plot([r.null_p2_5, r.null_p97_5], [k, k], color=lc.MUTED, lw=6, alpha=0.35, solid_capstyle="butt")
        bx.plot(r.null_mean, k, marker="|", color=lc.MUTED, ms=12, mew=2)
        bx.plot(r.share_also_at_access, k, marker="D", ms=8, mfc=gfill[r.gate], mec=lc.INK, ls="none")
        bx.text(1.02, k, f"{r.also_at_access}/{r.groups_departing}", va="center", fontsize=8, transform=bx.get_yaxis_transform())
    bx.set_yticks(range(len(cont)))
    bx.set_yticklabels([f"{r.gate.title()} ({gl[r.gate]})" for r in cont.itertuples()], fontsize=8.6)
    bx.set_ylim(len(cont) - 0.5, -0.5)
    bx.set_xlim(0, 1.05)
    bx.set_xlabel("Share of groups departing at the gate\nthat also depart at Access")
    bx.set_title("Is a later departure\nnested in Access?\n◆ observed · grey band: null 95%\n| null mean", loc="left", fontsize=9.2)
    bx.grid(axis="x", color=lc.GRID, lw=0.5)
    lc.footer(fig, f"{OID} · NODF nestedness (Almeida-Neto et al. 2008) with a curveball fixed-margins null (Strona et al. 2014; {DRAWS} seeded draws) — new method candidate LM26 · "
                   "cells from L20261213-09 (IN02 subsample null), read unchanged · gate letter in every cell (B Baseline, A Access, G Agree, V Vision, C Case), not colour alone · "
                   "groups, not people (R07)", y=0.0)
    lc.save(fig, f"{OID}_nodf.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())
    print(cont.to_string())


if __name__ == "__main__":
    main()
