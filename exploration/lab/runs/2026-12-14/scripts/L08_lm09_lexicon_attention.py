#!/usr/bin/env python3
"""L20261214-08 — LM09 two-mode (affiliation) network, vendor concepts × lab outputs, set against what decision-makers wrote: does the
lab look where decision-makers look — or, like a vendor, at its own vocabulary?

The asymmetry lexicon (01_instrument_reconstruction/asymmetry_lexicon.csv) names 28 vendor concepts (L01–L28: persona, prospecting,
discovery call, business case, account manager …). Every lab output states a 'vendor view' (INFERRED) and most cite the lexicon
concept it puts to the decision-maker. Two modes: concepts and outputs; a tie = an output whose vendor view cites the concept
(regex 'L<nn>' in vendor_view_INFERRED of every run's analyses.csv: 2026-12-03 to -13 from inputs/, today's from analyses.csv).
Set against each concept, read from committed data only:
    written attention    Phase 5 lexicon-layer codes (05_open_ended/codes.csv, layer 'lexicon', one coder, INFERRED): answers to Q21–Q25
                         and 'please specify' coded to the concept — what decision-makers wrote about without being asked in those terms
    structured presence  whether the lexicon cites a questionnaire item as the decision-maker's words (decision_maker_cites non-empty)
    gap                  whether the lexicon records a gap (no customer-side word; gap non-empty)
Measures (descriptive, 28 concepts): lab degree (outputs citing), written answers, Spearman rank correlation between the two; concepts
written about but never or rarely examined; concepts examined but seldom written about. Projection onto concepts: pairs of concepts
the lab examined together (co-cited by one output).
This analyses the lab's own attention beside decision-makers' written attention — an inversion of vantage. It is not a test of any
pattern about decision-makers. Written codes beside the lab's choices are colour, not evidence (R08). No respondent given a level.
Writes outputs/L20261214-08_concepts.csv, _ties.csv, _attention.svg, _summary.csv.
"""
import glob
import itertools
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261214-08"
PAT = re.compile(r"(?<![A-Za-z0-9])L(\d{2})(?![0-9])")


def main():
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv")
    files = sorted(glob.glob(str(lc.INP / "from_*" / "analyses.csv"))) + [str(lc.RUNDIR / "analyses.csv")]
    ties = []
    for f in files:
        a = pd.read_csv(f, dtype=str, keep_default_na=False)
        for r in a[a.output_id.str.startswith("L")].itertuples():
            for k in sorted(set(PAT.findall(r.vendor_view_INFERRED))):
                ties.append({"concept": f"L{k}", "output_id": r.output_id, "run": r.output_id[1:9],
                             "source_file": str(Path(f).relative_to(lc.ROOT))})
    T = pd.DataFrame(ties)
    T["run"] = T.run.map(lambda s: f"{s[:4]}-{s[4:6]}-{s[6:]}")
    lc.write_csv(T, f"{OID}_ties.csv")
    outputs_total = sum(int(pd.read_csv(f, dtype=str, keep_default_na=False).output_id.str.startswith("L").sum()) for f in files)

    codes = lc.rd("05_open_ended/codes.csv")
    lx = codes[codes.layer == "lexicon"]
    wr = lx.groupby("code").answer_id.nunique()
    wr_resp = lx.groupby("code").respid.nunique()
    rows = []
    for r in lex.itertuples():
        e = r.entry_id
        deg = int((T.concept == e).sum())
        rows.append({"concept_id": e, "gate_group": r.group, "concept": r.concept, "vendor_term": r.vendor_term,
                     "structured_item_cited": bool(r.decision_maker_cites.strip()), "gap_recorded": bool(r.gap.strip()),
                     "written_answers_coded": int(wr.get(e, 0)), "written_respondents": int(wr_resp.get(e, 0)), "lab_outputs_citing": deg,
                     "lab_outputs_citing_before_today": int(((T.concept == e) & (T.run != lc.RUN)).sum()),
                     "lab_outputs_citing_today": int(((T.concept == e) & (T.run == lc.RUN)).sum())})
    C = pd.DataFrame(rows)
    rho, p = spearmanr(C.written_answers_coded, C.lab_outputs_citing)
    C["written_rank"] = C.written_answers_coded.rank(ascending=False, method="min").astype(int)
    C["lab_rank"] = C.lab_outputs_citing.rank(ascending=False, method="min").astype(int)
    lc.write_csv(C, f"{OID}_concepts.csv")
    co = {}
    for o, q in T.groupby("output_id"):
        for a, b in itertools.combinations(sorted(q.concept.unique()), 2):
            co[(a, b)] = co.get((a, b), 0) + 1
    top_co = sorted(co.items(), key=lambda kv: -kv[1])[:5]
    wnl = C[(C.written_answers_coded >= 10) & (C.lab_outputs_citing_before_today <= 1)].sort_values("written_answers_coded", ascending=False)
    lnw = C[(C.lab_outputs_citing_before_today >= 4) & (C.written_answers_coded <= 5)].sort_values("lab_outputs_citing_before_today", ascending=False)
    never = C[C.lab_outputs_citing_before_today == 0]
    cited_outputs = T.output_id.nunique()
    lc.write_summary(OID, [
        ["concepts", len(C), "asymmetry lexicon L01–L28"],
        ["outputs", outputs_total, f"lab outputs 2026-12-03 to today; {cited_outputs} cite at least one concept in their vendor view"],
        ["ties", len(T), "output × concept"],
        ["spearman_written_vs_lab", f"{rho:+.3f}", f"p {p:.4f} (descriptive; 28 concepts)"],
        ["top_lab_attention", "; ".join(f"{r.concept_id} {r.concept} {r.lab_outputs_citing} outputs / {r.written_answers_coded} answers" for r in C.sort_values('lab_outputs_citing', ascending=False).head(5).itertuples()), ""],
        ["top_written_attention", "; ".join(f"{r.concept_id} {r.concept} {r.written_answers_coded} answers / {r.lab_outputs_citing} outputs" for r in C.sort_values('written_answers_coded', ascending=False).head(5).itertuples()), ""],
        ["written_not_examined", len(wnl), "; ".join(f"{r.concept_id} {r.concept} ({r.written_answers_coded} answers; {r.lab_outputs_citing_before_today} outputs before today)" for r in wnl.itertuples()) or "none"],
        ["examined_not_written", len(lnw), "; ".join(f"{r.concept_id} {r.concept} ({r.lab_outputs_citing_before_today} outputs; {r.written_answers_coded} answers)" for r in lnw.itertuples()) or "none"],
        ["never_examined_before_today", len(never), "; ".join(f"{r.concept_id} {r.concept}" for r in never.itertuples())],
        ["examined_today", int((C.lab_outputs_citing_today > 0).sum()), "; ".join(f"{r.concept_id}" for r in C[C.lab_outputs_citing_today > 0].itertuples())],
        ["co_examined_pairs", len(co), "; ".join(f"{a}+{b} {k}" for (a, b), k in top_co)],
    ])

    # ---- visual: lab attention (y) vs decision-makers' written attention (x, symlog); marker = structured item cited (filled) or not (hollow)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.5, 7))
    offs = {}
    for r in C.itertuples():
        filled = r.structured_item_cited
        x = r.written_answers_coded ** 0.5
        k = (round(x, 0), r.lab_outputs_citing)
        j = offs.get(k, 0)
        offs[k] = j + 1
        ax.scatter(x, r.lab_outputs_citing, s=70, marker="D" if r.gap_recorded else "o",
                   facecolor=lc.C1 if filled else "white", edgecolor=lc.C1 if filled else lc.C2, lw=1.4, zorder=3)
        big = r.lab_outputs_citing >= 4 or r.written_answers_coded >= 24
        txt = f"{r.concept_id} {lc.short(r.vendor_term.split(';')[0], 22)}" if big else r.concept_id
        ax.annotate(txt, (x, r.lab_outputs_citing), xytext=(6, 4 + 9 * j), textcoords="offset points", fontsize=7.2)
    ticks = [0, 1, 5, 10, 25, 50, 100, 200, 300]
    ax.set_xticks([t ** 0.5 for t in ticks])
    ax.set_xticklabels([str(t) for t in ticks])
    ax.set_xlim(-0.6, 19.5)
    ax.set_xlabel("decision-makers' written answers coded to the concept (Phase 5 lexicon layer; square-root scale)")
    ax.set_ylabel("lab outputs whose vendor view examines the concept (2026-12-03 to today)")
    ax.grid(color=lc.GRID, lw=0.5)
    h = [plt.Line2D([], [], marker="o", ls="none", color=lc.C1, label="the questionnaire has the decision-maker's words for it"),
         plt.Line2D([], [], marker="o", ls="none", mfc="white", mec=lc.C2, label="no questionnaire item"),
         plt.Line2D([], [], marker="D", ls="none", mfc="white", mec=lc.MUTED, label="gap recorded (no customer-side word)")]
    ax.legend(handles=h, fontsize=8, frameon=False, loc="upper right")
    ax.set_title(f"Where the lab looks vs where decision-makers write: Spearman {rho:+.2f} across 28 vendor concepts", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM09 two-mode network, vendor concepts × lab outputs (ties from each output's vendor view) · written attention from Phase 5 lexicon codes "
              "(one coder, INFERRED) · a reading about the lab's attention, not about decision-makers; written beside the lab's choices is colour (R08)", y=0.0)
    lc.save(fig, f"{OID}_attention.svg")
    print(C[["concept_id", "concept", "written_answers_coded", "lab_outputs_citing", "lab_outputs_citing_today"]].to_string())


if __name__ == "__main__":
    main()
