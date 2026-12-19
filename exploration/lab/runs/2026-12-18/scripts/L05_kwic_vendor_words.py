#!/usr/bin/env python3
"""L20261218-05 — Key word in context (KWIC concordance, new method candidate LM23): the vendor's words as decision-makers actually use
them in their own written answers (Q21–Q25), frame by frame — inversion of the vendor's vocabulary.

Question. Earlier runs counted the vendor's vocabulary in what decision-makers write and found it mostly absent (PT09, L20261213-05). A
count says whether a word appears, not what it means in the decision-maker's sentence. When a decision-maker does write a word from the
vendor's vocabulary — 'value', 'solution', 'partnership', 'account' — what is it attached to, and in which frame: what sets a vendor
apart (Q21), the best sales teams and relationships (Q22, Q24), or the worst (Q23, Q25)?

Method (new candidate LM23, exploration/lab/method_candidates.csv): key word in context (Luhn 1960; Sinclair 1991). Terms are fixed by
rule before any answer is read: every word of at least four letters (or an all-capital acronym in the source, here 'ROI') in the
'vendor_term' column of 01_instrument_reconstruction/asymmetry_lexicon.csv, minus a short stop list. A term is 'shared' when the same
word also appears in the lexicon's 'decision_maker_words' column (the instrument's own decision-maker wording), else 'vendor-only'.
Matching: exact lower-case token, or the token with a plural 's' / 'es'. Unit: an answer (Q21–Q25, non-answers excluded; 'please
specify' answers excluded because they have no frame). Counts are answers, never people, and never compared with survey shares (R08).
For each term: answers by frame (differentiator / best / worst), the five most frequent content-word collocates within four tokens
either side, and concordance lines (VERBATIM, left context, term, right context). Display rule (fixed before results): the eight
vendor-only and the four shared terms found in the most answers; per term up to three lines, the first answer in answer_id order in each
frame that has one.
Not a test: frames are written by partly the same people; no significance is claimed. Contexts are quoted VERBATIM; no respondent is
given a role level or stakeholder type; respid is not used.
Writes outputs/L20261218-05_terms.csv, _lines.csv, _kwic.svg, _summary.csv.
"""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261218-05"
FRAMES = ["differentiator", "best", "worst"]
STOP_TERMS = {"getting", "first", "past", "the", "of", "to", "in", "no", "set"}
STOP = set("""a an and are as at be been but by can do does don't for from has have he her his i if in into is it its just me more most my no not of on
or our out over so some such than that the their them then there they this those to too up us very was we were what when which who will with would you your
also about all any because being both each even get gets got had how know less like make many much never only other others own really same she should
still them these through time very well while""".split())
WIN = 4


def tokens(text):
    return [(m.group(0), m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z'’]*", text)]


def match(tok, term):
    t = tok.lower().replace("’", "'")
    return t == term or t == term + "s" or t == term + "es"


def main():
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv")
    vend = set()
    for v in lex.vendor_term:
        for ph in v.split(";"):
            for w in re.findall(r"[A-Za-z]+", ph):
                if w.isupper() and len(w) >= 2:
                    vend.add(w.lower())
                elif len(w) >= 4 and w.lower() not in STOP_TERMS:
                    vend.add(w.lower())
    dmw = {w.lower() for v in lex.decision_maker_words for w in re.findall(r"[A-Za-z]+", v)}
    terms = sorted(vend)
    C = lc.corpus()
    C = C[C.frame.isin(FRAMES) & (C.non_answer != "True")].sort_values("answer_id").reset_index(drop=True)
    base = C.frame.value_counts()
    rows, lines = [], []
    for term in terms:
        hits = {f: 0 for f in FRAMES}
        coll = Counter()
        first = {}
        for r in C.itertuples():
            tk = tokens(r.text)
            idx = [i for i, (w, _, _) in enumerate(tk) if match(w, term)]
            if not idx:
                continue
            hits[r.frame] += 1
            seen = set()
            for i in idx:
                for j in range(max(0, i - WIN), min(len(tk), i + WIN + 1)):
                    w = tk[j][0].lower().replace("’", "'")
                    if j != i and w not in STOP and len(w) > 2 and not match(w, term) and (j, w) not in seen:
                        seen.add((j, w))
                        coll[w] += 1
            if r.frame not in first:
                i = idx[0]
                s, e = tk[i][1], tk[i][2]
                first[r.frame] = (r.answer_id, r.item, r.text[:s], r.text[s:e], r.text[e:])
        tot = sum(hits.values())
        rows.append({"term": term, "kind": "shared" if term in dmw else "vendor-only", "answers": tot, **{f"answers_{f}": hits[f] for f in FRAMES},
                     **{f"per_100_{f}": round(100 * hits[f] / base[f], 2) for f in FRAMES},
                     "collocates_top5": "; ".join(f"{w} {k}" for w, k in sorted(coll.items(), key=lambda x: (-x[1], x[0]))[:5])})
        for f in FRAMES:
            if f in first:
                aid, item, left, kw, right = first[f]
                lines.append({"term": term, "frame": f, "answer_id": aid, "item": item, "left_VERBATIM": left, "keyword_VERBATIM": kw, "right_VERBATIM": right})
    T = pd.DataFrame(rows).sort_values(["answers", "term"], ascending=[False, True]).reset_index(drop=True)
    L = pd.DataFrame(lines)
    lc.write_csv(T, f"{OID}_terms.csv")
    lc.write_csv(L, f"{OID}_lines.csv")
    vo, sh = T[T.kind == "vendor-only"], T[T.kind == "shared"]
    show = pd.concat([vo.head(8), sh.head(4)])
    absent = T[T.answers == 0]

    def row(t):
        r = T.set_index("term").loc[t]
        return f"{t} {r.answers} (diff {r.answers_differentiator} / best {r.answers_best} / worst {r.answers_worst}; with: {r.collocates_top5})"

    lc.write_summary(OID, [
        ["answers_read", len(C), "; ".join(f"{f} {base[f]}" for f in FRAMES) + " (Q21–Q25, non-answers and 'please specify' excluded)"],
        ["terms", len(T), f"vendor-only {len(vo)}; shared with the instrument's decision-maker wording {len(sh)}"],
        ["terms_absent", len(absent), "; ".join(absent.term)],
        ["vendor_only_found", int((vo.answers > 0).sum()), f"of {len(vo)} vendor-only terms appear in at least one answer; in 10 or more: {int((vo.answers >= 10).sum())}"],
        ["vendor_only_answers", int(vo.answers.sum()), "term hits in answers (an answer with two terms counts twice)"],
        ["shared_answers", int(sh.answers.sum()), "term hits in answers"],
        ["top_vendor_only", "; ".join(row(t) for t in vo.head(8).term), "eight vendor-only terms in the most answers"],
        ["top_shared", "; ".join(row(t) for t in sh.head(4).term), "four shared terms in the most answers"],
        ["frame_lean", "; ".join(f"{r.term} {r.answers_best}/{r.answers_worst}" for r in show.itertuples()), "best / worst answers for the displayed terms"],
        ["displayed", "; ".join(show.term), "display rule fixed before results"],
    ])

    # ---- visual: concordance plate — one block per displayed term: header with counts by frame; up to three KWIC lines (VERBATIM)
    lc.setup_plot()
    blocks = []
    for t in show.term:
        ls = L[L.term == t]
        blocks.append((t, ls))
    height = sum(1.3 + 0.42 * max(1, len(ls)) for _, ls in blocks) + 1.2
    fig, ax = plt.subplots(figsize=(15.5, height * 0.62))
    ax.set_xlim(0, 100)
    ax.set_ylim(height, 0)
    ax.axis("off")
    y = 0.6
    mk = {"differentiator": "◆ Q21 differentiator", "best": "▲ best", "worst": "▼ worst"}
    for t, ls in blocks:
        r = T.set_index("term").loc[t]
        ax.text(0, y, f"{t.upper()}  [{r.kind}]", fontsize=10, fontweight="bold", va="center")
        ax.text(22, y, f"answers: differentiator {r.answers_differentiator} · best {r.answers_best} · worst {r.answers_worst}   ·   near it: {lc.short(r.collocates_top5, 78)}",
                fontsize=8, va="center", color=lc.MUTED)
        y += 0.55
        for q in ls.itertuples():
            left = q.left_VERBATIM.replace("\n", " ").strip()
            right = q.right_VERBATIM.replace("\n", " ").strip()
            left = ("…" + left[-62:]) if len(left) > 62 else left
            right = (right[:62] + "…") if len(right) > 62 else right
            ax.text(0, y, f"{mk[q.frame]} {q.answer_id}", fontsize=7.4, va="center", color=lc.MUTED)
            ax.text(56, y, left, fontsize=8, va="center", ha="right")
            ax.text(56.4, y, q.keyword_VERBATIM, fontsize=8, va="center", ha="left", fontweight="bold", color=lc.C1)
            ax.text(57.0 + 0.62 * len(q.keyword_VERBATIM), y, right, fontsize=8, va="center", ha="left")
            y += 0.42
        ax.plot([0, 100], [y + 0.12, y + 0.12], color=lc.GRID, lw=0.6)
        y += 0.75
    ax.set_title("The vendor's words in the decision-maker's sentence: key word in context, Q21–Q25 (VERBATIM)", loc="left", fontsize=11)
    lc.footer(fig, f"{OID} · KWIC concordance (Luhn 1960; Sinclair 1991; method candidate LM23) · terms fixed by rule from the asymmetry lexicon's vendor terms · "
                   "counts are answers, not people; never set against survey shares (R08) · ◆ Q21 what differentiates · ▲ best (Q22, Q24) · ▼ worst (Q23, Q25) · no test", y=0.0)
    lc.save(fig, f"{OID}_kwic.svg")
    print(T.head(25).to_string())


if __name__ == "__main__":
    main()
