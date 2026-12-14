#!/usr/bin/env python3
"""L20261213-05 — QL03 Keyness, turned on the instrument itself: which words do decision-makers use, in their own answers (Q21–Q25),
that the questionnaire never offered them — and which of the questionnaire's words do they never use back?

The questionnaire was written from the seller's side of the table (its items name what a vendor does: material, meetings, presentations,
case studies). Inverting it: the questionnaire's wording (VERBATIM stems and item labels of Q1–Q20, question_map.csv) is the reference
corpus, with the answer options offered for Q1–Q20 (gate_profile.csv option labels, each distinct text once); decision-makers' written answers to Q21–Q25 (05_open_ended/corpus.csv, answers only — non-answers and refusals removed) are the
study corpus.
Method: QL03 Keyness (method_register.csv), log-likelihood G² (Dunning 1993; Rayson & Garside 2000) with the log ratio effect size
(Hardie 2014). Engine combinations: QL03:Q21 … QL03:Q25 (valid.csv). Threshold stated before results: G² >= 15.13 (p < 0.0001, Rayson
et al. 2004) and a combined frequency of at least 10. Tokens: lower-case alphabetic words of 3+ letters; a fixed stop-word list (below);
no stemming; vendor names in the answers are kept (D5-4) but are not instrument words by construction and are listed separately.
Rules: R08 — written answers only; no survey share is used and no respondent is joined to a structured answer. The comparison is
of wording, not of results: the questionnaire's text is not an answer.
Writes outputs/L20261213-05_keyness.csv, _keyness.svg, _summary.csv.
"""
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261213-05"
STOP = set("""the and for that with this they are was were have has had not but you your our their them there what which who whom when where why how all
any can could would should will just than then too very more most much many some such into from about over also been being its it's i'm
we've they're don't didn't doesn't isn't aren't can't won't i've you're one two three other others what's out who's each own same only few
these those both did does doing done get got make made his her him she he my me us we it is be as at by an or if so no on in to of a
i do up off way well yes etc per via please specify""".split())  # last two: the formula 'please specify', not content
G2_MIN, F_MIN = 15.13, 10


def toks(t):
    return [w for w in re.findall(r"[a-z][a-z']+", t.lower()) if len(w) >= 3 and w not in STOP]


def g2(a, b, c, d):
    """a = freq in study, b = freq in reference, c = study size, d = reference size (Rayson & Garside 2000)."""
    e1 = c * (a + b) / (c + d)
    e2 = d * (a + b) / (c + d)
    s = 0.0
    if a:
        s += a * math.log(a / e1)
    if b:
        s += b * math.log(b / e2)
    return 2 * s


def main():
    corp = lc.rd("05_open_ended/corpus.csv")
    ans = corp[corp["item"].isin(["Q21", "Q22", "Q23", "Q24", "Q25"]) & (corp.non_answer == "False") & (corp.refusal == "False")]
    qm = lc.question_map()
    qm = qm[qm.item_id.str.match(r"^Q([1-9]|1[0-9]|20)(_|$)") & ~qm.item_id.str.contains("Other|_text", regex=True)]
    gp = lc.gate_profile()
    opts = gp[(gp.cohort == lc.ALL) & gp["item"].str.match(r"^Q([1-9]|1[0-9]|20)(_|$)")].option_label.tolist()
    instr_txt = list(dict.fromkeys([s for s in qm.stem.tolist() + qm.item_label.tolist() + opts if s]))
    study = Counter(w for t in ans.text for w in toks(t))
    ref = Counter(w for t in instr_txt for w in toks(t))
    c, d = sum(study.values()), sum(ref.values())
    rows = []
    for w in sorted(set(study) | set(ref)):
        a, b = study.get(w, 0), ref.get(w, 0)
        if a + b < F_MIN:
            continue
        lr = math.log2(((a + 0.5) / c) / ((b + 0.5) / d))
        rows.append({"word": w, "answers_freq": a, "instrument_freq": b, "answers_per_10k": round(a / c * 1e4, 2), "instrument_per_10k": round(b / d * 1e4, 2),
                     "g2": round(g2(a, b, c, d), 3), "log_ratio": round(lr, 3), "side": "answers" if a / c > b / d else "instrument",
                     "key": bool(g2(a, b, c, d) >= G2_MIN), "absent_from_instrument": b == 0, "absent_from_answers": a == 0})
    K = pd.DataFrame(rows).sort_values(["key", "g2"], ascending=[False, False]).reset_index(drop=True)
    lc.write_csv(K, f"{OID}_keyness.csv")
    ka = K[K.key & (K.side == "answers")].sort_values("g2", ascending=False)
    ki = K[K.key & (K.side == "instrument")].sort_values("g2", ascending=False)
    shared = K[(K.answers_freq > 0) & (K.instrument_freq > 0)]
    instr_words = [w for w, n in ref.items() if n >= 3]
    never = sorted(w for w in instr_words if study.get(w, 0) == 0)
    lc.write_summary(OID, [
        ["answers", len(ans), "Q21–Q25 written answers (non-answers and refusals removed)"],
        ["tokens", f"answers {c}; instrument {d}", "content words of 3+ letters after the stop list"],
        ["words_tested", len(K), f"combined frequency >= {F_MIN}"],
        ["key_answers", len(ka), "; ".join(f"{r.word} ({r.answers_freq} vs {r.instrument_freq})" for r in ka.head(15).itertuples())],
        ["key_instrument", len(ki), "; ".join(f"{r.word} ({r.answers_freq} vs {r.instrument_freq})" for r in ki.head(15).itertuples())],
        ["key_answers_absent_from_instrument", int(ka.absent_from_instrument.sum()), "; ".join(ka[ka.absent_from_instrument].word.head(20))],
        ["instrument_words_never_used_back", f"{len(never)} of {len(instr_words)}", "instrument content words used 3+ times in the questionnaire that no answer uses: " + "; ".join(never[:30])],
        ["shared_words", len(shared), "tested words used on both sides"],
        ["top_answers_by_log_ratio", "; ".join(f"{r.word} {r.log_ratio:+.2f}" for r in ka.sort_values("log_ratio", ascending=False).head(8).itertuples()), "log2 ratio of relative frequencies"],
        ["top_instrument_by_log_ratio", "; ".join(f"{r.word} {r.log_ratio:+.2f}" for r in ki.sort_values("log_ratio").head(8).itertuples()), ""],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 8.5))
    for ax, sub, col, ttl in [(axes[0], ki.head(20), lc.C2, "Key in the questionnaire's wording (asked)"), (axes[1], ka.head(20), lc.C1, "Key in decision-makers' answers (answered)")]:
        sub = sub.iloc[::-1]
        y = np.arange(len(sub))
        ax.barh(y, sub.g2, color=col, edgecolor=lc.INK, lw=0.5, hatch="//" if ax is axes[0] else None)
        for yi, r in zip(y, sub.itertuples()):
            ax.text(r.g2, yi, f"  {r.instrument_freq} asked · {r.answers_freq} answered", va="center", fontsize=7.2, color=lc.INK)
        ax.set_yticks(y)
        ax.set_yticklabels(sub.word, fontsize=8.5)
        ax.set_xlabel("log-likelihood G² (keyness)")
        ax.set_title(ttl, loc="left", fontsize=9.5)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_xlim(0, float(max(sub.g2.max(), 1)) * 1.6)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    fig.suptitle(f"Asked vs answered: the questionnaire's words against decision-makers' own ({s['answers']} answers to Q21–Q25) — {s['key_answers']} words key in the "
                 f"answers, {s['key_instrument']} in the questionnaire; {s['instrument_words_never_used_back']} questionnaire words never used back", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · QL03 keyness, log-likelihood G² (Dunning 1993; Rayson & Garside 2000), threshold G² >= {G2_MIN} and frequency >= {F_MIN} · reference = "
              "VERBATIM stems, item labels and answer options of Q1–Q20 · written answers only, never joined to survey shares (R08) · top 20 each side · "
              f"data: outputs/{OID}_keyness.csv")
    lc.save(fig, f"{OID}_keyness.svg")


if __name__ == "__main__":
    main()
