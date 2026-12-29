#!/usr/bin/env python3
"""L20261228-04 — MK03 SERVQUAL dimensions, read as a mirror inside each person: when a decision-maker recalls their best and their worst
sales team (Q22 / Q23), and their best and worst primary contact (Q24 / Q25), in which service dimension do they speak of each —
reliability, responsiveness, assurance, empathy, tangibles? Rotation beside it: the sales team against the person.

Lead: L20261227-05 read the behaviour layer best ↔ worst inside each person (QL02) and found one behaviour marking the worst on both counts
(PT104). Rotation to another coding layer of the same answers: the SERVQUAL layer (Phase 5 M6; Parasuraman, Zeithaml & Berry 1988), read
earlier only as frame-level shares (L20261206-06, L20261210-06), never paired inside the person.
Design (stated before results): SERVQUAL codes (layer 'servqual', INFERRED: S-RELIABILITY, S-RESPONSIVENESS, S-ASSURANCE, S-EMPATHY,
S-TANGIBLES, and S-NONE 'no SERVQUAL dimension'), presence per answer, polarity ignored (the dimension spoken of, praised or missed);
codable = the answer carries a valence code. Unit: respondents with a codable best AND a codable worst answer about the same object.
Separation of a dimension = share naming it in the best − share naming it in the worst (same people). Null (within-respondent): best and
worst labels swapped per respondent with probability 1/2, 9,999 seeded draws (seed 20261228) — keeps each person's codes; two-sided p per
dimension (the permutation form of McNemar's test), BH across the 12 dimension × object readings. Descriptive beside it, never tested and
never differenced against the pairs: the share of Q21 answers (what differentiates a vendor, asked in the abstract) naming each dimension.
No prediction about direction is made.
Rules: written answers only (no survey share used, R08); respondents compared only with themselves; no role level or stakeholder type on any
respondent (none exists); codes are INFERRED. The study date is not used.
Writes outputs/L20261228-04_dimensions.csv, _servqual.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L04_mk03_servqual_best_and_worst_in_the_same_person.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261228-04"
SEED, DRAWS = 20261228, 9999
PAIRS = [("sales team", "Q22", "Q23"), ("contact", "Q24", "Q25")]
DIMS = ["S-RELIABILITY", "S-RESPONSIVENESS", "S-ASSURANCE", "S-EMPATHY", "S-TANGIBLES", "S-NONE"]


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    frame = lc.rd("05_open_ended/coding_frame.csv")
    labels = frame[frame.layer == "servqual"].set_index("code").label
    codable = set(codes[codes.layer == "valence"].answer_id)
    sq = codes[(codes.layer == "servqual") & codes.answer_id.isin(codable)]
    rng = np.random.default_rng(SEED)
    rows = []
    for obj, qb, qw in PAIRS:
        ab = {r for r in codes[(codes["item"] == qb) & codes.answer_id.isin(codable)].respid}
        aw = {r for r in codes[(codes["item"] == qw) & codes.answer_id.isin(codable)].respid}
        resp = sorted(ab & aw, key=lambda s: int(s))
        idx = {r: i for i, r in enumerate(resp)}
        B = np.zeros((len(resp), len(DIMS)), bool)
        W = np.zeros_like(B)
        for M, q in ((B, qb), (W, qw)):
            for r in sq[sq["item"] == q].itertuples():
                if r.respid in idx:
                    M[idx[r.respid], DIMS.index(r.code)] = True
        d = B.mean(0) - W.mean(0)
        nd = np.empty((DRAWS, len(DIMS)))
        for k in range(DRAWS):
            fl = rng.random(len(resp)) < 0.5
            nd[k] = np.where(fl[:, None], W, B).mean(0) - np.where(fl[:, None], B, W).mean(0)
        p = (1 + (np.abs(nd) >= np.abs(d) - 1e-12).sum(0)) / (DRAWS + 1)
        for j, c in enumerate(DIMS):
            rows.append({"object": obj, "best_item": qb, "worst_item": qw, "dimension": c, "label": labels[c], "respondents": len(resp),
                         "share_best": round(B[:, j].mean(), 4), "share_worst": round(W[:, j].mean(), 4), "separation": round(float(d[j]), 4),
                         "best_only": int((B[:, j] & ~W[:, j]).sum()), "worst_only": int((~B[:, j] & W[:, j]).sum()), "both": int((B[:, j] & W[:, j]).sum()),
                         "p_perm": round(float(p[j]), 5), "combo_id": "MK03:CODE:servqual"})
    D = pd.DataFrame(rows)
    D["p_bh"] = np.round(lc.bh(D.p_perm.values), 5)
    q21 = set(codes[(codes["item"] == "Q21") & codes.answer_id.isin(codable)].answer_id)
    q21n = len(q21)
    q21s = {c: len(set(sq[(sq["item"] == "Q21") & (sq.code == c)].answer_id)) / q21n for c in DIMS}
    D["q21_share_descriptive"] = D.dimension.map(lambda c: round(q21s[c], 4))
    lc.write_csv(D, f"{OID}_dimensions.csv")

    def obj_line(o):
        x = D[D.object == o]
        return "; ".join(f"{r.label} best {r.share_best:.2f} / worst {r.share_worst:.2f} ({r.separation:+.2f}, p {r.p_perm:.4f}{', BH ' + format(r.p_bh, '.4f') if r.p_bh < 0.05 else ''})" for r in x.itertuples())
    sig = D[D.p_bh < 0.05]
    team, cont = D[D.object == "sales team"].set_index("dimension"), D[D.object == "contact"].set_index("dimension")
    lc.write_summary(OID, [
        ["respondents", "; ".join(f"{o} {int(D[D.object == o].respondents.iloc[0])}" for o, _, _ in PAIRS), "respondents with a codable best and a codable worst answer in the pair"],
        ["team", obj_line("sales team"), "Q22 best / Q23 worst: share naming each dimension (same people)"],
        ["contact", obj_line("contact"), "Q24 best / Q25 worst"],
        ["beyond_bh", int(len(sig)), "; ".join(f"{r.object} {r.label} {r.separation:+.2f}" for r in sig.itertuples()) or "none"],
        ["same_sign_both", "; ".join(f"{labels[c]} ({team.loc[c, 'separation']:+.2f} / {cont.loc[c, 'separation']:+.2f})" for c in DIMS if np.sign(team.loc[c, 'separation']) == np.sign(cont.loc[c, 'separation']) and team.loc[c, 'separation'] != 0),
         "dimensions separating best from worst in the same direction for team and contact (team / contact)"],
        ["opposite_sign", "; ".join(f"{labels[c]} ({team.loc[c, 'separation']:+.2f} / {cont.loc[c, 'separation']:+.2f})" for c in DIMS if np.sign(team.loc[c, 'separation']) * np.sign(cont.loc[c, 'separation']) < 0) or "none",
         "dimensions that separate in opposite directions (team / contact) — rotation"],
        ["q21_abstract", "; ".join(f"{labels[c]} {q21s[c]:.2f}" for c in DIMS), f"share of {q21n} codable Q21 answers naming each dimension (descriptive; never differenced against the pairs)"],
        ["empathy", f"team best {team.loc['S-EMPATHY', 'share_best']:.2f} / worst {team.loc['S-EMPATHY', 'share_worst']:.2f}; contact best {cont.loc['S-EMPATHY', 'share_best']:.2f} / worst {cont.loc['S-EMPATHY', 'share_worst']:.2f}", "the most-named dimension"],
    ])

    # ---- visual: dumbbells per dimension, best (filled circle) and worst (open square) shares, two panels; Q21 abstract share as a tick
    lc.setup_plot()
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.2), sharey=True)
    for ax, (obj, qb, qw) in zip(axs, PAIRS):
        x = D[D.object == obj].reset_index(drop=True)
        for y, r in x.iterrows():
            ax.plot([r.share_worst, r.share_best], [y, y], color=lc.MUTED, lw=2)
            ax.scatter(r.share_best, y, marker="o", s=70, color=lc.C1, zorder=3)
            ax.scatter(r.share_worst, y, marker="s", s=60, facecolor="white", edgecolor=lc.C2, lw=1.6, zorder=3)
            ax.plot([r.q21_share_descriptive] * 2, [y - 0.3, y + 0.3], color=lc.INK, lw=1, ls=":")
            ax.text(max(r.share_best, r.share_worst, r.q21_share_descriptive) + 0.02, y, f"{r.separation:+.2f} · p {r.p_perm:.3f}" + (" · BH<0.05" if r.p_bh < 0.05 else ""), va="center", fontsize=7.6)
        ax.set_yticks(range(len(x)))
        ax.set_yticklabels(list(x.label), fontsize=8.5)
        ax.set_ylim(len(x) - 0.5, -0.6)
        ax.set_xlim(0, 1.0)
        ax.set_xlabel("share of the same respondents naming the dimension", fontsize=8.5)
        ax.set_title(f"{obj}: {qb} best · {qw} worst ({int(x.respondents.iloc[0])} respondents)", loc="left", fontsize=9.5)
    hd = [plt.Line2D([], [], marker="o", ls="", color=lc.C1, label="best"), plt.Line2D([], [], marker="s", ls="", markerfacecolor="white", markeredgecolor=lc.C2, label="worst"),
          plt.Line2D([], [], color=lc.INK, ls=":", label="Q21 (abstract: what differentiates), descriptive only")]
    fig.legend(handles=hd, loc="lower center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.02))
    fig.suptitle("In which service dimension do decision-makers speak of their best and their worst — the sales team and the person who carries the relationship?", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    lc.footer(fig, f"{OID} · MK03 SERVQUAL dimensions (Parasuraman, Zeithaml & Berry 1988), paired inside each respondent · codes INFERRED (Phase 5) · null: best / worst swapped "
              "within each respondent, 9,999 draws, BH across 12 · written answers only (R08) · no role level or stakeholder type on any respondent", y=0.012)
    lc.save(fig, f"{OID}_servqual.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
