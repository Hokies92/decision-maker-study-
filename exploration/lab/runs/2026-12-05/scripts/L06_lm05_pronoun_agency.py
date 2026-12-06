#!/usr/bin/env python3
"""L20261205-06 — LM05 (new method candidate) Pronoun and agency analysis: in their own words, who acts — the vendor, the
decision-maker, or both together — when decision-makers describe their best and worst vendor relationships?

Question: a vendor tells its story with itself as the actor ('we prospect, we qualify, we present'). When decision-makers
write about the sales teams and contacts they find most and least effective, whom do they put in the sentence: themselves
('I', 'my'), their own side ('we', 'our'), or the vendor ('they', 'he', 'she')? Does that change between best and worst?
Method: function-word (pronoun) analysis (Pennebaker 2011; Tausczik & Pennebaker 2010), read as a proxy for agency in the
sense of systemic functional grammar (Halliday & Matthiessen 2014): which participant the writer names. A dictionary of
pronoun forms, fixed before counting (below), is applied to every written answer with content. Rates per 1,000 words with
exact Poisson 95% intervals; best vs worst compared per category with the log-likelihood G2 (Dunning 1993); answers that use
each category at least once, with Wilson intervals. Q21 (stated, in general) is shown for reference.
Not in the method register: candidate LM05 in exploration/lab/method_candidates.csv (this run's one new-method slot).
Operation: inversion (who is the actor: vendor vs decision-maker). Line of demarcation: best vs worst (mirror), written only.
Rules: written answers only; never joined to structured results by respondent (R08); no respondent is given a role level or
stakeholder type. Data: 05_open_ended/corpus.csv (non-answers dropped).
Writes outputs/L20261205-06_pronoun_rates.csv, outputs/L20261205-06_pronoun_agency.svg, outputs/L20261205-06_summary.csv.
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2 as chi2d  # noqa: E402

OID = "L20261205-06"
DICT = {
    "self (I, me, my)": ["i", "me", "my", "mine", "myself", "i'm", "i've", "i'd", "i'll", "im"],
    "own side (we, us, our)": ["we", "us", "our", "ours", "ourselves", "we're", "we've", "we'd", "we'll"],
    "vendor side (they, he, she)": ["they", "them", "their", "theirs", "themselves", "they're", "they've", "they'd", "they'll", "theyre",
                                    "he", "him", "his", "himself", "he's", "she", "her", "hers", "herself", "she's"],
    "you, your": ["you", "your", "yours", "yourself", "you're", "you've", "you'll", "you'd"],
}
FRAMES = [("differentiator", "Q21 stated (in general)"), ("best", "best (Q22, Q24)"), ("worst", "worst (Q23, Q25)")]
TOKEN = re.compile(r"[a-zà-ÿ]+(?:'[a-z]+)?")


def poisson_ci(k, alpha=0.05):
    lo = 0.0 if k == 0 else chi2d.ppf(alpha / 2, 2 * k) / 2
    hi = chi2d.ppf(1 - alpha / 2, 2 * (k + 1)) / 2
    return lo, hi


def g2(a, b, na, nb):
    """Dunning's log-likelihood for one word class in two corpora (counts a, b; sizes na, nb)."""
    e1 = na * (a + b) / (na + nb)
    e2 = nb * (a + b) / (na + nb)
    t = 0.0
    if a:
        t += a * math.log(a / e1)
    if b:
        t += b * math.log(b / e2)
    return 2 * t


def main():
    corp = lc.rd("05_open_ended/corpus.csv")
    corp = corp[(corp.non_answer == "False") & corp.frame.isin([f for f, _ in FRAMES])].copy()
    corp["tokens"] = corp.text.str.lower().str.replace("’", "'").map(TOKEN.findall)
    lookup = {w: c for c, ws in DICT.items() for w in ws}
    for c in DICT:
        corp[c] = corp.tokens.map(lambda t, c=c: sum(1 for w in t if lookup.get(w) == c))
    corp["words"] = corp.tokens.map(len)
    rows = []
    for f, flab in FRAMES:
        g = corp[corp.frame == f]
        W = int(g.words.sum())
        for c in DICT:
            k = int(g[c].sum())
            lo, hi = poisson_ci(k)
            ans = int((g[c] > 0).sum())
            alo, ahi = lc.wilson(ans / len(g), len(g))
            rows.append({"frame": f, "frame_label": flab, "category": c, "answers": len(g), "words": W, "count": k,
                         "per_1000_words": round(1000 * k / W, 2), "lo": round(1000 * lo / W, 2), "hi": round(1000 * hi / W, 2),
                         "answers_using": ans, "share_answers_using": round(ans / len(g), 4), "share_lo": round(alo, 4), "share_hi": round(ahi, 4)})
    D = pd.DataFrame(rows)
    # best vs worst per category
    b = D[D.frame == "best"].set_index("category")
    w = D[D.frame == "worst"].set_index("category")
    tests = []
    for c in DICT:
        G = g2(int(b.loc[c, "count"]), int(w.loc[c, "count"]), int(b.loc[c, "words"]), int(w.loc[c, "words"]))
        p = float(chi2d.sf(G, 1))
        lr = math.log2(((b.loc[c, "count"] + 0.5) / b.loc[c, "words"]) / ((w.loc[c, "count"] + 0.5) / w.loc[c, "words"]))
        tests.append((c, round(G, 3), p, round(lr, 3)))
    adj = lc.bh([t[2] for t in tests])
    T = pd.DataFrame([{"category": c, "G2_best_vs_worst": G, "p": round(p, 6), "p_bh": round(a, 6), "log2_ratio_best_over_worst": lr,
                       "best_vs_worst_leans_to": ("best" if lr > 0 else "worst") if a < 0.05 else "neither (BH)"} for (c, G, p, lr), a in zip(tests, adj)])
    D = D.merge(T.rename(columns={c: f"{c}" for c in T.columns}), on="category", how="left")
    lc.write_csv(D, f"{OID}_pronoun_rates.csv")

    def r(f, c, k="per_1000_words"):
        return D[(D.frame == f) & (D.category == c)][k].iloc[0]

    vs, sf, os_ = "vendor side (they, he, she)", "self (I, me, my)", "own side (we, us, our)"
    lc.write_summary(OID, [
        ["dictionary_forms", sum(len(v) for v in DICT.values()), "fixed before counting; 4 categories"],
        ["answers_best", int(r("best", vs, "answers")), f"{int(r('best', vs, 'words'))} words"],
        ["answers_worst", int(r("worst", vs, "answers")), f"{int(r('worst', vs, 'words'))} words"],
        ["vendor_side_per_1000_best", r("best", vs), ""],
        ["vendor_side_per_1000_worst", r("worst", vs), ""],
        ["vendor_side_leans_to", T.set_index("category").loc[vs, "best_vs_worst_leans_to"], f"p_bh {T.set_index('category').loc[vs, 'p_bh']}"],
        ["self_per_1000_best", r("best", sf), ""],
        ["self_per_1000_worst", r("worst", sf), ""],
        ["self_leans_to", T.set_index("category").loc[sf, "best_vs_worst_leans_to"], f"p_bh {T.set_index('category').loc[sf, 'p_bh']}"],
        ["own_side_per_1000_best", r("best", os_), ""],
        ["own_side_per_1000_worst", r("worst", os_), ""],
        ["own_side_leans_to", T.set_index("category").loc[os_, "best_vs_worst_leans_to"], f"p_bh {T.set_index('category').loc[os_, 'p_bh']}"],
        ["vendor_side_per_1000_stated", r("differentiator", vs), "Q21"],
        ["share_best_answers_naming_vendor_side", r("best", vs, "share_answers_using"), ""],
        ["share_worst_answers_naming_vendor_side", r("worst", vs, "share_answers_using"), ""],
        ["share_best_answers_naming_self_or_own", round(float(((corp.frame == "best") & ((corp[sf] + corp[os_]) > 0)).sum()) / int(r("best", vs, "answers")), 4), ""],
        ["share_worst_answers_naming_self_or_own", round(float(((corp.frame == "worst") & ((corp[sf] + corp[os_]) > 0)).sum()) / int(r("worst", vs, "answers")), 4), ""],
    ])

    # ---- visual: rates per 1,000 words with intervals, by frame; marker shape per frame
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    cats = list(DICT)
    sty = {"differentiator": ("D", lc.MUTED, "white", -0.25), "best": ("o", lc.C3, lc.C3, 0.0), "worst": ("s", lc.C2, "white", 0.25)}
    for f, flab in FRAMES:
        mk, col, fc, off = sty[f]
        for i, c in enumerate(cats):
            rr = D[(D.frame == f) & (D.category == c)].iloc[0]
            ax.plot([rr.lo, rr.hi], [i + off, i + off], color=col, lw=1.2)
            ax.plot(rr.per_1000_words, i + off, mk, color=col, mfc=fc, ms=6.5, label=flab if i == 0 else None)
            ax.text(rr.hi + 1, i + off, f"{rr.per_1000_words:.0f}", va="center", fontsize=7.5)
    for i, c in enumerate(cats):
        t = T.set_index("category").loc[c]
        ax.text(0, i - 0.42, f"best vs worst: G2 {t.G2_best_vs_worst:.1f}, p_bh {t.p_bh:.3g} → {t.best_vs_worst_leans_to}", fontsize=7.4, color=lc.MUTED)
    ax.set_yticks(range(len(cats)))
    ax.set_yticklabels(cats, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Uses per 1,000 words (exact Poisson 95% interval)")
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title(f"Who is in the sentence: 'we, us, our' {r('best', os_):.0f} per 1,000 words in best accounts vs {r('worst', os_):.0f} in worst; "
                 f"'they, he, she' {r('best', vs):.0f} vs {r('worst', vs):.0f}", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · LM05 pronoun and agency analysis (Pennebaker 2011; Halliday & Matthiessen 2014) — method candidate · dictionary of "
              f"{sum(len(v) for v in DICT.values())} pronoun forms fixed before counting · G2 (Dunning 1993), Benjamini–Hochberg over 4 · written answers only, "
              "never joined to survey answers (R08) · pronouns name a participant; answers that omit the subject ('Knows my business') are counted by their words only")
    lc.save(fig, f"{OID}_pronoun_agency.svg")
    print(D[["frame", "category", "count", "per_1000_words", "share_answers_using", "best_vs_worst_leans_to", "p_bh"]].to_string())


if __name__ == "__main__":
    main()
