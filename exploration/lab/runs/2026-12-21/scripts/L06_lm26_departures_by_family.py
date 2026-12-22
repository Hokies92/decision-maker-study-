#!/usr/bin/env python3
"""L20261221-06 — Nestedness (NODF) of departures from all 319, read separately inside each family of the vendor's segment keys:
is 'who differs at the door is not who differs later' (PT77) a story of the person (function, level), of the firm (size, revenue,
what it sells, industry), or of geography?

Question (holistic, topology; lead named on 2026-12-20). L20261220-09 found the 39 × 50 departure matrix not nested along the gates:
groups that depart at Agree, Vision or Case are less often Access departers than a fixed-margins null gives. The 39 groups mix four
kinds of segment key. Rotated: the same reading inside each family alone. If the later departures belong to the person keys (level,
function) while geography stops at Access, a vendor's map of 'who differs' changes with the gate it looks at.

Method: LM26 unchanged (method candidate, exploration/lab/method_candidates.csv; Almeida-Neto et al. 2008; Strona et al. 2014;
Ulrich & Gotelli 2007), applied to sub-matrices. Families fixed before results (from cohort_dimensions.csv):
    person     D-FUNCTION, D-LEVEL, D-LEVEL-IT, D-LEVEL-BUS                 (12 groups)
    firm       D-EMPLOYEES, D-REVENUE, D-SELLSTO, D-INDUSTRY7               (18 groups)
    geography  D-COUNTRY, D-REGION                                          (6 groups)
    contact    D-CONTACTFREQ                                                (3 groups; shown, not tested: fewer than 6 groups)
A cell = 1 when the group departs from all 319 beyond the subsample null (p_subsample < 0.05) in L20261213-09 (IN02; read unchanged
from inputs/from_2026-12-13/). Per family: NODF of the sorted sub-matrix against 999 seeded curveball draws (fixed margins); Access
containment of each later gate against the same draws; groups departing only past Access. Rule fixed before results: a family 'stops at
Access' when it has departures at Access and none at Agree, Vision or Case; 'later without Access' as in L20261220-09. Groups, not people
(R07); groups of different dimensions within a family share respondents. No survey count is recomputed. No respondent is given a role
level or stakeholder type.
Writes outputs/L20261221-06_families.csv, _gates.csv, _nodf_families.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L06_lm26_departures_by_family.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-06"
INP = "exploration/lab/runs/2026-12-21/inputs/from_2026-12-13/L20261213-09_cells.csv"
DRAWS = 999
SEED = 20261221
GATES = ["BASELINE", "ACCESS", "AGREE", "VISION", "CASE"]
LATER = ["AGREE", "VISION", "CASE"]
FAMILIES = {"person": ["D-FUNCTION", "D-LEVEL", "D-LEVEL-IT", "D-LEVEL-BUS"], "firm": ["D-EMPLOYEES", "D-REVENUE", "D-SELLSTO", "D-INDUSTRY7"],
            "geography": ["D-COUNTRY", "D-REGION"], "contact": ["D-CONTACTFREQ"]}
MIN_ROWS = 6


def sorted_matrix(A):
    r = np.argsort(-A.sum(1), kind="stable")
    c = np.argsort(-A.sum(0), kind="stable")
    return A[np.ix_(r, c)], r, c


def main():
    C = lc.rd(INP)
    C["dep"] = C.p_subsample.astype(float) < 0.05
    coh = lc.cohorts()
    C["dim"] = C.cohort.map(coh.dimension_id)
    items = list(dict.fromkeys(C["item"]))
    gate_of_col = np.array([C[C["item"] == it].gate.iloc[0] for it in items])
    rng = np.random.default_rng(SEED)
    fam_rows, gate_rows, mats = [], [], {}
    for fam, dims in FAMILIES.items():
        sub = C[C.dim.isin(dims)]
        groups = list(dict.fromkeys(sub.cohort))
        A = sub.pivot_table(index="cohort", columns="item", values="dep", aggfunc="first").reindex(index=groups, columns=items).fillna(False).astype(bool).values
        S, r, c = sorted_matrix(A)
        obs, obs_r, obs_c = lc.nodf(S)
        tested = len(groups) >= MIN_ROWS
        null_mean = null_p95 = z = p = float("nan")
        if tested:
            rows = [set(np.where(A[i])[0]) for i in range(A.shape[0])]
            nulls = []
            for _ in range(DRAWS):
                rr = lc.curveball(rows, rng, swaps=5 * len(rows))
                B = np.zeros_like(A)
                for i, s in enumerate(rr):
                    B[i, sorted(s)] = True
                nulls.append(lc.nodf(sorted_matrix(B)[0])[0])
            nulls = np.array(nulls)
            null_mean, null_p95 = float(nulls.mean()), float(np.quantile(nulls, 0.95))
            z = (obs - null_mean) / nulls.std(ddof=1) if nulls.std(ddof=1) > 0 else float("nan")
            p = (1 + int((nulls >= obs - 1e-12).sum())) / (DRAWS + 1)
        acc = A[:, gate_of_col == "ACCESS"].any(1)
        later = A[:, np.isin(gate_of_col, LATER)].any(1)
        by_gate = {g: int(A[:, gate_of_col == g].sum()) for g in GATES}
        cells_by_gate = {g: int((gate_of_col == g).sum()) * len(groups) for g in GATES}
        for g in GATES:
            gate_rows.append({"family": fam, "gate": g, "groups": len(groups), "cells": cells_by_gate[g], "departures": by_gate[g],
                              "rate": round(by_gate[g] / cells_by_gate[g], 4) if cells_by_gate[g] else np.nan,
                              "groups_departing": int(A[:, gate_of_col == g].any(1).sum())})
        only_later = [groups[i] for i in range(len(groups)) if later[i] and not acc[i]]
        only_acc = [groups[i] for i in range(len(groups)) if acc[i] and not later[i]]
        acc_rate = by_gate["ACCESS"] / cells_by_gate["ACCESS"]
        later_rate = sum(by_gate[g] for g in LATER) / sum(cells_by_gate[g] for g in LATER)
        fam_rows.append({"family": fam, "dimensions": "; ".join(dims), "groups": len(groups), "departures": int(A.sum()), "fill": round(float(A.mean()), 4),
                         "nodf": round(obs, 2), "nodf_rows": round(obs_r, 2), "nodf_cols": round(obs_c, 2), "tested": tested,
                         "null_mean": round(null_mean, 2) if tested else np.nan, "null_p95": round(null_p95, 2) if tested else np.nan,
                         "z": round(z, 2) if tested else np.nan, "p_one_sided": round(p, 4) if tested else np.nan,
                         "nested_beyond_null": bool(tested and obs > null_p95), "access_rate": round(acc_rate, 4), "later_rate": round(later_rate, 4),
                         "groups_access": int(acc.sum()), "groups_later": int(later.sum()),
                         "later_without_access": "; ".join(lc.tagged(g, coh) for g in only_later), "access_only": "; ".join(lc.tagged(g, coh) for g in only_acc),
                         "stops_at_access": bool(acc.any() and not later.any())})
        mats[fam] = (S, [groups[k] for k in r], [items[k] for k in c], gate_of_col[c])
    F = pd.DataFrame(fam_rows)
    G = pd.DataFrame(gate_rows)
    lc.write_csv(F, f"{OID}_families.csv")
    lc.write_csv(G, f"{OID}_gates.csv")
    rows = [["families", len(F), "person 12, firm 18, geography 6, contact 3 groups; cells from L20261213-09 (p_subsample < 0.05)"]]
    for f in F.itertuples():
        rows.append([f"{f.family}_nodf", f.nodf, (f"null mean {f.null_mean:.2f}, 95th pct {f.null_p95:.2f}; z {f.z:+.2f}; p {f.p_one_sided:.4f} (one-sided); "
                                                  f"nested beyond null {f.nested_beyond_null}") if f.tested else "shown, not tested (fewer than 6 groups)"])
        rows.append([f"{f.family}_rates", f"Access {f.access_rate:.3f}; Agree–Case {f.later_rate:.3f}",
                     f"departure rate per group × question cell; groups departing at Access {f.groups_access} of {f.groups}, past Access {f.groups_later}"])
        rows.append([f"{f.family}_later_without_access", len(f.later_without_access.split("; ")) if f.later_without_access else 0, f.later_without_access or "none"])
        rows.append([f"{f.family}_access_only", len(f.access_only.split("; ")) if f.access_only else 0, f.access_only or "none"])
    gg = G.pivot_table(index="family", columns="gate", values="rate", aggfunc="first").reindex(index=list(FAMILIES), columns=GATES)
    rows.append(["rate_by_gate", "; ".join(f"{fam}: " + ", ".join(f"{g.title()} {gg.loc[fam, g]:.2f}" for g in GATES[1:]) for fam in FAMILIES), "departure rate (cells departing / cells) by gate"])
    hi = {g: gg[g].idxmax() for g in GATES[1:]}
    rows.append(["highest_family_by_gate", "; ".join(f"{g.title()} {hi[g]}" for g in GATES[1:]), "family with the highest departure rate at each gate"])
    lc.write_summary(OID, rows)

    # ---- visual: four sorted incidence matrices side by side (gate letter in every cell), and the departure rate by gate per family
    lc.setup_plot()
    gl = {"BASELINE": "B", "ACCESS": "A", "AGREE": "G", "VISION": "V", "CASE": "C"}
    gfill = {"BASELINE": "#bdbdbd", "ACCESS": lc.C2, "AGREE": lc.C5, "VISION": lc.C1, "CASE": lc.C3}
    fig = plt.figure(figsize=(17, 15))
    gs = fig.add_gridspec(5, 1, height_ratios=[12, 18, 6, 3, 9], hspace=0.62)
    for k, fam in enumerate(FAMILIES):
        ax = fig.add_subplot(gs[k])
        S, gr, it, gcol = mats[fam]
        for i in range(S.shape[0]):
            for j in range(S.shape[1]):
                if S[i, j]:
                    ax.add_patch(plt.Rectangle((j - 0.45, i - 0.45), 0.9, 0.9, color=gfill[gcol[j]], ec=lc.INK, lw=0.3))
                    ax.text(j, i, gl[gcol[j]], ha="center", va="center", fontsize=5, color="white" if gcol[j] in ("ACCESS", "VISION", "CASE") else lc.INK)
        ax.set_xlim(-0.6, S.shape[1] - 0.4)
        ax.set_ylim(S.shape[0] - 0.4, -0.6)
        ax.set_yticks(range(S.shape[0]))
        ax.set_yticklabels([lc.tagged(g, coh, 30) for g in gr], fontsize=7)
        ax.set_xticks(range(S.shape[1]))
        ax.set_xticklabels([f"{x.replace('_PurchaseLimit', '')} ({gl[g]})" for x, g in zip(it, gcol)], rotation=90, fontsize=5.6)
        for x in range(S.shape[1]):
            ax.axvline(x, color=lc.GRID, lw=0.25, zorder=0)
        f = F[F.family == fam].iloc[0]
        st = (f"NODF {f.nodf:.1f} (null mean {f.null_mean:.1f}, 95th pct {f.null_p95:.1f}; p {f.p_one_sided:.3f})" if f.tested else f"NODF {f.nodf:.1f} (shown, not tested)")
        ax.set_title(f"{fam.title()} keys — {f.groups} groups, {f.departures} departures · {st} · Access rate {f.access_rate:.2f}, Agree–Case rate {f.later_rate:.2f}",
                     loc="left", fontsize=9.2)
    bx = fig.add_subplot(gs[4])
    marks = {"person": "o", "firm": "s", "geography": "D", "contact": "^"}
    cols = {"person": lc.C1, "firm": lc.C3, "geography": lc.C2, "contact": lc.C4}
    x = np.arange(len(GATES) - 1)
    for fam in FAMILIES:
        y = [gg.loc[fam, g] for g in GATES[1:]]
        bx.plot(x, y, marker=marks[fam], color=cols[fam], lw=1.6, ms=8, mec=lc.INK, label=fam)
        bx.text(x[-1] + 0.08, y[-1], fam, va="center", fontsize=8.5, color=lc.INK)
    bx.set_xticks(x)
    bx.set_xticklabels([g.title() for g in GATES[1:]])
    bx.set_ylabel("Departure rate\n(cells departing / cells)")
    bx.grid(axis="y", color=lc.GRID, lw=0.5)
    bx.legend(frameon=False, fontsize=8, loc="upper right")
    bx.set_title("Translation along the gates: where each family of segment keys departs from all 319", loc="left", fontsize=9.5)
    lc.footer(fig, f"{OID} · LM26 NODF nestedness (Almeida-Neto et al. 2008) with a curveball fixed-margins null (Strona et al. 2014; {DRAWS} seeded draws per family), unchanged "
                   "from L20261220-09, applied inside each family of segment keys (families fixed before results) · cells from L20261213-09 (IN02, p_subsample < 0.05), read unchanged · "
                   "gate letter in every cell (B Baseline, A Access, G Agree, V Vision, C Case) and marker shape per family, not colour alone · groups, not people (R07)", y=0.03)
    lc.save(fig, f"{OID}_nodf_families.svg")
    print(F.to_string())
    print(gg.to_string())


if __name__ == "__main__":
    main()
