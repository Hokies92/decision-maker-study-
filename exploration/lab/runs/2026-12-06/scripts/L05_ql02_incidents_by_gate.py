#!/usr/bin/env python3
"""L20261206-05 — QL02 Critical incident technique: at which gate do the incidents decision-makers remember take place —
and which behaviours mark the effective and the ineffective side at each gate?

Question: a vendor tends to explain wins and losses at the end of the process — price, ROI, the proposal (vendor terms 'business
case; ROI calculator; value engineering' and 'closed-lost', lexicon L20, L23, INFERRED). When decision-makers recall their most
and least effective sales teams (Q22, Q23) and their best and worst relationships (Q24, Q25), where along the gates do those
incidents sit? And when they say in the abstract what differentiates a vendor (Q21), where do they place it?
Method: QL02 critical incident technique (Flanagan 1954) on the Phase 5 codes (05_open_ended/codes.csv; codes INFERRED in source,
agreement checked in P5.S06): the primary gate code of every coded answer (layer 'gate', one primary per answer), by frame —
'differentiator' (Q21, abstract), 'best' (Q22, Q24), 'worst' (Q23, Q25). Shares of coded answers with Wilson 95% intervals;
best vs worst called separated only when the gap exceeds 1.96 × the worst-case standard error (sd_a/√n_a + sd_b/√n_b — valid
whatever the dependence between the two frames, which come from the same people). Then, per gate, the behaviour codes (layer
'behaviour') that mark the effective side (polarity +, best frame) and the ineffective side (polarity −, worst frame), joined by
answer_id within the written answers only. Written answers only: no survey share is used (R08); no respondent is given a role
level or stakeholder type.
Operation: translation (along the gates Target → Case, plus the relationship) and mirror (best vs worst; abstract vs remembered).
Combinations: QL02:CODE:gate, QL02:CODE:behaviour (valid.csv).
Writes outputs/L20261206-05_gate_by_frame.csv, outputs/L20261206-05_behaviours_by_gate.csv, outputs/L20261206-05_incidents_by_gate.svg,
outputs/L20261206-05_summary.csv.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-05"
GATES = ["G-TARGET", "G-ACCESS", "G-AGREE", "G-VISION", "G-CASE", "G-RELATIONSHIP", "G-NONE"]
GNAME = {"G-TARGET": "Target", "G-ACCESS": "Access", "G-AGREE": "Agree", "G-VISION": "Vision", "G-CASE": "Case",
         "G-RELATIONSHIP": "Relationship (cross-gate)", "G-NONE": "No gate"}
FRAMES = [("differentiator", "Q21 what differentiates (abstract)"), ("best", "Q22 + Q24 most effective / best"), ("worst", "Q23 + Q25 least effective / worst")]


def main():
    c = lc.rd("05_open_ended/codes.csv")
    fr = lc.rd("05_open_ended/coding_frame.csv").set_index("code")
    g = c[(c.layer == "gate") & (c.primary == "True") & c.frame.isin([f for f, _ in FRAMES])]
    rows = []
    for f, flab in FRAMES:
        x = g[g.frame == f]
        n = x.answer_id.nunique()
        for code in GATES:
            k = int((x.code == code).sum())
            lo, hi = lc.wilson(k / n, n)
            rows.append({"frame": f, "frame_label": flab, "items": "; ".join(sorted(x["item"].unique())), "gate_code": code, "gate": GNAME[code],
                         "answers": k, "coded_answers": n, "share": round(k / n, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    D = pd.DataFrame(rows)
    # best vs worst separation, worst-case SE
    sep = []
    for code in GATES:
        a = D[(D.frame == "best") & (D.gate_code == code)].iloc[0]
        b = D[(D.frame == "worst") & (D.gate_code == code)].iloc[0]
        se = math.sqrt(a.share * (1 - a.share)) / math.sqrt(a.coded_answers) + math.sqrt(b.share * (1 - b.share)) / math.sqrt(b.coded_answers)
        sep.append({"gate_code": code, "best_minus_worst_pts": round((a.share - b.share) * 100, 1), "worst_case_se_pts": round(se * 100, 2),
                    "separated": bool(abs(a.share - b.share) > 1.96 * se)})
    S = pd.DataFrame(sep)
    D = D.merge(S, on="gate_code", how="left")
    lc.write_csv(D, f"{OID}_gate_by_frame.csv")

    # behaviours per gate: effective (+, best) and ineffective (−, worst)
    b = c[(c.layer == "behaviour")]
    gb = g[["answer_id", "frame", "code"]].rename(columns={"code": "gate_code"}).merge(
        b[["answer_id", "code", "polarity"]].rename(columns={"code": "behaviour"}), on="answer_id")
    brow = []
    for side, f, pol in [("effective", "best", "+"), ("ineffective", "worst", "-")]:
        x = gb[(gb.frame == f) & (gb.polarity == pol)]
        for code in GATES:
            y = x[x.gate_code == code]
            n_ans = g[(g.frame == f) & (g.code == code)].answer_id.nunique()
            for beh, k in y.groupby("behaviour").answer_id.nunique().sort_values(ascending=False).items():
                brow.append({"side": side, "frame": f, "gate_code": code, "gate": GNAME[code], "behaviour": beh,
                             "behaviour_label": fr.loc[beh, "label"] if beh in fr.index else beh, "answers": int(k), "answers_at_gate": n_ans})
    B = pd.DataFrame(brow).sort_values(["side", "gate_code", "answers", "behaviour"], ascending=[True, True, False, True])
    lc.write_csv(B, f"{OID}_behaviours_by_gate.csv")

    def sh(f, code):
        return D[(D.frame == f) & (D.gate_code == code)].iloc[0]

    def top(side, code, k=3):
        y = B[(B.side == side) & (B.gate_code == code)].head(k)
        pre = "" if side == "effective" else "lacking: "
        return "; ".join(f"{pre}{r.behaviour_label} ({r.answers})" for r in y.itertuples()) or "—"

    lc.write_summary(OID, [
        ["coded_answers", "; ".join(f"{f} {sh(f, 'G-AGREE').coded_answers}" for f, _ in FRAMES), "answers with a primary gate code"],
        ["relationship_share", "; ".join(f"{f} {sh(f, 'G-RELATIONSHIP').share:.4f}" for f, _ in FRAMES), "cross-gate relationship code"],
        ["agree_share", "; ".join(f"{f} {sh(f, 'G-AGREE').share:.4f}" for f, _ in FRAMES), ""],
        ["vision_share", "; ".join(f"{f} {sh(f, 'G-VISION').share:.4f}" for f, _ in FRAMES), ""],
        ["case_share", "; ".join(f"{f} {sh(f, 'G-CASE').share:.4f}" for f, _ in FRAMES), ""],
        ["target_access_share", "; ".join(f"{f} {sh(f, 'G-TARGET').share + sh(f, 'G-ACCESS').share:.4f}" for f, _ in FRAMES), "Target + Access"],
        ["best_vs_worst_separated", "; ".join(f"{GNAME[r.gate_code]} {r.best_minus_worst_pts:+} pts" for r in S[S.separated].itertuples()) or "none",
         "beyond 1.96 × worst-case SE"],
        ["best_vs_worst_not_separated", "; ".join(GNAME[r.gate_code] for r in S[~S.separated].itertuples()), ""],
        ["effective_relationship", top("effective", "G-RELATIONSHIP"), "behaviours, best frame, +"],
        ["ineffective_relationship", top("ineffective", "G-RELATIONSHIP"), "behaviours, worst frame, polarity − (the behaviour named as missing or reversed)"],
        ["effective_agree", top("effective", "G-AGREE"), ""],
        ["ineffective_agree", top("ineffective", "G-AGREE"), ""],
        ["effective_vision", top("effective", "G-VISION"), ""],
        ["ineffective_case", top("ineffective", "G-CASE"), ""],
    ])

    # ---- visual: gate along the x-axis, three frames as marked dots with intervals
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.4, 5.4))
    sty = {"differentiator": ("D", lc.MUTED, "white", -0.22), "best": ("o", lc.C1, lc.C1, 0.0), "worst": ("s", lc.C2, "white", 0.22)}
    for f, flab in FRAMES:
        m, col, fc, dx = sty[f]
        x = D[D.frame == f]
        for i, code in enumerate(GATES):
            r = x[x.gate_code == code].iloc[0]
            ax.plot([i + dx, i + dx], [r.wilson_lo * 100, r.wilson_hi * 100], color=col, lw=1.2)
            ax.plot(i + dx, r.share * 100, m, color=col, mfc=fc, ms=6.5, label=f"{flab} (n {r.coded_answers} answers)" if i == 0 else None)
            if f != "differentiator":
                ax.text(i + dx + 0.04, r.share * 100, f"{r.share * 100:.0f}", fontsize=7.3, va="center", ha="left", color=col)
    for i, code in enumerate(GATES):
        s = S[S.gate_code == code].iloc[0]
        if s.separated:
            ax.text(i, 62, "best ≠ worst", ha="center", fontsize=7.5, fontweight="bold")
    ax.axvline(4.5, color=lc.INK, lw=0.6, ls=":")
    ax.set_xticks(range(len(GATES)))
    ax.set_xticklabels([GNAME[g_] for g_ in GATES], fontsize=8.8)
    ax.set_ylim(0, 66)
    ax.set_ylabel("Share of coded answers (%), Wilson 95%")
    ax.grid(axis="y", color=lc.GRID, lw=0.6)
    ax.legend(loc="upper left", fontsize=8.2, frameon=True, framealpha=0.95)
    rb, rw = sh("best", "G-RELATIONSHIP").share, sh("worst", "G-RELATIONSHIP").share
    cb, cw = sh("best", "G-CASE").share, sh("worst", "G-CASE").share
    ax.set_title(f"Remembered incidents sit in the relationship ({rb * 100:.0f}% of best, {rw * 100:.0f}% of worst answers) and the meeting; "
                 f"the business case holds {cb * 100:.0f}% of best and {cw * 100:.0f}% of worst", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · QL02 critical incident technique (Flanagan 1954) on Phase 5 gate codes (INFERRED in source; P5.S06 agreement) · unit: answer; one primary "
              "gate per answer · 'best ≠ worst' only beyond 1.96 × worst-case SE (same people write both) · Q22 and Q24 answers from one person count as two · "
              "written answers only, no survey share (R08) · no role level or stakeholder type on any respondent", y=-0.02)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.save(fig, f"{OID}_incidents_by_gate.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
