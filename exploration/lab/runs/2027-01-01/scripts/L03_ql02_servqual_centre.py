#!/usr/bin/env python3
"""L20270101-03 — QL02 critical incident technique read by centrality, used again unchanged, rotated from the behaviour layer to the SERVQUAL
layer: when an account of the best or worst names several service dimensions, which one is the centre of the account?

Lead named on 2026-12-31 ('Where to look next', fixed before today's results): "PT119 (solving the problem is mentioned, not the centre) rests
on the coder's primary code. Named now: the same centrality test on the SERVQUAL layer — is reliability (keeping promises, solving) named but
seldom central in the best? Prediction: reliability's observed/expected ratio in the best is below 1."
Why this vantage (rotation): the vendor's service model (SERVQUAL: reliability, responsiveness, assurance, empathy, tangibles; Parasuraman,
Zeithaml & Berry 1988) says reliability — doing what was promised — weighs most. The decision-maker's account has a centre (Phase 5 rule 3,
Scott D5-3). The same test as L20261231-06 (commit 58ede7e), on a coarser lens of the same answers.
Design (carried unchanged from L20261231-06, except the layer and one threshold): SERVQUAL layer (6 codes incl. 'no SERVQUAL dimension',
INFERRED); best = Q22 / Q24, worst = Q23 / Q25; answers with two or more SERVQUAL codes only. Null: inside each answer the centre falls at
random among its k codes (1/k each); exact Poisson-binomial distribution per code and frame (Hong 2013); two-sided p; BH across all
code × frame tests. Threshold changed before computing any expected value: codes named in at least 5 multi-code answers of the frame (not 10),
because the layer has fewer multi-code answers (48 best, 29 worst — seen while checking that the layer has a primary code per answer).
Prediction (fixed 2026-12-31): P1 in the best, reliability (S-RELIABILITY) observed/expected ratio below 1 (held = ratio < 1; 'beyond BH'
reported beside it).
Rules: written answers only; answers compared only with themselves; never joined to survey shares (R08); codes and centres INFERRED; no
role level or stakeholder type on any respondent. The study date is not used.
Writes outputs/L20270101-03_codes.csv, _centrality.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L03_ql02_servqual_centre.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-03"
FR = {"best": ["Q22", "Q24"], "worst": ["Q23", "Q25"]}
MIN_MENTIONS = 5


def poisson_binomial(ps):
    """Exact pmf of a sum of independent Bernoulli(p_i) by recursive convolution (Hong 2013, the DFT-CF method's direct equivalent)."""
    pmf = np.array([1.0])
    for p in ps:
        pmf = np.convolve(pmf, [1 - p, p])
    return pmf


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    labels = lc.rd("05_open_ended/coding_frame.csv")
    labels = labels[labels.layer == "servqual"].set_index("code").label
    codable = set(codes[codes.layer == "valence"].answer_id)
    b = codes[(codes.layer == "servqual") & codes.answer_id.isin(codable)].copy()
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
                         "p_two_sided": round(p_two, 6), "combo_id": "QL02:CODE:servqual"})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p_two_sided.values), 6)
    T = T.sort_values(["frame", "ratio"], ascending=[True, False]).reset_index(drop=True)
    lc.write_csv(T, f"{OID}_codes.csv")

    def pv(frame, code):
        r = T[(T.frame == frame) & (T.code == code)]
        if not len(r):
            return "not testable", f"fewer than {MIN_MENTIONS} multi-code answers"
        r = r.iloc[0]
        v = "held" if r.ratio < 1 else "not held"
        return v, f"ratio {r.ratio:.2f} ({'beyond BH' if r.p_bh < 0.05 else 'not beyond BH'}); {r.label}: centre in {r.centre_observed} of {r.multi_code_answers} multi-code answers vs {r.centre_expected:.1f} expected (p {r.p_two_sided:.4f}, BH {r.p_bh:.4f})"
    p1 = pv("best", "S-RELIABILITY")
    wr = pv("worst", "S-RELIABILITY")
    bb = T[T.p_bh < 0.05]
    n_multi = {f: int(b[b["item"].isin(it)].groupby("answer_id").code.size().ge(2).sum()) for f, it in FR.items()}
    lc.write_summary(OID, [
        ["answers", f"best {n_multi['best']}; worst {n_multi['worst']}", "codable answers with two or more SERVQUAL codes"],
        ["tests", len(T), f"code × frame with at least {MIN_MENTIONS} multi-code answers"],
        ["p1_reliability_best", p1[0], f"P1 (fixed 2026-12-31): {p1[1]}"],
        ["reliability_worst", {"held": "ratio < 1", "not held": "ratio >= 1"}.get(wr[0], wr[0]), f"companion (not predicted): {wr[1]}"],
        ["beyond_bh", f"{len(bb)} of {len(T)}", "; ".join(f"{r.frame}: {r.label} {r.centre_observed} vs {r.centre_expected:.1f}" for r in bb.itertuples()) or "none"],
        ["most_central", "; ".join(f"{f}: " + ", ".join(f"{r.label} {r.ratio:.2f}" for r in T[T.frame == f].head(3).itertuples()) for f in FR), "highest observed/expected ratio per frame"],
        ["least_central", "; ".join(f"{f}: " + ", ".join(f"{r.label} {r.ratio:.2f}" for r in T[T.frame == f].tail(3).itertuples()) for f in FR), "lowest observed/expected ratio per frame (named, seldom the centre)"],
    ])

    # ---- visual: per frame, each code's mentions (bar outline) and centres (filled), expected centres as a tick; ratio printed
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.4))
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
    axes[0].legend(frameon=False, fontsize=7.5, loc="lower right")
    fig.suptitle("Named or central, on the service lens: which SERVQUAL dimension an account of the best or worst turns on, against chance", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · QL02 critical incidents read by centrality, SERVQUAL layer (primary code, Phase 5 rule 3) · exact Poisson-binomial null (centre at random among an answer's k "
              f"codes) · codes named in >= {MIN_MENTIONS} multi-code answers · BH across {len(T)} · codes INFERRED · written answers only (R08) · readings INFERRED", y=0.0)
    lc.save(fig, f"{OID}_centrality.svg")


if __name__ == "__main__":
    main()
