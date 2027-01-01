#!/usr/bin/env python3
"""L20261231-08 — LM01 Kendall's W coefficient of concordance, used again unchanged, rotated to the several-answer questions where a top box
does not exist: do the decision-makers a vendor meets most put the same things first at Baseline, Access, Agree and Case — and do they simply
tick more?

Why this vantage (rotation of PT116; translation along the gates): PT116 reads the weekly-contact group as louder, not different, on rating
scales (Q19; translated to Q8 and Q12 today in L20261231-04). A several-answer question has no intensity; the analogue of 'stronger terms' is
breadth — choosing more of the options. If the most-met customers reorder the list, the vendor's loudest voice misleads on priorities; if
they only choose more, it misleads on how much each item matters, not on which.
Design (stated before results): four several-answer questions, one per gate — Q1 (Baseline: what makes a vendor strategic), Q7 (Access: why
a meeting was accepted), Q11 (Agree: what makes a meeting valuable), Q15 (Case: why a purchase was pulled back); 'Other' and 'Don't know'
options left out. Contact-frequency groups (quarterly-to-monthly 148, monthly-to-weekly 115, weekly or more 56). (1) Kendall's W of the three
groups' orders per question (ties averaged). (2) Reversals: every item pair that all 319 put in a clear order at the worst-case bound
(difference of two shares of the same people > 1.96 × (sd_a + sd_b)/√n) — is it reversed in any contact group, and is the reversal itself
beyond that group's worst-case bound? (3) Breadth: mean number of options chosen = the sum of the group's shares within the one question;
weekly against quarterly-to-monthly, judged at a worst-case standard error (Cauchy–Schwarz: SE ≤ Σ sd_i / √n per group, groups independent).
Predictions (fixed before results, today): P1 no settled pair is reversed beyond the bound in any contact group, in any of the four questions
(the order holds); P2 the weekly group chooses more options than the quarterly-to-monthly group in at least three of the four questions
(direction), beyond the worst-case bound in at least one.
Rules: arithmetic only within one question (R01: orders, pairs and sums of one question's own options); contact groups do not overlap (R06),
all n >= 25 (R05); groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261231-08_questions.csv, _reversals.csv, _orders.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L08_lm01_louder_or_reordered.py
"""
import math
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

OID = "L20261231-08"
QS = {"Q1": "Baseline", "Q7": "Access", "Q11": "Agree", "Q15": "Case"}
G = lc.ORDERED["D-CONTACTFREQ"]
GL = {G[0]: "quarterly–monthly", G[1]: "monthly–weekly", G[2]: "weekly+"}


def items_of(gp, q, qm):
    its = sorted({i for i in gp["item"].unique() if i.startswith(q + "_") and i[len(q) + 1:].isdigit()}, key=lambda s: int(s.split("_")[1]))
    keep = []
    for it in its:
        lab = lc.item_text(it, qm).strip().lower().replace("\u2019", "'")
        if lab.startswith("other") or lab.startswith("don't know") or lab.startswith("none"):
            continue
        keep.append(it)
    return keep


def all_items(gp, q):
    """The question's full item set as the engine's DS06 combination names it ('Other' and 'Don't know' are left out of the analysis,
    not of the combination)."""
    return sorted({i for i in gp["item"].unique() if i.startswith(q + "_") and i[len(q) + 1:].isdigit()}, key=lambda s: int(s.split("_")[1]))


def kendall_w(R):
    """R: m raters × n items of ranks (ties averaged). W without tie correction (Kendall & Babington Smith 1939)."""
    m, n = R.shape
    S = float(((R.sum(0) - m * (n + 1) / 2) ** 2).sum())
    return 12 * S / (m * m * (n ** 3 - n))


def main():
    gp = lc.gate_profile()
    qm = lc.question_map()
    coh = lc.cohorts()
    qrows, rev = [], []
    for q, gate in QS.items():
        its = items_of(gp, q, qm)
        allsh = np.array([lc.sel_share(gp, it, lc.ALL) for it in its])
        N = lc.base_n(gp, its[0], lc.ALL)
        sh = {g: np.array([lc.sel_share(gp, it, g) for it in its]) for g in G}
        ns = {g: lc.base_n(gp, its[0], g) for g in G}
        R = np.array([rankdata(-sh[g]) for g in G])
        W = kendall_w(R)
        settled = []
        for a, b in combinations(range(len(its)), 2):
            d, se, ok = lc.bound_check(allsh[a], allsh[b], N)
            if ok:
                hi, lo = (a, b) if allsh[a] > allsh[b] else (b, a)
                settled.append((hi, lo))
                for g in G:
                    dg, seg, okg = lc.bound_check(sh[g][hi], sh[g][lo], ns[g])
                    reversed_ = sh[g][hi] < sh[g][lo]
                    rev.append({"question": q, "gate": gate, "higher_in_all": its[hi], "lower_in_all": its[lo], "group": GL[g], "n": ns[g],
                                "share_higher_item": round(float(sh[g][hi]), 4), "share_lower_item": round(float(sh[g][lo]), 4), "reversed": bool(reversed_),
                                "reversal_settled": bool(reversed_ and okg), "combo_id": f"DS07:{its[min(hi, lo)]}+{its[max(hi, lo)]}"})
        br = {g: float(sh[g].sum()) for g in G}
        se = {g: float(sum(math.sqrt(p * (1 - p)) for p in sh[g]) / math.sqrt(ns[g])) for g in G}
        diff = br[G[2]] - br[G[0]]
        bound = 1.96 * math.sqrt(se[G[2]] ** 2 + se[G[0]] ** 2)
        lead = {g: its[int(np.argmax(sh[g]))] for g in G}
        qrows.append({"question": q, "gate": gate, "items": len(its), "kendall_W": round(W, 4), "settled_pairs": len(settled),
                      "breadth_quarterly": round(br[G[0]], 3), "breadth_monthly": round(br[G[1]], 3), "breadth_weekly": round(br[G[2]], 3),
                      "breadth_diff_weekly_minus_quarterly": round(diff, 3), "worst_case_bound": round(bound, 3), "breadth_beyond_bound": bool(abs(diff) > bound),
                      "leader_quarterly": lead[G[0]], "leader_monthly": lead[G[1]], "leader_weekly": lead[G[2]],
                      "combo_id": "DS06:" + "+".join(all_items(gp, q))})
    Q = pd.DataFrame(qrows)
    V = pd.DataFrame(rev)
    lc.write_csv(Q, f"{OID}_questions.csv")
    lc.write_csv(V, f"{OID}_reversals.csv")
    nrev, nset = int(V.reversed.sum()), int(V.reversal_settled.sum())
    p1 = "held" if nset == 0 else "not held"
    up = int((Q.breadth_diff_weekly_minus_quarterly > 0).sum())
    beyond = int((Q.breadth_beyond_bound & (Q.breadth_diff_weekly_minus_quarterly > 0)).sum())
    p2 = "held" if (up >= 3 and beyond >= 1) else ("direction only" if up >= 3 else "not held")
    lc.write_summary(OID, [
        ["kendall_W", "; ".join(f"{r.question} ({r.gate}) {r.kendall_W:.2f}" for r in Q.itertuples()), "concordance of the three contact groups' orders (1 = identical)"],
        ["settled_pairs", f"{len(V) // 3} pair checks × 3 groups", "; ".join(f"{r.question} {r.settled_pairs}" for r in Q.itertuples())],
        ["reversals", f"{nrev} of {len(V)}; settled {nset}", "group × settled pair checks in which the group reverses the order of all 319; settled = beyond that group's worst-case bound"],
        ["p1_order_holds", p1, f"P1 (fixed today): no settled pair reversed beyond the bound — {nset} settled reversals"],
        ["breadth", "; ".join(f"{r.question}: {r.breadth_quarterly:.2f} → {r.breadth_monthly:.2f} → {r.breadth_weekly:.2f} (weekly − quarterly {r.breadth_diff_weekly_minus_quarterly:+.2f}, bound ±{r.worst_case_bound:.2f})" for r in Q.itertuples()), "mean options chosen (sum of shares within one question), quarterly–monthly → monthly–weekly → weekly+"],
        ["p2_weekly_broader", p2, f"P2 (fixed today): weekly chooses more in {up} of 4; beyond the worst-case bound in {beyond}"],
        ["leaders", "; ".join(f"{r.question}: {r.leader_quarterly} / {r.leader_monthly} / {r.leader_weekly}" for r in Q.itertuples()), "item chosen most, by contact group"],
        ["reversed_examples", "; ".join(f"{r.question} {r.group}: {r.lower_in_all} {r.share_lower_item:.2f} over {r.higher_in_all} {r.share_higher_item:.2f}" for r in V[V.reversed].head(6).itertuples()) or "none", "first reversals (not settled unless marked in the data file)"],
    ])

    # ---- visual: per question, items in the order of all 319; three markers per item (contact groups); breadth in the panel title
    lc.setup_plot()
    fig, axes = plt.subplots(1, 4, figsize=(17, 5.6), gridspec_kw={"wspace": 1.15})
    mk = {G[0]: ("o", "white", lc.INK), G[1]: ("s", lc.C6, lc.C6), G[2]: ("D", lc.C2, lc.C2)}
    for ax, r in zip(axes, Q.itertuples()):
        its = items_of(gp, r.question, qm)
        allsh = np.array([lc.sel_share(gp, it, lc.ALL) for it in its])
        order = list(np.argsort(-allsh))
        for j, i in enumerate(order):
            it = its[i]
            vals = [lc.sel_share(gp, it, g) for g in G]
            ax.plot([min(vals), max(vals)], [j, j], color=lc.GRID, lw=1)
            for g, v in zip(G, vals):
                m, fc, ec = mk[g]
                ax.scatter(v, j, marker=m, facecolor=fc, edgecolor=ec, s=28, zorder=3)
        ax.set_yticks(range(len(order)))
        ax.set_yticklabels([f"{its[i]} {lc.short(lc.item_text(its[i], qm), 30)}" for i in order], fontsize=7)
        ax.invert_yaxis()
        ax.set_xlim(0, 0.9)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_title(f"{r.question} · {r.gate} · W {r.kendall_W:.2f}\noptions chosen {r.breadth_quarterly:.2f} → {r.breadth_weekly:.2f}"
                     + (" (beyond bound)" if r.breadth_beyond_bound else ""), loc="left", fontsize=8.5)
    for g in G:
        m, fc, ec = mk[g]
        axes[0].scatter([], [], marker=m, facecolor=fc, edgecolor=ec, label=f"{GL[g]} ({coh.loc[g, 'n_i']})")
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False, fontsize=8)
    fig.suptitle(f"Louder or reordered? Across four several-answer questions the contact groups keep the order (settled reversals: {nset}); "
                 f"the weekly group chooses more in {up} of 4", x=0.01, y=1.04, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM01 Kendall's W of three contact groups' orders; settled pairs at the worst-case bound for shares of the same people; breadth = sum of shares within "
              "one question (R01), worst-case SE by Cauchy–Schwarz · items in the order of all 319 · 'Other' / 'Don't know' left out · groups, not people (R07) · readings INFERRED", y=-0.06)
    lc.save(fig, f"{OID}_orders.svg")


if __name__ == "__main__":
    main()
