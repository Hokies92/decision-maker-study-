#!/usr/bin/env python3
"""L20261230-05 — LM40 association rules with lift between two frames of the same person (NEW method candidate,
exploration/lab/method_candidates.csv): when a decision-maker credits a behaviour in their best account (Q22 sales team or Q24 primary contact),
what do they find in their worst (Q23 or Q25)? Directional rules 'credited X in the best → found Y in the worst', with support, confidence and
lift against a pairing null.

Why this vantage (mirror, then inversion): a vendor's enablement programme treats behaviours as a menu — train 'knows the business', 'responsive',
'solves problems' — and assumes the customer weighs each on its own. The mirror asks whether the best and the worst of one person are written on
the same axis (the same behaviour credited and missed: the diagonal) or on different ones (credited for knowledge, faulted for putting the sale
first: off the diagonal). The inversion reads the rule from the worst back: what the customer misses is predicted by what they prize.
Method: association rules (Agrawal, Imieliński & Swami 1993; Brin, Motwani, Ullman & Tsur 1997 for lift; Hahsler, Grün & Hornik 2005) on one
person's two frames, with a permutation null that keeps every person's best set and every person's worst set and re-pairs them at random (each
code's frequency in each frame unchanged): lift_obs against 4,999 re-pairings (seed 20261230), two-sided p, BH across all rules.
Design (stated before results): behaviour codes (Phase 5 layer 'behaviour', INFERRED), presence per answer, polarity ignored; codable = the
answer carries a valence code. Unit: respondents with at least one codable best (Q22 or Q24) and at least one codable worst (Q23 or Q25) answer.
Codes: the ten behaviours named by the most of these respondents in either frame (rule fixed before results) → 100 rules X → Y. Minimum
support for a rule to be read: 3 respondents with both.
Beside the rules, the frame shift of each behaviour inside the person (named in the best only vs the worst only) is tested by the exact McNemar\ntest (McNemar 1947; register IS05 logic applied to written codes within person), BH across the ten — a descriptive companion, not a prediction.\nPredictions fixed before results: P1 (PT111, one lens, rotated from the abstract to best ↔ worst): the median lift of the ten diagonal rules
(X → X) exceeds the median lift of the 90 off-diagonal rules. P2: at least one diagonal rule is beyond BH.
Rules: written answers only (R08); each person compared only with themselves; never joined to survey shares; no role level or stakeholder type
on any respondent (none exists); codes are INFERRED. The study date is not used.
Writes outputs/L20261230-05_rules.csv, _codes.csv, _rules.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L05_lm40_credited_then_missed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-05"
SEED, PERMS, TOP, MINSUP = 20261230, 4999, 10, 3
BEST, WORST = ["Q22", "Q24"], ["Q23", "Q25"]


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    frame = lc.rd("05_open_ended/coding_frame.csv")
    labels = frame[frame.layer == "behaviour"].set_index("code").label
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "QL02:CODE:behaviour" in valid and "NS03:CODE:behaviour" in valid
    codable = set(codes[codes.layer == "valence"].answer_id)
    cod = codes[codes.answer_id.isin(codable)]
    resp = sorted(set(cod[cod["item"].isin(BEST)].respid) & set(cod[cod["item"].isin(WORST)].respid), key=int)
    b = cod[(cod.layer == "behaviour") & cod.respid.isin(resp)]
    freq = b[b["item"].isin(BEST + WORST)].groupby("code").respid.nunique()
    top = sorted(freq.index, key=lambda c: (-freq[c], c))[:TOP]
    idx = {r: i for i, r in enumerate(resp)}
    N = len(resp)
    X = np.zeros((N, TOP), bool)  # credited in the best
    Y = np.zeros((N, TOP), bool)  # found in the worst
    for j, c in enumerate(top):
        for r in b[(b.code == c) & b["item"].isin(BEST)].respid:
            X[idx[r], j] = True
        for r in b[(b.code == c) & b["item"].isin(WORST)].respid:
            Y[idx[r], j] = True
    obs = X.T.astype(int) @ Y.astype(int)  # TOP × TOP joint counts
    px, py = X.mean(0), Y.mean(0)
    rng = np.random.default_rng(SEED)
    ge = np.zeros_like(obs, dtype=int)
    le = np.zeros_like(obs, dtype=int)
    Xi = X.T.astype(int)
    for _ in range(PERMS):
        J = Xi @ Y[rng.permutation(N)].astype(int)
        ge += J >= obs
        le += J <= obs
    rows = []
    for i, a in enumerate(top):
        for j, c in enumerate(top):
            k = int(obs[i, j])
            exp = px[i] * py[j] * N
            p = float(min(1.0, 2 * min((1 + ge[i, j]) / (PERMS + 1), (1 + le[i, j]) / (PERMS + 1))))
            rows.append({"antecedent_best": a, "antecedent_label": labels[a], "consequent_worst": c, "consequent_label": labels[c], "diagonal": a == c,
                         "n_best": int(X[:, i].sum()), "n_worst": int(Y[:, j].sum()), "both": k, "expected": round(exp, 3), "support": round(k / N, 4),
                         "confidence": round(k / X[:, i].sum(), 4) if X[:, i].sum() else float("nan"), "lift": round(k / exp, 4) if exp > 0 else float("nan"),
                         "p_perm": round(p, 5), "readable": k >= MINSUP, "combo_id": "QL02:CODE:behaviour; NS03:CODE:behaviour"})
    R = pd.DataFrame(rows)
    R["p_bh"] = np.round(lc.bh(R.p_perm.values), 5)
    R["verdict"] = np.where(R.p_bh < 0.05, np.where(R.both > R.expected, "MORE than chance", "LESS than chance"),
                            np.where(R.p_perm < 0.05, np.where(R.both > R.expected, "more (uncorrected)", "less (uncorrected)"), ""))
    lc.write_csv(R, f"{OID}_rules.csv")
    from scipy.stats import binomtest
    crow = []
    for j, c in enumerate(top):
        only_b, only_w = int((X[:, j] & ~Y[:, j]).sum()), int((~X[:, j] & Y[:, j]).sum())
        pm = binomtest(only_b, only_b + only_w, 0.5).pvalue if only_b + only_w else 1.0
        crow.append({"code": c, "label": labels[c], "credited_in_best": int(X[:, j].sum()), "found_in_worst": int(Y[:, j].sum()),
                     "share_best": round(px[j], 4), "share_worst": round(py[j], 4), "best_only": only_b, "worst_only": only_w, "p_mcnemar_exact": round(float(pm), 6)})
    Cd = pd.DataFrame(crow)
    Cd["p_mcnemar_bh"] = np.round(lc.bh(Cd.p_mcnemar_exact.values), 6)
    lc.write_csv(Cd, f"{OID}_codes.csv")
    dg, od = R[R.diagonal], R[~R.diagonal]
    p1 = "held" if dg.lift.median() > od.lift.median() else "not held"
    p2 = "held" if (dg.p_bh < 0.05).any() else "not held"
    strong = R[R.p_perm < 0.05].sort_values("p_perm")
    lc.write_summary(OID, [
        ["respondents", N, "respondents with a codable best (Q22 or Q24) and a codable worst (Q23 or Q25) answer"],
        ["codes", "; ".join(f"{r.label} (best {r.credited_in_best}, worst {r.found_in_worst})" for r in Cd.itertuples()), "the ten behaviours named by the most of them in either frame (rule fixed before results)"],
        ["rules", len(R), f"readable (both >= {MINSUP}): {int(R.readable.sum())}"],
        ["beyond_bh", int((R.p_bh < 0.05).sum()), "; ".join(f"{r.antecedent_label} → {r.consequent_label}: {r.both} vs {r.expected:.1f} (lift {r.lift:.2f}, BH {r.p_bh:.3f})" for r in R[R.p_bh < 0.05].itertuples()) or "none"],
        ["uncorrected", int((R.p_perm < 0.05).sum()), "; ".join(f"{r.antecedent_label} → {r.consequent_label}: {r.both} vs {r.expected:.1f} (lift {r.lift:.2f}, p {r.p_perm:.3f})" for r in strong.itertuples()) or "none"],
        ["p1_diagonal_lift", p1, f"P1 (PT111 rotated): median lift diagonal {dg.lift.median():.2f} vs off-diagonal {od.lift.median():.2f}"],
        ["p2_diagonal_bh", p2, "P2: diagonal rules beyond BH: " + ("; ".join(dg[dg.p_bh < 0.05].antecedent_label) or "none")],
        ["diagonal", "; ".join(f"{r.antecedent_label} {r.both} vs {r.expected:.1f} (lift {r.lift:.2f}, p {r.p_perm:.3f})" for r in dg.itertuples()), "credited in the best and found in the worst by the same person"],
        ["frame_asymmetry", "; ".join(f"{r.label} {r.share_best:.2f} → {r.share_worst:.2f}" for r in Cd.sort_values("share_worst", ascending=False).itertuples()), "share of these respondents naming each behaviour in the best → in the worst"],
        ["frame_shift_mcnemar", "; ".join(f"{r.label} {r.best_only}:{r.worst_only} (BH {r.p_mcnemar_bh:.4f})" for r in Cd[Cd.p_mcnemar_bh < 0.05].sort_values("p_mcnemar_bh").itertuples()) or "none",
         "behaviours named in one frame and not the other by the same person (best only : worst only), exact McNemar, BH across 10 — beyond BH listed"],
        ["knows_business_rules", "; ".join(f"→ {r.consequent_label} conf {r.confidence:.2f} lift {r.lift:.2f}" for r in R[R.antecedent_best == "B-KNOWS-BUSINESS"].sort_values("lift", ascending=False).head(4).itertuples()),
         "those who credit knowing the business in the best: what they find in the worst (top four by lift)"],
    ])

    # ---- visual: (left) frame asymmetry — share in best vs worst per behaviour; (right) lift matrix best (rows) → worst (columns)
    lc.setup_plot()
    fig, (ax0, ax) = plt.subplots(1, 2, figsize=(16, 7.6), gridspec_kw={"width_ratios": [0.8, 1.4]})
    o = Cd.sort_values("share_best").reset_index(drop=True)
    for yy, r in o.iterrows():
        ax0.plot([r.share_best, r.share_worst], [yy, yy], color=lc.GRID, lw=2, zorder=1)
        ax0.scatter(r.share_best, yy, marker="o", s=50, color=lc.C1, zorder=2)
        ax0.scatter(r.share_worst, yy, marker="s", s=50, facecolor="white", edgecolor=lc.C2, lw=1.4, zorder=3)
        ax0.text(max(r.share_best, r.share_worst) + 0.012, yy, f"{r.share_best:.2f} → {r.share_worst:.2f}", va="center", fontsize=7)
    ax0.set_yticks(range(len(o)))
    ax0.set_yticklabels(o.label, fontsize=8)
    ax0.set_xlim(0, max(o.share_best.max(), o.share_worst.max()) + 0.12)
    ax0.set_xlabel("share of the same people naming it\n● credited in the best (Q22/Q24)   □ found in the worst (Q23/Q25)", fontsize=8)
    ax0.set_title(f"Same {N} people, two frames", loc="left", fontsize=9.5)
    L = np.array([[R[(R.antecedent_best == a) & (R.consequent_worst == c)].lift.iloc[0] for c in top] for a in top])
    im = ax.imshow(np.log2(np.clip(L, 0.125, 8)), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
    for i, a in enumerate(top):
        for j, c in enumerate(top):
            r = R[(R.antecedent_best == a) & (R.consequent_worst == c)].iloc[0]
            mark = {"MORE than chance": " ++", "LESS than chance": " −−", "more (uncorrected)": " +?", "less (uncorrected)": " −?"}.get(r.verdict, "")
            ax.text(j, i, f"{r.both}{mark}", ha="center", va="center", fontsize=7.4, fontweight="bold" if r.diagonal else "normal",
                    color="white" if abs(np.log2(max(min(r.lift if r.lift == r.lift else 1, 8), 0.125))) > 1.4 else lc.INK)
        ax.add_patch(plt.Rectangle((i - 0.5, i - 0.5), 1, 1, fill=False, ec=lc.INK, lw=1.2))
    ax.set_xticks(range(len(top)))
    ax.set_xticklabels([lc.short(labels[c], 18) for c in top], rotation=40, ha="right", fontsize=7.4)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels([lc.short(labels[c], 26) for c in top], fontsize=7.6)
    ax.set_xlabel("found in the WORST (consequent)", fontsize=8)
    ax.set_ylabel("credited in the BEST (antecedent)", fontsize=8)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01)
    cb.set_label("log2(lift)", fontsize=8)
    ax.set_title("Rules best → worst: cell = people with both; boxed = same behaviour; ++/−− beyond BH; +?/−? before correction", loc="left", fontsize=9.5)
    fig.suptitle("Credited in the best, found in the worst: is one person's best and worst written on the same behaviour?", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    lc.footer(fig, f"{OID} · LM40 association rules with lift (Agrawal et al. 1993; Brin et al. 1997) — new method candidate · re-pairing null keeps each person's best and worst "
              "sets, 4,999 draws, BH across 100 rules · behaviour codes INFERRED (Phase 5) · written answers only (R08) · no role level or stakeholder type on any respondent", y=0.01)
    lc.save(fig, f"{OID}_rules.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
