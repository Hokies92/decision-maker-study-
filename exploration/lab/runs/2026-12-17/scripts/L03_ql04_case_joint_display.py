#!/usr/bin/env python3
"""L20261217-03 — QL04 joint display at the Case gate: what decision-makers write about price and the case, beside what the structured
questions about the case show — joined by concept only.

Question (lead of 2026-12-16, PT56). Decision-makers write about price at the Case gate; the structured Case questions never ask about
price. Put the two side by side, concept by concept: where do the sources agree, where does one expand the other, and where is one silent?

Method: QL04 joint display (Fetters, Curry & Creswell 2013), with a convergence judgement per concept in the categories of the
triangulation protocol — agreement, partial agreement (expansion), silence, dissonance (Farmer et al. 2006). Engine combinations
(valid.csv, checked): QL04:CODE:behaviour+Q18__self_built; QL04:CODE:behaviour+Q12_3__top2; QL04:CODE:behaviour+CODE:lexicon+Q19_6__top2.
The fourth concept (price) has no structured item; its row is the written side alone with the structured side recorded as silent —
no structured field is joined, so no QL04 combination is needed for it.
Concepts (authored before results; INFERRED):
    A  the vendor quantifies the value / builds the case   Q18__self_built (did most or all of the justification ourselves)   B-QUANTIFIES-VALUE
    B  the vendor helps carry it inside the company        Q12_3__top2 (can easily share the material inside)              B-HELPS-SELL-INTERNALLY
    C  a way to keep proving value                         Q19_6__top2 (important for shaping the plan)                     lexicon L20 (the vendor's case words)
    D  price and value for money                            (no structured item)                                            B-PRICE
Rules: structured shares (people) and written counts (answers, respondents) are never on one axis or differenced (R08); the join is by
concept, never by respondent (no respondent is given a role level or stakeholder type); counts reconstructed as round(share × 319).
Written bases: respondents with at least one codable answer in the frame (lc.written_frames); 'please specify' answers counted apart.
The convergence judgements are authored after both columns are seen, in Farmer's categories, and are INFERRED — for Scott.
Writes outputs/L20261217-03_joint.csv, _quotes.csv, _joint.svg, _summary.csv.
"""
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261217-03"
CONCEPTS = [
    ("A", "The vendor quantifies the value / builds the case", "Q18__self_built", ("behaviour", "B-QUANTIFIES-VALUE"), "QL04:CODE:behaviour+Q18__self_built"),
    ("B", "The vendor helps carry it inside the company", "Q12_3__top2", ("behaviour", "B-HELPS-SELL-INTERNALLY"), "QL04:CODE:behaviour+Q12_3__top2"),
    ("C", "A way to keep proving value", "Q19_6__top2", ("lexicon", "L20"), "QL04:CODE:behaviour+CODE:lexicon+Q19_6__top2"),
    ("D", "Price and value for money", "", ("behaviour", "B-PRICE"), ""),
]
STRUCT = {"Q18__self_built": ("Q18", [4, 5], "Considering the materials that vendors typically provide you… — 'I can identify potential impact, but not…' or 'Limited materials were provided. We had…' (did most or all of the justification ourselves)"),
          "Q12_3__top2": ("Q12_3", [3, 4], "'I can easily share the material with others inside my company.' — agree or strongly agree"),
          "Q19_6__top2": ("Q19_6", [1, 2], "'A clear way to make sure the initiative continuously adds value, with reporting and measurement programs factored in' — very or somewhat important")}
JUDGE = {  # authored after both columns were seen (Farmer et al. 2006 categories); INFERRED
    "A": ("partial agreement (expansion)", "Fewer than three in ten did most or all of the justification themselves, so most decision-makers build the case with what vendors provide; in writing, a vendor that quantifies the value is almost never what makes it stand out, best or worst — the structured answer says the material is used, the written answers say the vendor's own case work is not what is remembered"),
    "B": ("silence (written)", "Most agree the material is easy to share inside; almost no one writes about a vendor helping them sell it internally — the written side is nearly silent"),
    "C": ("partial agreement (expansion)", "Almost everyone calls a way to keep proving value important for the plan; the vendor's case words (business case, ROI, value engineering) appear in few written answers — valued in the abstract, rarely named in the decision-makers' own words"),
    "D": ("silence (structured)", "No structured question asks about price; in writing, price and value for money is named more than any other Case behaviour, credited in the abstract and the best, found wanting in the worst — the instrument is silent where the decision-makers are loudest at this gate"),
}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for c in CONCEPTS:
        if c[4]:
            assert c[4] in valid, c[4]
    gp, coh = lc.gate_profile(), lc.cohorts()
    gpi = gp.dropna(subset=["o"]).set_index(["item", "cohort", "o"]).share_f
    codes = lc.rd("05_open_ended/codes.csv")
    corp = lc.corpus().set_index("answer_id")
    wcodes, base, codable = lc.written_frames()
    gate = codes[codes.layer == "gate"]
    case_ans = set(gate[gate.code == "G-CASE"].answer_id)
    groups = lc.groups39(coh)
    rows, quotes = [], []
    for cid, concept, field, (layer, code), combo in CONCEPTS:
        r = {"concept_id": cid, "concept_INFERRED": concept, "structured_field": field or "(none — no structured item asks)", "combo_id": combo or "(written side only)"}
        if field:
            item, opts, wording = STRUCT[field]
            s = sum(float(gpi.get((item, lc.ALL, float(o)), 0.0)) for o in opts)
            k = int(round(s * 319))
            lo, hi = lc.wilson(k / 319, 319)
            gs = [sum(float(gpi.get((item, g, float(o)), 0.0)) for o in opts) for g in groups]
            r.update({"structured_wording_VERBATIM": wording, "structured_share_all": round(s, 4), "structured_k": k, "structured_lo": round(lo, 4), "structured_hi": round(hi, 4),
                      "structured_min_group": round(min(gs), 4), "structured_max_group": round(max(gs), 4)})
        else:
            r.update({"structured_wording_VERBATIM": "", "structured_share_all": float("nan"), "structured_k": float("nan"), "structured_lo": float("nan"),
                      "structured_hi": float("nan"), "structured_min_group": float("nan"), "structured_max_group": float("nan")})
        sel = codes[(codes.layer == layer) & (codes.code == code)]
        for f in ("differentiator", "best", "worst"):
            x = sel[sel.answer_id.isin(wcodes.answer_id) & (sel.frame == f)]
            r[f"written_resp_{f}"] = int(x.respid.nunique())
            r[f"written_base_{f}"] = int(base.get(f, 0))
            r[f"written_share_resp_{f}"] = round(x.respid.nunique() / base.get(f, 1), 4)
        sp = sel[sel.frame == "specify"]
        r["written_answers_specify"] = int(sp.answer_id.nunique())
        r["written_answers_total"] = int(sel.answer_id.nunique())
        r["written_answers_at_case_gate"] = int(sel[sel.answer_id.isin(case_ans)].answer_id.nunique())
        r["written_pos"] = int((sel.polarity == "+").sum())
        r["written_neg"] = int((sel.polarity == "-").sum())
        r["judgement_INFERRED"], r["judgement_reason_INFERRED"] = JUDGE[cid]
        rows.append(r)
        # quotes: up to two per concept, deterministic (shortest substantive answers, best then worst, ties by answer_id); VERBATIM
        for f in ("differentiator", "best", "worst", "specify"):
            ids = sorted(set(sel[sel.frame == f].answer_id))
            cand = [(int(corp.loc[a, "n_words"]), a) for a in ids if a in corp.index and 4 <= int(corp.loc[a, "n_words"]) <= 30]
            for _, a in sorted(cand)[:1]:
                quotes.append({"concept_id": cid, "frame": f, "answer_id": a, "respid": corp.loc[a, "respid"], "text_VERBATIM": corp.loc[a, "text"]})
    J = pd.DataFrame(rows)
    Q = pd.DataFrame(quotes)
    lc.write_csv(J, f"{OID}_joint.csv")
    lc.write_csv(Q, f"{OID}_quotes.csv")
    Jd = J.set_index("concept_id")

    def wr(c):
        x = Jd.loc[c]
        return (f"differentiator {x.written_resp_differentiator}/{x.written_base_differentiator}; best {x.written_resp_best}/{x.written_base_best}; worst {x.written_resp_worst}/{x.written_base_worst}; "
                f"specify {x.written_answers_specify} answers; + {x.written_pos} / − {x.written_neg}; at the Case gate {x.written_answers_at_case_gate} of {x.written_answers_total}")
    lc.write_summary(OID, [
        ["concepts", len(J), "A–C joined by concept to a structured field; D has no structured item"],
        ["A_structured", Jd.loc["A", "structured_share_all"], f"Q18 did most or all of the justification ourselves (Wilson {Jd.loc['A', 'structured_lo']:.3f}–{Jd.loc['A', 'structured_hi']:.3f}; groups {Jd.loc['A', 'structured_min_group']:.2f}–{Jd.loc['A', 'structured_max_group']:.2f})"],
        ["A_written", Jd.loc["A", "written_answers_total"], wr("A")],
        ["B_structured", Jd.loc["B", "structured_share_all"], f"Q12_3 agree (Wilson {Jd.loc['B', 'structured_lo']:.3f}–{Jd.loc['B', 'structured_hi']:.3f})"],
        ["B_written", Jd.loc["B", "written_answers_total"], wr("B")],
        ["C_structured", Jd.loc["C", "structured_share_all"], f"Q19_6 important (Wilson {Jd.loc['C', 'structured_lo']:.3f}–{Jd.loc['C', 'structured_hi']:.3f})"],
        ["C_written", Jd.loc["C", "written_answers_total"], wr("C")],
        ["D_structured", "silent", "no structured question asks about price"],
        ["D_written", Jd.loc["D", "written_answers_total"], wr("D")],
        ["judgements", "; ".join(f"{c} {Jd.loc[c, 'judgement_INFERRED']}" for c in Jd.index), "Farmer et al. 2006 categories; INFERRED, authored after both columns were seen"],
        ["quotes", len(Q), "VERBATIM, deterministic choice (shortest answers of 4–30 words per frame)"],
    ])

    # ---- visual: three panels per concept row — structured share (own axis) | written respondents by frame (own axis) | judgement text
    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(16, 7.2), gridspec_kw={"width_ratios": [1.2, 1.2, 2.3], "wspace": 0.18})
    a1, a2, a3 = axes
    ys = range(len(J))
    for i, r in J.iterrows():
        if pd.notna(r.structured_share_all):
            a1.barh(i, r.structured_share_all, color=lc.C1, height=0.5, edgecolor=lc.INK, lw=0.4)
            a1.plot([r.structured_lo, r.structured_hi], [i, i], color=lc.INK, lw=1.2)
            a1.text(r.structured_hi + 0.02, i, f"{r.structured_share_all:.2f}\n{r.structured_field}", va="center", fontsize=7.5)
        else:
            a1.text(0.02, i, "no structured item asks\n(silent)", va="center", fontsize=8, style="italic", color=lc.MUTED)
        for k, (f, m) in enumerate([("differentiator", "s"), ("best", "^"), ("worst", "v")]):
            a2.plot(r[f"written_resp_{f}"], i + (k - 1) * 0.18, m, color=[lc.C3, lc.C1, lc.C2][k], mec=lc.INK, mew=0.4, ms=7, label=f if i == 0 else None)
            a2.text(r[f"written_resp_{f}"] + 1.2, i + (k - 1) * 0.18, str(r[f"written_resp_{f}"]), va="center", fontsize=7)
        a3.text(0.0, i - 0.3, r.judgement_INFERRED.upper(), fontsize=8.5, fontweight="bold", va="center")
        a3.text(0.0, i - 0.18, textwrap.fill(r.judgement_reason_INFERRED, 82), fontsize=7.2, va="top")
    a1.set_yticks(list(ys))
    a1.set_yticklabels([f"{r.concept_id} · " + textwrap.fill(r.concept_INFERRED, 26) for r in J.itertuples()], fontsize=8.4)
    for ax in axes:
        ax.set_ylim(len(J) - 0.5, -0.6)
    a1.set_xlim(0, 1.25)
    a1.set_xlabel("Survey: share of all 319\n(people; Wilson 95%)")
    a1.set_title("Survey (people)", loc="left", fontsize=10)
    a2.set_yticks([])
    a2.set_xlim(0, max(J[[f"written_resp_{f}" for f in ("differentiator", "best", "worst")]].max()) * 1.25 + 2)
    a2.set_xlabel("Written: respondents naming it,\nby frame (count)")
    a2.set_title("Written answers (respondents)", loc="left", fontsize=10)
    a2.legend(fontsize=7.5, frameon=False, loc="lower right")
    a3.axis("off")
    a3.set_xlim(0, 1)
    a3.set_title("Convergence (Farmer et al. 2006) — INFERRED", loc="left", fontsize=10)
    fig.suptitle("The business case from both sides: joined by concept, never on one axis (Case gate)", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · QL04 joint display (Fetters, Curry & Creswell 2013) · survey shares (people) and written counts (respondents) on separate axes (R08) · joined by concept only, "
                   "never by respondent · written bases: respondents with a codable answer in the frame · judgements authored after both columns were seen (INFERRED)")
    lc.save(fig, f"{OID}_joint.svg")
    print(J.T.to_string())
    print(Q.to_string())


if __name__ == "__main__":
    main()
