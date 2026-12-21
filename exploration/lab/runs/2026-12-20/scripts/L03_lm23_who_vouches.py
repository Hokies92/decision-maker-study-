#!/usr/bin/env python3
"""L20261220-03 — Key word in context (method candidate LM23, unchanged from L20261219-04): who vouches for a vendor in what decision-makers
write? The vendor's door-opener words (referral, introduction, recommendation; lexicon L07 'warm intro; referral') beside the words of
standing that decision-makers might use instead (trust; reputation; peers and references), in Q21–Q25 and in the 'please specify' answers
to Q7 (reasons for taking an appointment).

Question (lead of 2026-12-19, PT69 inverted). On Q7 a trusted colleague's referral is a minority reason for taking an appointment in every
kind of decision-maker (L20261219-02). The vendor's view: warm introductions open doors. When decision-makers write in their own words
about what sets a vendor apart and about their best and worst relationships, does anyone else — a referrer, a peer, a reference — appear at
all? Or is the vendor's standing something the vendor earns directly, in words like trust and reputation?

Method: KWIC (Luhn 1960; Sinclair 1991), LM23 unchanged. Term classes fixed before any answer was read:
    referral (someone sent them)   refer, referral, referred, recommend, recommended, recommendation, introduce, introduced, introduction
    peers and references           peer, colleague, reference, network ('word of mouth' as a phrase)
    reputation                     reputation, reputable, reputed
    trust                          trust, trusted, trustworthy, trusting
Matching: exact lower-case token, with plural 's' (and 'trusts'). Unit: an answer (Q21–Q25, non-answers excluded; frames differentiator /
best / worst as in Phase 5), plus Q7_Other read separately (four answers). Content collocates within four tokens; concordance lines
(VERBATIM): up to two per class and frame, the first answers in answer_id order. Not a test; counts are answers, not people; never set
against survey shares (R08). respid is not used; no respondent attribute.
Sense of each hit (added after reading the concordance, stated, INFERRED): every answer that matched a door-opener class (referral; peers and
references) is listed in _hits.csv with an authored reading of whether a third party vouches for the vendor in it (SENSE below). The term
classes, frames and counts were not changed; the reading is reported beside them, never in place of them.
Writes outputs/L20261220-03_terms.csv, _lines.csv, _hits.csv, _q7_other.csv, _vouch.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L03_lm23_who_vouches.py
"""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261220-03"
FRAMES = ["differentiator", "best", "worst"]
CLASSES = {"referral (someone sent them)": ["refer", "referral", "referred", "recommend", "recommended", "recommendation", "introduce", "introduced", "introduction"],
           "peers and references": ["peer", "colleague", "reference", "network"],
           "reputation": ["reputation", "reputable", "reputed"],
           "trust": ["trust", "trusted", "trustworthy", "trusting", "trusts"]}
VENDOR_CLASSES = ["referral (someone sent them)", "peers and references"]
STOP = set("""a an and are as at be been but by can do does don't for from has have he her his i if in into is it its just me more most my no not of on
or our out over so some such than that the their them then there they this those to too up us very was we were what when which who will with would you your
also about all any because being both each even get gets got had how know less like make many much never only other others own really same she should
still them these through time very well while""".split())
WIN = 4
# authored after reading the concordance (INFERRED): does a third party vouch for the vendor in this answer?
SENSE = {"Q21-R106": ("yes", "success within the peer group"), "Q21-R121": ("yes", "customer references"), "Q21-R223": ("yes", "product references"),
         "Q21-R226": ("yes", "customer references"), "Q21-R248": ("yes", "use of products by competitors and peers"),
         "Q21-R188": ("no", "'colleague development': the vendor's own staff"), "Q21-R259": ("no", "the vendor's own recommendation to the customer"),
         "Q22-R022": ("no", "part of a company name"), "Q22-R178": ("no", "part of a company name"),
         "Q24-R174": ("no", "the contact is a long-time friend and colleague: a personal tie, not a referral"),
         "Q25-R204": ("no", "a remark about the survey"), "Q24-R204": ("no", "a remark about the survey")}


def tokens(text):
    return [(m.group(0), m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z'’]*", text)]


def norm(w):
    return w.lower().replace("’", "'")


def is_term(w, cls):
    t = norm(w)
    return any(t == x or t == x + "s" for x in CLASSES[cls])


def phrase_wom(text):
    return re.search(r"word[\s-]+of[\s-]+mouth", text, flags=re.I)


def main():
    Call = lc.corpus()
    C = Call[Call.frame.isin(FRAMES) & (Call.non_answer != "True")].sort_values("answer_id").reset_index(drop=True)
    base = C.frame.value_counts()
    hits = {c: {f: 0 for f in FRAMES} for c in CLASSES}
    terms = {c: Counter() for c in CLASSES}
    coll = {c: Counter() for c in CLASSES}
    any_vouch = {f: 0 for f in FRAMES}
    lines, seen, allhits = [], Counter(), []
    for r in C.itertuples():
        tk = tokens(r.text)
        vouched = False
        for cls in CLASSES:
            idx = [i for i, (w, _, _) in enumerate(tk) if is_term(w, cls)]
            m = phrase_wom(r.text) if cls == "peers and references" else None
            if not idx and not m:
                continue
            hits[cls][r.frame] += 1
            if cls in VENDOR_CLASSES:
                vouched = True
                sense = SENSE.get(r.answer_id, ("unread", ""))
                allhits.append({"answer_id": r.answer_id, "item": r.item, "frame": r.frame, "term_class": cls, "text_VERBATIM": r.text,
                                "third_party_vouches_INFERRED": sense[0], "reading_INFERRED": sense[1]})
            for i in idx:
                terms[cls][norm(tk[i][0])] += 1
            if m:
                terms[cls]["word of mouth"] += 1
            got = set()
            for i in idx:
                for j in range(max(0, i - WIN), min(len(tk), i + WIN + 1)):
                    w = norm(tk[j][0])
                    if j != i and w not in STOP and len(w) > 2 and not is_term(w, cls) and w not in got:
                        got.add(w)
                        coll[cls][w] += 1
            if seen[(cls, r.frame)] < 2:
                if idx:
                    s, e = tk[idx[0]][1], tk[idx[0]][2]
                else:
                    s, e = m.start(), m.end()
                lines.append({"term_class": cls, "frame": r.frame, "answer_id": r.answer_id, "item": r.item, "left_VERBATIM": r.text[:s],
                              "keyword_VERBATIM": r.text[s:e], "right_VERBATIM": r.text[e:]})
                seen[(cls, r.frame)] += 1
        if vouched:
            any_vouch[r.frame] += 1
    T = pd.DataFrame([{"term_class": c, "terms": "; ".join(CLASSES[c]) + ("; word of mouth" if c == "peers and references" else ""), "answers": sum(hits[c].values()),
                       **{f"answers_{f}": hits[c][f] for f in FRAMES}, **{f"per_100_{f}": round(100 * hits[c][f] / base[f], 2) for f in FRAMES},
                       "term_counts": "; ".join(f"{w} {k}" for w, k in sorted(terms[c].items(), key=lambda x: (-x[1], x[0]))),
                       "collocates_top8": "; ".join(f"{w} {k}" for w, k in sorted(coll[c].items(), key=lambda x: (-x[1], x[0]))[:8])} for c in CLASSES])
    L = pd.DataFrame(lines)
    Q7 = Call[(Call["item"] == "Q7_Other")].sort_values("answer_id")[["answer_id", "item", "text", "non_answer"]].rename(columns={"text": "text_VERBATIM"})
    lc.write_csv(T, f"{OID}_terms.csv")
    lc.write_csv(L, f"{OID}_lines.csv")
    lc.write_csv(Q7, f"{OID}_q7_other.csv")
    Hh = pd.DataFrame(allhits)
    lc.write_csv(Hh, f"{OID}_hits.csv")
    yes = Hh[Hh.third_party_vouches_INFERRED == "yes"].drop_duplicates("answer_id")
    Ti = T.set_index("term_class")
    q7_hits = sum(1 for t in Q7.text_VERBATIM if any(is_term(w, c) for c in VENDOR_CLASSES for w, _, _ in tokens(t)) or phrase_wom(t))

    def cl(c):
        r = Ti.loc[c]
        return f"{r.answers} answers (per 100: diff {r.per_100_differentiator} / best {r.per_100_best} / worst {r.per_100_worst}); terms: {r.term_counts or 'none'}; with: {r.collocates_top8 or 'none'}"

    vendor_ans = sum(any_vouch.values())
    own = int(Ti.loc["trust", "answers"] + Ti.loc["reputation", "answers"])
    lc.write_summary(OID, [
        ["answers_read", len(C), "; ".join(f"{f} {base[f]}" for f in FRAMES) + " (Q21–Q25, non-answers excluded)"],
        ["referral", int(Ti.loc["referral (someone sent them)", "answers"]), cl("referral (someone sent them)")],
        ["peers_references", int(Ti.loc["peers and references", "answers"]), cl("peers and references")],
        ["reputation", int(Ti.loc["reputation", "answers"]), cl("reputation")],
        ["trust", int(Ti.loc["trust", "answers"]), cl("trust")],
        ["someone_else_vouches", vendor_ans, "answers naming a referral, recommendation, introduction, peer, colleague, reference, network or word of mouth; per 100: "
         + " / ".join(f"{f[:4]} {100 * any_vouch[f] / base[f]:.2f}" for f in FRAMES)],
        ["third_party_vouches_INFERRED", len(yes), "of the door-opener hits, answers in which a third party vouches for the vendor (reading authored after the concordance): "
         + "; ".join(f"{f} {int((yes.frame == f).sum())}" for f in FRAMES) + "; " + "; ".join(f"{r.answer_id} {SENSE[r.answer_id][1]}" for r in yes.itertuples())],
        ["door_opener_words", int(sum(1 for c in ("refer", "referral", "referred", "introduce", "introduced", "introduction") for _ in [0] if terms["referral (someone sent them)"][c] or terms["referral (someone sent them)"][c + "s"])),
         "of the six referral and introduction words (refer, referral, referred, introduce, introduced, introduction), how many appear at all in 1,403 answers"],
        ["standing_words_per_vouch_word", round(own / max(1, vendor_ans), 2), "answers with trust or reputation words (classes counted separately; an answer can hold both) per answer in which someone else vouches"],
        ["q7_other", len(Q7), f"'please specify' answers to Q7 (reasons for taking an appointment); naming a referral or peer: {q7_hits}"],
    ])

    # ---- visual: left — answers per 100 by class and frame (hatching by frame); right — concordance lines (VERBATIM)
    lc.setup_plot()
    fig = plt.figure(figsize=(15, 10.5))
    gs = fig.add_gridspec(2, 1, height_ratios=[1, 1.25], hspace=0.28)
    a1, a3 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    sty = {"differentiator": (lc.C3, "///"), "best": (lc.C1, ""), "worst": (lc.C2, "xx")}
    cls = list(CLASSES)
    w = 0.26
    for k, f in enumerate(FRAMES):
        v = [Ti.loc[c, f"per_100_{f}"] for c in cls]
        a1.barh([i + (k - 1) * w for i in range(len(cls))], v, height=w, color=sty[f][0], hatch=sty[f][1], edgecolor=lc.INK, lw=0.4, label=f)
        for i, x in enumerate(v):
            a1.text(x + 0.15, i + (k - 1) * w, f"{x:.1f}  ({Ti.loc[cls[i], f'answers_{f}']})", va="center", fontsize=7.4)
    a1.set_yticks(range(len(cls)))
    a1.set_yticklabels([("◆ vendor's door-opener: " if c in VENDOR_CLASSES else "● standing: ") + c for c in cls], fontsize=8.6)
    a1.set_ylim(len(cls) - 0.5, -0.5)
    a1.set_xlabel("Answers per 100 answers in the frame (answers in brackets)")
    a1.legend(fontsize=7.8, frameon=True, framealpha=0.95, loc="center right", title="frame", title_fontsize=7.8)
    a1.set_title("Who vouches for a vendor in decision-makers' own words: someone else (referral, peers) or the vendor's own standing (trust, reputation)?",
                 loc="left", fontsize=10)
    a3.axis("off")
    y = 0.97
    mk = {"differentiator": "◆ diff", "best": "▲ best", "worst": "▼ worst"}
    for c in cls:
        a3.text(0, y, c.upper(), fontsize=8.4, fontweight="bold", transform=a3.transAxes)
        y -= 0.052
        sub = L[L.term_class == c].head(4) if len(L) else L
        if not len(sub):
            a3.text(0.02, y, "(no answer)", fontsize=7.8, color=lc.MUTED, transform=a3.transAxes)
            y -= 0.05
        for q in sub.itertuples():
            lt = q.left_VERBATIM.replace("\n", " ").strip()
            rt = q.right_VERBATIM.replace("\n", " ").strip()
            lt = ("…" + lt[-58:]) if len(lt) > 58 else lt
            rt = (rt[:66] + "…") if len(rt) > 66 else rt
            a3.text(0.0, y, f"{mk[q.frame]} {q.answer_id}" + (f" · third party: {SENSE.get(q.answer_id, (chr(8212),))[0]}" if c in VENDOR_CLASSES else ""), fontsize=7.2, color=lc.MUTED, transform=a3.transAxes)
            a3.text(0.52, y, lt, fontsize=7.8, ha="right", transform=a3.transAxes)
            a3.text(0.525, y, f"{q.keyword_VERBATIM}  {rt}", fontsize=7.8, ha="left", transform=a3.transAxes)
            y -= 0.045
        y -= 0.02
    fig.suptitle("The vendor's door-opener (lexicon L07: warm intro; referral) beside decision-makers' own words of standing (Q21–Q25, VERBATIM; 'third party' = reading authored after the concordance, INFERRED)",
                 x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · KWIC concordance (Luhn 1960; Sinclair 1991; method candidate LM23, unchanged) · term classes fixed before reading · counts are answers, not people; "
                   "never set against survey shares (R08) · frames by hatching and labels, classes by symbol, not colour alone · no test", y=0.035)
    lc.save(fig, f"{OID}_vouch.svg")
    print(T.to_string())
    print(Q7.to_string())


if __name__ == "__main__":
    main()
