#!/usr/bin/env python3
"""V01_rigor_checks.py — a second, stricter pass over the 2026-12-03 lab run, written after Scott's review (2026-12-04).

Each check tests whether a claim made in the first pass survives a standard a professional reviewer would apply.
Outputs: outputs/V01_rigor_checks.csv (one row per check: claim, test, statistic, result, verdict) and
         outputs/V01_group_tests.csv (chi-square tests by non-overlapping dimension, Benjamini–Hochberg adjusted).

Checks
  C1  Q7: is 'already looking' (rank 1) separable from 'addressed a business problem' (rank 2)? Both items come from the
      same respondents, so a paired test needs respondent-level data (not held, R04). Conservative bound instead: the
      largest possible standard error of a difference of two shares from the same n people is (sd_a + sd_b)/sqrt(n)
      (Cauchy–Schwarz; perfect negative correlation). A difference larger than 1.96 × that bound is robust to any
      correlation; a smaller one is not established.
  C2  Q11: same bound for 'demo compelling' against the next-lowest meeting quality.
  C3  Q17 (business-case difficulty) and C4 Q9 ('Frequently' valuable): chi-square test of homogeneity within each
      non-overlapping tabulated dimension, groups n >= 25 (R05, R06), every expected count >= 5 (R15; Q17 banded into
      easy / sometimes / always-or-harder, Q9 into Frequently / not, after 'Don't know' is dropped), BH across dimensions.
  C5  Written accounts: is 'best accounts name more behaviours per answer' explained by answer length? Codes per 10 words.
  C6  Kendall's W (L08): does the median W of a question track how far apart its items sit (Spearman, 10 questions)?
  C7  L09 joint display: are the 'valued' and 'received' measures for 'knows my business' the same question and scale?
      (R01, R11). Read from the data register.
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/V01_rigor_checks.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2_contingency, spearmanr  # noqa: E402


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    adj = np.empty_like(p)
    m, run = len(p), 1.0
    for rank, i in enumerate(o[::-1]):
        run = min(run, p[i] * m / (m - rank))
        adj[i] = run
    return adj


def bound_check(a, b, n):
    sd = math.sqrt(a * (1 - a)) + math.sqrt(b * (1 - b))
    se_max = sd / math.sqrt(n)
    return abs(a - b), se_max, abs(a - b) > 1.96 * se_max


def group_tests(gp, coh, dims, item, bands, label):
    rows = []
    q = gp[gp["item"] == item]
    for d in lc.exclusive_dims():
        cs = sorted(c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh))
        if len(cs) < 2:
            continue
        T = []
        for c in cs:
            g = q[q.cohort == c].set_index("o").share_f
            n = int(coh.loc[c, "n_i"])
            T.append([round(sum(float(g.get(o, 0.0)) for o in band) * n) for band in bands])
        T = np.array(T, float)
        chi2, p, dof, exp = chi2_contingency(T)
        rows.append({"item": item, "measure": label, "dimension": dims.loc[d, "name"], "groups": len(cs), "n": int(T.sum()),
                     "chi2": round(chi2, 3), "df": dof, "p": p, "min_expected": round(float(exp.min()), 2), "expected_ok": bool(exp.min() >= 5),
                     "cramers_v": round(math.sqrt(chi2 / (T.sum() * (min(T.shape) - 1))), 3)})
    D = pd.DataFrame(rows)
    ok = D.expected_ok
    D["p_bh"] = np.nan
    D.loc[ok, "p_bh"] = bh(D.loc[ok, "p"].values)
    D["p"] = D.p.round(4)
    D["p_bh"] = D.p_bh.round(4)
    D["differs_at_5pct_after_bh"] = D.p_bh < 0.05
    return D


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    a = gp[gp.cohort == lc.ALL]
    sh = lambda it: float(a[a["item"] == it].share_f.iloc[0])  # noqa: E731
    R = []

    d, se, ok = bound_check(sh("Q7_1"), sh("Q7_2"), 319)
    R.append({"check": "C1", "claim": "'Already looking' (Q7_1) is a stronger reason to take a meeting than 'addressed a business problem I have' (Q7_2)",
              "test": "difference vs 1.96 × worst-case standard error (same respondents)", "statistic": f"difference {d*100:.1f} pts; worst-case SE {se*100:.1f} pts",
              "result": "robust" if ok else "not established", "verdict": "keep" if ok else "withdraw the ranking claim; keep 'both far above a compelling conversation'"})
    d, se, ok = bound_check(sh("Q7_2"), sh("Q7_7"), 319)
    R.append({"check": "C1b", "claim": "'Compelling conversation' (Q7_7) is cited less than 'addressed a business problem' (Q7_2)",
              "test": "same bound", "statistic": f"difference {d*100:.1f} pts; worst-case SE {se*100:.1f} pts", "result": "robust" if ok else "not established", "verdict": "keep" if ok else "withdraw"})
    q11 = {f"Q11_{i}": sh(f"Q11_{i}") for i in range(1, 7)}
    nxt = min((v, k) for k, v in q11.items() if k != "Q11_6")
    d, se, ok = bound_check(q11["Q11_6"], nxt[0], 319)
    R.append({"check": "C2", "claim": f"'Demo compelling' (Q11_6) is the least-chosen meeting quality, below the next-lowest ({nxt[1]})",
              "test": "same bound", "statistic": f"difference {d*100:.1f} pts; worst-case SE {se*100:.1f} pts", "result": "robust" if ok else "not established", "verdict": "keep" if ok else "withdraw"})

    d, se, ok = bound_check(q11["Q11_3"], q11["Q11_1"], 319)
    R.append({"check": "C2b", "claim": "'Understands my business issues' (Q11_3) is chosen more often than 'helps me think through a business problem' (Q11_1)",
              "test": "same bound", "statistic": f"difference {d*100:.1f} pts; worst-case SE {se*100:.1f} pts", "result": "robust" if ok else "not established",
              "verdict": "keep" if ok else "report the two as the leading pair, not ranked"})
    diff13 = {f"Q13_{i}": float(a[(a["item"] == f"Q13_{i}") & (a.o == 3.0)].share_f.sum()) for i in range(1, 10)}
    top13 = sorted(diff13.items(), key=lambda kv: -kv[1])
    d, se, ok = bound_check(top13[0][1], top13[1][1], 319)
    R.append({"check": "C2c", "claim": f"'{top13[0][0]}' is called a differentiator more often than '{top13[1][0]}' (Q13, 'Important, and a differentiator')",
              "test": "same bound", "statistic": f"difference {d*100:.1f} pts; worst-case SE {se*100:.1f} pts", "result": "robust" if ok else "not established",
              "verdict": "keep" if ok else "report the two as the leading pair, not ranked"})
    d, se, ok = bound_check(top13[1][1], top13[2][1], 319)
    R.append({"check": "C2d", "claim": f"The leading pair in Q13 ('{top13[0][0]}', '{top13[1][0]}') stands above the third item ('{top13[2][0]}')",
              "test": "same bound, second against third", "statistic": f"difference {d*100:.1f} pts; worst-case SE {se*100:.1f} pts", "result": "robust" if ok else "not established",
              "verdict": "keep" if ok else "do not separate the pair from the rest"})
    t17 = group_tests(gp, coh, dims, "Q17", [[1.0], [2.0], [3.0, 4.0, 5.0]], "very easy / sometimes / always or harder (Don't know dropped)")
    t9 = group_tests(gp, coh, dims, "Q9", [[4.0], [1.0, 2.0, 3.0]], "Frequently / not")
    T = pd.concat([t17, t9], ignore_index=True)
    lc.write_csv(T, "V01_group_tests.csv")
    for item, t in [("Q17", t17), ("Q9", t9)]:
        sig = t[t.differs_at_5pct_after_bh == True]  # noqa: E712
        held = t[~t.expected_ok]
        R.append({"check": "C3" if item == "Q17" else "C4",
                  "claim": "Business-case difficulty is shared across groups" if item == "Q17" else "Meeting value does not vary by firmographics; varies by country",
                  "test": "chi-square by dimension, BH-adjusted, expected counts >= 5",
                  "statistic": f"{len(sig)} of {int(t.expected_ok.sum())} testable dimensions differ" + (f" ({', '.join(sig.dimension)})" if len(sig) else "")
                  + (f"; not testable (expected < 5): {', '.join(held.dimension)}" if len(held) else ""),
                  "result": "differences found" if len(sig) else "no difference found",
                  "verdict": "see V01_group_tests.csv"})

    c = lc.rd("05_open_ended/corpus.csv")
    c["nw"] = pd.to_numeric(c.n_words)
    codes = lc.rd("05_open_ended/codes.csv")
    b = codes[codes.layer == "behaviour"]
    stats = {}
    for side, items, pol in [("best", ["Q22", "Q24"], "+"), ("worst", ["Q23", "Q25"], "-")]:
        x = b[b["item"].isin(items) & (b.polarity == pol)]
        per = x.groupby("answer_id").code.nunique()
        words = c.set_index("answer_id").nw.reindex(per.index)
        stats[side] = (per.mean(), words.mean(), (per / words).mean() * 10)
    R.append({"check": "C5", "claim": "Best accounts name more behaviours per answer than worst accounts (pattern PT06)",
              "test": "behaviour codes per 10 words of answer",
              "statistic": f"best {stats['best'][0]:.2f} codes, {stats['best'][1]:.1f} words, {stats['best'][2]:.2f} per 10 words; "
                           f"worst {stats['worst'][0]:.2f} codes, {stats['worst'][1]:.1f} words, {stats['worst'][2]:.2f} per 10 words",
              "result": "explained by answer length" if abs(stats["best"][2] - stats["worst"][2]) < 0.1 else "not explained by length",
              "verdict": "withdraw PT06" if abs(stats["best"][2] - stats["worst"][2]) < 0.1 else "keep"})

    w = pd.read_csv(lc.OUT / "L20261203-08_kendall_w.csv").groupby("question").agg(W=("kendall_w", "median"), spread=("item_spread_all_pts", "first"))
    rho, p = spearmanr(w.W, w.spread)
    R.append({"check": "C6", "claim": "High Kendall's W means groups of decision-makers share one priority order",
              "test": "Spearman correlation of median W with item spread across 10 questions",
              "statistic": f"rho {rho:.2f}, p {p:.3f}", "result": "W tracks item spread" if rho > 0.5 else "W independent of spread",
              "verdict": "withdraw the 'one customer' reading; W mostly reflects how far apart the items are" if rho > 0.5 else "keep"})

    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    v, r = "Q13_3__differentiator", "Q8_3__topbox"
    same = reg.loc[v, "thread"] == reg.loc[r, "thread"] and reg.loc[v, "scale_id"] == reg.loc[r, "scale_id"]
    R.append({"check": "C7", "claim": "'Knows my business' is valued by 63% but received by 24% (L09)",
              "test": "same question and scale? (R01, R11)",
              "statistic": f"valued {v}: {reg.loc[v, 'thread']} {reg.loc[v, 'scale_id']}; received {r}: {reg.loc[r, 'thread']} {reg.loc[r, 'scale_id']}",
              "result": "same question and scale" if same else "different questions and scales",
              "verdict": "keep" if same else "withdraw the contrast; use the within-question Q8 comparison (P6.S10 DS07) instead"})
    lc.write_csv(pd.DataFrame(R), "V01_rigor_checks.csv")
    print(pd.DataFrame(R)[["check", "result", "statistic"]].to_string())
    print(T[["item", "dimension", "groups", "chi2", "p", "p_bh", "min_expected", "cramers_v", "differs_at_5pct_after_bh"]].to_string())


if __name__ == "__main__":
    main()
