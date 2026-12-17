#!/usr/bin/env python3
"""L20261216-08 — CM03 principal components of the function × level groups, question by question along the gates: do the published
cross groups line up by function or by level?

Holistic, topology; the same question as L20261216-02 (persona = function or level?) from another vantage: not one field at a time with a
test, but each question's whole answer profile as a map of the six cross groups the source publishes with n >= 25 — IT C-level (34), IT
director (70), IT manager (44), business vice president (30), business director (81), business manager (30). (IT vice presidents, 12, and
business C-level, 18, are below R05 and left out.)

Method: CM03 principal components of cohort profiles (Jolliffe 2002) on every CM03 combination in valid.csv that is not a definition of
level or function (S2, S3, S6 and the top-box / top-two variants excluded before results; the full answer profiles kept): every remaining
question set, Target → Case. For each set, the share of the between-group sum of squares (Euclidean distances between profiles; Anderson 2001, the
PERMANOVA decomposition) that lies between the two functions (R²_function) and between the three level tiers (R²_level; tiers: top = IT
C-level and business vice president — the highest published tier with n >= 25 in each function, stated as a limit — director, manager). Exact
null: every relabelling of the six groups (20 for function, 90 for level), p = share with R² >= observed (Good 2005). Because swapping the
names of the classes leaves R² unchanged, there are only 10 distinct function partitions and 15 distinct tier partitions: the smallest
attainable p is 0.1 for function and 0.067 for level, so no set can reach 0.05 — R² is read against its chance expectation (df / (n − 1):
function 0.2, level tier 0.4) and 'at the floor' means the observed split is the most extreme possible. A joint map of
all sets (each set scaled to unit total variance, so no question weighs more for having more options) is drawn with PCA.
Profiles are shares of one question at a time; sets are never added or differenced against each other (R01) — the joint map scales each set
to equal weight before concatenation, which is a display, not arithmetic between results. Groups, not people (R07).
Writes outputs/L20261216-08_sets.csv, _coords.csv, _map.svg, _summary.csv.
"""
import sys
from itertools import combinations, permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261216-08"
GROUPS = ["C-LEVEL-IT-C-LEVEL", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-MANAGER", "C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-MANAGER"]
SHORT = ["IT C-level", "IT director", "IT manager", "Bus. vice president", "Bus. director", "Bus. manager"]
FUNC = [0, 0, 0, 1, 1, 1]
TIER = [0, 1, 2, 0, 1, 2]
EXCLUDE = {"S2", "S3", "S6_1+S6_2+S6_3+S6_4+S6_5+S6_6+S6_7"}
GATE_RANK = {"TARGET": 0, "BASELINE": 1, "ACCESS": 2, "AGREE": 3, "VISION": 4, "CASE": 5}


def r2(X, lab):
    """Share of the total sum of squares (about the grand centroid) that lies between the labelled groups."""
    tot = ((X - X.mean(0)) ** 2).sum()
    lab = np.asarray(lab)
    btw = sum((lab == k).sum() * ((X[lab == k].mean(0) - X.mean(0)) ** 2).sum() for k in set(lab))
    return float(btw / tot) if tot > 0 else float("nan")


def distinct(lab):
    return sorted({tuple(lab[i] for i in p) for p in permutations(range(len(lab)))})


def main():
    valid = lc.rd("06_visualization/inventory/valid.csv")
    sets = [c.split(":", 1)[1] for c in valid.combo_id if c.startswith("CM03:") and "__" not in c and c.split(":", 1)[1] not in EXCLUDE]
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    gpi = gp.set_index(["item", "cohort"]).sort_index()
    gate_of = gp.drop_duplicates("item").set_index("item").gate.str.upper()
    for g in GROUPS:
        assert int(coh.loc[g, "n_i"]) >= lc.MIN_N, g

    def prof(items, g):
        v = []
        for it in items:
            q = gpi.loc[(it, g)]
            q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
            o = q.dropna(subset=["o"])
            v += list(o.sort_values("o").share_f) if len(o) else [float(q.share_f.iloc[0])]
        return np.array(v, float)

    perm_f, perm_t = distinct(FUNC), distinct(TIER)
    rows, blocks = [], []
    for s in sets:
        items = s.split("+")
        X = np.vstack([prof(items, g) for g in GROUPS])
        rf, rt = r2(X, FUNC), r2(X, TIER)
        pf = float(np.mean([r2(X, p) >= rf - 1e-12 for p in perm_f]))
        pt = float(np.mean([r2(X, p) >= rt - 1e-12 for p in perm_t]))
        Xc = X - X.mean(0)
        U, sv, Vt = np.linalg.svd(Xc, full_matrices=False)
        pc1 = U[:, 0] * sv[0]
        q = items[0].split("_")[0] if items[0].startswith("Q") else items[0].split("_")[0]
        rows.append({"set": s, "question": q, "gate": gate_of[items[0]].title(), "combo_id": f"CM03:{s}", "stem_VERBATIM": lc.short(lc.stem(items[0], qm), 140),
                     "columns": X.shape[1], "total_ss": round(float((Xc ** 2).sum()), 6), "r2_function": round(rf, 4), "p_function_exact": round(pf, 4),
                     "r2_level_tier": round(rt, 4), "p_level_exact": round(pt, 4), "pc1_share": round(float(sv[0] ** 2 / (sv ** 2).sum()), 4),
                     "pc1_splits_function": bool(np.sign(pc1[:3]).tolist().count(np.sign(pc1[0])) == 3 and all(np.sign(pc1[3:]) == -np.sign(pc1[0]))),
                     "excess_function": round(rf - 0.2, 4), "excess_level": round(rt - 0.4, 4),
                     "lean": "function" if rf - 0.2 > rt - 0.4 else "level", "function_at_floor": pf <= 0.1 + 1e-9, "level_at_floor": pt <= 1 / 15 + 1e-9})
        blocks.append(Xc / np.sqrt((Xc ** 2).sum()) if (Xc ** 2).sum() > 0 else Xc)
    D = pd.DataFrame(rows)
    D["_g"] = D.gate.str.upper().map(GATE_RANK)
    D = D.sort_values(["_g", "set"]).drop(columns="_g")
    D["p_function_bh"] = [round(x, 4) for x in lc.bh(D.p_function_exact)]
    D["p_level_bh"] = [round(x, 4) for x in lc.bh(D.p_level_exact)]
    lc.write_csv(D, f"{OID}_sets.csv")

    J = np.hstack(blocks)
    U, sv, Vt = np.linalg.svd(J - J.mean(0), full_matrices=False)
    sh = sv ** 2 / (sv ** 2).sum()
    F = U[:, :2] * sv[:2]
    if F[0, 0] < 0:
        F[:, 0] *= -1
    rf_all, rt_all = r2(J, FUNC), r2(J, TIER)
    pf_all = float(np.mean([r2(J, p) >= rf_all - 1e-12 for p in perm_f]))
    pt_all = float(np.mean([r2(J, p) >= rt_all - 1e-12 for p in perm_t]))
    C = pd.DataFrame({"cohort": GROUPS, "group": SHORT, "function": ["IT" if f == 0 else "business" for f in FUNC], "tier": [["top", "director", "manager"][t] for t in TIER],
                      "n": [int(coh.loc[g, "n_i"]) for g in GROUPS], "pc1": np.round(F[:, 0], 4), "pc2": np.round(F[:, 1], 4)})
    lc.write_csv(C, f"{OID}_coords.csv")
    pf_sig, pt_sig = D[D.function_at_floor], D[D.level_at_floor]
    lc.write_summary(OID, [
        ["sets", len(D), "CM03 question sets (full answer profiles), Target → Case; level- and function-defining sets excluded"],
        ["lean_function", int((D.lean == "function").sum()), "sets where R² by function exceeds its chance expectation by more than R² by level tier exceeds its own: " + "; ".join(D[D.lean == "function"].set.str.split("+").str[0].str.split("_").str[0])],
        ["lean_level", int((D.lean == "level").sum()), "; ".join(D[D.lean == "level"].set.str.split("+").str[0].str.split("_").str[0])],
        ["median_r2", f"function {D.r2_function.median():.3f}; level tier {D.r2_level_tier.median():.3f}", "chance expectation with 6 groups: function 1/5 = 0.200; level tier 2/5 = 0.400 (df / (n − 1))"],
        ["above_chance", f"function {int((D.excess_function > 0).sum())}; level tier {int((D.excess_level > 0).sum())}", f"of {len(D)} sets, R² above its chance expectation"],
        ["function_at_floor", len(pf_sig), "; ".join(f"{r.question} R² {r.r2_function:.2f} p {r.p_function_exact:.3f}" for r in pf_sig.itertuples()) or "none"],
        ["level_at_floor", len(pt_sig), "; ".join(f"{r.question} R² {r.r2_level_tier:.2f} p {r.p_level_exact:.3f}" for r in pt_sig.itertuples()) or "none"],
        ["pc1_splits_function", int(D.pc1_splits_function.sum()), "sets whose first component puts the three IT groups on one side and the three business groups on the other"],
        ["joint_map", f"PC1 {sh[0]:.3f}; PC2 {sh[1]:.3f}", f"all sets, each scaled to equal weight; R² function {rf_all:.3f} (exact p {pf_all:.3f}); R² level tier {rt_all:.3f} (exact p {pt_all:.3f})"],
        ["joint_coords", "; ".join(f"{r.group} ({r.pc1:+.2f}, {r.pc2:+.2f})" for r in C.itertuples()), "PC1, PC2"],
    ])

    # ---- visual: left = R² by function vs by level tier per question set (gate-ordered), right = joint PCA of the six groups
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 7.2), gridspec_kw={"width_ratios": [1.6, 1], "wspace": 0.35})
    y = np.arange(len(D))
    ax.axvline(0.2, color=lc.C1, lw=0.8, ls=":")
    ax.axvline(0.4, color=lc.C2, lw=0.8, ls=":")
    for k, r in enumerate(D.itertuples()):
        ax.plot([r.r2_function, r.r2_level_tier], [k, k], color=lc.GRID, lw=1.2, zorder=1)
        ax.scatter(r.r2_function, k, marker="o", s=46, color=lc.C1 if r.function_at_floor else "white", edgecolors=lc.C1, lw=1.3, zorder=3)
        ax.scatter(r.r2_level_tier, k, marker="s", s=46, color=lc.C2 if r.level_at_floor else "white", edgecolors=lc.C2, lw=1.3, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.gate[:6]} · {r.question}{' (' + str(r.set.count('+') + 1) + ' items)' if '+' in r.set else ''}" for r in D.itertuples()], fontsize=8.2)
    ax.set_ylim(len(D) - 0.4, -0.6)
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of the between-group spread explained (R²)")
    ax.scatter([], [], marker="o", color=lc.C1, label="by function (IT vs business); chance 0.20")
    ax.scatter([], [], marker="s", color=lc.C2, label="by level tier (top / director / manager); chance 0.40")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.09), fontsize=8, frameon=False, ncol=2, title="filled = the most extreme split possible\n(exact p at its floor: function 0.1, level 0.067)", title_fontsize=8)
    ax.set_title("Question by question: do the six cross groups sort by function or by level?", loc="left", fontsize=10.5)
    mk = {("IT", "top"): ("D", lc.C1), ("IT", "director"): ("o", lc.C1), ("IT", "manager"): ("^", lc.C1),
          ("business", "top"): ("D", lc.C2), ("business", "director"): ("o", lc.C2), ("business", "manager"): ("^", lc.C2)}
    for r in C.itertuples():
        m, c = mk[(r.function, r.tier)]
        ax2.scatter(r.pc1, r.pc2, marker=m, s=90, color=c, edgecolors=lc.INK, lw=0.6, zorder=3)
        ax2.annotate(f"{r.group} ({r.n})", (r.pc1, r.pc2), xytext=(6, 5), textcoords="offset points", fontsize=8.5)
    ax2.axhline(0, color=lc.GRID, lw=0.8)
    ax2.axvline(0, color=lc.GRID, lw=0.8)
    lim = float(np.abs(C[["pc1", "pc2"]].values).max()) * 1.45
    ax2.set_xlim(-lim, lim)
    ax2.set_ylim(-lim, lim)
    ax2.set_xlabel(f"PC1 ({sh[0] * 100:.0f}%)")
    ax2.set_ylabel(f"PC2 ({sh[1] * 100:.0f}%)")
    ax2.set_title(f"All {len(D)} sets on one map (each set equal weight)", loc="left", fontsize=10.5)
    ax2.text(-lim * 0.97, -lim * 0.95, "◆ top tier  ● director  ▲ manager\nblue = IT, orange = business", fontsize=8, color=lc.MUTED)
    fig.subplots_adjust(bottom=0.24)
    lc.footer(fig, f"{OID} · CM03 principal components of cohort profiles with the PERMANOVA share of spread (Anderson 2001), exact relabelling null over the six groups · top tier = IT C-level "
                   "and business vice president (the highest tier with n >= 25 in each function; not the same title) · level- and function-defining questions excluded · groups, not people (R07)")
    lc.save(fig, f"{OID}_map.svg")
    print(D[["set", "gate", "r2_function", "p_function_exact", "r2_level_tier", "p_level_exact", "lean"]].to_string())
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
