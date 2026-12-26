#!/usr/bin/env python3
"""L20261225-05 — QL01 qualitative content analysis on the gate layer, with a respondent-level permutation null: decision-makers
whose answer to 'what most differentiates a vendor' names no single gate — where do they place their best and worst sales teams and
contacts?

Lead (2026-12-24, PT93): the meeting is the one gate that travels from the abstract answer (Q21) to the remembered ones (Q22–Q25). About
one in four Q21 answers names no single gate (Phase 5 code G-NONE). Translation along the gates, from the abstract answer to the
remembered ones: do those decision-makers remember their vendors at a gate of their own, at no gate either, or like everyone else?
Design (stated before results): engine combination QL01:CODE:gate (valid.csv). Codable answers (a valence code) to Q21–Q25 with their
Phase 5 gate codes (INFERRED). Q21 respondents in three classes fixed in advance: NONE (their Q21 answer carries G-NONE), MEETING (carries
G-AGREE, not G-NONE), OTHER (any other gate set). Outcome: for each respondent and each remembered question they answered (Q22 best team,
Q23 worst team, Q24 best contact, Q25 worst contact), the gates their answer carries. Statistic per gate: share of the class's remembered
answers carrying that gate, NONE against everyone else (MEETING + OTHER); and the total variation distance between the two gate
profiles. Null: class labels permuted among Q21 respondents who answered at least one remembered question (each respondent's answers kept
together), 9,999 seeded draws (seed 20261225); two-sided p per gate (BH across 6 gates) and one-sided p for the distance. Sensitivity
(fixed): best (Q22, Q24) and worst (Q23, Q25) read separately (distance only).
Rules: written answers only, no survey share on an axis (R08); codes INFERRED; respondents are counted, never given a role level or
stakeholder type. The study date is not used.
Writes outputs/L20261225-05_profile.csv, _gates.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L05_ql01_no_single_gate_where_they_remember.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261225-05"
SEED = 20261225
PERMS = 9999
REM = ["Q22", "Q23", "Q24", "Q25"]
GATES = ["G-ACCESS", "G-AGREE", "G-VISION", "G-CASE", "G-RELATIONSHIP", "G-NONE"]
GLAB = {"G-TARGET": "Target", "G-ACCESS": "Access", "G-AGREE": "Agree (the meeting)", "G-VISION": "Vision", "G-CASE": "Case", "G-RELATIONSHIP": "After the case", "G-NONE": "No single gate"}


def main():
    codes, base, codable = lc.written_frames()
    g = codes[codes.layer == "gate"].copy()
    g["q"] = g.answer_id.str.split("-").str[0]
    S = {q: g[g.q == q].groupby("respid").code.apply(lambda s: frozenset(s)).to_dict() for q in ["Q21"] + REM}

    def klass(s):
        return "NONE" if "G-NONE" in s else ("MEETING" if "G-AGREE" in s else "OTHER")
    cls = {r: klass(s) for r, s in S["Q21"].items()}
    resp = sorted(r for r in cls if any(r in S[q] for q in REM))
    # per respondent: list of remembered answers' gate sets, by question
    ans = {r: [(q, S[q][r]) for q in REM if r in S[q]] for r in resp}
    lab = np.array([cls[r] for r in resp])

    def profile(mask, qs=REM):
        tot = 0
        cnt = {gt: 0 for gt in GATES}
        for r, m in zip(resp, mask):
            if not m:
                continue
            for q, s in ans[r]:
                if q not in qs:
                    continue
                tot += 1
                for gt in GATES:
                    cnt[gt] += gt in s
        return np.array([cnt[gt] / tot if tot else np.nan for gt in GATES]), tot

    def tvd(a, b):
        a, b = a / a.sum(), b / b.sum()
        return 0.5 * float(np.abs(a - b).sum())
    obs = {}
    for name, qs in [("all", REM), ("best", ["Q22", "Q24"]), ("worst", ["Q23", "Q25"])]:
        pn, tn = profile(lab == "NONE", qs)
        pr, tr = profile(lab != "NONE", qs)
        obs[name] = (pn, tn, pr, tr, tvd(pn, pr))
    pm, tm = profile(lab == "MEETING")
    po, to = profile(lab == "OTHER")
    rng = np.random.default_rng(SEED)
    nd = {k: np.empty(PERMS) for k in obs}
    ng = np.empty((PERMS, len(GATES)))
    for i in range(PERMS):
        L = rng.permutation(lab)
        for name, qs in [("all", REM), ("best", ["Q22", "Q24"]), ("worst", ["Q23", "Q25"])]:
            a, _ = profile(L == "NONE", qs)
            b, _ = profile(L != "NONE", qs)
            nd[name][i] = tvd(a, b)
            if name == "all":
                ng[i] = a - b
    pn, tn, pr, tr, d = obs["all"]
    diff = pn - pr
    p_gate = [float((1 + (np.abs(ng[:, k]) >= abs(diff[k]) - 1e-12).sum()) / (PERMS + 1)) for k in range(len(GATES))]
    p_bh = lc.bh(p_gate)
    p_d = {k: float((1 + (nd[k] >= obs[k][4] - 1e-12).sum()) / (PERMS + 1)) for k in obs}
    rows = []
    for k, gt in enumerate(GATES):
        rows.append({"gate": GLAB[gt], "code": gt, "share_none_class": round(pn[k], 4), "share_rest": round(pr[k], 4), "share_meeting_class": round(pm[k], 4),
                     "share_other_class": round(po[k], 4), "none_minus_rest": round(diff[k], 4), "null_lo": round(float(np.quantile(ng[:, k], 0.025)), 4),
                     "null_hi": round(float(np.quantile(ng[:, k], 0.975)), 4), "p": round(p_gate[k], 4), "p_bh": round(float(p_bh[k]), 4), "combo_id": "QL01:CODE:gate"})
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_profile.csv")
    nres = {c: int((lab == c).sum()) for c in ["NONE", "MEETING", "OTHER"]}
    q21n = {c: sum(1 for v in cls.values() if v == c) for c in ["NONE", "MEETING", "OTHER"]}
    lc.write_summary(OID, [
        ["q21_classes", "; ".join(f"{c} {q21n[c]}" for c in q21n), f"Q21 respondents with a codable, gate-coded answer: {len(cls)}"],
        ["with_remembered", "; ".join(f"{c} {nres[c]}" for c in nres), f"answered at least one of Q22–Q25: {len(resp)}"],
        ["answers", f"NONE class {tn}; rest {tr}", "remembered answers (Q22–Q25)"],
        ["distance_all", round(d, 4), f"total variation distance NONE vs rest; null mean {nd['all'].mean():.4f}; p {p_d['all']:.4f}"],
        ["distance_best_worst", f"best {obs['best'][4]:.4f} (p {p_d['best']:.4f}); worst {obs['worst'][4]:.4f} (p {p_d['worst']:.4f})", "sensitivity, fixed in advance"],
        ["by_gate", "; ".join(f"{r.gate} {r.share_none_class:.2f} vs {r.share_rest:.2f} (p {r.p:.3f})" for r in T.itertuples()), "share of remembered answers carrying the gate: NONE class vs rest"],
        ["bh_below_05", int((T.p_bh < 0.05).sum()), "; ".join(f"{r.gate} {r.none_minus_rest:+.3f}" for r in T[T.p_bh < 0.05].itertuples()) or "none"],
        ["p_below_05", int((T.p < 0.05).sum()), "; ".join(f"{r.gate} {r.none_minus_rest:+.3f} (p {r.p:.3f})" for r in T[T.p < 0.05].itertuples()) or "none"],
        ["meeting_class", "; ".join(f"{r.gate} {r.share_meeting_class:.2f}" for r in T.itertuples()), f"MEETING class ({tm} answers), shown"],
        ["other_class", "; ".join(f"{r.gate} {r.share_other_class:.2f}" for r in T.itertuples()), f"OTHER class ({to} answers), shown"],
        ["top_gate_none_class", T.sort_values("share_none_class", ascending=False).iloc[0].gate, f"{T.share_none_class.max():.2f} of their remembered answers"],
    ])

    # ---- visual: grouped bars per gate (three classes), with the null band for NONE − rest as a side panel
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [1.5, 1]})
    x = np.arange(len(GATES))
    w = 0.26
    for k, (col, lab_, fc, h) in enumerate([("share_none_class", f"Q21 names no single gate ({nres['NONE']} respondents)", lc.C1, ""),
                                            ("share_meeting_class", f"Q21 at the meeting ({nres['MEETING']})", "white", "///"),
                                            ("share_other_class", f"Q21 at another gate ({nres['OTHER']})", "#bdbdbd", "..")]):
        bx_ = ax.bar(x + (k - 1) * w, T[col], w, color=fc, hatch=h, edgecolor=lc.INK, lw=0.6, label=lab_)
        for xi, v in zip(x + (k - 1) * w, T[col]):
            ax.text(xi, v + 0.01, f"{v:.2f}", ha="center", fontsize=6.8)
    ax.set_xticks(x)
    ax.set_xticklabels([GLAB[gt] for gt in GATES], fontsize=8.5)
    ax.set_ylabel("share of remembered answers (Q22–Q25) carrying the gate")
    ax.set_ylim(0, max(T[["share_none_class", "share_meeting_class", "share_other_class"]].max()) + 0.1)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.set_title("Where they place their best and worst sales teams and contacts, by where they placed what differentiates (Q21)", loc="left", fontsize=9)
    for k, r in enumerate(T.itertuples()):
        bx.plot([r.null_lo, r.null_hi], [k, k], color=lc.GRID, lw=8, solid_capstyle="butt")
        bx.scatter(r.none_minus_rest, k, marker="D", s=55, color=lc.C1 if r.p_bh < 0.05 else "white", edgecolor=lc.INK, zorder=3)
        bx.text(0.32, k, f"{r.none_minus_rest:+.2f} · p {r.p:.3f}", va="center", fontsize=8)
    bx.axvline(0, color=lc.INK, lw=0.6)
    bx.set_yticks(range(len(T)))
    bx.set_yticklabels(T.gate, fontsize=8.5)
    bx.set_ylim(len(T) - 0.5, -0.6)
    bx.set_xlim(-0.3, 0.5)
    bx.set_xlabel("'no single gate' class minus the rest (band: 95% of label shuffles)")
    bx.set_title(f"Against chance (distance {d:.3f}, p {p_d['all']:.3f})", loc="left", fontsize=9)
    fig.suptitle("Decision-makers who name no single gate for what differentiates a vendor: where do they remember their vendors?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · QL01 content analysis on Phase 5 gate codes (INFERRED) · classes of the Q21 answer fixed in advance · respondent labels permuted, answers kept together, {PERMS} draws, BH across 6 gates · "
              "written answers only (R08); respondents counted, no level or stakeholder given to anyone", y=0.02)
    lc.save(fig, f"{OID}_gates.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
