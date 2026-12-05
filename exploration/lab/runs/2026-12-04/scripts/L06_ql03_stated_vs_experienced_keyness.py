#!/usr/bin/env python3
"""L20261204-06 — QL03 keyness, on Q21 ('what most differentiates a vendor') against the best and the worst accounts.

Question: when decision-makers say in general what sets a vendor apart (Q21), do they use the same words as when they
describe the sales teams and relationships they actually rate best (Q22, Q24) or worst (Q23, Q25)?
Combinations (valid.csv, status valid): QL03:Q21, QL03:Q22, QL03:Q23, QL03:Q24, QL03:Q25.
Operation: MIRROR across the line stated criteria (Q21, asked in the abstract) vs remembered experience (Q22–Q25).
Phase 5 already compared best with worst (05_open_ended/views/keyness_best_vs_worst.csv); this comparison is new.
Method: Dunning (1993) log-likelihood G2 per word, with Hardie's (2014) log ratio as the effect size
(log2 of the ratio of relative frequencies; +1 = twice as frequent). A word is reported as key only if G2 >= 15.13
(p < 0.0001; Rayson, Berridge & Francis 2004) and it occurs at least 5 times in the two corpora together.
Text: 05_open_ended/corpus.csv, non-answers and refusals dropped, and answers coded non-answer, unintelligible or off
topic in Phase 5 (05_open_ended/codes.csv) dropped, same tokeniser and stop list as Phase 5
(scripts/p5_build_text_views.py, reproduced here). Vendor names (05_open_ended/gazetteer/vendors.csv) are removed
before counting, so company names cannot dominate the best accounts. Unit: word tokens; corpora differ in size and
G2 accounts for that. Words that appear in the wording of Q21–Q25
themselves (e.g. 'account manager, consultant, product specialist, or executive' in Q24/Q25) are removed too: they echo
the prompt, not the decision-maker's own choice of words (list in the summary file). 'product' is kept as a word; only the
prompted phrase 'product specialist' is removed. Written answers carry no role level or stakeholder type and none is assigned.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L06_ql03_stated_vs_experienced_keyness.py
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

OID = "L20261204-06"
TOKEN = re.compile(r"[a-z][a-z'&\-]+")
G2_MIN = 15.13
G2_IND = 6.63  # p < 0.01: shown as 'indicative', never called key
MIN_COUNT = 5


def stop_words():
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    return set(ENGLISH_STOP_WORDS) | {"don't", "doesn't", "they're", "it's", "i'm", "i've", "can't", "won't", "didn't", "isn't",
                                      "the", "and", "they", "them", "their", "are", "very", "just", "really"}


def g2(a, b, na, nb):
    e1, e2 = na * (a + b) / (na + nb), nb * (a + b) / (na + nb)
    ll = 0.0
    if a:
        ll += a * math.log(a / e1)
    if b:
        ll += b * math.log(b / e2)
    return 2 * ll


def log_ratio(a, b, na, nb):
    # Hardie (2014): zero counts replaced by 0.5 so the ratio stays finite
    return math.log2(((a or 0.5) / na) / ((b or 0.5) / nb))


def main():
    c = lc.rd("05_open_ended/corpus.csv")
    c = c[(c.non_answer == "False") & (c.refusal == "False")].copy()
    codes = lc.rd("05_open_ended/codes.csv")
    junk = set(codes[codes.code.isin(["N-NONANSWER", "N-UNINTELLIGIBLE", "N-OFF-TOPIC"])].answer_id)
    c = c[~c.answer_id.isin(junk)].copy()
    vend = lc.rd("05_open_ended/gazetteer/vendors.csv")
    pats = [re.compile(p, re.I) for p in vend.pattern if p]
    sw = stop_words()
    qm = lc.question_map()
    prompt = set()
    for q in ["Q21", "Q22", "Q23", "Q24", "Q25"]:
        st = re.sub(r"<[^>]+>", " ", lc.stem(q, qm)).lower()
        prompt |= {w.strip("'-") for w in TOKEN.findall(st)}
    prompt -= sw
    prompt -= {"product"}  # kept: a substantive word; only the prompted phrase 'product specialist' is removed (below)
    prompt_words = sorted(prompt)
    sw = sw | prompt

    def toks(t):
        t = re.sub(r"product specialists?", " ", t.lower())
        for p in pats:
            t = p.sub(" ", t)
        return [w.strip("'-") for w in TOKEN.findall(t) if w.strip("'-") not in sw and len(w.strip("'-")) > 1]

    c["tokens"] = c.text.map(toks)
    corp = {"stated_Q21": c[c["item"] == "Q21"], "best_Q22_Q24": c[c["item"].isin(["Q22", "Q24"])], "worst_Q23_Q25": c[c["item"].isin(["Q23", "Q25"])]}
    cnt = {k: Counter(w for t in v.tokens for w in t) for k, v in corp.items()}
    size = {k: sum(v.values()) for k, v in cnt.items()}
    answers = {k: len(v) for k, v in corp.items()}
    rows = []
    for other in ["best_Q22_Q24", "worst_Q23_Q25"]:
        a_c, b_c, na, nb = cnt["stated_Q21"], cnt[other], size["stated_Q21"], size[other]
        for w in sorted(set(a_c) | set(b_c)):
            a, b = a_c.get(w, 0), b_c.get(w, 0)
            if a + b < MIN_COUNT:
                continue
            gg = g2(a, b, na, nb)
            rows.append({"comparison": f"stated_Q21 vs {other}", "word": w, "count_stated_Q21": a, f"count_other": b,
                         "per_1000_stated": round(1000 * a / na, 2), "per_1000_other": round(1000 * b / nb, 2),
                         "g2": round(gg, 3), "log_ratio": round(log_ratio(a, b, na, nb), 3),
                         "leans": "stated_Q21" if a / na > b / nb else other, "key": gg >= G2_MIN,
                         "tier": "key (p<0.0001)" if gg >= G2_MIN else ("indicative (p<0.01)" if gg >= G2_IND else "")})
    K = pd.DataFrame(rows).sort_values(["comparison", "key", "g2", "word"], ascending=[True, False, False, True], kind="stable")
    lc.write_csv(K, f"{OID}_keyness.csv")
    kk = K[K.key]
    ki = K[K.tier != ""]
    both_stated = sorted(set(kk[(kk.comparison.str.endswith("best_Q22_Q24")) & (kk.leans == "stated_Q21")].word)
                         & set(kk[(kk.comparison.str.endswith("worst_Q23_Q25")) & (kk.leans == "stated_Q21")].word))
    lc.write_summary(OID, [
        ["tokens_stated_Q21", size["stated_Q21"], f"{answers['stated_Q21']} answers"],
        ["tokens_best", size["best_Q22_Q24"], f"{answers['best_Q22_Q24']} answers"],
        ["tokens_worst", size["worst_Q23_Q25"], f"{answers['worst_Q23_Q25']} answers"],
        ["key_words_stated_vs_best", int((kk.comparison.str.endswith("best_Q22_Q24")).sum()), f"G2 >= {G2_MIN}"],
        ["key_words_stated_vs_worst", int((kk.comparison.str.endswith("worst_Q23_Q25")).sum()), f"G2 >= {G2_MIN}"],
        ["stated_key_against_both", len(both_stated), "; ".join(both_stated)],
        ["prompt_words_removed", len(prompt_words), " ".join(prompt_words)],
        ["key_words_leaning_to_accounts", int((kk.leans != "stated_Q21").sum()), "; ".join(kk[kk.leans != "stated_Q21"].word)],
        ["indicative_words_leaning_to_best", int(((ki.leans == "best_Q22_Q24") & ~ki.key).sum()), "; ".join(ki[(ki.leans == "best_Q22_Q24") & ~ki.key].word)],
        ["indicative_words_leaning_to_worst", int(((ki.leans == "worst_Q23_Q25") & ~ki.key).sum()), "; ".join(ki[(ki.leans == "worst_Q23_Q25") & ~ki.key].word)],
        ["indicative_words_leaning_to_stated", int(((ki.leans == "stated_Q21") & ~ki.key).sum()), "; ".join(sorted(set(ki[(ki.leans == "stated_Q21") & ~ki.key].word)))],
    ])

    # ---- visual: two panels; within each, key words by log ratio (left = stated, right = experienced)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 6.6))
    for ax, other, lab, col in [(axes[0], "best_Q22_Q24", "best accounts (Q22, Q24)", lc.C3), (axes[1], "worst_Q23_Q25", "worst accounts (Q23, Q25)", lc.C2)]:
        sub = ki[ki.comparison.str.endswith(other)]
        st = sub[sub.leans == "stated_Q21"].nlargest(12, "g2")
        ex = sub[sub.leans == other].nlargest(12, "g2")
        P = pd.concat([st.sort_values("log_ratio"), ex.sort_values("log_ratio")])
        y = range(len(P))
        ax.barh(list(y), P.log_ratio, color=[(lc.C1 if l == "stated_Q21" else col) if k else "#cfcfcf" for l, k in zip(P.leans, P.key)],
                hatch=["" if l == "stated_Q21" else "///" for l in P.leans], edgecolor="white", lw=0.4)
        for yy, r in zip(y, P.itertuples()):
            ha = "left" if r.log_ratio > 0 else "right"
            ax.text(r.log_ratio + (0.08 if r.log_ratio > 0 else -0.08), yy, f"{r.word}  ({r.count_stated_Q21} / {r.count_other})" + ("" if r.key else " ·"),
                    ha=ha, va="center", fontsize=7.6, fontweight="bold" if r.key else "normal")
        ax.axvline(0, color=lc.INK, lw=0.8)
        ax.set_yticks([])
        lim = max(4.5, P.log_ratio.abs().max() + 2.2)
        ax.set_xlim(-lim, lim)
        ax.set_xlabel(f"log2 ratio of relative frequency · right: Q21 · left: {lab}", fontsize=8)
        ax.set_title(f"Q21 'what most differentiates' vs {lab}", loc="left", fontsize=9.5)
        ax.text(lim * 0.97, len(P) - 0.2, "used more when stating criteria →", ha="right", fontsize=7.5, color=lc.C1, va="bottom")
        ax.text(-lim * 0.97, len(P) - 0.2, f"← used more in {lab.split(' (')[0]}", ha="left", fontsize=7.5, color=lc.INK, va="bottom")
        ax.set_ylim(-0.7, len(P) + 0.6)
    fig.suptitle("Stating what differentiates a vendor vs remembering the best and the worst: the words that separate them", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · QL03 keyness: Dunning (1993) G2, key if G2 >= {G2_MIN} (Rayson et al. 2004) and >= {MIN_COUNT} uses; effect = log ratio (Hardie 2014) · "
              f"bold, filled = key; grey with a trailing dot = indicative only (G2 >= 6.63, p < 0.01) · counts in brackets: Q21 / other corpus · tokens: Q21 {size['stated_Q21']}, best {size['best_Q22_Q24']}, worst {size['worst_Q23_Q25']}; vendor names and the questions' own words removed · "
              "data: 05_open_ended/corpus.csv · unit: word tokens · up to 12 key words per side, by G2", y=-0.01)
    lc.save(fig, f"{OID}_keyness.svg")
    print(size, answers)
    print(kk[["comparison", "word", "count_stated_Q21", "count_other", "g2", "log_ratio", "leans"]].to_string())


if __name__ == "__main__":
    main()
