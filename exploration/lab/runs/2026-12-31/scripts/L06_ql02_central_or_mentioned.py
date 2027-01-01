#!/usr/bin/env python3
"""L20261231-06 — QL02 critical incident technique, read by centrality rather than by mention: when a decision-maker names several behaviours
in one account of their best or worst sales team or contact, which behaviour is the centre of the account more often than its place among
the others would give?

Why this vantage (inversion): a vendor's win/loss summary counts how often a reason is named (identity: 'responsiveness came up in 40% of
accounts'). The decision-maker's own account has a centre — the idea the answer turns on. Phase 5 marks one code per layer as primary, 'the
most central idea of the answer' (coding_frame.md rule 3, Scott D5-3). Counting centres instead of mentions asks what the account is about,
not what it touches.
Design (stated before results): behaviour layer (30 codes, INFERRED); best = Q22 / Q24, worst = Q23 / Q25; answers with two or more
behaviour codes only (an answer with one code carries no information about centrality). Null: inside each answer the centre falls at random
among its k codes (probability 1/k each). For each code and frame, the observed number of answers in which it is the centre is compared with
its exact Poisson-binomial distribution (sum over the answers that mention it of Bernoulli(1/k); Hong, Y. 2013. On computing the
distribution function for the Poisson binomial distribution. Computational Statistics & Data Analysis 59, 41–51); two-sided p; codes
mentioned in at least 10 multi-code answers of the frame; BH across all code × frame tests.
Predictions (fixed before results, today): P1 in the worst, 'Puts my needs before their sale' (B-CUSTOMER-FIRST) is the centre more often
than chance; P2 in the best, 'Knows my business' (B-KNOWS-BUSINESS) is the centre more often than chance (held = beyond BH; direction only =
observed > expected without BH).
Rules: written answers only; answers compared only with themselves; never joined to survey shares (R08); codes and centres INFERRED; no
role level or stakeholder type on any respondent. The study date is not used.
Writes outputs/L20261231-06_codes.csv, _centrality.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L06_ql02_central_or_mentioned.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261231-06"
FR = {"best": ["Q22", "Q24"], "worst": ["Q23", "Q25"]}
MIN_MENTIONS = 10


def poisson_binomial(ps):
    """Exact pmf of a sum of independent Bernoulli(p_i) by recursive convolution (Hong 2013, the DFT-CF method's direct equivalent)."""
    pmf = np.array([1.0])
    for p in ps:
        pmf = np.convolve(pmf, [1 - p, p])
    return pmf


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    labels = lc.rd("05_open_ended/coding_frame.csv")
    labels = labels[labels.layer == "behaviour"].set_index("code").label
    codable = set(codes[codes.layer == "valence"].answer_id)
    b = codes[(codes.layer == "behaviour") & codes.answer_id.isin(codable)].copy()
    rows = []
    for f, items in FR.items():
        s = b[b["item"].isin(items)]
        k = s.groupby("answer_id").code.size()
        multi = k[k >= 2].index
        s = s[s.answer_id.isin(multi)]
        kk = s.answer_id.map(k)
        s = s.assign(pk=1.0 / kk)
        all_m = b[b["item"].isin(items)].groupby("code").answer_id.nunique()
        for c, g in s.groupby("code"):
            m = len(g)
            if m < MIN_MENTIONS:
                continue
            obs = int((g.primary == "True").sum())
            pmf = poisson_binomial(g.pk.values)
            exp = float(g.pk.sum())
            p_obs = pmf[obs]
            p_two = float(min(1.0, pmf[pmf <= p_obs + 1e-12].sum()))
            rows.append({"frame": f, "code": c, "label": labels.get(c, c), "answers_all": int(all_m.get(c, 0)), "multi_code_answers": m, "centre_observed": obs,
                         "centre_expected": round(exp, 3), "ratio": round(obs / exp, 3) if exp else np.nan, "centre_share_when_named": round(obs / m, 4),
                         "p_two_sided": round(p_two, 6), "combo_id": "QL02:CODE:behaviour"})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p_two_sided.values), 6)
    T = T.sort_values(["frame", "ratio"], ascending=[True, False]).reset_index(drop=True)
    lc.write_csv(T, f"{OID}_codes.csv")

    def pv(frame, code):
        r = T[(T.frame == frame) & (T.code == code)]
        if not len(r):
            return "not testable", "fewer than 10 multi-code answers"
        r = r.iloc[0]
        v = "held" if (r.centre_observed > r.centre_expected and r.p_bh < 0.05) else ("direction only" if r.centre_observed > r.centre_expected else "not held")
        return v, f"{r.label}: centre in {r.centre_observed} of {r.multi_code_answers} multi-code answers vs {r.centre_expected:.1f} expected (p {r.p_two_sided:.4f}, BH {r.p_bh:.4f})"
    p1, p2 = pv("worst", "B-CUSTOMER-FIRST"), pv("best", "B-KNOWS-BUSINESS")
    bb = T[T.p_bh < 0.05]
    n_multi = {f: int(b[b["item"].isin(it)].groupby("answer_id").code.size().ge(2).sum()) for f, it in FR.items()}
    lc.write_summary(OID, [
        ["answers", f"best {n_multi['best']}; worst {n_multi['worst']}", "codable answers with two or more behaviour codes"],
        ["tests", len(T), f"code × frame with at least {MIN_MENTIONS} multi-code answers"],
        ["p1_worst_sale_first", p1[0], f"P1 (fixed today): {p1[1]}"],
        ["p2_best_knows_business", p2[0], f"P2 (fixed today): {p2[1]}"],
        ["beyond_bh", f"{len(bb)} of {len(T)}", "; ".join(f"{r.frame}: {r.label} {r.centre_observed} vs {r.centre_expected:.1f}" for r in bb.itertuples()) or "none"],
        ["most_central", "; ".join(f"{f}: " + ", ".join(f"{r.label} {r.ratio:.2f}" for r in T[T.frame == f].head(3).itertuples()) for f in FR), "highest observed/expected ratio per frame"],
        ["least_central", "; ".join(f"{f}: " + ", ".join(f"{r.label} {r.ratio:.2f}" for r in T[T.frame == f].tail(3).itertuples()) for f in FR), "lowest observed/expected ratio per frame (named, seldom the centre)"],
    ])

    # ---- visual: per frame, each code's mentions (bar outline) and centres (filled), expected centres as a tick; ratio printed
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.8))
    for ax, f in zip(axes, FR):
        s = T[T.frame == f].sort_values("ratio")
        y = np.arange(len(s))
        ax.barh(y, s.multi_code_answers, color="white", edgecolor=lc.MUTED, height=0.7, label="named (multi-code answers)")
        ax.barh(y, s.centre_observed, color=lc.C1 if f == "best" else lc.C2, height=0.7, label="the centre of the answer")
        ax.scatter(s.centre_expected, y, marker="|", s=160, color=lc.INK, zorder=3, label="centres expected at random")
        for j, r in enumerate(s.itertuples()):
            ax.text(r.multi_code_answers + 0.8, j, f"×{r.ratio:.2f}" + (" BH" if r.p_bh < 0.05 else ""), va="center", fontsize=7.5,
                    fontweight="bold" if r.p_bh < 0.05 else "normal")
        ax.set_yticks(y)
        ax.set_yticklabels(s.label, fontsize=8)
        ax.set_title(f"{'Best' if f == 'best' else 'Worst'} (Q{'22/Q24' if f == 'best' else '23/Q25'}) · {n_multi[f]} multi-code answers", loc="left", fontsize=9.5)
        ax.set_xlabel("answers")
        ax.set_xlim(0, s.multi_code_answers.max() * 1.25)
    axes[0].legend(frameon=False, fontsize=7.5, loc="upper right")
    fig.suptitle("Named or central? Which behaviour an account of the best or worst turns on, against chance among the behaviours it names", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · QL02 critical incidents read by centrality (primary code, Phase 5 rule 3) · exact Poisson-binomial null (centre at random among an answer's k "
              f"codes) · codes named in >= {MIN_MENTIONS} multi-code answers · BH across {len(T)} · codes INFERRED · written answers only (R08) · readings INFERRED", y=0.0)
    lc.save(fig, f"{OID}_centrality.svg")


if __name__ == "__main__":
    main()
