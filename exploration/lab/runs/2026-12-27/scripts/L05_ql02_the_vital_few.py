#!/usr/bin/env python3
"""L20261227-05 — QL02 critical incident technique, read for concentration: of all the behaviours decision-makers name in their best and
worst sales team (Q22 / Q23) and their best and worst contact (Q24 / Q25), how few carry what separates the best from the worst — and is
that concentration more than chance would give?

Lead (Scott, project instructions: 'we are focused on all of the wrong things… but we don't have to do a lot to be very different').
Mirror (best ↔ worst) on the same people: each respondent who wrote a codable best AND a codable worst answer about the same object is
compared with themself. Rotation beside it: sales team (Q22 / Q23) and contact (Q24 / Q25) read separately.
Design (stated before results): behaviour codes (Phase 5 layer 'behaviour', INFERRED, 30 codes), presence per answer, polarity ignored (the
behaviour named, whether praised or missed); codable = the answer carries a valence code. Unit: respondents with a codable best and a codable
worst answer in the pair. Separation of a code = share of these respondents naming it in the best − share naming it in the worst.
Concentration: |separations| sorted; the number of codes carrying half and four-fifths of the total; Gini of |separation| (Gini 1912).
Null (within-respondent): each respondent's best and worst labels swapped with probability 1/2, 4,999 seeded draws (seed 20261227) — keeps
each person's codes and every code's total; per-code two-sided p from the same draws (sign-flip of the discordant pairs, the permutation form
of McNemar's test on written answers), BH within each pair of questions.
Rules: written answers only (no survey share used, R08); respondents compared only with themselves; no role level or stakeholder type on any
respondent (none exists); codes are INFERRED. The study date is not used.
Writes outputs/L20261227-05_codes.csv, _concentration.csv, _vital_few.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L05_ql02_the_vital_few.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-05"
SEED, DRAWS = 20261227, 4999
PAIRS = [("sales team", "Q22", "Q23"), ("contact", "Q24", "Q25")]


def shares(B, W, flip):
    Bx = np.where(flip[:, None], W, B)
    Wx = np.where(flip[:, None], B, W)
    return Bx.mean(0) - Wx.mean(0)


def conc(d):
    a = np.sort(np.abs(d))[::-1]
    t = a.sum()
    cum = np.cumsum(a) / t if t > 0 else np.zeros_like(a)
    return {"half": int(np.searchsorted(cum, 0.5) + 1), "four_fifths": int(np.searchsorted(cum, 0.8) + 1), "gini": lc.gini(a), "total": float(t),
            "top3": float(cum[2]) if len(cum) > 2 else float("nan")}


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    frame = lc.rd("05_open_ended/coding_frame.csv")
    labels = frame[frame.layer == "behaviour"].set_index("code").label
    allcodes = sorted(labels.index)
    codable = set(codes[codes.layer == "valence"].answer_id)
    beh = codes[(codes.layer == "behaviour") & codes.answer_id.isin(codable)]
    rng = np.random.default_rng(SEED)
    crow, srow = [], []
    for obj, qb, qw in PAIRS:
        ab = {r for r in codes[(codes["item"] == qb) & codes.answer_id.isin(codable)].respid}
        aw = {r for r in codes[(codes["item"] == qw) & codes.answer_id.isin(codable)].respid}
        resp = sorted(ab & aw, key=lambda s: int(s))
        idx = {r: i for i, r in enumerate(resp)}
        B = np.zeros((len(resp), len(allcodes)), bool)
        W = np.zeros_like(B)
        ci = {c: j for j, c in enumerate(allcodes)}
        for r in beh[beh["item"] == qb].itertuples():
            if r.respid in idx:
                B[idx[r.respid], ci[r.code]] = True
        for r in beh[beh["item"] == qw].itertuples():
            if r.respid in idx:
                W[idx[r.respid], ci[r.code]] = True
        d = shares(B, W, np.zeros(len(resp), bool))
        obs = conc(d)
        nd = np.empty((DRAWS, len(allcodes)))
        nc = []
        for k in range(DRAWS):
            dd = shares(B, W, rng.random(len(resp)) < 0.5)
            nd[k] = dd
            nc.append(conc(dd))
        p_code = (1 + (np.abs(nd) >= np.abs(d) - 1e-12).sum(0)) / (DRAWS + 1)
        p_bh = lc.bh(p_code)
        for j, c in enumerate(allcodes):
            crow.append({"object": obj, "best_item": qb, "worst_item": qw, "code": c, "label": labels[c], "respondents": len(resp),
                         "share_best": round(B[:, j].mean(), 4), "share_worst": round(W[:, j].mean(), 4), "separation": round(d[j], 4),
                         "best_only": int((B[:, j] & ~W[:, j]).sum()), "worst_only": int((~B[:, j] & W[:, j]).sum()), "both": int((B[:, j] & W[:, j]).sum()),
                         "p_perm": round(float(p_code[j]), 5), "p_bh": round(float(p_bh[j]), 5), "combo_id": "QL02:CODE:behaviour"})
        nul = pd.DataFrame(nc)
        srow.append({"object": obj, "respondents": len(resp), "codes_named": int((B | W).any(0).sum()),
                     "total_separation": round(obs["total"], 4), "null_total_mean": round(nul.total.mean(), 4),
                     "p_total": round(float((1 + (nul.total >= obs["total"] - 1e-12).sum()) / (DRAWS + 1)), 5),
                     "codes_for_half": obs["half"], "null_half_median": float(nul.half.median()), "codes_for_four_fifths": obs["four_fifths"],
                     "null_four_fifths_median": float(nul.four_fifths.median()),
                     "p_four_fifths_fewer": round(float((1 + (nul.four_fifths <= obs["four_fifths"]).sum()) / (DRAWS + 1)), 5),
                     "gini": round(obs["gini"], 4), "null_gini_mean": round(nul.gini.mean(), 4),
                     "p_gini": round(float((1 + (nul.gini >= obs["gini"] - 1e-12).sum()) / (DRAWS + 1)), 5), "top3_share": round(obs["top3"], 4),
                     "null_top3_mean": round(nul.top3.mean(), 4)})
    C, S = pd.DataFrame(crow), pd.DataFrame(srow)
    lc.write_csv(C, f"{OID}_codes.csv")
    lc.write_csv(S, f"{OID}_concentration.csv")

    def vital(obj):
        d = C[C.object == obj].assign(a=lambda x: x.separation.abs()).sort_values(["a", "code"], ascending=[False, True])
        return "; ".join(f"{r.label} {r.separation:+.2f}{' *' if r.p_bh < 0.05 else ''}" for r in d.head(6).itertuples())
    s = S.set_index("object")
    lc.write_summary(OID, [
        ["respondents", "; ".join(f"{o} {int(s.loc[o, 'respondents'])}" for o in s.index), "respondents with a codable best and a codable worst answer in the pair"],
        ["total_separation", "; ".join(f"{o} {s.loc[o, 'total_separation']:.2f} (null {s.loc[o, 'null_total_mean']:.2f}; p {s.loc[o, 'p_total']:.4f})" for o in s.index), "sum of |best − worst| over 30 codes against the within-person swap"],
        ["codes_for_half", "; ".join(f"{o} {int(s.loc[o, 'codes_for_half'])} (null median {s.loc[o, 'null_half_median']:.0f})" for o in s.index), "codes carrying half of the separation"],
        ["codes_for_four_fifths", "; ".join(f"{o} {int(s.loc[o, 'codes_for_four_fifths'])} (null median {s.loc[o, 'null_four_fifths_median']:.0f}; p fewer {s.loc[o, 'p_four_fifths_fewer']:.4f})" for o in s.index), "codes carrying four-fifths"],
        ["gini", "; ".join(f"{o} {s.loc[o, 'gini']:.3f} (null {s.loc[o, 'null_gini_mean']:.3f}; p {s.loc[o, 'p_gini']:.4f})" for o in s.index), "concentration of |separation|"],
        ["top3_share", "; ".join(f"{o} {s.loc[o, 'top3_share']:.2f} (null {s.loc[o, 'null_top3_mean']:.2f})" for o in s.index), "share of all separation carried by the three largest"],
        ["vital_team", vital("sales team"), "largest separations, sales team (+ = named more in the best; * = beyond BH)"],
        ["vital_contact", vital("contact"), "largest separations, contact"],
        ["beyond_bh", "; ".join(f"{o} {int(((C.object == o) & (C.p_bh < 0.05)).sum())}" for o in s.index), "codes beyond BH within each pair"],
        ["both_pairs", "; ".join(sorted(set(C[(C.object == 'sales team') & (C.p_bh < 0.05)].label) & set(C[(C.object == 'contact') & (C.p_bh < 0.05)].label))) or "none", "codes beyond BH in both pairs"],
    ])

    # ---- visual: per pair, separations sorted (bars, labelled), with the cumulative share line and null band of the cumulative curve
    lc.setup_plot()
    fig, axs = plt.subplots(1, 2, figsize=(16, 8.6))
    for ax, (obj, qb, qw) in zip(axs, PAIRS):
        d = C[C.object == obj].assign(a=lambda x: x.separation.abs()).sort_values(["a", "code"], ascending=[False, True]).reset_index(drop=True)
        d = d[d.a > 0]
        for y, r in d.iterrows():
            ax.barh(y, r.separation, color=lc.C1 if r.separation > 0 else lc.C2, hatch="" if r.separation > 0 else "///", edgecolor=lc.INK, lw=0.5)
            ax.text(r.separation + (0.006 if r.separation > 0 else -0.006), y, f"{r.separation:+.2f}{' *' if r.p_bh < 0.05 else ''}", va="center",
                    ha="left" if r.separation > 0 else "right", fontsize=7)
        ax.set_yticks(range(len(d)))
        ax.set_yticklabels([lc.short(l, 34) for l in d.label], fontsize=7.4)
        ax.set_ylim(len(d) - 0.5, -0.6)
        ax.axvline(0, color=lc.INK, lw=0.6)
        r = S[S.object == obj].iloc[0]
        ax.set_title(f"{obj} ({qb} best · {qw} worst), {int(r.respondents)} respondents\nhalf the separation in {int(r.codes_for_half)} codes (chance ≈{r.null_half_median:.0f}); "
                     f"four-fifths in {int(r.codes_for_four_fifths)} (chance ≈{r.null_four_fifths_median:.0f}); Gini {r.gini:.2f} (chance {r.null_gini_mean:.2f})", loc="left", fontsize=8.6)
        ax.set_xlabel("share naming the behaviour in the best − in the worst (same people)", fontsize=8)
        lim = max(0.05, d.a.max()) * 1.35
        ax.set_xlim(-lim, lim)
    hd = [plt.Rectangle((0, 0), 1, 1, color=lc.C1, label="named more in the best"), plt.Rectangle((0, 0), 1, 1, facecolor=lc.C2, hatch="///", edgecolor=lc.INK, label="named more in the worst"),
          plt.Line2D([], [], ls="", label="* beyond BH (within-person swap null)")]
    fig.legend(handles=hd, loc="lower center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.03))
    fig.suptitle("How few behaviours separate the best from the worst — for the sales team and for the person who carries the relationship?", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    lc.footer(fig, f"{OID} · QL02 critical incident technique (Flanagan 1954), separations by respondent · behaviour codes INFERRED (Phase 5) · null: best / worst swapped within "
              "each respondent, 4,999 draws · written answers only (R08) · no role level or stakeholder type on any respondent", y=0.012)
    lc.save(fig, f"{OID}_vital_few.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
