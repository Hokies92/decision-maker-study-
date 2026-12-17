#!/usr/bin/env python3
"""L20261216-04 — QL03 keyness of the Case-gate answers against every other written answer, beside the vendor's Case vocabulary.

Inversion at the Case gate. The vendor's words for this gate (asymmetry lexicon L20–L22, INFERRED in Phase 1): business case, ROI
calculator, value engineering, objection handling, risk mitigation, economic buyer, signing authority. Which words are particular to what
decision-makers write when what they write is about the business case — and do the vendor's words come back?

Method: QL03 keyness (Dunning 1993 log-likelihood G²; Rayson & Garside 2000) with Hardie's (2014) log ratio as effect size. Target corpus:
Q21–Q25 answers that carry a Case gate code (primary or secondary); reference corpus: every other Q21–Q25 answer with a gate code. Tokens:
lower-case alphabetic words, a fixed English stop-word list (below, set before results), no stemming. Keywords: G² >= 10.83 (p < 0.001,
1 df) and target frequency >= 3. Vendor terms searched as phrases in both corpora; presence counted per answer.
Written answers only (R08); counts per answer and per word, never put beside survey shares. Text is the decision-makers' own (VERBATIM in
05_open_ended/corpus.csv); only word counts are written here. No respondent is given a role level or stakeholder type.
Writes outputs/L20261216-04_keyness.csv, _vendor_terms.csv, _keyness.svg, _summary.csv.
"""
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261216-04"
ITEMS = ["Q21", "Q22", "Q23", "Q24", "Q25"]
STOP = set("""a about above after again against all am an and any are as at be because been before being below between both but by can could did do does
doing down during each few for from further had has have having he her here hers him his how i if in into is it its itself just me more most my myself no nor not
of off on once only or other our ours ourselves out over own same she should so some such than that the their theirs them themselves then there these they this
those through to too under until up very was we were what when where which while who whom why will with would you your yours yourself also very really get gets
got one ones us s t don dont doesn didn isn wasn aren weren won wouldn couldn shouldn etc e g eg ie i e""".split())
VENDOR = {"L20": ["business case", "roi", "return on investment", "calculator", "value engineering"],
          "L21": ["objection", "risk mitigation", "mitigate"],
          "L22": ["economic buyer", "signing authority", "sign off", "authority"]}
CRIT = 10.83
# Words that the coding frame itself uses to place an answer at the Case gate (coding_frame.csv, G-CASE 'include': ROI; price; cost; risk;
# contract terms; approval) — a keyword among them is partly definitional (the code was given because the word was there) and is marked so.
DEFINITIONAL = {"roi", "price", "prices", "pricing", "cost", "costs", "risk", "risks", "contract", "contracts", "terms", "approval"}


def toks(t):
    return [w for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP and len(w) > 1]


def g2(a, b, c, d):
    """a = freq in target, b = freq in reference, c = target size, d = reference size (Rayson & Garside 2000)."""
    e1 = c * (a + b) / (c + d)
    e2 = d * (a + b) / (c + d)
    v = 0.0
    if a > 0:
        v += a * math.log(a / e1)
    if b > 0:
        v += b * math.log(b / e2)
    return 2 * v


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for i in ITEMS:
        assert f"QL03:{i}" in valid, i
    cor = lc.corpus()
    cor = cor[cor["item"].isin(ITEMS) & (cor.non_answer != "True")]
    codes = lc.rd("05_open_ended/codes.csv")
    gated = set(codes[(codes.layer == "gate")].answer_id)
    case = set(codes[(codes.layer == "gate") & (codes.code == "G-CASE")].answer_id)
    cor = cor[cor.answer_id.isin(gated)].copy()
    cor["corpus"] = cor.answer_id.map(lambda a: "case" if a in case else "reference")
    cor["tokens"] = cor.text.map(toks)
    tc = Counter(w for t in cor[cor.corpus == "case"].tokens for w in t)
    rc = Counter(w for t in cor[cor.corpus == "reference"].tokens for w in t)
    C, R = sum(tc.values()), sum(rc.values())
    rows = []
    for w in sorted(set(tc) | set(rc)):
        a, b = tc.get(w, 0), rc.get(w, 0)
        if a + b < 3:
            continue
        lr = math.log2(((a + 0.5) / C) / ((b + 0.5) / R))
        rows.append({"word": w, "freq_case": a, "freq_reference": b, "per_1000_case": round(1000 * a / C, 3), "per_1000_reference": round(1000 * b / R, 3),
                     "g2": round(g2(a, b, C, R), 4), "log_ratio": round(lr, 4), "direction": "case" if a / C > b / R else "reference",
                     "answers_case": int(cor[cor.corpus == "case"].tokens.map(lambda t: w in t).sum()),
                     "answers_reference": int(cor[cor.corpus == "reference"].tokens.map(lambda t: w in t).sum())})
    K = pd.DataFrame(rows).sort_values(["g2", "word"], ascending=[False, True])
    K["keyword"] = (K.g2 >= CRIT) & (K.freq_case >= 3) & (K.direction == "case")
    K["negative_keyword"] = (K.g2 >= CRIT) & (K.direction == "reference")
    K["definitional_frame_word"] = K.word.isin(DEFINITIONAL)
    lc.write_csv(K, f"{OID}_keyness.csv")

    vt = []
    low_c = cor[cor.corpus == "case"].text.str.lower()
    low_r = cor[cor.corpus == "reference"].text.str.lower()
    for lid, terms in VENDOR.items():
        for t in terms:
            pat = r"\b" + re.escape(t) + r"\b"
            vt.append({"lexicon_entry": lid, "vendor_term": t, "answers_case": int(low_c.str.contains(pat, regex=True).sum()),
                       "answers_reference": int(low_r.str.contains(pat, regex=True).sum())})
    V = pd.DataFrame(vt)
    lc.write_csv(V, f"{OID}_vendor_terms.csv")

    kw = K[K.keyword]
    neg = K[K.negative_keyword].sort_values("g2", ascending=False)
    n_case, n_ref = int((cor.corpus == "case").sum()), int((cor.corpus == "reference").sum())
    vhit = V[(V.answers_case + V.answers_reference) > 0]
    lc.write_summary(OID, [
        ["answers", n_case + n_ref, f"case {n_case} ({C} tokens); reference {n_ref} ({R} tokens)"],
        ["keywords_case", len(kw), "; ".join(f"{r.word} {r.freq_case}/{r.freq_reference} (G² {r.g2:.1f}; LR {r.log_ratio:+.2f}; in {r.answers_case} of {n_case} answers)" for r in kw.itertuples())],
        ["keywords_not_definitional", int((~kw.definitional_frame_word).sum()), "; ".join(kw[~kw.definitional_frame_word].word) + " (the rest are words the coding frame uses to place an answer at the Case gate)"],
        ["negative_keywords", len(neg), "; ".join(f"{r.word} {r.freq_case}/{r.freq_reference} (G² {r.g2:.1f})" for r in neg.head(8).itertuples()) or "none"],
        ["vendor_terms_found", len(vhit), "; ".join(f"{r.vendor_term} ({r.lexicon_entry}) case {r.answers_case}, reference {r.answers_reference}" for r in vhit.itertuples()) or "none"],
        ["vendor_terms_searched", len(V), "; ".join(V.vendor_term)],
        ["price_cost_words", "; ".join(f"{w} {tc.get(w, 0)}/{rc.get(w, 0)}" for w in ["price", "pricing", "cost", "costs", "value", "quality", "budget", "money", "cheaper", "expensive"]), "case / reference token counts"],
    ])

    # ---- visual: top keywords both ways as a diverging bar of log ratio, labelled with frequencies and G²
    lc.setup_plot()
    top = pd.concat([kw.head(14), neg.head(8)])
    top = top.sort_values("log_ratio")
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 6.4), gridspec_kw={"width_ratios": [2.3, 1.2], "wspace": 0.5})
    y = range(len(top))
    cols = [lc.C2 if d == "case" else lc.C1 for d in top.direction]
    ax.barh(list(y), top.log_ratio, color=cols, edgecolor=lc.INK, lw=0.4, hatch=None)
    for yi, r in zip(y, top.itertuples()):
        ax.text(r.log_ratio + (0.08 if r.log_ratio >= 0 else -0.08), yi, f"{r.freq_case}/{r.freq_reference} · G² {r.g2:.0f}", va="center",
                ha="left" if r.log_ratio >= 0 else "right", fontsize=7.5)
    ax.set_yticks(list(y))
    ax.set_yticklabels([("▲ " if d == "case" else "▼ ") + w + (" (frame word)" if f else "") for w, d, f in zip(top.word, top.direction, top.definitional_frame_word)], fontsize=9)
    ax.axvline(0, color=lc.INK, lw=0.8)
    ax.set_xlabel("log2 ratio of relative frequency, Case answers vs every other answer (Hardie 2014)")
    ax.set_title(f"Words particular to what decision-makers write about the case ({n_case} answers)", loc="left", fontsize=10.5)
    lo, hi = top.log_ratio.min(), top.log_ratio.max()
    ax.set_xlim(lo - 1.6, hi + 1.6)
    vv = V.groupby("lexicon_entry")[["answers_case", "answers_reference"]].sum().reindex(["L20", "L21", "L22"])
    names = {"L20": "L20 business case,\nROI, calculator,\nvalue engineering", "L21": "L21 objection,\nrisk mitigation", "L22": "L22 economic buyer,\nsigning authority"}
    for i, (lid, r) in enumerate(vv.iterrows()):
        ax2.barh(i - 0.18, r.answers_case, height=0.34, color=lc.C2, edgecolor=lc.INK, lw=0.4, label="Case answers" if i == 0 else None)
        ax2.barh(i + 0.18, r.answers_reference, height=0.34, color=lc.C1, edgecolor=lc.INK, lw=0.4, hatch="//", label="all other answers" if i == 0 else None)
        ax2.text(r.answers_case + 0.1, i - 0.18, f"{int(r.answers_case)} of {n_case}", va="center", fontsize=8)
        ax2.text(r.answers_reference + 0.1, i + 0.18, f"{int(r.answers_reference)} of {n_ref}", va="center", fontsize=8)
    ax2.set_yticks(range(3))
    ax2.set_yticklabels([names[k] for k in vv.index], fontsize=8.5)
    ax2.set_ylim(2.6, -0.6)
    ax2.set_xlim(0, max(4, vv.values.max() + 3))
    ax2.set_xlabel("answers using the vendor's word")
    ax2.set_title("The vendor's Case words", loc="left", fontsize=10.5)
    ax2.legend(loc="lower right", fontsize=8, frameon=False)
    lc.footer(fig, f"{OID} · QL03 keyness, Dunning log-likelihood G² (keyword: G² >= 10.83 and >= 3 uses; ▲ Case, ▼ other answers) · Case = Q21–Q25 answers carrying a Case gate code "
                   "(Phase 5, one coder, INFERRED); '(frame word)' = a word the coding frame uses to place an answer at Case, so partly definitional · vendor words from the asymmetry lexicon L20–L22 (INFERRED), searched as phrases · word counts only; written answers never set beside survey shares (R08)")
    lc.save(fig, f"{OID}_keyness.svg")
    print(K.head(25).to_string())
    print(V.to_string())


if __name__ == "__main__":
    main()
