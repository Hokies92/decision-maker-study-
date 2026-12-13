#!/usr/bin/env python3
"""L20261212-08 — NS03 Code co-occurrence network, across questions and within each person: when a decision-maker says in the abstract
what differentiates a vendor (Q21), is that what they credit in their best relationships (Q22, Q24) — and what they find missing in their
worst (Q23, Q25)? A vendor's win/loss interview asks the first question and assumes the answer predicts the others.

Method: NS03 (method_register.csv; code co-occurrence network; engine combination NS03:CODE:behaviour in valid.csv), drawn as a
two-mode network (abstract code → remembered code) within the same respondent (Borgatti & Everett 1997 for two-mode networks). This is
written-to-written, by respondent, which the rules allow; no written answer is joined to a survey share (R08). Units: respondents with
at least one behaviour code in both frames. Null: the abstract answers are shuffled among those respondents (999 seeded draws) within strata of how many
abstract codes a person gave (1, 2, 3+), which keeps every person's own best (or worst) account, how much each person wrote in the
abstract and every code's frequency, and breaks only who said what.
Statistics: (1) the share of respondents whose abstract differentiator reappears in their best account (same code), and in their worst
(same code, as missing) — against the null; (2) every abstract → remembered pair seen in >= 3 respondents, with lift and a one-sided
permutation p, Benjamini–Hochberg across pairs. Codes are Phase 5 behaviour codes (INFERRED); polarity follows the frame (best +, worst −).
No respondent is given a level or stakeholder type.
Writes outputs/L20261212-08_edges.csv, _match.csv, _network.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-08"
PERMS = 999
MIN_CO = 3


def main():
    codes, base, codable = lc.written_frames()
    beh = codes[codes.layer == "behaviour"]
    cats = sorted(beh.code.unique())
    ix = {c: i for i, c in enumerate(cats)}

    def mat(frame, people):
        M = np.zeros((len(people), len(cats)), int)
        pi = {p: i for i, p in enumerate(people)}
        for r in beh[(beh.f == frame) & beh.respid.isin(people)].itertuples():
            M[pi[r.respid], ix[r.code]] = 1
        return M

    rng = np.random.default_rng(20261212)
    edges, match = [], []
    keep_A = {}
    for side in ["best", "worst"]:
        people = sorted(set(beh[beh.f == "differentiator"].respid) & set(beh[beh.f == side].respid), key=int)
        A, B = mat("differentiator", people), mat(side, people)
        keep_A[side] = (A, B, people)
        co = A.T @ B
        same = float(((A * B).sum(1) > 0).mean())
        null_same = np.empty(PERMS)
        ge = np.zeros_like(co)
        size = np.minimum(A.sum(1), 3)
        strata = [np.where(size == k)[0] for k in sorted(set(size))]
        for t in range(PERMS):
            p = np.arange(len(people))
            for st in strata:
                p[st] = st[rng.permutation(len(st))]
            Ap = A[p]
            null_same[t] = ((Ap * B).sum(1) > 0).mean()
            ge += (Ap.T @ B) >= co
        pv = (ge + 1) / (PERMS + 1)
        n = len(people)
        pa, pb = A.mean(0), B.mean(0)
        match.append({"side": side, "respondents": n, "share_same_code": round(same, 4), "null_median": round(float(np.median(null_same)), 4),
                      "null_p95": round(float(np.quantile(null_same, 0.95)), 4), "p": round(float((np.sum(null_same >= same) + 1) / (PERMS + 1)), 4),
                      "ratio_to_null_median": round(same / float(np.median(null_same)), 3)})
        for i in range(len(cats)):
            for j in range(len(cats)):
                if co[i, j] >= MIN_CO:
                    edges.append({"side": side, "abstract_code": cats[i], "remembered_code": cats[j], "same_code": i == j, "respondents_both": int(co[i, j]),
                                  "abstract_share": round(float(pa[i]), 4), "remembered_share": round(float(pb[j]), 4),
                                  "lift": round(float(co[i, j] / n / (pa[i] * pb[j])), 3), "p": float(pv[i, j]), "base": n})
    E = pd.DataFrame(edges)
    E["p_bh"] = np.round(lc.bh(E.p.to_numpy()), 5)
    E["p"] = E.p.round(5)
    E["holds_after_bh"] = E.p_bh < 0.05
    E = E.sort_values(["side", "lift"], ascending=[True, False])
    lc.write_csv(E, f"{OID}_edges.csv")
    Mt = pd.DataFrame(match).set_index("side")
    lc.write_csv(Mt.reset_index(), f"{OID}_match.csv")
    sig = E[E.holds_after_bh]
    same_e = E[E.same_code]
    lc.write_summary(OID, [
        ["respondents", "; ".join(f"{s} {Mt.loc[s, 'respondents']}" for s in Mt.index), "with behaviour codes in the abstract (Q21) and in that frame"],
        *[[f"same_code_{s}", Mt.loc[s, "share_same_code"], f"null median {Mt.loc[s, 'null_median']:.3f}, 95th {Mt.loc[s, 'null_p95']:.3f}; p {Mt.loc[s, 'p']:.4f}; "
           f"{Mt.loc[s, 'ratio_to_null_median']:.2f} × null"] for s in Mt.index],
        ["pairs_tested", len(E), f"abstract → remembered pairs seen in >= {MIN_CO} respondents (both sides)"],
        ["pairs_holding_after_bh", len(sig), "; ".join(f"{r.side}: {r.abstract_code} → {r.remembered_code} (lift {r.lift:.2f}, {r.respondents_both} people)" for r in sig.itertuples()) or "none"],
        ["same_code_pairs_top", "; ".join(f"{r.side}: {r.abstract_code} lift {r.lift:.2f} ({r.respondents_both}; p {r.p:.3f})" for r in same_e.sort_values('lift', ascending=False).head(5).itertuples()), "same code in the abstract and the remembered account"],
        ["top_cross_pairs", "; ".join(f"{r.side}: {r.abstract_code} → {r.remembered_code} lift {r.lift:.2f} ({r.respondents_both}; p {r.p:.3f})" for r in E[~E.same_code].sort_values('p').head(4).itertuples()), "lowest p among different-code pairs"],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 10))
    show = E[(E.p < 0.05) | (E.same_code & (E.respondents_both >= 5))]
    used = sorted(set(show.abstract_code) | set(show.remembered_code))
    yi = {c: k for k, c in enumerate(used)}
    xs = {"worst": 0, "abstract": 1, "best": 2}
    for c in used:
        for col in xs.values():
            ax.text(col, yi[c], c.replace("B-", "").lower(), ha="center", va="center", fontsize=7.6,
                    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=lc.MUTED, lw=0.5))
    for r in show.itertuples():
        x0, x1 = xs["abstract"], xs[r.side]
        sgn = 1 if r.side == "best" else -1
        ls = "-" if r.holds_after_bh else ("--" if r.p < 0.05 else ":")
        ax.plot([x0 + sgn * 0.16, x1 - sgn * 0.16], [yi[r.abstract_code], yi[r.remembered_code]], ls=ls, lw=0.6 + 0.9 * min(r.lift, 4),
                color=lc.C3 if r.side == "best" else lc.C2, alpha=0.85)
    ax.set_xlim(-0.4, 2.4)
    ax.set_ylim(len(used) - 0.3, -1.2)
    for k, t in [(0, f"WORST (Q23, Q25)\nfound missing · same code {Mt.loc['worst', 'share_same_code']:.0%} (null {Mt.loc['worst', 'null_median']:.0%})"),
                 (1, "ABSTRACT (Q21)\nwhat differentiates"), (2, f"BEST (Q22, Q24)\ncredited · same code {Mt.loc['best', 'share_same_code']:.0%} (null {Mt.loc['best', 'null_median']:.0%})")]:
        ax.text(k, -0.9, t, ha="center", va="center", fontsize=9, fontweight="bold")
    ax.axis("off")
    ax.set_title("Said vs remembered, person by person: does what a decision-maker calls a differentiator reappear in their best and worst accounts?", loc="left", fontsize=10.5, pad=34)
    fig.text(0.01, 0.03, "Lines: same respondent says the left code in the abstract and the right code in the remembered account · solid = holds after BH · dashed = p < 0.05 "
             "before correction · dotted = same-code pair, not beyond the null · width = lift · green right (best), orange left (worst); line style carries the reading, colour only repeats the side",
             fontsize=7.8, wrap=True)
    lc.footer(fig, f"{OID} · NS03 two-mode co-occurrence within respondents (written to written; R08 respected) · null: abstract answers shuffled among respondents with the same number of abstract codes, {PERMS} "
              f"seeded draws · Phase 5 behaviour codes, INFERRED · data: outputs/{OID}_edges.csv, outputs/{OID}_match.csv", y=0.012)
    lc.save(fig, f"{OID}_network.svg")


if __name__ == "__main__":
    main()
