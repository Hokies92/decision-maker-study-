#!/usr/bin/env python3
"""L20261224-09 — NS03 code co-occurrence network on the gate layer, across a respondent's own answers: when a decision-maker places what
sets a vendor apart at one gate (Q21), do they remember their best and worst sales team and contact at the same gate (Q22–Q25)?

Question (holistic; co-occurrence topology; translation along the gates and across the questions asked). The vendor's funnel assigns each
customer a stage; the questionnaire asks the written questions one by one. Read across one person's five answers: does the gate a
decision-maker writes about travel with them from the abstract question (Q21) to their best (Q22, Q24) and worst (Q23, Q25) accounts —
or does each question pull its own gate? PT50 (abstract answers place the differentiator along meeting, vision and case; remembered ones
at the meeting and after the sale) and PT33 (what they say depends on whom you ask about) read the frames as columns; here the links
inside each respondent are read.
Design (stated before results): engine combination NS03:CODE:gate (valid.csv). Codable answers to Q21–Q25 (a valence code) with their
Phase 5 gate codes (1 or 2 per answer, INFERRED; 'No single gate' kept as a node). Nodes = (question, gate); edge = respondents whose
answer to one question carries gate A and whose answer to another question carries gate B. Per pair of questions: the share of
respondents (with codable answers to both) whose two answers share a gate. Null: within each question the answers' gate sets are
permuted among the respondents who answered it (who answered is kept, the link inside a person is broken), 999 seeded draws (seed
20261224); one-sided p for 'more shared than chance' per question pair (BH across 10 pairs) and per edge (BH across edges with an
expected count >= 5).
Rules: written answers only, no survey share on an axis (R08); unit = respondents (one answer per respondent per question); codes
INFERRED; no respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261224-09_pairs.csv, _edges.csv, _gate_travel.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L09_ns03_does_the_gate_travel_with_the_person.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-09"
SEED = 20261224
PERMS = 999
QS = ["Q21", "Q22", "Q23", "Q24", "Q25"]
QLAB = {"Q21": "Q21 what differentiates (abstract)", "Q22": "Q22 best sales team", "Q23": "Q23 worst sales team", "Q24": "Q24 best contact", "Q25": "Q25 worst contact"}
GATES = ["G-TARGET", "G-ACCESS", "G-AGREE", "G-VISION", "G-CASE", "G-RELATIONSHIP", "G-NONE"]
GLAB = {"G-TARGET": "Target", "G-ACCESS": "Access", "G-AGREE": "Agree", "G-VISION": "Vision", "G-CASE": "Case", "G-RELATIONSHIP": "After the case", "G-NONE": "No single gate"}


def main():
    codes, base, codable = lc.written_frames()
    g = codes[codes.layer == "gate"].copy()
    g["q"] = g.answer_id.str.split("-").str[0]
    S = {q: g[g.q == q].groupby("respid").code.apply(lambda s: frozenset(s)).to_dict() for q in QS}
    resp = {q: sorted(S[q]) for q in QS}
    rng = np.random.default_rng(SEED)
    pairs = list(itertools.combinations(QS, 2))
    edges = [(qa, ga, qb, gb) for qa, qb in pairs for ga in GATES for gb in GATES]

    def stats(Sx):
        shared = {}
        ecount = {}
        for qa, qb in pairs:
            both = set(Sx[qa]) & set(Sx[qb])
            shared[(qa, qb)] = (sum(1 for r in both if Sx[qa][r] & Sx[qb][r]), len(both))
            for ga in GATES:
                ra = {r for r in both if ga in Sx[qa][r]}
                for gb in GATES:
                    ecount[(qa, ga, qb, gb)] = sum(1 for r in ra if gb in Sx[qb][r])
        return shared, ecount
    obs_sh, obs_e = stats(S)
    null_sh = {p: np.empty(PERMS) for p in pairs}
    null_e = {e: np.empty(PERMS) for e in edges}
    for k in range(PERMS):
        Sp = {}
        for q in QS:
            vals = [S[q][r] for r in resp[q]]
            perm = rng.permutation(len(vals))
            Sp[q] = {r: vals[perm[i]] for i, r in enumerate(resp[q])}
        sh, ec = stats(Sp)
        for p in pairs:
            null_sh[p][k] = sh[p][0]
        for e in edges:
            null_e[e][k] = ec[e]
    P = []
    for p in pairs:
        o, nboth = obs_sh[p]
        nl = null_sh[p]
        P.append({"q_a": p[0], "q_b": p[1], "respondents_both": nboth, "shared_gate": o, "share_shared": round(o / nboth, 4) if nboth else float("nan"),
                  "null_mean_share": round(nl.mean() / nboth, 4), "null_95_share": round(np.quantile(nl, 0.95) / nboth, 4),
                  "p_more": round(float((1 + (nl >= o).sum()) / (PERMS + 1)), 4), "ratio_to_null": round(o / nl.mean(), 3) if nl.mean() else float("nan"),
                  "combo_id": "NS03:CODE:gate"})
    P = pd.DataFrame(P)
    P["p_bh"] = np.round(lc.bh(P.p_more.values), 4)
    lc.write_csv(P, f"{OID}_pairs.csv")
    E = []
    for e in edges:
        nl = null_e[e]
        if obs_e[e] == 0 and nl.mean() == 0:
            continue
        E.append({"q_a": e[0], "gate_a": GLAB[e[1]], "q_b": e[2], "gate_b": GLAB[e[3]], "respondents": obs_e[e], "null_mean": round(nl.mean(), 3),
                  "p_more": round(float((1 + (nl >= obs_e[e]).sum()) / (PERMS + 1)), 4), "same_gate": e[1] == e[3], "tested": bool(nl.mean() >= 5)})
    E = pd.DataFrame(E)
    E["p_bh"] = np.nan
    E.loc[E.tested, "p_bh"] = np.round(lc.bh(E.loc[E.tested, "p_more"].values), 4)
    lc.write_csv(E, f"{OID}_edges.csv")
    sig = E[E.p_bh < 0.05]
    abs_pairs = P[P.q_a == "Q21"]
    rem = P[P.q_a != "Q21"]
    lc.write_summary(OID, [
        ["answers", "; ".join(f"{q} {len(S[q])}" for q in QS), "respondents with a codable answer (gate-coded)"],
        ["pairs_beyond_bh", int((P.p_bh < 0.05).sum()), "; ".join(f"{r.q_a}×{r.q_b} {r.share_shared:.2f} vs {r.null_mean_share:.2f}" for r in P[P.p_bh < 0.05].itertuples()) or "none"],
        ["abstract_to_remembered", "; ".join(f"Q21×{r.q_b} {r.share_shared:.2f} (null {r.null_mean_share:.2f}, p {r.p_more:.3f})" for r in abs_pairs.itertuples()),
         "share whose abstract and remembered answers share a gate"],
        ["between_remembered", "; ".join(f"{r.q_a}×{r.q_b} {r.share_shared:.2f} (null {r.null_mean_share:.2f}, p {r.p_more:.3f})" for r in rem.itertuples()), ""],
        ["edges_tested", int(E.tested.sum()), "edges with expected count >= 5"],
        ["edges_beyond_bh", len(sig), "; ".join(f"{r.q_a} {r.gate_a} — {r.q_b} {r.gate_b} {r.respondents} (null {r.null_mean:.1f})" for r in sig.sort_values('p_more').itertuples()) or "none"],
        ["same_gate_edges_beyond_bh", int(sig.same_gate.sum()), f"of {len(sig)}"],
        ["mean_ratio_to_null", round(float(P.ratio_to_null.mean()), 3), "observed ÷ null shared-gate counts, mean over 10 pairs (descriptive)"],
        ["gate_mix", "; ".join(f"{q}: " + ", ".join(f"{GLAB[x]} {sum(1 for r in S[q] if x in S[q][r])}" for x in GATES if sum(1 for r in S[q] if x in S[q][r])) for q in QS),
         "respondents per gate code"],
    ])

    # ---- visual: (left) per question pair observed share vs null band; (right) five columns of gate nodes, edges beyond BH
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={"width_ratios": [1, 1.5]})
    for i, r in enumerate(P.itertuples()):
        ax.plot([r.null_mean_share, r.null_95_share], [i, i], color=lc.MUTED, lw=5, alpha=0.45, solid_capstyle="butt")
        ax.scatter(r.null_mean_share, i, marker="|", s=120, color=lc.INK)
        ax.scatter(r.share_shared, i, marker="o", s=55, facecolor=lc.C1 if r.p_bh < 0.05 else "white", edgecolor=lc.INK, lw=0.8, zorder=3)
        ax.text(1.0, i, f"{r.shared_gate}/{r.respondents_both}  p {r.p_more:.3f}{'*' if r.p_bh < 0.05 else ''}", fontsize=7.5, va="center", ha="right")
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{r.q_a} × {r.q_b}" for r in P.itertuples()], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of respondents whose two answers share a gate\n(dot = observed; tick and band = null mean to 95th percentile)")
    ax.set_title("Does the gate travel from one answer to the next? (* beyond BH)", loc="left", fontsize=9.5)
    xs = {q: i for i, q in enumerate(QS)}
    ys = {gt: -k for k, gt in enumerate(GATES)}
    for r in sig.itertuples():
        ga = [k for k, v in GLAB.items() if v == r.gate_a][0]
        gb = [k for k, v in GLAB.items() if v == r.gate_b][0]
        bx.plot([xs[r.q_a], xs[r.q_b]], [ys[ga], ys[gb]], color=lc.C1 if r.same_gate else lc.C2, lw=0.6 + r.respondents / 12,
                ls="-" if r.same_gate else "--", alpha=0.8, zorder=1)
    for q in QS:
        for gt in GATES:
            k = sum(1 for rr in S[q] if gt in S[q][rr])
            if k:
                bx.scatter(xs[q], ys[gt], s=20 + k * 2.2, facecolor="white", edgecolor=lc.INK, lw=0.8, zorder=3)
                bx.text(xs[q] + 0.08, ys[gt] + 0.18, str(k), fontsize=6.8, color=lc.MUTED)
    bx.set_xticks(range(len(QS)))
    bx.set_xticklabels([QLAB[q].replace(" ", "\n", 1) for q in QS], fontsize=8)
    bx.set_yticks([ys[gt] for gt in GATES])
    bx.set_yticklabels([GLAB[gt] for gt in GATES], fontsize=8.5)
    bx.set_xlim(-0.4, len(QS) - 0.4)
    bx.set_title(f"Links beyond BH ({len(sig)}): solid = same gate in both answers, dashed = different gates; node size = respondents", loc="left", fontsize=9.5)
    for sp in ["top", "right"]:
        bx.spines[sp].set_visible(False)
    fig.suptitle("Does a decision-maker's gate travel with them across their own answers — from what differentiates to their best and worst vendors?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    lc.footer(fig, f"{OID} · NS03 code co-occurrence network (Carley 1993) on the Phase 5 gate layer (INFERRED), respondents as unit · within-question permutation null, 999 draws, "
              "BH across pairs and across edges with expected >= 5 · written answers only (R08) · no level or stakeholder on any respondent", y=0.012)
    lc.save(fig, f"{OID}_gate_travel.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
