#!/usr/bin/env python3
"""L20261204-07 — LM03 (new method candidate) dictionary-based content analysis: do decision-makers speak the vendor's language?

Question: when decision-makers write freely about what differentiates vendors and about their best and worst sales teams,
how often do they use the vendor's own vocabulary for the process — solution, pitch, demo, partnership, business case,
champion, buyer — and which of those words never appear at all?
Method: dictionary-based content analysis (Stone et al. 1966, the General Inquirer; Pennebaker et al. 2015, LIWC):
a fixed dictionary is counted in every answer and reported as a rate per 1,000 words. Not in the method register:
added as candidate LM03 in exploration/lab/method_candidates.csv (this run's first of two new-method slots).
Dictionary: every vendor_term in 01_instrument_reconstruction/asymmetry_lexicon.csv (L01–L28; INFERRED in source),
matched case-insensitively at word boundaries with an optional plural. Supplement, fixed before counting: 'buyer(s)' and
'buying' — the words the study itself was designed never to use (CLAUDE.md vocabulary rule; Scott, design intent).
Variants (INFERRED, fixed before counting, listed in the output): partnership also matches partner/partners/partnering;
demo also matches demonstration(s); ROI calculator also matches 'ROI'; relevance also matches 'relevant'.
Prompt echo: a term that occurs in the question's own wording (e.g. 'account manager' in Q24/Q25, 'presentation' in Q13)
is counted separately as an echo and left out of the rate, because the respondent may be repeating the prompt.
Operation: INVERSION — the vendor's vocabulary looked for in the decision-maker's words.
Line of demarcation: vendor vocabulary vs decision-maker vocabulary; frames stated (Q21), best (Q22, Q24), worst (Q23, Q25),
'please specify' answers. Rates use all words of every answer in the frame (05_open_ended/corpus.csv n_words), non-answers
and refusals dropped. Intervals: exact Poisson (Garwood 1936) on the count, scaled per 1,000 words.
Written answers carry no role level or stakeholder type and none is assigned.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L07_lm03_vendor_vocabulary.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2  # noqa: E402

OID = "L20261204-07"
VARIANTS = {"partnership": r"partner(?:s|ship|ships|ing)?", "demo": r"demo(?:s)?|demonstrations?", "roi calculator": r"roi(?: calculators?)?",
            "relevance": r"relevan(?:ce|t)", "pitch": r"pitch(?:es)?", "buyer": r"buyers?", "buying": r"buying"}
SUPPLEMENT = [("S1", "Supplement", "buyer"), ("S2", "Supplement", "buying")]
FRAMES = {"differentiator": "stated (Q21)", "best": "best (Q22, Q24)", "worst": "worst (Q23, Q25)", "specify": "'please specify'"}


def pattern(term):
    t = term.strip().lower()
    body = VARIANTS.get(t) or (re.escape(t) + r"(?:s|es)?")
    return re.compile(r"\b(?:" + body + r")\b", re.I)


def garwood(k, scale):
    lo = 0.0 if k == 0 else chi2.ppf(0.025, 2 * k) / 2
    hi = chi2.ppf(0.975, 2 * (k + 1)) / 2
    return lo * scale, hi * scale


def main():
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv")
    terms, seen = [], set()
    for r in lex.itertuples():
        for t in r.vendor_term.split(";"):
            t = t.strip()
            if t and t.lower() not in seen:  # a term listed under two entries (e.g. 'value proposition') is counted once, under its first entry
                seen.add(t.lower())
                terms.append((r.entry_id, r.group, t))
    terms += SUPPLEMENT
    c = lc.rd("05_open_ended/corpus.csv")
    c = c[(c.non_answer == "False") & (c.refusal == "False")].copy()
    c["words"] = c.n_words.astype(int)
    qm = lc.question_map()

    def wording(item):
        base = item.split("_Other")[0].split("_text")[0].split("_2")[0]
        txt = " ".join(qm[qm.item_id.str.startswith(base)].stem.tolist() + qm[qm.item_id.str.startswith(base)].item_label.tolist())
        return re.sub(r"<[^>]+>", " ", txt)

    W = {it: wording(it) for it in c["item"].unique()}
    hits, examples = [], []
    for eid, grp, term in terms:
        pat = pattern(term)
        for r in c.itertuples():
            k = len(pat.findall(r.text))
            if not k:
                continue
            echo = bool(pat.search(W[r.item]))
            hits.append({"entry_id": eid, "group": grp, "term": term, "answer_id": r.answer_id, "item": r.item, "frame": r.frame, "hits": k, "prompt_echo": echo})
    H = pd.DataFrame(hits)
    # per term × frame
    T = []
    for eid, grp, term in terms:
        row = {"entry_id": eid, "group": grp, "vendor_term": term, "pattern": pattern(term).pattern}
        h = H[(H.term == term)] if len(H) else H
        for f in FRAMES:
            hf = h[(h.frame == f)] if len(h) else h
            row[f"hits_{f}"] = int(hf[~hf.prompt_echo].hits.sum()) if len(hf) else 0
            row[f"echo_{f}"] = int(hf[hf.prompt_echo].hits.sum()) if len(hf) else 0
        row["hits_total"] = sum(row[f"hits_{f}"] for f in FRAMES)
        ex = h[~h.prompt_echo].answer_id.head(2).tolist() if len(h) else []
        row["example_answer_ids"] = "; ".join(ex)
        row["example_text_VERBATIM"] = " | ".join(c.set_index("answer_id").loc[ex, "text"].str.strip().str.slice(0, 140)) if ex else ""
        T.append(row)
    T = pd.DataFrame(T)
    lc.write_csv(T, f"{OID}_terms.csv")
    # per frame rates
    F = []
    for f, lab in FRAMES.items():
        words = int(c[c.frame == f].words.sum())
        k = int(T[f"hits_{f}"].sum())
        lo, hi = garwood(k, 1000 / words)
        F.append({"frame": f, "label": lab, "answers": int((c.frame == f).sum()), "words": words, "vendor_term_hits": k,
                  "echo_hits_excluded": int(T[f"echo_{f}"].sum()), "per_1000_words": round(1000 * k / words, 2),
                  "ci_lo": round(lo, 2), "ci_hi": round(hi, 2),
                  "answers_with_any_term": int(H[(H.frame == f) & ~H.prompt_echo].answer_id.nunique()) if len(H) else 0})
    F = pd.DataFrame(F)
    F["share_of_answers_with_any_term"] = (F.answers_with_any_term / F.answers).round(4)
    lc.write_csv(F, f"{OID}_frames.csv")

    used = T[T.hits_total > 0]
    lex_terms = T[~T.entry_id.str.startswith("S")]
    lc.write_summary(OID, [
        ["dictionary_terms", len(lex_terms), "distinct vendor terms in the asymmetry lexicon (L01–L28)"],
        ["lexicon_terms_ever_used", int((lex_terms.hits_total > 0).sum()), "; ".join(lex_terms[lex_terms.hits_total > 0].vendor_term)],
        ["lexicon_terms_never_used", int((lex_terms.hits_total == 0).sum()), ""],
        ["buyer_buying_hits", int(T[T.entry_id.str.startswith("S")].hits_total.sum()), "supplement: the words the study avoided"],
        ["total_words", int(F.words.sum()), f"{int(F.answers.sum())} answers"],
        ["total_hits", int(F.vendor_term_hits.sum()), "prompt echoes excluded"],
        ["answers_with_any_term", int(F.answers_with_any_term.sum()), f"of {int(F.answers.sum())}"],
        ["top_term", used.sort_values("hits_total", ascending=False).iloc[0].vendor_term, int(used.hits_total.max())],
        ["echo_hits_excluded", int(F.echo_hits_excluded.sum()), "mostly 'account manager' in Q24/Q25"],
    ])

    # ---- visual: left — rate per 1,000 words by frame; right — every lexicon group with the terms used and how often
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(10.4, 9.2), gridspec_kw={"height_ratios": [1, 1.9], "hspace": 0.38})
    y = range(len(F))
    ax.errorbar(F.per_1000_words, list(y), xerr=[F.per_1000_words - F.ci_lo, F.ci_hi - F.per_1000_words], fmt="o", color=lc.C1, ms=7, capsize=3)
    for yy, r in zip(y, F.itertuples()):
        ax.text(r.ci_hi + 0.6, yy, f"{r.per_1000_words:.1f} per 1,000 words · {r.vendor_term_hits} uses in {r.words:,} words · {r.answers_with_any_term} of {r.answers} answers",
                va="center", fontsize=7.5)
    ax.set_yticks(list(y))
    ax.set_yticklabels(F.label, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, max(F.ci_hi) + 30)
    ax.set_xlabel("vendor terms per 1,000 words (exact Poisson 95% interval)", fontsize=8.5)
    ax.set_title("How often the vendor's words appear", loc="left", fontsize=10)
    G = T.groupby(["group"], sort=False).agg(terms=("vendor_term", "count"), used=("hits_total", lambda s: int((s > 0).sum())), hits=("hits_total", "sum")).reset_index()
    order = ["Target", "Baseline", "Access", "Agree", "Vision", "Case", "Not yes", "Relationship", "Supplement"]
    G["k"] = G.group.map({g: i for i, g in enumerate(order)})
    G = G.sort_values("k").reset_index(drop=True)
    for yy, r in G.iterrows():
        bx.barh(yy, r.terms, color="#e6e6e6", edgecolor=lc.MUTED, lw=0.5, hatch="..")
        bx.barh(yy, r.used, color=lc.C2, edgecolor="white")
        words = T[(T.group == r.group) & (T.hits_total > 0)].sort_values("hits_total", ascending=False)
        txt = ", ".join(f"{w.vendor_term} {w.hits_total}" for w in words.itertuples()) or "none used"
        bx.text(r.terms + 0.3, yy, lc.short(txt, 70), va="center", fontsize=7.6)
    bx.set_yticks(range(len(G)))
    bx.set_yticklabels([("buyer / buying (supplement)" if g == "Supplement" else g) for g in G.group], fontsize=8.5)
    bx.invert_yaxis()
    bx.set_xlim(0, 22)
    bx.set_xlabel("vendor terms in the lexicon group: dotted = all terms, filled = terms decision-makers ever used (uses after each term)", fontsize=8)
    bx.set_title("Which of the vendor's words ever appear, by gate", loc="left", fontsize=10)
    s = {m: v for m, v, _ in [(r.metric, r.value, r.note) for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", keep_default_na=False, dtype=str).itertuples()]}
    fig.suptitle(f"Decision-makers rarely speak the vendor's language: {s['lexicon_terms_ever_used']} of {s['dictionary_terms']} vendor terms ever appear in "
                 f"{int(F.answers.sum()):,} written answers", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM03 dictionary-based content analysis (Stone et al. 1966; Pennebaker et al. 2015) — method candidate · dictionary: "
              "01_instrument_reconstruction/asymmetry_lexicon.csv vendor terms + 'buyer', 'buying' · text: 05_open_ended/corpus.csv · unit: words and answers · "
              f"prompt echoes excluded ({s['echo_hits_excluded']} uses, e.g. 'account manager' asked about in Q24/Q25) · no respondent is given a level or function", y=-0.01)
    lc.save(fig, f"{OID}_vendor_vocabulary.svg")
    print(F.to_string()); print(used[["entry_id", "vendor_term"] + [f"hits_{f}" for f in FRAMES] + [f"echo_{f}" for f in FRAMES]].to_string())


if __name__ == "__main__":
    main()
