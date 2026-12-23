#!/usr/bin/env python3
"""L20261222-05 — LM20 Bayesian surprise map (Correll & Heer 2017), read along level: past the door, which questions carry the
departures of vice presidents and managers from all 319 — and which part of the room is it?

Question (analytical; lead named on 2026-12-21: PT80, the person keys differ past the door — rank the Agree and Vision questions that
carry the vice-president and manager departures). The vendor reads a segment table by the biggest gap; a gap in a small group is often
noise. Surprise weights each group-against-whole cell by how much it moves belief between a base-rate model and a sampling (de Moivre
funnel) model. Here the map is read for the level groups only, question by question, along the gates.
Method: LM20 (method candidate, exploration/lab/method_candidates.csv; unchanged from L20261215-09): base-rate likelihood 1 − |gap|;
funnel likelihood 2(1 − Φ(|z|)) with the finite-population z (every group is part of the same 319); prior 0.5 / 0.5; surprise =
KL(posterior ‖ prior) in bits, signed by direction. Fields and the share counted per field are those of L20261215-09, fixed then
(DS02 share selecting on several-answer options; DS03 'Frequently', agree, 'Important, and a differentiator', 'Very important'; every
combination checked in valid.csv; Q19_4 excluded). The top-5% threshold is set over every field × all 39 groups (n >= 25) of 11
non-overlapping dimensions, as on 2026-12-15, so today's level reading is on the same scale; then the level groups are read: combined
level (manager, director, vice president, C-level) and the published IT and business level groups with n >= 25 (IT vice president
n 12 and business C-level n 18 shown only, R05). Each cell is one group against the whole on ONE field; counts by question are tallies
of separate cells, never sums of values across questions (R01). Groups, not people (R07).
Writes outputs/L20261222-05_cells.csv, _by_question.csv, _surprise_level.svg, _summary.csv. No respondent is given a role level or
stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L05_lm20_surprise_by_level.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261222-05"
FIELDS = ([(f"S5_{i}", None, "DS02", "Target") for i in range(1, 6)] + [(f"Q1_{i}", None, "DS02", "Baseline") for i in range(1, 11)]
          + [(f"Q3_{i}", [4], "DS03", "Access") for i in range(1, 7)] + [(f"Q4_{i}", [4], "DS03", "Access") for i in range(1, 5)]
          + [(f"Q7_{i}", None, "DS02", "Access") for i in range(1, 8)]
          + [(f"Q8_{i}", [4], "DS03", "Agree") for i in range(1, 8)] + [("Q9", [4], "DS03", "Agree"), ("Q10", [4], "DS03", "Agree")]
          + [(f"Q11_{i}", None, "DS02", "Agree") for i in range(1, 7)]
          + [(f"Q12_{i}", [3, 4], "DS03", "Vision") for i in range(1, 10)] + [(f"Q13_{i}", [3], "DS03", "Vision") for i in range(1, 10)]
          + [(f"Q15_{i}", None, "DS02", "Vision") for i in range(1, 7)] + [("Q16", [4], "DS03", "Vision")]
          + [(f"Q19_{i}", [1], "DS03", "Case") for i in (1, 2, 3, 5, 6)])
GATES = ["Target", "Baseline", "Access", "Agree", "Vision", "Case"]
LEVEL_DIMS = ["D-LEVEL", "D-LEVEL-IT", "D-LEVEL-BUS"]
N_ALL = 319


def kl_bits(post, prior):
    return float(sum(p * math.log2(p / q) for p, q in zip(post, prior) if p > 0))


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for f, _, m, _ in FIELDS:
        assert f"{m}:{f}" in valid, f
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    level = [c for c in coh.index if coh.loc[c, "dimension_id"] in LEVEL_DIMS]
    groups = list(dict.fromkeys(lc.groups39(coh) + level))
    gpi = gp.set_index(["item", "cohort"]).sort_index()

    def share(f, opts, g):
        q = gpi.loc[(f, g)]
        q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
        base = int(round(float(q.base.iloc[0])))
        if opts is None:
            return float(q.share_f.iloc[0]), base
        s = q.dropna(subset=["o"]).set_index("o").share_f
        return float(sum(float(s.get(float(o), 0.0)) for o in opts)), base

    rows, prior = [], (0.5, 0.5)
    for f, opts, m, gate in FIELDS:
        pa, _ = share(f, opts, lc.ALL)
        for g in groups:
            p, n = share(f, opts, g)
            d = p - pa
            se = math.sqrt(max(pa * (1 - pa), 1e-12) / n * max(N_ALL - n, 0) / (N_ALL - 1))
            z = d / se if se > 0 else 0.0
            lb, lf = max(1 - abs(d), 1e-12), max(2 * norm.sf(abs(z)), 1e-300)
            post = (prior[0] * lb, prior[1] * lf)
            post = (post[0] / sum(post), post[1] / sum(post))
            su = kl_bits(post, prior)
            rows.append({"field": f, "question": f.split("_")[0], "gate": gate, "answer_counted": "selected" if opts is None else "+".join(map(str, opts)),
                         "combo_id": f"{m}:{f}", "item_label_VERBATIM": lc.item_text(f, qm), "cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"],
                         "n": n, "usable": n >= lc.MIN_N, "level_group": g in level, "share_group": round(p, 4), "share_all": round(pa, 4), "gap": round(d, 4),
                         "z_fpc": round(z, 3), "surprise_bits": round(su, 4), "signed_surprise": round(su if d >= 0 else -su, 4)})
    D = pd.DataFrame(rows)
    ref = D[D.cohort.isin(lc.groups39(coh))]
    thr = float(ref.surprise_bits.quantile(0.95))
    D["top5_surprise"] = D.surprise_bits >= thr
    L = D[D.level_group].copy()
    lc.write_csv(L, f"{OID}_cells.csv")
    LU = L[L.usable]
    Q = (LU.groupby(["cohort", "question", "gate"], sort=False)
         .agg(fields=("field", "size"), top5_cells=("top5_surprise", "sum"), max_surprise=("surprise_bits", "max"),
              above=("signed_surprise", lambda s: int(((s > 0) & (s.abs() >= thr)).sum())), below=("signed_surprise", lambda s: int(((s < 0) & (s.abs() >= thr)).sum())))
         .reset_index())
    Q["group"] = Q.cohort.map(lambda c: lc.tagged(c, coh, 30))
    lc.write_csv(Q, f"{OID}_by_question.csv")

    def tally(c):
        x = LU[(LU.cohort == c) & LU.top5_surprise]
        bg = x.gate.value_counts().reindex(GATES, fill_value=0)
        return "; ".join(f"{g} {bg[g]}" for g in GATES if bg[g]) or "none"

    def topq(c):
        x = Q[(Q.cohort == c) & (Q.top5_cells > 0)].sort_values(["top5_cells", "max_surprise"], ascending=False)
        return "; ".join(f"{r.question} {int(r.top5_cells)}/{r.fields} (↑{r.above} ↓{r.below})" for r in x.itertuples()) or "none"

    def cells(c, k=4):
        x = LU[(LU.cohort == c) & LU.top5_surprise].sort_values("surprise_bits", ascending=False).head(k)
        return "; ".join(f"{r.field} {r.share_group:.2f} vs {r.share_all:.2f}" for r in x.itertuples()) or "none"
    VP, MG, DR, CL = "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-MANAGER", "C-LEVEL-DIRECTOR", "C-LEVEL-C-LEVEL"
    past = LU[LU.top5_surprise & LU.gate.isin(["Agree", "Vision", "Case"])]
    door = LU[LU.top5_surprise & LU.gate.isin(["Target", "Baseline", "Access"])]
    lc.write_summary(OID, [
        ["threshold_bits", round(thr, 4), f"top-5% surprise over {len(ref)} cells (all fields × all 39 groups), as on 2026-12-15"],
        ["level_cells", len(LU), f"{LU.cohort.nunique()} level groups (n >= 25) × {LU.field.nunique()} fields"],
        ["top5_level_cells", int(LU.top5_surprise.sum()), f"of {len(LU)}; at the door (Target–Access) {len(door)}, past it (Agree–Case) {len(past)}"],
        ["vp_by_gate", tally(VP), "vice president (combined level): top-5% cells by gate"],
        ["vp_questions", topq(VP), "questions carrying the vice-president departures: top cells / fields (above all 319 ↑, below ↓)"],
        ["vp_cells", cells(VP), "most surprising vice-president cells: group vs all 319"],
        ["manager_by_gate", tally(MG), "manager (combined level)"],
        ["manager_questions", topq(MG), ""],
        ["manager_cells", cells(MG), ""],
        ["director_by_gate", tally(DR), "director (combined level)"],
        ["clevel_by_gate", tally(CL), "C-level (combined level)"],
        ["clevel_questions", topq(CL), ""],
        ["split_groups", "; ".join(f"{lc.tagged(c, coh, 26)} {tally(c)}" for c in LU.cohort.unique() if coh.loc[c, 'dimension_id'] != "D-LEVEL"), "IT and business level groups (n >= 25)"],
        ["shown_only", "; ".join(f"{lc.tagged(c, coh, 26)} (n {int(coh.loc[c, 'n_i'])}) {int((L[(L.cohort == c)].top5_surprise).sum())} cells over the threshold" for c in L[~L.usable].cohort.unique()), "below 25: shown, not compared (R05)"],
    ])

    # ---- visual: heat-table, level groups (rows) × fields in gate order (columns), signed surprise; top-5% cells outlined and marked ▲/▼
    lc.setup_plot()
    rowsg = [c for c in [CL, VP, DR, MG] + [c for c in level if coh.loc[c, "dimension_id"] != "D-LEVEL"]]
    fields = [f for f, _, _, _ in FIELDS]
    H = L.pivot_table(index="cohort", columns="field", values="signed_surprise").reindex(index=rowsg, columns=fields)
    T5 = L.pivot_table(index="cohort", columns="field", values="top5_surprise", aggfunc="max").reindex(index=rowsg, columns=fields)
    fig, ax = plt.subplots(figsize=(17, 6.8))
    vmax = float(np.nanmax(np.abs(H.values)))
    im = ax.imshow(H.values, cmap="PuOr_r", vmin=-vmax, vmax=vmax, aspect="auto")
    for i, c in enumerate(rowsg):
        for j, f in enumerate(fields):
            if bool(T5.loc[c, f]):
                ax.text(j, i, "▲" if H.loc[c, f] > 0 else "▼", ha="center", va="center", fontsize=7, color=lc.INK)
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec=lc.INK, lw=0.9))
    ax.set_yticks(range(len(rowsg)))
    ax.set_yticklabels([lc.tagged(c, coh, 30) + (" (shown only)" if not lc.usable(c, coh) else "") for c in rowsg], fontsize=7.6)
    ax.set_xticks(range(len(fields)))
    ax.set_xticklabels(fields, rotation=90, fontsize=6.4)
    prev = None
    for j, (f, _, _, g) in enumerate(FIELDS):
        if g != prev:
            ax.axvline(j - 0.5, color=lc.INK, lw=0.8)
            ax.text(j - 0.3, -0.9, g.upper(), fontsize=7.6, fontweight="bold")
            prev = g
    ax.axhline(3.5, color=lc.INK, lw=0.8)
    cb = fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01)
    cb.set_label("signed surprise (bits): + group above all 319, − below", fontsize=7.6)
    ax.set_title(f"Where do the levels depart from all 319? Bayesian surprise per field (▲/▼ outlined = top 5% of all groups' cells, ≥ {thr:.3f} bits); "
                 f"{len(door)} level cells over the line at the door, {len(past)} past it", loc="left", fontsize=9.6, pad=22)
    lc.footer(fig, f"{OID} · LM20 Bayesian surprise (Correll & Heer 2017; method candidate, unchanged from L20261215-09) · base-rate and finite-population funnel models, prior "
                   "0.5/0.5 · fields and counted shares as fixed on 2026-12-15 (DS02/DS03 combinations in valid.csv) · each cell one group vs all 319 on one field; nothing "
                   "combined across questions (R01) · outline and arrow mark the top cells, not colour alone · groups, not people (R07)", y=0.02)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    lc.save(fig, f"{OID}_surprise_level.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
