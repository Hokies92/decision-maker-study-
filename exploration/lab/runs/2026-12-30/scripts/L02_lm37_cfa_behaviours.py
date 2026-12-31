#!/usr/bin/env python3
"""L20261230-02 — LM37 configural frequency analysis (method candidate, exploration/lab/method_candidates.csv), used again unchanged, ROTATED
from the service dimensions to the behaviour layer: what one person says sets a vendor apart (Q21, asked in the abstract), credits in their best
(Q22 sales team or Q24 primary contact) and finds in their worst (Q23 or Q25). For the five behaviours decision-makers write about most, which
of the eight said / credited / found patterns occur in more people than independence would give (types), and which in fewer (antitypes)?

Lead named on 2026-12-29 ('Where to look next'): PT111 (each decision-maker writes through one lens) rests on one SERVQUAL configuration before
correction. Rotation to the behaviour layer (30 codes, more mentions per person): does a person who names 'knows my business' name it in all three
answers? CFA on the five most frequent behaviour codes, BH across 40.
Why this vantage: a vendor's win/loss interview assumes the three answers line up — the customer names what matters, credits it when it is
there, misses it when it is not (lexicon L26 win/loss analysis). The behaviour codes are the salesperson's own conduct, the layer a sales
team trains.
Design (stated before results; cfa_first_order carried unchanged in lab_common from 2026-12-29): behaviour codes (Phase 5 layer 'behaviour',
INFERRED); the five codes named by the most respondents across all codable Q21–Q25 answers (rule fixed before results); presence per answer,
polarity ignored; codable = the answer carries a valence code. Unit: respondents with a codable Q21, at least one codable best and at least one
codable worst answer (the same unit as L20261229-06). Configuration code = said · credited · found (1 = named).
Predictions fixed before results: P1 (PT111 rotated): for 'knows my business', the configuration named in all three (111) is more frequent
than independence (type beyond BH = held; observed > expected only = direction only). P2 (PT111, second half): the coherent win/loss case
'said and credited, not found in the worst' (110) is a type in none of the five behaviours.
Rules: written answers only (R08); each person compared only with themselves; no role level or stakeholder type on any respondent (none
exists); codes are INFERRED. The study date is not used.
Writes outputs/L20261230-02_cells.csv, _margins.csv, _cfa.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L02_lm37_cfa_behaviours.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-02"
TOP = 5
FR = {"said": ["Q21"], "credited": ["Q22", "Q24"], "found": ["Q23", "Q25"]}
CFG_LABEL = {"111": "said · credited · found", "110": "said · credited", "101": "said · found in worst", "100": "said only",
             "011": "credited · found", "010": "credited only", "001": "found in worst only", "000": "none of the three"}


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    frame = lc.rd("05_open_ended/coding_frame.csv")
    labels = frame[frame.layer == "behaviour"].set_index("code").label
    codable = set(codes[codes.layer == "valence"].answer_id)
    cod = codes[codes.answer_id.isin(codable)]
    has = {f: set(cod[cod["item"].isin(items)].respid) for f, items in FR.items()}
    resp = sorted(has["said"] & has["credited"] & has["found"], key=lambda s: int(s))
    idx = {r: i for i, r in enumerate(resp)}
    sq = cod[(cod.layer == "behaviour") & cod["item"].isin(["Q21", "Q22", "Q23", "Q24", "Q25"])]
    freq = sq.groupby("code").respid.nunique()
    DIMS = sorted(freq.index, key=lambda c: (-freq[c], c))[:TOP]
    rows, marg = [], []
    for d in DIMS:
        X = np.zeros((len(resp), 3), bool)
        for j, (f, items) in enumerate(FR.items()):
            for r in sq[(sq.code == d) & sq["item"].isin(items)].respid:
                if r in idx:
                    X[idx[r], j] = True
        marg.append({"dimension": d, "label": labels[d], "respondents": len(resp), **{f"share_{f}": round(X[:, j].mean(), 4) for j, f in enumerate(FR)}})
        for c in lc.cfa_first_order(X):
            rows.append({"dimension": d, "label": labels[d], "config": c["config"], "pattern": CFG_LABEL[c["config"]], "respondents": len(resp), "observed": c["observed"],
                         "expected": round(c["expected"], 3), "ratio": round(c["ratio"], 3), "p_type": round(c["p_type"], 6), "p_antitype": round(c["p_antitype"], 6),
                         "p": round(c["p"], 6), "combo_id": "QL02:CODE:behaviour"})
    C = pd.DataFrame(rows)
    C["p_bh"] = np.round(lc.bh(C.p.values), 6)
    C["verdict"] = np.where(C.p_bh < 0.05, np.where(C.observed > C.expected, "TYPE", "ANTITYPE"), np.where(C.p < 0.05, np.where(C.observed > C.expected, "type (uncorrected)", "antitype (uncorrected)"), ""))
    C["config"] = C["config"].astype(str)
    lc.write_csv(C, f"{OID}_cells.csv")
    M = pd.DataFrame(marg)
    lc.write_csv(M, f"{OID}_margins.csv")
    T = C[C.verdict.isin(["TYPE", "ANTITYPE"])]
    k111 = C[(C.dimension == "B-KNOWS-BUSINESS") & (C.config == "111")].iloc[0]
    c110 = C[(C.config == "110")]
    t110 = c110[c110.verdict == "TYPE"]
    lc.write_summary(OID, [
        ["respondents", len(resp), "respondents with a codable Q21, a codable best (Q22 or Q24) and a codable worst (Q23 or Q25)"],
        ["margins", "; ".join(f"{r.label}: said {r.share_said:.2f}, credited {r.share_credited:.2f}, found {r.share_found:.2f}" for r in M.itertuples()), "share of the same people naming each behaviour in each frame"],
        ["types", "; ".join(f"{r.label} {r.config} ({r.pattern}) {r.observed} vs {r.expected:.1f}" for r in T[T.verdict == 'TYPE'].itertuples()) or "none", "configurations more frequent than independence, beyond BH across 40"],
        ["antitypes", "; ".join(f"{r.label} {r.config} ({r.pattern}) {r.observed} vs {r.expected:.1f}" for r in T[T.verdict == 'ANTITYPE'].itertuples()) or "none", "configurations rarer than independence, beyond BH"],
        ["uncorrected", "; ".join(f"{r.label} {r.config} {r.verdict.split(' ')[0]} {r.observed} vs {r.expected:.1f} (p {r.p:.4f})" for r in C[C.verdict.str.contains('uncorrected')].itertuples()) or "none", "p < 0.05 before correction only"],
        ["top_codes", "; ".join(f"{labels[d]} ({int(freq[d])} respondents)" for d in DIMS), "the five behaviours named by the most respondents in any codable Q21–Q25 answer (rule fixed before results)"],
        ["p1_knows_business_all_three", "held" if k111.verdict == "TYPE" else ("direction only" if k111.observed > k111.expected else "not held"),
         f"P1 (PT111 rotated): knows my business 111 observed {k111.observed} vs expected {k111.expected:.1f} (p {k111.p_type:.4f}, BH {k111.p_bh:.4f})"],
        ["p2_no_coherent_type", "held" if len(t110) == 0 else "not held", f"P2 (PT111): 'said and credited, not found' (110) a type in {len(t110)} of 5 — " + "; ".join(f"{labels[r.dimension]} {r.observed} vs {r.expected:.1f}" for r in c110.itertuples())],
        ["coherent_110", "; ".join(f"{r.label} {r.observed} vs {r.expected:.1f} ({r.verdict or 'n.s.'})" for r in C[C.config == '110'].itertuples()), "said and credited, not found in the worst — the win/loss interview's coherent case"],
        ["all_three_111", "; ".join(f"{r.label} {r.observed} vs {r.expected:.1f} ({r.verdict or 'n.s.'})" for r in C[C.config == '111'].itertuples()), "named in all three answers"],
    ])

    # ---- visual: dimensions × configurations; cell = observed / expected with the count; type '+' and antitype '−' marked in text
    lc.setup_plot()
    cfgs = ["111", "110", "101", "100", "011", "010", "001", "000"]
    fig, ax = plt.subplots(figsize=(15, 5.6))
    R = np.array([[C[(C.dimension == d) & (C.config == c)].ratio.iloc[0] for c in cfgs] for d in DIMS])
    im = ax.imshow(np.log2(np.clip(R, 0.125, 8)), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
    for i, d in enumerate(DIMS):
        for j, c in enumerate(cfgs):
            r = C[(C.dimension == d) & (C.config == c)].iloc[0]
            mark = {"TYPE": "TYPE +", "ANTITYPE": "ANTI −"}.get(r.verdict, "+?" if "type (" in r.verdict and "anti" not in r.verdict else ("−?" if "anti" in r.verdict else ""))
            ax.text(j, i, f"{r.observed} / {r.expected:.1f}\n{mark}", ha="center", va="center", fontsize=7.6, fontweight="bold" if r.verdict in ("TYPE", "ANTITYPE") else "normal",
                    color="white" if abs(np.log2(max(min(r.ratio, 8), 0.125))) > 1.4 else lc.INK)
    ax.set_xticks(range(len(cfgs)))
    ax.set_xticklabels([f"{c}\n{CFG_LABEL[c]}" for c in cfgs], fontsize=7.4)
    ax.set_yticks(range(len(DIMS)))
    ax.set_yticklabels([labels[d] for d in DIMS], fontsize=8.5)
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cb.set_label("log2(observed / expected)", fontsize=8)
    ax.set_title(f"Five behaviours — said (Q21) · credited in the best (Q22/Q24) · found in the worst (Q23/Q25): which patterns of one person's answers are types? ({len(resp)} respondents)",
                 loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    lc.footer(fig, f"{OID} · LM37 configural frequency analysis, first order (Lienert 1969; von Eye 2002), used again unchanged · cell: observed / expected under independence; "
              "TYPE + / ANTI − beyond BH across 40; +? / −? before correction only · behaviour codes INFERRED (Phase 5) · written answers only (R08) · no role level or stakeholder type", y=0.02)
    lc.save(fig, f"{OID}_cfa.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
