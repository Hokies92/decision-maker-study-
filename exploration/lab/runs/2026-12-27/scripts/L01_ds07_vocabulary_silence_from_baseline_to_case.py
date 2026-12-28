#!/usr/bin/env python3
"""L20261227-01 — DS07 difference between two items of one question, with the vendor's vocabulary as the classes, translated along the
gates: from what makes a vendor strategic (Baseline, Q1) through why a meeting is taken (Access, Q7) to what helps turn a vision into a
plan (Case, Q19) — does the vendor have words for what decision-makers choose most?

Lead (2026-12-26, 'where to look next', PT97): PT97 was read at the meeting (Q8, Q11, Q13) by inversion. A pattern needs another vantage on
other questions. Translation: the same classification moved along the gates to the three ranked questions it has not read.
Design (stated before results): classes from the asymmetry lexicon, by a rule fixed before reading any share — an item is NAMED when a
lexicon entry cites it in decision_maker_cites (the vendor has a word for its concept, vendor_term), else UNNAMED (lab_common.lexicon_items).
Q15 is left out: every one of its six reasons is cited, so no named-unnamed pair exists. 'Other' options are left out.
Shares, all 319 (one base per question): Q1 and Q7 share selecting (several answers); Q19 'Very important' (option 1).
Statistic: every named × unnamed pair inside one question; the difference counts as robust only beyond 1.96 × the worst-case standard error
for two shares of the same people (bound_check; Scott's review of 2026-12-03). Prediction from PT97 (stated before results): in each
question unnamed items lie above named ones in most robust pairs, and the top item is unnamed.
Rotation beside it (descriptive, no test): in each of the 39 groups (n >= 25), the class of each question's most chosen item.
Rules: pairs inside one question only (R01); one base per question (R11); groups shown, not compared (no test across groups); classes are
INFERRED (lexicon citations authored in P1.S10a). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261227-01_items.csv, _pairs.csv, _groups.csv, _silence.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L01_ds07_vocabulary_silence_from_baseline_to_case.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-01"
QUESTIONS = [("Q1", "Baseline", [f"Q1_{i}" for i in range(1, 11)], None, "selected"),
             ("Q7", "Access", [f"Q7_{i}" for i in range(1, 8)], None, "selected"),
             ("Q19", "Case", ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], [1], "'Very important'")]


def share(gp, it, g, opts):
    return lc.sel_share(gp, it, g) if opts is None else lc.top_share(gp, it, g, opts)


def main():
    gp, coh, qm, lex = lc.gate_profile(), lc.cohorts(), lc.question_map(), lc.lexicon()
    cited = lc.lexicon_items()
    items, pairs = [], []
    for q, gate, its, opts, reading in QUESTIONS:
        n = lc.base_n(gp, its[0], lc.ALL)
        sh = {it: share(gp, it, lc.ALL, opts) for it in its}
        rank = {it: k + 1 for k, it in enumerate(sorted(its, key=lambda i: (-sh[i], i)))}
        for it in its:
            ents = cited.get(it, [])
            items.append({"question": q, "gate": gate, "item": it, "label": lc.item_text(it, qm), "reading": reading, "class": "NAMED" if ents else "UNNAMED",
                          "lexicon_entries": "; ".join(ents), "vendor_terms": " | ".join(lex.loc[e, "vendor_term"] for e in ents), "n": n,
                          "share": round(sh[it], 4), "rank": rank[it]})
        for a in its:
            for b in its:
                if a in cited and b not in cited:
                    d, se, rob = lc.bound_check(sh[a], sh[b], n)
                    lo, hi = sorted([a, b], key=lambda i: int(i.split("_")[1]))
                    pairs.append({"question": q, "gate": gate, "named": a, "unnamed": b, "share_named": round(sh[a], 4), "share_unnamed": round(sh[b], 4),
                                  "unnamed_minus_named": round(sh[b] - sh[a], 4), "worst_case_se": round(se, 4), "robust": bool(rob),
                                  "higher": "unnamed" if sh[b] > sh[a] else ("named" if sh[a] > sh[b] else "tie"), "combo_id": f"DS07:{lo}+{hi}"})
    I, P = pd.DataFrame(items), pd.DataFrame(pairs)
    lc.write_csv(I, f"{OID}_items.csv")
    lc.write_csv(P, f"{OID}_pairs.csv")
    # rotation: top item's class in each group (descriptive)
    G = []
    for g in lc.groups39(coh):
        row = {"cohort": g, "label": lc.tagged(g, coh), "n": int(coh.loc[g, "n_i"])}
        for q, gate, its, opts, _ in QUESTIONS:
            sh = {it: share(gp, it, g, opts) for it in its}
            top = sorted(its, key=lambda i: (-sh[i], i))[0]
            row[f"{q}_top"] = top
            row[f"{q}_top_share"] = round(sh[top], 4)
            row[f"{q}_top_class"] = "NAMED" if top in cited else "UNNAMED"
        G.append(row)
    G = pd.DataFrame(G)
    lc.write_csv(G, f"{OID}_groups.csv")

    per_q, pred = [], []
    for q, gate, its, _, _ in QUESTIONS:
        iq, pq = I[I.question == q], P[P.question == q]
        top = iq.sort_values(["rank"]).iloc[0]
        rb = pq[pq.robust]
        un_hi = int((rb.higher == "unnamed").sum())
        mean_n = iq[iq["class"] == "NAMED"].share.mean()
        mean_u = iq[iq["class"] == "UNNAMED"].share.mean()
        per_q.append((q, gate, top, len(pq), len(rb), un_hi, mean_n, mean_u, iq))
        held = (un_hi > len(rb) - un_hi) and top["class"] == "UNNAMED"
        pred.append(f"{q} {'as predicted' if held else 'not as predicted'}")
    tot_rb = int(P.robust.sum())
    tot_un = int(((P.higher == "unnamed") & P.robust).sum())
    lc.write_summary(OID, [
        ["classes", "; ".join(f"{q}: named {', '.join(iq[iq['class'] == 'NAMED'].item)} of {len(iq)}" for q, _, _, _, _, _, _, _, iq in per_q), "rule fixed before results: item cited by a lexicon entry = NAMED"],
        ["named_terms", "; ".join(f"{r.item} ({r.vendor_terms})" for r in I[I['class'] == 'NAMED'].itertuples()), "vendor_term of each citing entry"],
        ["top_items", "; ".join(f"{q} {top['item']} {top['share']:.2f} ({top['class']})" for q, _, top, *_ in per_q), "most chosen item of each question, all 319"],
        ["robust_pairs", "; ".join(f"{q}: {nr} of {npairs} robust, unnamed higher in {uh}" for q, _, _, npairs, nr, uh, *_ in per_q), "worst-case bound inside one question"],
        ["robust_total", f"{tot_un} of {tot_rb}", f"robust cross-class pairs where the unnamed item is higher (of {len(P)} cross-class pairs)"],
        ["class_means", "; ".join(f"{q}: named {mn:.2f} / unnamed {mu:.2f}" for q, _, _, _, _, _, mn, mu, _ in per_q), "mean share by class inside one question (side by side, not subtracted across questions)"],
        ["prediction", "; ".join(pred), "PT97 prediction: unnamed above named in most robust pairs and top item unnamed"],
        ["groups_top_named", "; ".join(f"{q} {int((G[f'{q}_top_class'] == 'NAMED').sum())} of {len(G)}" for q, *_ in QUESTIONS), "groups whose most chosen item is named (descriptive)"],
        ["groups_top_items", "; ".join(f"{q}: " + ", ".join(f"{k} {v}" for k, v in G[f'{q}_top'].value_counts().sort_index().items()) for q, *_ in QUESTIONS), "which item is the top item, count of groups"],
    ])

    # ---- visual: one panel per gate, items as dots, filled = vendor has a word (with the term), open = no word
    lc.setup_plot()
    fig, axs = plt.subplots(1, 3, figsize=(17, 7.6), gridspec_kw={"width_ratios": [10, 7, 5]})
    for ax, (q, gate, top, npairs, nr, uh, mn, mu, iq) in zip(axs, per_q):
        iq = iq.sort_values("share")
        for k, r in enumerate(iq.itertuples()):
            named = r._6 == "NAMED"
            ax.plot([0, r.share], [k, k], color=lc.GRID, lw=1)
            ax.scatter(r.share, k, s=90, marker="o" if named else "s", facecolor=lc.C2 if named else "white", edgecolor=lc.INK, lw=1.1, zorder=3)
            ax.text(r.share + 0.03, k, f"{r.share:.2f}" + (f"  ← {lc.short(r.vendor_terms.split(';')[0], 26)}" if named else ""), va="center", fontsize=7.6,
                    color=lc.INK if named else lc.MUTED)
        ax.set_yticks(range(len(iq)))
        ax.set_yticklabels([f"{r.item} {lc.short(r.label, 44)}" for r in iq.itertuples()], fontsize=7.6)
        ax.set_xlim(0, 1.05)
        ax.set_xlabel(f"share of all 319 ({iq.reading.iloc[0]})", fontsize=8)
        ax.set_title(f"{gate} · {q}\nrobust pairs {nr} of {npairs}: unnamed higher in {uh}\nmeans: named {mn:.2f} · unnamed {mu:.2f}", loc="left", fontsize=9)
    hd = [plt.Line2D([], [], marker="o", ls="", markerfacecolor=lc.C2, markeredgecolor=lc.INK, label="NAMED: the vendor has a word (lexicon term shown)"),
          plt.Line2D([], [], marker="s", ls="", markerfacecolor="white", markeredgecolor=lc.INK, label="UNNAMED: no vendor word")]
    fig.legend(handles=hd, loc="upper right", fontsize=8, frameon=False, ncol=2)
    fig.suptitle("Translated along the gates: does the vendor have words for what decision-makers choose most — from what makes a vendor strategic to the case?",
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.93))
    lc.footer(fig, f"{OID} · DS07 differences inside one question with the worst-case standard error (same people) · classes from asymmetry_lexicon.csv citations "
              "(INFERRED, rule fixed before results) · Q15 left out (all six reasons cited) · 'Other' left out · all 319 · no arithmetic across questions (R01)", y=0.02)
    lc.save(fig, f"{OID}_silence.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
