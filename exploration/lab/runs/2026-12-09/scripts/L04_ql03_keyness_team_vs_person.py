#!/usr/bin/env python3
"""L20261209-04 — QL03 keyness of best vs worst accounts, rotated between two levels of the vendor: the company's sales team
(Q22 most vs Q23 least effective) and the one person who carries the relationship (Q24 best vs Q25 worst point of contact).

Question: Phase 5 and earlier runs read best against worst with Q22 + Q24 pooled against Q23 + Q25. A vendor reads its reputation at
two levels — the sales organisation it manages and the account manager it assigns. Which words mark the best and the worst at each
level, and which hold at both?
Combinations (valid.csv, status valid): QL03:Q22, QL03:Q23, QL03:Q24, QL03:Q25.
Operation: mirror (best ↔ worst) and rotation (the same mirror at the team level and at the person level). Line of demarcation: the
vendor organisation vs the person who represents it.
Method: Dunning (1993) log-likelihood G2 per word, with Hardie's (2014) log ratio as the effect size. A word is key if G2 >= 15.13
(p < 0.0001; Rayson, Berridge & Francis 2004) and it occurs at least 5 times in the two corpora of its comparison; 'indicative' if
G2 >= 6.63 (p < 0.01). Classes: a word MARKED (key or indicative) on the same side at both levels HOLDS; marked at one level only is
LEVEL-SPECIFIC (team only / person only); marked on opposite sides FLIPS. Change made after the first count (stated in the report):
the classes were first drawn on key words only, and only one word ('good', team level) was key — each level's corpus is 530–800 word
tokens — so the classes are drawn on marked words; that makes this reading exploratory, and no word below the key tier is called key.
Text: 05_open_ended/corpus.csv, non-answers and refusals dropped, answers coded non-answer, unintelligible or off topic in Phase 5
dropped; tokeniser, stop list, vendor-name removal and removal of the questions' own words carried unchanged from L20261204-06
(commit 0e57b12). Written answers carry no role level or stakeholder type and none is assigned.
Writes outputs/L20261209-04_keyness.csv, outputs/L20261209-04_classes.csv, outputs/L20261209-04_keyness.svg, outputs/L20261209-04_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L04_ql03_keyness_team_vs_person.py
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

OID = "L20261209-04"
TOKEN = re.compile(r"[a-z][a-z'&\-]+")
G2_MIN = 15.13
G2_IND = 6.63
MIN_COUNT = 5
LEVELS = {"team": ("Q22", "Q23", "sales team: most (Q22) vs least (Q23) effective"), "person": ("Q24", "Q25", "point of contact: best (Q24) vs worst (Q25) relationship")}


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
    return math.log2(((a or 0.5) / na) / ((b or 0.5) / nb))


def tier(gg):
    return "key" if gg >= G2_MIN else ("indicative" if gg >= G2_IND else "")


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
    prompt -= {"product"}
    sw = sw | prompt

    def toks(t):
        t = re.sub(r"product specialists?", " ", t.lower())
        for p in pats:
            t = p.sub(" ", t)
        return [w.strip("'-") for w in TOKEN.findall(t) if w.strip("'-") not in sw and len(w.strip("'-")) > 1]

    c["tokens"] = c.text.map(toks)
    cnt = {q: Counter(w for t in c[c["item"] == q].tokens for w in t) for q in ["Q22", "Q23", "Q24", "Q25"]}
    size = {q: sum(v.values()) for q, v in cnt.items()}
    answers = {q: int((c["item"] == q).sum()) for q in cnt}
    rows = []
    for lev, (b, w_, lab) in LEVELS.items():
        nb, nw = size[b], size[w_]
        for w in sorted(set(cnt[b]) | set(cnt[w_])):
            x, y = cnt[b].get(w, 0), cnt[w_].get(w, 0)
            if x + y < MIN_COUNT:
                continue
            gg = g2(x, y, nb, nw)
            rows.append({"level": lev, "comparison": lab, "word": w, "count_best": x, "count_worst": y,
                         "per_1000_best": round(1000 * x / nb, 2), "per_1000_worst": round(1000 * y / nw, 2), "g2": round(gg, 3),
                         "log_ratio_best_over_worst": round(log_ratio(x, y, nb, nw), 3), "leans": "best" if x / nb > y / nw else "worst", "tier": tier(gg)})
    K = pd.DataFrame(rows).sort_values(["level", "g2", "word"], ascending=[True, False, True], kind="stable")
    lc.write_csv(K, f"{OID}_keyness.csv")

    T = K[K.level == "team"].set_index("word")
    Pn = K[K.level == "person"].set_index("word")
    cls = []
    for w in sorted(set(K[K.tier != ""].word)):
        t = T.loc[w] if w in T.index else None
        p = Pn.loc[w] if w in Pn.index else None
        tt, tp = (t.tier if t is not None else ""), (p.tier if p is not None else "")
        lt, lp = (t.leans if t is not None else ""), (p.leans if p is not None else "")
        if tt and tp and lt != lp:
            k = "flips"
        elif tt and tp and lt == lp:
            k = "holds"
        else:
            k = "team only" if tt else "person only"
        cls.append({"word": w, "class": k, "side": (lt if tt else lp) if k != "flips" else f"team {lt}, person {lp}",
                    "team_tier": tt or "–", "team_count_best": int(t.count_best) if t is not None else 0, "team_count_worst": int(t.count_worst) if t is not None else 0,
                    "team_g2": float(t.g2) if t is not None else 0.0, "person_tier": tp or "–", "person_count_best": int(p.count_best) if p is not None else 0,
                    "person_count_worst": int(p.count_worst) if p is not None else 0, "person_g2": float(p.g2) if p is not None else 0.0})
    C = pd.DataFrame(cls).sort_values(["class", "side", "word"], kind="stable")
    lc.write_csv(C, f"{OID}_classes.csv")

    def words(k, side=None):
        x = C[C["class"] == k]
        if side:
            x = x[x.side == side]
        return "; ".join(x.word)

    kk = K[K.tier == "key"]
    lc.write_summary(OID, [
        ["tokens", "; ".join(f"{q} {size[q]}" for q in size), "; ".join(f"{q} {answers[q]} answers" for q in answers)],
        ["key_team", int((kk.level == "team").sum()), f"G2 >= {G2_MIN}: best {int(((kk.level == 'team') & (kk.leans == 'best')).sum())}, worst {int(((kk.level == 'team') & (kk.leans == 'worst')).sum())}"],
        ["key_person", int((kk.level == "person").sum()), f"G2 >= {G2_MIN}: best {int(((kk.level == 'person') & (kk.leans == 'best')).sum())}, worst {int(((kk.level == 'person') & (kk.leans == 'worst')).sum())}"],
        ["holds_best", int(((C["class"] == "holds") & (C.side == "best")).sum()), words("holds", "best") or "none"],
        ["holds_worst", int(((C["class"] == "holds") & (C.side == "worst")).sum()), words("holds", "worst") or "none"],
        ["team_only", int((C["class"] == "team only").sum()), "; ".join(f"{r.word} ({r.side})" for r in C[C["class"] == "team only"].itertuples()) or "none"],
        ["person_only", int((C["class"] == "person only").sum()), "; ".join(f"{r.word} ({r.side})" for r in C[C["class"] == "person only"].itertuples()) or "none"],
        ["flips", int((C["class"] == "flips").sum()), "; ".join(f"{r.word} ({r.side})" for r in C[C["class"] == "flips"].itertuples()) or "none"],
    ])

    # ---- visual: two panels, best to the right and worst to the left, word labels with a class mark
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 7.4))
    mark = {r.word: r["class"] for _, r in C.iterrows()}
    sym = {"holds": "●", "team only": "T", "person only": "P", "flips": "↔"}
    for ax, lev in zip(axes, ["team", "person"]):
        sub = K[(K.level == lev) & (K.tier != "")]
        P = pd.concat([sub[sub.leans == "worst"].nlargest(12, "g2").sort_values("log_ratio_best_over_worst", ascending=False),
                       sub[sub.leans == "best"].nlargest(12, "g2").sort_values("log_ratio_best_over_worst")]).reset_index(drop=True)
        P = P.iloc[::-1].reset_index(drop=True)
        cols = [(lc.C3 if r.leans == "best" else lc.C2) if r.tier == "key" else ("#bfe8d8" if r.leans == "best" else "#f7cfb0") for r in P.itertuples()]
        ax.barh(range(len(P)), P.log_ratio_best_over_worst, color=cols, hatch=["" if r.leans == "best" else "///" for r in P.itertuples()], edgecolor="white", lw=0.4)
        for yy, r in P.iterrows():
            lr = r.log_ratio_best_over_worst
            tag = sym.get(mark.get(r.word, ""), "")
            ax.text(lr + (0.08 if lr > 0 else -0.08), yy, f"{tag} {r.word} ({r.count_best}/{r.count_worst})" + ("" if r.tier == "key" else " ·"),
                    ha="left" if lr > 0 else "right", va="center", fontsize=7.6, fontweight="bold" if r.tier == "key" else "normal")
        ax.axvline(0, color=lc.INK, lw=0.8)
        ax.set_yticks([])
        lim = max(4.5, P.log_ratio_best_over_worst.abs().max() + 2.6)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-0.7, len(P) + 0.6)
        b, w_, lab = LEVELS[lev]
        ax.set_title(f"{lab}", loc="left", fontsize=9.4)
        ax.set_xlabel("log2 ratio of relative frequency (best over worst)", fontsize=8)
        ax.text(lim * 0.97, len(P) - 0.2, "marks the best →", ha="right", fontsize=7.5, color=lc.C3, va="bottom")
        ax.text(-lim * 0.97, len(P) - 0.2, "← marks the worst", ha="left", fontsize=7.5, color=lc.C2, va="bottom")
    nh = int((C["class"] == "holds").sum())
    fig.suptitle(f"Best vs worst at two levels of the vendor — the sales team and the person: {nh} marked word(s) hold at both levels, "
                 f"{int((C['class'] == 'team only').sum())} only for the team, {int((C['class'] == 'person only').sum())} only for the person",
                 x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · QL03 keyness: Dunning (1993) G2, key if G2 >= {G2_MIN} (Rayson et al. 2004) and >= {MIN_COUNT} uses; effect = log ratio (Hardie 2014) · bold, "
              "filled = key (green = best, hatched orange = worst); pale with a trailing dot = indicative only (G2 >= 6.63) · ● holds at both levels, T team only, P person only, "
              f"↔ flips · counts (best/worst) in brackets · tokens: Q22 {size['Q22']}, Q23 {size['Q23']}, Q24 {size['Q24']}, Q25 {size['Q25']}; vendor names and the "
              "questions' own words removed · up to 12 words per side, by G2", y=-0.01)
    lc.save(fig, f"{OID}_keyness.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value", "note"]].to_string())


if __name__ == "__main__":
    main()
