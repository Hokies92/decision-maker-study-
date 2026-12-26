#!/usr/bin/env python3
"""L20261225-01 — DS06 rank items within one question, with IS01 intervals and IS03 tests: what vice presidents receive in a
meeting (Q8), set beside what they say makes a meeting valuable (Q11) — each ranked inside its own question.

Lead (2026-12-24): PT88 reads that vice presidents want the meeting every level wants; PT39 reads that they receive less past the
meeting. Mirror (valued ↔ received): read what vice presidents receive item by item against what they value most — on separate panels,
joined by concept only, never subtracted (R01, R11).
Design (stated before results): vice presidents (n 42) against the other three levels summed within one item only (Manager 74 +
Director 151 + C-level 52 = 277; R01). Received: Q8_1 … Q8_7 share 'Frequently' (top box; 'Frequently or occasionally' shown).
Valued: Q11_1 … Q11_6 share selecting. DS06: items ranked inside each question for each side; an order between two items is robust only
when the gap exceeds 1.96 × the worst-case standard error for two shares of the same people (standard of 2026-12-03). IS01: Wilson 95%
intervals. IS03: vice presidents vs the other levels on each Q8 item (top box), BH across 7 (Q11 was tested on 2026-12-24 and is shown
only). Concept links between the two questions (authored before reading, INFERRED): A = understanding the decision-maker's business
issues (Q11_3 ↔ Q8_5, Q8_3); B = the decision-maker's role (Q11_5 ↔ Q8_4); C = the vendor's own story (Q11_6 demo ↔ Q8_1 own company
and products, Q8_7 case studies). Links compare ranks inside each question only.
Rules: one question per panel; no arithmetic across questions (R01); levels of one non-overlapping dimension (R06); n 42 >= 25 (R05);
groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261225-01_items.csv, _mirror.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L01_ds06_is01_what_vice_presidents_get_beside_what_they_want.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm, spearmanr  # noqa: E402

OID = "L20261225-01"
VP = "C-LEVEL-VICE-PRESIDENT"
OTHERS = ["C-LEVEL-MANAGER", "C-LEVEL-DIRECTOR", "C-LEVEL-C-LEVEL"]
Q8 = [f"Q8_{i}" for i in range(1, 8)]
Q11 = [f"Q11_{i}" for i in range(1, 7)]
LINK = {"Q11_3": "A", "Q8_5": "A", "Q8_3": "A", "Q11_5": "B", "Q8_4": "B", "Q11_6": "C", "Q8_1": "C", "Q8_7": "C"}


def z2(k1, n1, k2, n2):
    p1, p2, pp = k1 / n1, k2 / n2, (k1 + k2) / (n1 + n2)
    se = (pp * (1 - pp) * (1 / n1 + 1 / n2)) ** 0.5
    return p1 - p2, float(2 * norm.sf(abs(p1 - p2) / se)) if se > 0 else 1.0


def robust_order(items, shares, n):
    """For the items ranked by share: is each item robustly above the next (worst-case bound, same people)?"""
    o = sorted(items, key=lambda i: -shares[i])
    out = {}
    for a, b in zip(o, o[1:]):
        out[a] = lc.bound_check(shares[a], shares[b], n)[2]
    out[o[-1]] = ""
    return o, out


def main():
    gp, qm = lc.gate_profile(), lc.question_map()
    rows = []
    for q, items, opts in [("Q8", Q8, [4]), ("Q11", Q11, None)]:
        sv, so = {}, {}
        for it in items:
            kv, nv = lc.k_of(gp, it, VP, opts)
            ko, no = lc.k_pooled(gp, it, OTHERS, opts)
            sv[it], so[it] = kv / nv, ko / no
            lo, hi = lc.wilson(kv / nv, nv)
            d, p = z2(kv, nv, ko, no)
            t2v = lc.k_of(gp, it, VP, [3, 4])[0] / nv if q == "Q8" else float("nan")
            t2o = lc.k_pooled(gp, it, OTHERS, [3, 4])[0] / no if q == "Q8" else float("nan")
            rows.append({"question": q, "item": it, "item_text_VERBATIM": lc.item_text(it, qm), "reading": "Frequently" if q == "Q8" else "selected",
                         "concept_link_INFERRED": LINK.get(it, ""), "k_vp": kv, "n_vp": nv, "share_vp": round(kv / nv, 4), "ci_lo_vp": round(lo, 4), "ci_hi_vp": round(hi, 4),
                         "k_others": ko, "n_others": no, "share_others": round(ko / no, 4), "difference": round(d, 4), "p": round(p, 5),
                         "top2_vp": round(t2v, 4) if q == "Q8" else "", "top2_others": round(t2o, 4) if q == "Q8" else "",
                         "combo_id": f"IS03:{it}" if q == "Q8" else f"IS01:{it}"})
        ov, rv = robust_order(items, sv, 42)
        oo, ro = robust_order(items, so, 277)
        for r in rows:
            if r["question"] == q:
                r["rank_vp"] = ov.index(r["item"]) + 1
                r["rank_others"] = oo.index(r["item"]) + 1
                r["robustly_above_next_vp"] = rv[r["item"]]
                r["robustly_above_next_others"] = ro[r["item"]]
    T = pd.DataFrame(rows)
    t8 = T[T.question == "Q8"].copy()
    T.loc[T.question == "Q8", "p_bh"] = [round(x, 5) for x in lc.bh(t8.p)]
    T["p_bh"] = T["p_bh"].map(lambda x: "" if pd.isna(x) else x)
    lc.write_csv(T, f"{OID}_items.csv")
    t8 = T[T.question == "Q8"]
    t11 = T[T.question == "Q11"]
    rho8 = spearmanr(t8.share_vp, t8.share_others).statistic
    rho11 = spearmanr(t11.share_vp, t11.share_others).statistic

    def rk(it):
        r = T[T["item"] == it].iloc[0]
        return f"{it} VP rank {r.rank_vp} of {7 if r.question == 'Q8' else 6} ({r.share_vp:.2f}); others rank {r.rank_others} ({r.share_others:.2f})"
    top_rob_vp = [r.item for r in t8.sort_values("rank_vp").itertuples() if r.robustly_above_next_vp is True]
    lc.write_summary(OID, [
        ["bases", "Vice president 42; other levels 277", "Manager 74 + Director 151 + C-level 52, summed within one item only (R01)"],
        ["q8_tests", len(t8), f"IS03 vice president vs other levels, 'Frequently', BH across {len(t8)}"],
        ["q8_bh_below_05", int((t8.p_bh < 0.05).sum()), "; ".join(f"{r.item} {r.difference:+.3f} (p {r.p:.3f}; BH {r.p_bh:.3f})" for r in t8.itertuples() if r.p_bh < 0.05) or "none"],
        ["q8_p_below_05", int((t8.p < 0.05).sum()), "; ".join(f"{r.item} {r.difference:+.3f} (p {r.p:.3f})" for r in t8.itertuples() if r.p < 0.05) or "none"],
        ["q8_vp_lower", int((t8.difference < 0).sum()), f"of {len(t8)} Q8 items where vice presidents' 'Frequently' share is below the other levels' (direction only)"],
        ["q8_by_item", "; ".join(f"{r.item} VP {r.share_vp:.2f} [{r.ci_lo_vp:.2f}–{r.ci_hi_vp:.2f}] / others {r.share_others:.2f}" for r in t8.itertuples()), "'Frequently', Wilson 95% for vice presidents"],
        ["q11_by_item", "; ".join(f"{r.item} VP {r.share_vp:.2f} [{r.ci_lo_vp:.2f}–{r.ci_hi_vp:.2f}] / others {r.share_others:.2f}" for r in t11.itertuples()), "share selecting (tested 2026-12-24; shown only)"],
        ["order_q8_vp", " > ".join(t8.sort_values("rank_vp").item), f"robust steps (worst-case bound, n 42): {'; '.join(top_rob_vp) or 'none'}"],
        ["order_q8_others", " > ".join(t8.sort_values("rank_others").item), "other levels"],
        ["order_q11_vp", " > ".join(t11.sort_values("rank_vp").item), "vice presidents, valued"],
        ["rank_agreement", f"Q8 rho {rho8:.3f}; Q11 rho {rho11:.3f}", "Spearman between vice presidents' and other levels' item orders, inside each question (descriptive)"],
        ["link_A", f"{rk('Q11_3')} | {rk('Q8_5')}; {rk('Q8_3')}", "understanding my business issues: valued (Q11) beside received (Q8) — ranks inside each question only"],
        ["link_B", f"{rk('Q11_5')} | {rk('Q8_4')}", "my role"],
        ["link_C", f"{rk('Q11_6')} | {rk('Q8_1')}; {rk('Q8_7')}", "the vendor's own story"],
    ])

    # ---- visual: two panels, one question each; vice presidents filled with interval, other levels open; concept letters in labels
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.6), gridspec_kw={"width_ratios": [1, 1.1]})
    for ax, D, ttl, xl in [(axes[0], t11.sort_values("rank_vp"), "Valued — Q11 'What would you consider a valuable meeting…?' (share selecting)", "share selecting"),
                           (axes[1], t8.sort_values("rank_vp"), "Received — Q8 'how often are they prepared…' (share 'Frequently')", "share 'Frequently'")]:
        for k, r in enumerate(D.itertuples()):
            ax.plot([r.ci_lo_vp, r.ci_hi_vp], [k, k], color=lc.C1, lw=2.2, alpha=0.55)
            ax.scatter(r.share_vp, k, marker="D", s=60, color=lc.C1, edgecolor=lc.INK, lw=0.5, zorder=3)
            ax.scatter(r.share_others, k, marker="o", s=60, facecolor="white", edgecolor=lc.INK, lw=1.2, zorder=3)
            star = " *" if r.question == "Q8" and r.p_bh < 0.05 else ""
            ax.text(1.0, k, f"VP {r.share_vp:.2f} · others {r.share_others:.2f}{star}", va="center", fontsize=8, color=lc.MUTED)
        ax.set_yticks(range(len(D)))
        ax.set_yticklabels([(f"[{r.concept_link_INFERRED}] " if r.concept_link_INFERRED else "") + f"{r.item} · " + lc.short(r.item_text_VERBATIM, 46) for r in D.itertuples()], fontsize=8)
        ax.set_ylim(len(D) - 0.5, -0.6)
        ax.set_xlim(0, 1.35)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_xlabel(xl)
        ax.grid(axis="x", color=lc.GRID, lw=0.6)
        ax.set_title(ttl, loc="left", fontsize=9)
    axes[0].scatter([], [], marker="D", color=lc.C1, edgecolor=lc.INK, label="vice presidents (n 42), Wilson 95%")
    axes[0].scatter([], [], marker="o", facecolor="white", edgecolor=lc.INK, label="other levels (n 277)")
    axes[0].legend(loc="upper left", bbox_to_anchor=(0.0, -0.1), fontsize=8, frameon=False, ncol=2)
    fig.suptitle("What vice presidents want from a meeting, and what they get — each ranked inside its own question (rows ordered by vice presidents' share)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    lc.footer(fig, f"{OID} · DS06 ranks inside one question; IS01 Wilson intervals; IS03 on Q8 (BH across 7; * = beyond BH) · [A] understanding my business issues, [B] my role, [C] the vendor's own "
              "story — concept links authored before reading (INFERRED), compared as ranks inside each question, never subtracted across questions (R01) · counts reconstructed from rounded shares · groups, not people (R07)",
              y=0.02)
    lc.save(fig, f"{OID}_mirror.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
