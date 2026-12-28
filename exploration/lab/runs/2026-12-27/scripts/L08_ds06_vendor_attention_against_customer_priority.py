#!/usr/bin/env python3
"""L20261227-08 — DS06 rank items within one question, read against the vendor's attention across the whole instrument (holistic lane:
cross-question pattern search): in every ranked question from Baseline to Case, do the items the vendor's vocabulary attends to rank higher
or lower with decision-makers than the items it has no word for — and does any kind of decision-maker rank them the vendor's way?

Why: L20261226-04 (the meeting) and L20261227-01 (Baseline → Case) read the vendor's vocabulary question by question with a worst-case bound.
Holistic: one statistic over every ranked question at once, against a null that keeps how many items of each question the vendor names.
Design (stated before results): attention of an item = the number of asymmetry-lexicon entries citing it (0, 1, 2; lab_common.lexicon_items;
INFERRED, P1.S10a). Ranked questions (engine-valid DS06 sets) with their reading: Q1 selected, Q3 'Frequently', Q4 'Frequently', Q7 selected,
Q8 'Frequently', Q11 selected, Q13 'Important, and a differentiator', Q15 selected, Q19 'Very important'; 'Other' and 'Don't know' left out;
Q12 left out (its statements run both for and against the material, so a rank is not a priority). Statistic: within each question the Kendall
S between attention and share (concordant − discordant item pairs; ties in attention give nothing), summed over questions; null = attention
permuted within each question (19,999 seeded draws, seed 20261227), two-sided p; per gate the same. Questions where every item gets the same
attention (Q3, Q4: none cited; Q15: all cited) add nothing and are reported as such. Rotation beside it: the same summed S in each of the 39
groups (descriptive count of groups on each side; no test across groups).
Rules: ranks inside one question only, never across (R01); one base per question (R11); groups shown, not compared; lexicon citations INFERRED.
No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261227-08_items.csv, _questions.csv, _groups.csv, _attention.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L08_ds06_vendor_attention_against_customer_priority.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-08"
SEED, DRAWS = 20261227, 19999
QS = [("Q1", "Baseline", [f"Q1_{i}" for i in range(1, 11)], None, "DS06:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11"),
      ("Q3", "Access", [f"Q3_{i}" for i in range(1, 7)], [4], "DS06:Q3_1+Q3_2+Q3_3+Q3_4+Q3_5+Q3_6"),
      ("Q4", "Access", [f"Q4_{i}" for i in range(1, 5)], [4], "DS06:Q4_1+Q4_2+Q4_3+Q4_4"),
      ("Q7", "Access", [f"Q7_{i}" for i in range(1, 8)], None, "DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8"),
      ("Q8", "Agree", [f"Q8_{i}" for i in range(1, 8)], [4], "DS06:Q8_1+Q8_2+Q8_3+Q8_4+Q8_5+Q8_6+Q8_7"),
      ("Q11", "Agree", [f"Q11_{i}" for i in range(1, 7)], None, "DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7"),
      ("Q13", "Vision", [f"Q13_{i}" for i in range(1, 10)], [3], "DS06:Q13_1+Q13_2+Q13_3+Q13_4+Q13_5+Q13_6+Q13_7+Q13_8+Q13_9"),
      ("Q15", "Vision", [f"Q15_{i}" for i in range(1, 7)], None, "DS06:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8"),
      ("Q19", "Case", ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], [1], "DS06:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6")]


def kendall_s(w, s):
    w, s = np.asarray(w, float), np.asarray(s, float)
    dw = np.sign(w[:, None] - w[None, :])
    ds = np.sign(s[:, None] - s[None, :])
    return float(np.triu(dw * ds, 1).sum())


def share(gp, it, g, opts):
    return lc.sel_share(gp, it, g) if opts is None else lc.top_share(gp, it, g, opts)


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    cited = lc.lexicon_items()
    rng = np.random.default_rng(SEED)
    items, qrows = [], []
    W, Sh = {}, {}
    for q, gate, its, opts, combo in QS:
        w = np.array([len(cited.get(it, [])) for it in its], float)
        s = np.array([share(gp, it, lc.ALL, opts) for it in its])
        W[q], Sh[q] = w, s
        for it, wi, si in zip(its, w, s):
            items.append({"question": q, "gate": gate, "item": it, "label": lc.item_text(it, qm), "attention": int(wi), "share": round(si, 4)})
    S_obs = {q: kendall_s(W[q], Sh[q]) for q, *_ in QS}
    null = np.empty((DRAWS, len(QS)))
    for d in range(DRAWS):
        for k, (q, *_) in enumerate(QS):
            null[d, k] = kendall_s(rng.permutation(W[q]), Sh[q])
    for k, (q, gate, its, opts, combo) in enumerate(QS):
        nq = null[:, k]
        informative = len(set(W[q])) > 1
        p = float((1 + (np.abs(nq) >= abs(S_obs[q]) - 1e-12).sum()) / (DRAWS + 1)) if informative else float("nan")
        pairs = int(sum(1 for i in range(len(its)) for j in range(i + 1, len(its)) if W[q][i] != W[q][j]))
        top = its[int(np.argmax(Sh[q]))]
        qrows.append({"question": q, "gate": gate, "items": len(its), "attended": int((W[q] > 0).sum()), "informative": informative, "pairs_untied": pairs,
                      "kendall_S": S_obs[q], "S_per_pair": round(S_obs[q] / pairs, 4) if pairs else float("nan"), "p_perm": round(p, 5) if informative else "",
                      "top_item": top, "top_attention": int(W[q][its.index(top)]), "combo_id": combo})
    Qd = pd.DataFrame(qrows)
    tot = sum(S_obs.values())
    tnull = null.sum(1)
    p_tot = float((1 + (np.abs(tnull) >= abs(tot) - 1e-12).sum()) / (DRAWS + 1))
    pairs_tot = int(Qd.pairs_untied.sum())
    gates = list(dict.fromkeys(g for _, g, *_ in QS))
    gate_rows = []
    for g in gates:
        ks = [k for k, (_, gg, *_) in enumerate(QS) if gg == g]
        so = sum(S_obs[QS[k][0]] for k in ks)
        sn = null[:, ks].sum(1)
        pr = int(Qd[Qd.gate == g].pairs_untied.sum())
        gate_rows.append((g, so, pr, float((1 + (np.abs(sn) >= abs(so) - 1e-12).sum()) / (DRAWS + 1)) if pr else float("nan")))
    lc.write_csv(pd.DataFrame(items), f"{OID}_items.csv")
    lc.write_csv(Qd, f"{OID}_questions.csv")
    grows = []
    for g in lc.groups39(coh):
        sg = {q: kendall_s(W[q], [share(gp, it, g, opts) for it in its]) for q, gate, its, opts, _ in QS}
        grows.append({"cohort": g, "label": lc.tagged(g, coh), "n": int(coh.loc[g, "n_i"]), **{f"S_{q}": v for q, v in sg.items()},
                      "S_total": sum(sg.values()), "S_meeting_and_case": sum(sg[q] for q in ("Q8", "Q11", "Q13", "Q19")), "S_baseline_access": sum(sg[q] for q in ("Q1", "Q7"))})
    Gd = pd.DataFrame(grows)
    lc.write_csv(Gd, f"{OID}_groups.csv")
    lc.write_summary(OID, [
        ["total", f"S {tot:+.0f} of {pairs_tot} untied pairs (per pair {tot / pairs_tot:+.3f})", f"null mean {tnull.mean():+.2f}; two-sided p {p_tot:.4f} (attention permuted within question, 19,999 draws)"],
        ["by_question", "; ".join(f"{r.question} {r.kendall_S:+.0f}/{r.pairs_untied} (p {r.p_perm})" for r in Qd[Qd.informative].itertuples()), "Kendall S between attention and share; + = attended items ranked higher"],
        ["uninformative", "; ".join(f"{r.question} ({'none cited' if r.attended == 0 else 'all cited'})" for r in Qd[~Qd.informative].itertuples()), "every item the same attention"],
        ["by_gate", "; ".join(f"{g} {so:+.0f}/{pr}" + (f" (p {pp:.4f})" if pr else "") for g, so, pr, pp in gate_rows), "summed S per gate"],
        ["top_items", "; ".join(f"{r.question} {r.top_item} (attention {r.top_attention})" for r in Qd.itertuples()), "the most chosen item of each question and the vendor's attention to it"],
        ["groups_sign", f"total: + {int((Gd.S_total > 0).sum())}, − {int((Gd.S_total < 0).sum())}, 0 {int((Gd.S_total == 0).sum())}", "groups by the sign of their summed S (descriptive)"],
        ["groups_split", f"Baseline + Access (Q1, Q7): + {int((Gd.S_baseline_access > 0).sum())} / − {int((Gd.S_baseline_access < 0).sum())}; meeting to case (Q8, Q11, Q13, Q19): + {int((Gd.S_meeting_and_case > 0).sum())} / − {int((Gd.S_meeting_and_case < 0).sum())}",
         "groups by sign, early gates vs later gates"],
        ["groups_extremes", "; ".join(f"{r.label} {r.S_total:+.0f}" for r in Gd.sort_values(['S_total', 'cohort']).iloc[[0, 1, -2, -1]].itertuples()), "two lowest, two highest summed S"],
    ])

    # ---- visual: per question, items plotted share vs attention (jittered), with S; plus group histogram of summed S
    lc.setup_plot()
    infq = [r for r in Qd.itertuples() if r.informative]
    fig, axs = plt.subplots(1, len(infq) + 1, figsize=(18, 6.6), gridspec_kw={"width_ratios": [1] * len(infq) + [1.5]})
    for ax, r in zip(axs, infq):
        w, s = W[r.question], Sh[r.question]
        for a in sorted(set(w)):
            ys = s[w == a]
            ax.scatter(np.full(len(ys), a) + np.linspace(-0.12, 0.12, len(ys)), ys, marker="o" if a else "s", s=40, facecolor=lc.C2 if a else "white", edgecolor=lc.INK, lw=0.9)
        ax.set_xticks(sorted(set(w)))
        ax.set_xticklabels([str(int(a)) for a in sorted(set(w))])
        ax.set_xlim(-0.5, max(w) + 0.5)
        ax.set_ylim(0, 0.85)
        ax.set_title(f"{r.gate} · {r.question}\nS {r.kendall_S:+.0f}/{r.pairs_untied} · p {r.p_perm}", loc="left", fontsize=8.6)
        ax.set_xlabel("vendor terms citing the item", fontsize=7.5)
    axs[0].set_ylabel("share of all 319 (each question's own reading)")
    gx = axs[-1]
    vals = Gd.S_total.values
    bins = np.arange(vals.min() - 1.5, vals.max() + 2.5, 2)
    gx.hist(vals, bins=bins, color="white", edgecolor=lc.INK, hatch="//")
    gx.axvline(0, color=lc.MUTED, ls="--", lw=0.8)
    gx.axvline(tot, color=lc.C1, lw=2)
    gx.text(tot, gx.get_ylim()[1] * 1.02, f" all 319: {tot:+.0f} (p {p_tot:.3f})", color=lc.INK, fontsize=8)
    gx.set_title("Summed S in each of the 39 groups (descriptive)", loc="left", fontsize=8.6)
    gx.set_xlabel("summed Kendall S (+ = attended items rank higher)", fontsize=7.5)
    fig.suptitle("Across every ranked question: do the items the vendor has words for rank higher or lower with decision-makers than the items it has no word for?",
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.94))
    lc.footer(fig, f"{OID} · DS06 ranks within one question, Kendall S against lexicon attention, stratified permutation null (19,999 draws) · filled circle = cited by a vendor term, open square = not · "
              "Q3, Q4 (none cited) and Q15 (all cited) add nothing · Q12 left out · lexicon citations INFERRED · no rank compared across questions (R01)", y=0.012)
    lc.save(fig, f"{OID}_attention.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
