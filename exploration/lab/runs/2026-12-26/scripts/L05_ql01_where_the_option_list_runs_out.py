#!/usr/bin/env python3
"""L20261226-05 — QL01 qualitative content analysis of the 'please specify' answers: where the questionnaire's option list ran out, what
did decision-makers add — a restatement of an option they were offered, a concept another question asks about, or something no structured
question names at all — and at which gate?

Question (analytical; inversion; structured ↔ written). Every closed list is a vantage point: whoever wrote the options decided what
could be said. The 'Other (please specify)' answers are the one place in the structured questions where decision-makers wrote past that
list. Inversion: the list's concepts against the concepts in what they wrote instead. No earlier run has read these answers on their own.
Corpus: the 'please specify' answers to the vendor-experience questions (Q1, Q7, Q8, Q12, Q13, Q15, Q18, Q19 '_Other'), read from
05_open_ended/corpus.csv; their Phase 5 codes from 05_open_ended/codes.csv (lexicon, behaviour, gate layers; codes INFERRED in Phase 5,
reliability in consistency_report.md). Left out: S4_Other (an IT role title, screener) and Q20_2_text (the amount of a purchase limit).
Classification (rule fixed before results, scripted): each lexicon entry is 'offered' by a question when 01_instrument_reconstruction/
asymmetry_lexicon.csv cites one of that question's options — or its stem — for it (stem citations added after the first run: L23 'Not yes'
is the stem of Q15 itself, so without them every Q15 answer 'moved'). An answer is RESTATES when every lexicon code it carries is offered by
its own question; EXTENDS when some are and some are not; MOVES when none is offered by its own question but each is cited by another
structured item; UNNAMED when it carries a lexicon code no structured item cites, or a behaviour code but no lexicon code; NOT CODABLE
when Phase 5 marked it a non-answer, unintelligible or not codable. Gate shift: the answer's gate code against its question's gate in the
data register (Phase 5 gate layer; G-NONE left out).
Unit: answers (respondents counted by respid only to report how many people wrote). No test (counts far below any threshold); written
answers beside the structured options are colour for any structured pattern (Scott, 2026-12-03; R08: never on one axis with survey
shares). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261226-05_answers.csv, _by_question.csv, _escape.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L05_ql01_where_the_option_list_runs_out.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261226-05"
QS = ["Q1", "Q7", "Q8", "Q12", "Q13", "Q15", "Q18", "Q19"]
GATE_CODE = {"G-TARGET": "Target", "G-BASELINE": "Baseline", "G-ACCESS": "Access", "G-AGREE": "Agree", "G-VISION": "Vision", "G-CASE": "Case"}
CLASSES = ["RESTATES", "EXTENDS", "MOVES", "UNNAMED", "NOT CODABLE"]


def offered_by_question():
    lx = lc.lexicon()
    off, anywhere = {}, set()
    for eid, r in lx.iterrows():
        for cite in r.decision_maker_cites.split("|"):
            tok = cite.strip().split(" ")[0]
            m = re.match(r"^(Q\d+|S\d+)(?:_\d+|:opt\d+)$", tok)
            if m:
                off.setdefault(m.group(1), set()).add(eid)
                anywhere.add(eid)
            else:
                ms = re.match(r"^(Q\d+|S\d+):stem$", tok)
                if ms:   # a stem citation counts as offered by that question (changed after the first run; stated in the report)
                    off.setdefault(ms.group(1), set()).add(eid)
                    anywhere.add(eid)
    return off, anywhere, lx


def main():
    corp = lc.corpus()
    codes = lc.rd("05_open_ended/codes.csv")
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    off, anywhere, lx = offered_by_question()
    first_item = {"Q1": "Q1_1", "Q7": "Q7_1", "Q8": "Q8_1", "Q12": "Q12_1", "Q13": "Q13_1", "Q15": "Q15_1", "Q18": "Q18", "Q19": "Q19_1"}
    A = corp[corp["item"].isin([f"{q}_Other" for q in QS])].copy()
    rows = []
    for r in A.itertuples():
        q = r.item.split("_")[0]
        c = codes[codes.answer_id == r.answer_id]
        lex = sorted(set(c[c.layer == "lexicon"].code))
        beh = sorted(set(c[c.layer == "behaviour"].code))
        gates = sorted(set(c[c.layer == "gate"].code) - {"G-NONE"})
        notc = sorted(set(c[c.layer == "notcodable"].code))
        qoff = off.get(q, set())
        if r.non_answer == "True" or r.refusal == "True" or notc or (not lex and not beh):
            cls = "NOT CODABLE"
        elif lex and all(e in qoff for e in lex):
            cls = "RESTATES"
        elif lex and any(e in qoff for e in lex):
            cls = "EXTENDS"
        elif lex and all(e in anywhere for e in lex):
            cls = "MOVES"
        else:
            cls = "UNNAMED"
        qgate = reg.loc[first_item[q], "gate"].split(" ")[0]
        agates = [GATE_CODE[g] for g in gates if g in GATE_CODE]
        shift = "" if cls == "NOT CODABLE" or not agates else ("same gate" if qgate in agates else "other gate")
        rows.append({"answer_id": r.answer_id, "respid": r.respid, "question": q, "question_gate": qgate, "n_words": int(r.n_words),
                     "text_VERBATIM": r.text, "lexicon_codes": "; ".join(lex), "lexicon_concepts": "; ".join(lx.loc[e, "concept"] for e in lex),
                     "offered_by_question": "; ".join(sorted(qoff)), "behaviour_codes": "; ".join(beh), "answer_gates": "; ".join(agates),
                     "class_INFERRED": cls, "gate_shift": shift})
    T = pd.DataFrame(rows).sort_values(["question", "answer_id"]).reset_index(drop=True)
    lc.write_csv(T, f"{OID}_answers.csv")
    Q = []
    for q in QS:
        t = T[T.question == q]
        Q.append({"question": q, "stem_VERBATIM": lc.stem(first_item[q]), "gate": t.question_gate.iloc[0] if len(t) else "", "answers": len(t),
                  "respondents": t.respid.nunique(), **{c.lower().replace(" ", "_"): int((t.class_INFERRED == c).sum()) for c in CLASSES},
                  "other_gate": int((t.gate_shift == "other gate").sum()), "same_gate": int((t.gate_shift == "same gate").sum()),
                  "behaviours": "; ".join(f"{k} {v}" for k, v in pd.Series([b for x in t.behaviour_codes for b in x.split("; ") if b]).value_counts().items()),
                  "lexicon_concepts_written": "; ".join(f"{k} {v}" for k, v in pd.Series([b for x in t.lexicon_codes for b in x.split("; ") if b]).value_counts().items()),
                  "offered_concepts": "; ".join(sorted(off.get(q, set())))})
    QQ = pd.DataFrame(Q)
    lc.write_csv(QQ, f"{OID}_by_question.csv")
    cod = T[T.class_INFERRED != "NOT CODABLE"]
    allbeh = pd.Series([b for x in cod.behaviour_codes for b in x.split("; ") if b]).value_counts()
    alllex = pd.Series([b for x in cod.lexicon_codes for b in x.split("; ") if b]).value_counts()
    shift = cod[cod.gate_shift != ""]
    shift_to = pd.Series([g for r in shift[shift.gate_shift == "other gate"].itertuples() for g in r.answer_gates.split("; ") if g != r.question_gate]).value_counts()
    q15 = T[(T.question == "Q15") & (T.class_INFERRED != "NOT CODABLE")]
    lc.write_summary(OID, [
        ["answers", len(T), f"{T.respid.nunique()} respondents; questions: " + "; ".join(f"{r.question} {r.answers}" for r in QQ.itertuples())],
        ["codable", len(cod), f"{cod.respid.nunique()} respondents; not codable {int((T.class_INFERRED == 'NOT CODABLE').sum())}"],
        ["classes", "; ".join(f"{c} {int((T.class_INFERRED == c).sum())}" for c in CLASSES), "rule fixed before results, stem citations added after the first run (INFERRED: rests on Phase 5 codes and the lexicon's citations)"],
        ["share_not_restating", f"{(cod.class_INFERRED != 'RESTATES').mean():.2f}", f"codable answers that add a concept their question does not offer ({int((cod.class_INFERRED != 'RESTATES').sum())} of {len(cod)})"],
        ["gate_shift", f"other gate {int((shift.gate_shift == 'other gate').sum())}; same gate {int((shift.gate_shift == 'same gate').sum())}", "codable answers with a gate code; moved to: " + "; ".join(f"{k} {v}" for k, v in shift_to.items())],
        ["behaviours", "; ".join(f"{k} {v}" for k, v in allbeh.head(8).items()), "behaviour codes on codable answers (answers can carry several)"],
        ["lexicon_written", "; ".join(f"{k} {lc.lexicon().loc[k, 'concept']} {v}" for k, v in alllex.head(8).items()), "lexicon codes on codable answers"],
        ["q15_walked_away", "; ".join(f"{r.class_INFERRED.lower()}: {lc.short(r.text_VERBATIM, 60)}" for r in q15.itertuples()) or "none", "Q15_Other, codable answers (VERBATIM, abridged)"],
        ["price_written", int(cod.behaviour_codes.str.contains("B-PRICE").sum()), "codable answers coded B-PRICE; questions: " + "; ".join(sorted(set(cod[cod.behaviour_codes.str.contains('B-PRICE')].question)))],
    ])

    # ---- visual: (left) stacked bars per question by class (hatch + letter, not colour alone); (right) gate of question vs gate written (arrows)
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={"width_ratios": [1.5, 1]})
    hatch = {"RESTATES": "", "EXTENDS": "..", "MOVES": "//", "UNNAMED": "xx", "NOT CODABLE": ""}
    face = {"RESTATES": lc.C1, "EXTENDS": lc.C6, "MOVES": "white", "UNNAMED": lc.C2, "NOT CODABLE": "#e6e6e6"}
    y = np.arange(len(QQ))
    left = np.zeros(len(QQ))
    for c in CLASSES:
        v = QQ[c.lower().replace(" ", "_")].values.astype(float)
        ax.barh(y, v, left=left, color=face[c], hatch=hatch[c], edgecolor=lc.INK, lw=0.6, label=c.lower())
        for yi, (l_, vv) in enumerate(zip(left, v)):
            if vv > 0:
                ax.text(l_ + vv / 2, yi, f"{c[0]}{int(vv)}", ha="center", va="center", fontsize=7.5, color="white" if c in ("RESTATES", "UNNAMED") else lc.INK)
        left += v
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.question} ({r.gate}) · {lc.short(r.stem_VERBATIM, 46)}" for r in QQ.itertuples()], fontsize=7.8)
    ax.set_ylim(len(QQ) - 0.5, -0.6)
    ax.set_xlabel("'please specify' answers (count)")
    ax.legend(fontsize=7.6, frameon=False, loc="lower right", title="class (R E M U N; INFERRED)", title_fontsize=7.6)
    ax.set_title(f"Where the option list ran out: {len(T)} answers from {T.respid.nunique()} decision-makers — {len(cod)} codable", loc="left", fontsize=9.5)
    order = ["Target", "Baseline", "Access", "Agree", "Vision", "Case"]
    pairs = pd.Series([(r.question_gate, g) for r in shift.itertuples() for g in r.answer_gates.split("; ")]).value_counts()
    for (qg, ag), v in pairs.items():
        y0, y1 = order.index(qg), order.index(ag)
        bx.annotate("", xy=(1, y1), xytext=(0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.8 + 0.6 * v, color=lc.INK if qg != ag else lc.MUTED,
                                                                    ls="-" if qg != ag else ":", shrinkA=8, shrinkB=8))
        fx = 0.5 if qg == ag else 0.22
        bx.text(fx, y0 + fx * (y1 - y0) - 0.1, str(v), fontsize=8, ha="center", color=lc.INK, bbox=dict(fc="white", ec="none", pad=0.5))
    for k, g in enumerate(order):
        bx.text(-0.05, k, g, ha="right", va="center", fontsize=9)
        bx.text(1.05, k, g, ha="left", va="center", fontsize=9)
    bx.text(0, -0.9, "gate of the question", ha="center", fontsize=8.5, color=lc.MUTED)
    bx.text(1, -0.9, "gate of what they wrote", ha="center", fontsize=8.5, color=lc.MUTED)
    bx.set_xlim(-0.5, 1.5)
    bx.set_ylim(len(order) - 0.4, -1.2)
    bx.axis("off")
    bx.set_title(f"Gate shift: {int((shift.gate_shift == 'other gate').sum())} of {len(shift)} gate-coded answers write about another gate (solid)", loc="left", fontsize=9.5)
    fig.suptitle("What decision-makers wrote when the questionnaire's options were not enough", x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.footer(fig, f"{OID} · QL01 qualitative content analysis (Mayring 2000/2014; Krippendorff 2004) on Phase 5 codes (INFERRED) · classes by a rule fixed before results against the lexicon's "
              "citations · unit: answers · no test · written beside the structured options: colour for any structured pattern (R08) · respondents by respid only", y=0.02)
    lc.save(fig, f"{OID}_escape.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
