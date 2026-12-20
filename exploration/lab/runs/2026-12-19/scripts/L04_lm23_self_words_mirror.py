#!/usr/bin/env python3
"""L20261219-04 — Key word in context (method candidate LM23, unchanged from L20261218-05): the decision-maker's words for themselves
('we', 'our', 'my', 'me') beside the vendor's words for them ('customer', 'client', 'buyer', 'prospect', 'user') in the written answers
(Q21–Q25) — the mirror of yesterday's reading.

Question (lead of 2026-12-18, PT66). Yesterday: when decision-makers write the vendor's word 'customer' it most often means the vendor's
customer service, not themselves. Mirrored: when they write about themselves, in their own words, what do they attach to themselves —
what do they call 'ours' — and what does the vendor's word for them attach to? Which side of the table does each set of words sit on?

Method: KWIC (Luhn 1960; Sinclair 1991), LM23 unchanged. Terms fixed before any answer was read:
    self, plural    we, our, ours, us
    self, singular  i, my, mine, me
    vendor's word for them   customer, client, buyer, prospect, user (with plural 's'; 'account' left out: in decision-makers' answers it
                             names the vendor's role, 'account manager', L20261218-05)
Matching: exact lower-case token (plural 's' / 'es' for the vendor's words). Unit: an answer (Q21–Q25; non-answers and 'please specify'
excluded). For 'our' and 'my': the next content word (what decision-makers call theirs) counted by answer. For the vendor's words: content
collocates within four tokens. Concordance lines (VERBATIM): up to two per term class and frame, the first answers in answer_id order.
Not a test; counts are answers, not people; never set against survey shares (R08). respid is not used; no respondent attribute.
Writes outputs/L20261219-04_terms.csv, _owned.csv, _lines.csv, _mirror.svg, _summary.csv.
"""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261219-04"
FRAMES = ["differentiator", "best", "worst"]
CLASSES = {"self, plural": ["we", "our", "ours", "us"], "self, singular": ["i", "my", "mine", "me"],
           "vendor's word for them": ["customer", "client", "buyer", "prospect", "user"]}
POSS = {"our", "my"}
STOP = set("""a an and are as at be been but by can do does don't for from has have he her his i if in into is it its just me more most my no not of on
or our out over so some such than that the their them then there they this those to too up us very was we were what when which who will with would you your
also about all any because being both each even get gets got had how know less like make many much never only other others own really same she should
still them these through time very well while""".split())
WIN = 4


def tokens(text):
    return [(m.group(0), m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z'’]*", text)]


def norm(w):
    return w.lower().replace("’", "'")


def is_term(w, cls):
    t = norm(w)
    if cls == "vendor's word for them":
        return any(t == x or t == x + "s" or t == x + "es" for x in CLASSES[cls])
    return t in CLASSES[cls]


def main():
    C = lc.corpus()
    C = C[C.frame.isin(FRAMES) & (C.non_answer != "True")].sort_values("answer_id").reset_index(drop=True)
    base = C.frame.value_counts()
    hits = {c: {f: 0 for f in FRAMES} for c in CLASSES}
    coll = {c: Counter() for c in CLASSES}
    owned = {f: Counter() for f in FRAMES}
    lines = []
    seen_lines = Counter()
    for r in C.itertuples():
        tk = tokens(r.text)
        for cls in CLASSES:
            idx = [i for i, (w, _, _) in enumerate(tk) if is_term(w, cls)]
            if not idx:
                continue
            hits[cls][r.frame] += 1
            got = set()
            for i in idx:
                for j in range(max(0, i - WIN), min(len(tk), i + WIN + 1)):
                    w = norm(tk[j][0])
                    if j != i and w not in STOP and len(w) > 2 and not is_term(w, cls) and w not in got:
                        got.add(w)
                        coll[cls][w] += 1
            if seen_lines[(cls, r.frame)] < 2:
                i = idx[0]
                s, e = tk[i][1], tk[i][2]
                lines.append({"term_class": cls, "frame": r.frame, "answer_id": r.answer_id, "item": r.item, "left_VERBATIM": r.text[:s],
                              "keyword_VERBATIM": r.text[s:e], "right_VERBATIM": r.text[e:]})
                seen_lines[(cls, r.frame)] += 1
        got = set()
        for i, (w, _, _) in enumerate(tk):
            if norm(w) in POSS:
                for j in range(i + 1, min(len(tk), i + 3)):
                    x = norm(tk[j][0])
                    if x not in STOP and len(x) > 2:
                        if x not in got:
                            owned[r.frame][x] += 1
                            got.add(x)
                        break
    T = pd.DataFrame([{"term_class": c, "terms": "; ".join(CLASSES[c]), "answers": sum(hits[c].values()), **{f"answers_{f}": hits[c][f] for f in FRAMES},
                       **{f"per_100_{f}": round(100 * hits[c][f] / base[f], 2) for f in FRAMES},
                       "collocates_top8": "; ".join(f"{w} {k}" for w, k in sorted(coll[c].items(), key=lambda x: (-x[1], x[0]))[:8])} for c in CLASSES])
    words = sorted(set().union(*[set(owned[f]) for f in FRAMES]))
    O = pd.DataFrame([{"word_after_our_my": w, **{f"answers_{f}": owned[f][w] for f in FRAMES}, "answers": sum(owned[f][w] for f in FRAMES)} for w in words])
    O = O.sort_values(["answers", "word_after_our_my"], ascending=[False, True]).reset_index(drop=True)
    L = pd.DataFrame(lines)
    lc.write_csv(T, f"{OID}_terms.csv")
    lc.write_csv(O, f"{OID}_owned.csv")
    lc.write_csv(L, f"{OID}_lines.csv")
    Ti = T.set_index("term_class")

    def cl(c):
        r = Ti.loc[c]
        return (f"{r.answers} answers (per 100: diff {r.per_100_differentiator} / best {r.per_100_best} / worst {r.per_100_worst}); with: {r.collocates_top8}")

    top_owned = O.head(10)
    lc.write_summary(OID, [
        ["answers_read", len(C), "; ".join(f"{f} {base[f]}" for f in FRAMES) + " (Q21–Q25, non-answers and 'please specify' excluded)"],
        ["self_plural", int(Ti.loc["self, plural", "answers"]), cl("self, plural")],
        ["self_singular", int(Ti.loc["self, singular", "answers"]), cl("self, singular")],
        ["vendor_word", int(Ti.loc["vendor's word for them", "answers"]), cl("vendor's word for them")],
        ["owned_top10", "; ".join(f"{r.word_after_our_my} {r.answers} (d {r.answers_differentiator}/b {r.answers_best}/w {r.answers_worst})" for r in top_owned.itertuples()),
         "words decision-makers put after 'our' or 'my' (answers)"],
        ["owned_words", len(O), "different words after 'our' or 'my'"],
        ["ratio_self_to_vendor_word", round(float(Ti.loc["self, plural", "answers"] + Ti.loc["self, singular", "answers"]) / max(1, int(Ti.loc["vendor's word for them", "answers"])), 2),
         "answers naming themselves in their own words per answer using a vendor's word for them (answers can hold both)"],
    ])

    # ---- visual: left — what decision-makers call theirs (word after our/my), by frame with hatching; right — the vendor's word for them,
    #      its collocates; below — two concordance lines per class (VERBATIM)
    lc.setup_plot()
    fig = plt.figure(figsize=(15, 10.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1], hspace=0.32, wspace=0.35)
    a1, a2, a3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])
    sty = {"differentiator": (lc.C3, "///"), "best": (lc.C1, ""), "worst": (lc.C2, "xx")}
    top = O.head(14).iloc[::-1]
    left = [0] * len(top)
    for f in FRAMES:
        v = top[f"answers_{f}"].tolist()
        a1.barh(range(len(top)), v, left=left, color=sty[f][0], hatch=sty[f][1], edgecolor=lc.INK, lw=0.4, label=f)
        left = [x + y for x, y in zip(left, v)]
    for i, r in enumerate(top.itertuples()):
        a1.text(r.answers + 0.4, i, str(r.answers), va="center", fontsize=7.6)
    a1.set_yticks(range(len(top)))
    a1.set_yticklabels([f"our / my {w}" for w in top.word_after_our_my], fontsize=8.4)
    a1.set_xlabel("Answers (Q21–Q25)")
    a1.set_title("What decision-makers call theirs:\nthe word after 'our' or 'my'", loc="left", fontsize=10)
    a1.legend(fontsize=7.6, frameon=False, loc="lower right", title="frame", title_fontsize=7.6)
    vc = [x.rsplit(" ", 1) for x in Ti.loc["vendor's word for them", "collocates_top8"].split("; ") if x]
    vc = vc[::-1]
    a2.barh(range(len(vc)), [int(k) for _, k in vc], color="white", edgecolor=lc.C4, hatch="..", lw=1)
    for i, (w, k) in enumerate(vc):
        a2.text(int(k) + 0.3, i, k, va="center", fontsize=7.6)
    a2.set_yticks(range(len(vc)))
    a2.set_yticklabels(vc and [w for w, _ in vc], fontsize=8.4)
    r = Ti.loc["vendor's word for them"]
    a2.set_xlabel("Answers with the word within four words")
    a2.set_title(f"The vendor's word for them (customer, client, buyer,\nprospect, user): {r.answers} answers — what it stands beside", loc="left", fontsize=10)
    a3.axis("off")
    a3.set_xlim(0, 100)
    y = 0.95
    mk = {"differentiator": "◆ diff", "best": "▲ best", "worst": "▼ worst"}
    for cls in CLASSES:
        a3.text(0, y, cls.upper(), fontsize=8.6, fontweight="bold", transform=a3.transAxes)
        y -= 0.075
        for q in L[L.term_class == cls].head(4).itertuples():
            lt = q.left_VERBATIM.replace("\n", " ").strip()
            rt = q.right_VERBATIM.replace("\n", " ").strip()
            lt = ("…" + lt[-58:]) if len(lt) > 58 else lt
            rt = (rt[:66] + "…") if len(rt) > 66 else rt
            a3.text(0.0, y, f"{mk[q.frame]} {q.answer_id}", fontsize=7.2, color=lc.MUTED, transform=a3.transAxes)
            a3.text(0.52, y, lt, fontsize=7.8, ha="right", transform=a3.transAxes)
            a3.text(0.525, y, f"{q.keyword_VERBATIM}  {rt}", fontsize=7.8, ha="left", transform=a3.transAxes)
            y -= 0.062
        y -= 0.03
    fig.suptitle("Mirror of the vendor's vocabulary: the decision-maker's words for themselves beside the vendor's word for them (Q21–Q25, VERBATIM)",
                 x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · KWIC concordance (Luhn 1960; Sinclair 1991; method candidate LM23, unchanged) · terms fixed before reading · counts are answers, not people; "
                   "never set against survey shares (R08) · frames by hatching and labels, not colour alone · no test", y=0.035)
    lc.save(fig, f"{OID}_mirror.svg")
    print(T.to_string())
    print(O.head(25).to_string())


if __name__ == "__main__":
    main()
