#!/usr/bin/env python3
"""L20261223-04 — QL01 qualitative content analysis of the written-in 'Other (please specify)' answers at Vision and Case: when the
questionnaire's list runs out, what do decision-makers add in their own words — and whom do they hold responsible?

Question (analytical; inversion across the structured / written line). The options of Q12, Q13, Q15, Q18 and Q19 were written from the
vendor's side of the table (what material does, what a meeting should be, why a purchase stalls, what turns a vision into a plan). The
'please specify' answers are the decision-makers' own additions. Read with the Phase 5 codes: which side they credit or blame (attribution),
which vendor belief the coders saw in them (lexicon), and their valence.
Design (stated before results): engine combinations QL01:CODE:attribution, QL01:CODE:lexicon, QL01:CODE:valence (valid.csv). Corpus: every
'specify' answer of the Vision and Case questions (gates from the data register: Q12, Q13, Q15 Vision; Q18, Q19 Case), read from
05_open_ended/corpus.csv with codes from 05_open_ended/codes.csv. Unit: answers. Every item has fewer than 25 answers, so nothing is tested
or compared (R05): counts only, per item and in total, with one short quotation (VERBATIM, trimmed) per item chosen as the longest codable
answer (most words; ties by answer id; changed from 'first by answer id' after the first run: selection only, no count changed). Written answers are colour beside the structured options, never a test of them (Scott, 2026-12-03); no count is put on
an axis with a survey share (R08). Codes are INFERRED (Phase 5). No respondent is given a role level or stakeholder type.
Writes outputs/L20261223-04_answers.csv, _codes.csv, _codes.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L04_ql01_when_the_list_runs_out.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-04"
ITEMS = {"Q12_Other": "Vision", "Q13_Other": "Vision", "Q15_Other": "Vision", "Q18_Other": "Case", "Q19_Other": "Case"}
LAYERS = ["attribution", "lexicon", "valence"]


def main():
    co = lc.corpus()
    codes = lc.rd("05_open_ended/codes.csv")
    lex = lc.lexicon()
    qm = lc.question_map()
    a = co[co["item"].isin(ITEMS)].copy().sort_values(["item", "answer_id"])
    a["gate"] = a["item"].map(ITEMS)
    c = codes[codes.answer_id.isin(a.answer_id) & codes.layer.isin(LAYERS + ["notcodable"])]
    a["codes"] = a.answer_id.map(c.groupby("answer_id").code.apply(lambda s: "; ".join(sorted(s))))
    a["codable"] = ~a.answer_id.isin(c[c.layer == "notcodable"].answer_id) & (a.non_answer != "True")
    a["stem_VERBATIM"] = a["item"].map(lambda i: lc.stem(i.replace("_Other", "_1"), qm))
    lc.write_csv(a[["answer_id", "respid", "item", "gate", "stem_VERBATIM", "text", "n_words", "non_answer", "codable", "codes"]].rename(columns={"text": "text_VERBATIM"}),
                 f"{OID}_answers.csv")
    cc = c[c.layer.isin(LAYERS) & c.answer_id.isin(a[a.codable].answer_id)].drop_duplicates(["answer_id", "code"])
    K = (cc.assign(item=cc.answer_id.map(a.set_index("answer_id")["item"])).groupby(["layer", "code", "item"]).answer_id.nunique()
         .unstack("item").reindex(columns=list(ITEMS)).fillna(0).astype(int))
    K["total"] = K.sum(axis=1)
    K = K.reset_index()
    K["label"] = [lex.loc[r.code, "concept"] if r.layer == "lexicon" and r.code in lex.index else r.code for r in K.itertuples()]
    K["combo_id"] = "QL01:CODE:" + K.layer
    lc.write_csv(K, f"{OID}_codes.csv")

    n_by = a.groupby("item").size().reindex(list(ITEMS)).fillna(0).astype(int)
    cod_by = a[a.codable].groupby("item").size().reindex(list(ITEMS)).fillna(0).astype(int)
    att = K[K.layer == "attribution"].set_index("code").total
    val = K[K.layer == "valence"].set_index("code").total
    lexk = K[K.layer == "lexicon"].sort_values(["total", "code"], ascending=[False, True])
    quotes = []
    for it in ITEMS:
        s = a[(a["item"] == it) & a.codable].assign(w=lambda d: d.n_words.astype(int)).sort_values(["w", "answer_id"], ascending=[False, True])
        if len(s):
            t = " ".join(s.text.iloc[0].split())
            quotes.append(f"{it} ({s.answer_id.iloc[0]}): '{t[:110]}{'…' if len(t) > 110 else ''}'")
    lc.write_summary(OID, [
        ["answers", int(n_by.sum()), "; ".join(f"{i} {n_by[i]}" for i in ITEMS)],
        ["codable", int(cod_by.sum()), "; ".join(f"{i} {cod_by[i]}" for i in ITEMS)],
        ["attribution", "; ".join(f"{k} {int(v)}" for k, v in att.sort_values(ascending=False).items()), "codable answers carrying each attribution code (an answer may carry more than one)"],
        ["own_company_q15", int(K[(K.code == 'A-OWN')]['Q15_Other'].sum()) if (K.code == 'A-OWN').any() else 0, "Q15 written-in reasons attributed to the decision-maker's own company"],
        ["valence", "; ".join(f"{k} {int(v)}" for k, v in val.sort_values(ascending=False).items()), "codable answers"],
        ["lexicon", "; ".join(f"{r.code} {lc.short(r.label, 30)} {r.total}" for r in lexk.itertuples()), "vendor beliefs the coders saw in the written-in answers"],
        ["quotes", " | ".join(quotes), "longest codable answer per item, VERBATIM, trimmed"],
        ["tests", "none", "every item has fewer than 25 answers (R05): counts only"],
    ])

    # ---- visual: counts per code (rows) × item (columns) as a labelled tile grid; numbers printed in every tile (not colour alone)
    lc.setup_plot()
    V = K.sort_values(["layer", "total"], ascending=[True, False]).reset_index(drop=True)
    cols = list(ITEMS)
    fig, ax = plt.subplots(figsize=(10.5, 0.34 * len(V) + 2))
    mx = max(1, V[cols].values.max())
    for i, r in V.iterrows():
        for j, it in enumerate(cols):
            v = int(r[it])
            ax.add_patch(plt.Rectangle((j - 0.45, i - 0.4), 0.9, 0.8, color=lc.C6, alpha=0.15 + 0.85 * v / mx if v else 0.0, ec=lc.GRID, lw=0.5))
            ax.text(j, i, str(v) if v else "·", ha="center", va="center", fontsize=8, color=lc.INK)
        ax.text(len(cols) - 0.3, i, f"{int(r.total)}", va="center", fontsize=8, fontweight="bold")
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([f"{it}\n{ITEMS[it]} · {n_by[it]} answers" for it in cols], fontsize=8)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(V)))
    ax.set_yticklabels([f"{r.layer} · {r.code} {'' if r.label == r.code else lc.short(r.label, 32)}" for r in V.itertuples()], fontsize=8)
    ax.set_xlim(-0.6, len(cols) + 0.2)
    ax.set_ylim(len(V) - 0.5, -0.6)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("When the list runs out: codes on the decision-makers' own 'please specify' answers at Vision and Case (answers; total at right)", loc="left", fontsize=10.5, pad=34)
    lc.footer(fig, f"{OID} · QL01 qualitative content analysis (Mayring 2014; Krippendorff 2004) on Phase 5 codes (INFERRED) · every item < 25 answers: counts only, "
              "nothing compared (R05) · colour beside the structured options, never a test of them · written answers only (R08)", y=0.0)
    lc.save(fig, f"{OID}_codes.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
