#!/usr/bin/env python3
"""L20261212-06 — LM15 (new method candidate) Hill-number diversity with rarefaction: is what decision-makers praise more varied than
what they blame — once the number of things said is held equal?

On 2026-12-03 'praise is plural, blame is singular' (PT06) was withdrawn at review: best accounts are longer, so they name more things.
Diversity measured on equal samples answers the question that review left open. Hill numbers (Hill 1973; Chao et al. 2014) give the
effective number of distinct behaviours at three weights: q = 0 counts every behaviour named (richness), q = 1 weighs them by frequency
(exp Shannon), q = 2 counts only the dominant ones (inverse Simpson). Each frame is rarefied to the same number of code mentions
(individual-based rarefaction; Hurlbert 1971; Gotelli & Colwell 2001; 999 seeded draws), and a bootstrap over answers (999 seeded
draws; answers resampled within frame, so codes from one answer stay together) gives a 95% interval. Resampling with replacement
repeats answers and so lowers diversity; the interval is therefore centred on the rarefied estimate (percentile interval shifted by
the bootstrap bias, which is reported per frame — Efron & Tibshirani 1993, §10). Good–Turing coverage (Chao & Jost
2012) says how complete each frame's sample is.
Data: Phase 5 behaviour codes (05_open_ended/codes.csv, layer behaviour, every code assigned — primary and secondary) on codable answers
to Q21 (differentiator), Q22/Q24 (best), Q23/Q25 (worst). Engine: written-code combinations QL02:CODE:behaviour and MK02:CODE:behaviour
(valid.csv). Written answers only — no survey share is used (R08); codes are INFERRED; no respondent is given a level or stakeholder type.
Writes outputs/L20261212-06_diversity.csv, _codes.csv, _hill.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-06"
FR = ["differentiator", "best", "worst"]
QS = [0, 1, 2]
DRAWS = 999


def rarefied(pool, m, rng):
    return np.array([[lc.hill(np.bincount(rng.choice(pool, m, replace=False)), q) for q in QS] for _ in range(DRAWS)]).mean(0)


def main():
    codes, base, codable = lc.written_frames()
    beh = codes[codes.layer == "behaviour"].copy()
    corp = lc.rd("05_open_ended/corpus.csv").set_index("answer_id")
    cats = sorted(beh.code.unique())
    ix = {c: i for i, c in enumerate(cats)}
    rng = np.random.default_rng(20261212)
    pools, by_answer = {}, {}
    for f in FR:
        b = beh[beh.f == f]
        pools[f] = np.array([ix[c] for c in b.code])
        by_answer[f] = [np.array([ix[c] for c in g.code]) for _, g in b.groupby("answer_id")]
    m = min(len(p) for p in pools.values())
    rows, crows = [], []
    for f in FR:
        ab = np.bincount(pools[f], minlength=len(cats))
        obs = [lc.hill(ab, q) for q in QS]
        rar = rarefied(pools[f], m, rng)
        boot = []
        for _ in range(DRAWS):
            pick = rng.integers(0, len(by_answer[f]), len(by_answer[f]))
            pool = np.concatenate([by_answer[f][i] for i in pick])
            mm = min(m, len(pool))
            boot.append([lc.hill(np.bincount(rng.choice(pool, mm, replace=False)), q) for q in QS])
        boot = np.array(boot)
        ans = beh[beh.f == f].answer_id.unique()
        words = pd.to_numeric(corp.loc[ans, "n_words"])
        top = np.argsort(-ab)[:3]
        rows.append({"frame": f, "items": "Q21" if f == "differentiator" else ("Q22; Q24" if f == "best" else "Q23; Q25"),
                     "answers_with_behaviour_code": len(ans), "respondents": int(beh[beh.f == f].respid.nunique()), "code_mentions": int(ab.sum()),
                     "codes_per_answer": round(ab.sum() / len(ans), 3), "mean_words_per_answer": round(float(words.mean()), 2),
                     "coverage": round(lc.coverage(ab), 4), "rarefied_to": m,
                     **{f"q{q}_observed": round(obs[k], 3) for k, q in enumerate(QS)},
                     **{f"q{q}_rarefied": round(float(rar[k]), 3) for k, q in enumerate(QS)},
                     **{f"q{q}_lo95": round(float(rar[k] + np.quantile(boot[:, k], 0.025) - boot[:, k].mean()), 3) for k, q in enumerate(QS)},
                     **{f"q{q}_hi95": round(float(rar[k] + np.quantile(boot[:, k], 0.975) - boot[:, k].mean()), 3) for k, q in enumerate(QS)},
                     **{f"q{q}_boot_bias": round(float(boot[:, k].mean() - rar[k]), 3) for k, q in enumerate(QS)},
                     "top3": "; ".join(f"{cats[i]} {ab[i] / ab.sum():.3f}" for i in top)})
        for i, c in enumerate(cats):
            crows.append({"frame": f, "code": c, "mentions": int(ab[i]), "share_of_mentions": round(ab[i] / ab.sum(), 4)})
    D = pd.DataFrame(rows).set_index("frame")
    lc.write_csv(D.reset_index(), f"{OID}_diversity.csv")
    lc.write_csv(pd.DataFrame(crows), f"{OID}_codes.csv")

    def sep(a, b, q):
        return D.loc[a, f"q{q}_lo95"] > D.loc[b, f"q{q}_hi95"] or D.loc[b, f"q{q}_lo95"] > D.loc[a, f"q{q}_hi95"]
    lc.write_summary(OID, [
        ["rarefied_to", m, "code mentions per frame (the smallest frame's total)"],
        ["mentions", "; ".join(f"{f} {D.loc[f, 'code_mentions']}" for f in FR), "behaviour codes (primary and secondary) on codable answers"],
        ["codes_per_answer", "; ".join(f"{f} {D.loc[f, 'codes_per_answer']:.2f}" for f in FR), f"mean words per answer: " + "; ".join(f"{f} {D.loc[f, 'mean_words_per_answer']:.1f}" for f in FR)],
        ["coverage", "; ".join(f"{f} {D.loc[f, 'coverage']:.3f}" for f in FR), "Good–Turing sample coverage"],
        *[[f"q{q}_rarefied", "; ".join(f"{f} {D.loc[f, f'q{q}_rarefied']:.2f} ({D.loc[f, f'q{q}_lo95']:.2f}–{D.loc[f, f'q{q}_hi95']:.2f})" for f in FR),
           {0: "richness", 1: "exp Shannon", 2: "inverse Simpson"}[q] + " at equal mentions; bootstrap 95% interval over answers, centred on the estimate (bias-shifted)"] for q in QS],
        ["best_vs_worst_separated", "; ".join(f"q{q} {sep('best', 'worst', q)}" for q in QS), "intervals do not overlap (a conservative reading)"],
        ["best_minus_worst_rarefied", "; ".join(f"q{q} {D.loc['best', f'q{q}_rarefied'] - D.loc['worst', f'q{q}_rarefied']:+.2f}" for q in QS), "effective number of behaviours"],
        ["top3", " | ".join(f"{f}: {D.loc[f, 'top3']}" for f in FR), "most frequent behaviour codes and their share of mentions"],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.8), sharey=False)
    mk = {"differentiator": ("s", "white"), "best": ("o", lc.C3), "worst": ("D", lc.C2)}
    for ax, q in zip(axes, QS):
        for k, f in enumerate(FR):
            r = D.loc[f]
            ax.plot([k, k], [r[f"q{q}_lo95"], r[f"q{q}_hi95"]], color=lc.INK, lw=1.4)
            ax.scatter([k], [r[f"q{q}_rarefied"]], marker=mk[f][0], s=70, facecolor=mk[f][1], edgecolor=lc.INK, zorder=3)
            ax.text(k + 0.08, r[f"q{q}_rarefied"], f"{r[f'q{q}_rarefied']:.1f}", va="center", fontsize=8.5)
        ax.set_xticks(range(3))
        ax.set_xticklabels(["differentiator\n(Q21, abstract)", "best\n(Q22, Q24)", "worst\n(Q23, Q25)"], fontsize=8.5)
        ax.set_xlim(-0.5, 2.6)
        ax.set_title({0: "q = 0: behaviours named (richness)", 1: "q = 1: typical behaviours (exp Shannon)", 2: "q = 2: dominant behaviours (inverse Simpson)"}[q],
                     loc="left", fontsize=9.5)
        ax.set_ylabel("effective number of distinct behaviours")
        ax.grid(axis="y", color=lc.GRID, lw=0.5)
    fig.suptitle(f"Is praise more varied than blame once the amount said is held equal? Each frame rarefied to {m} behaviour mentions", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · LM15 (method candidate) Hill numbers (Hill 1973; Chao et al. 2014), individual-based rarefaction, bootstrap over answers (999 draws each) · "
              f"Phase 5 behaviour codes, INFERRED · written answers only (R08) · data: outputs/{OID}_diversity.csv", y=-0.03)
    lc.save(fig, f"{OID}_hill.svg")


if __name__ == "__main__":
    main()
