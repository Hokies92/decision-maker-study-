#!/usr/bin/env python3
"""L20261215-04 — QL01 qualitative content analysis, gate layer: at which gate do decision-makers place what they write — when asked in
the abstract what sets a vendor apart (Q21), and when they remember their best and worst sales teams and relationships (Q22–Q25)?

The lattice of 2026-12-14 (L20261214-10) found that no pattern yet holds a gate together with the abstract-vs-remembered line: those
pairs live only in the written answers. The Phase 5 coding frame places every codable answer at a gate (layer 'gate': G-TARGET, G-ACCESS,
G-AGREE, G-VISION, G-CASE, G-RELATIONSHIP for the running relationship after the sale, G-NONE when no gate is named). This output reads that
layer frame by frame: differentiator (Q21, abstract), best (Q22 sales team, Q24 primary contact) and worst (Q23, Q25).
Unit: respondents with at least one codable answer in the frame (the 748-answer base of the data register); share naming each gate.
Separation between two frames is called only beyond 1.96 × the worst-case standard error for frames written partly by the same people
(lab_common.frame_sep; the standard adopted at the 2026-12-03 review). Rotation inside 'remembered': sales team (Q22/Q23) vs primary contact
(Q24/Q25). Written answers only (R08): nothing here is put on an axis with a survey share. One coder (INFERRED codes). No respondent is
given a role level or stakeholder type.
Writes outputs/L20261215-04_gates.csv, _pairs.csv, _gates.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-04"
GATES = ["G-TARGET", "G-ACCESS", "G-AGREE", "G-VISION", "G-CASE", "G-RELATIONSHIP", "G-NONE"]
GL = {"G-TARGET": "Target", "G-ACCESS": "Access", "G-AGREE": "Agree (the meeting)", "G-VISION": "Vision", "G-CASE": "Case",
      "G-RELATIONSHIP": "Relationship (after the sale)", "G-NONE": "no gate named"}
VIEWS = [("Abstract — what sets a vendor apart (Q21)", ["Q21"]), ("Best — sales team (Q22)", ["Q22"]), ("Best — primary contact (Q24)", ["Q24"]),
         ("Worst — sales team (Q23)", ["Q23"]), ("Worst — primary contact (Q25)", ["Q25"]), ("Remembered best (Q22 + Q24)", ["Q22", "Q24"]),
         ("Remembered worst (Q23 + Q25)", ["Q23", "Q25"])]
PAIRS = [(0, 5, "abstract vs remembered best"), (0, 6, "abstract vs remembered worst"), (5, 6, "best vs worst"),
         (1, 2, "best: team vs contact"), (3, 4, "worst: team vs contact"),
         # added after the first run (stated in the report): Q24/Q25 ask about the relationship and nearly all their answers are placed at
         # 'Relationship', so the clean abstract-vs-remembered reading is Q21 against the sales-team questions alone
         (0, 1, "abstract vs best team"), (0, 3, "abstract vs worst team"), (1, 3, "team: best vs worst")]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "QL01:CODE:gate" in valid
    codes, base, codable = lc.written_frames()
    g = codes[codes.layer == "gate"]
    rows = []
    for name, items in VIEWS:
        resp = codable[codable.answer_id.isin(codes[codes["item"].isin(items)].answer_id)].respid.unique()
        n = len(resp)
        gi = g[g["item"].isin(items)]
        for gate in GATES:
            k = gi[gi.code == gate].respid.nunique()
            lo, hi = lc.wilson(k / n, n)
            rows.append({"view": name, "items": "+".join(items), "base_respondents": n, "gate": gate, "gate_label": GL[gate], "respondents": k,
                         "share": round(k / n, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_gates.csv")
    prow = []
    for a, b, lab in PAIRS:
        va, vb = VIEWS[a][0], VIEWS[b][0]
        for gate in GATES:
            ra = G[(G.view == va) & (G.gate == gate)].iloc[0]
            rb = G[(G.view == vb) & (G.gate == gate)].iloc[0]
            p1, p2, se, sep = lc.frame_sep(ra.respondents, ra.base_respondents, rb.respondents, rb.base_respondents)
            prow.append({"comparison": lab, "view_a": va, "view_b": vb, "gate": gate, "gate_label": GL[gate], "share_a": round(p1, 4), "share_b": round(p2, 4),
                         "difference": round(p1 - p2, 4), "worst_case_se": round(se, 4), "separated_beyond_1_96_se": bool(sep)})
    Pp = pd.DataFrame(prow)
    lc.write_csv(Pp, f"{OID}_pairs.csv")

    def shares(view):
        d = G[G.view == view]
        return "; ".join(f"{r.gate_label} {r.share}" for r in d.itertuples())
    sep = Pp[Pp.separated_beyond_1_96_se]
    lc.write_summary(OID, [
        ["bases", "; ".join(f"{v} {G[G.view == v].base_respondents.iloc[0]}" for v, _ in VIEWS), "respondents with a codable answer in the frame"],
        ["abstract", shares(VIEWS[0][0]), "share of respondents naming each gate"],
        ["remembered_best", shares(VIEWS[5][0]), ""],
        ["remembered_worst", shares(VIEWS[6][0]), ""],
        ["team_best", shares(VIEWS[1][0]), ""], ["contact_best", shares(VIEWS[2][0]), ""],
        ["team_worst", shares(VIEWS[3][0]), ""], ["contact_worst", shares(VIEWS[4][0]), ""],
        ["separated", len(sep), "; ".join(f"{r.comparison}: {r.gate_label} {r.share_a} vs {r.share_b}" for r in sep.itertuples()) or "none"],
        ["not_separated_large", "; ".join(f"{r.comparison}: {r.gate_label} {r.share_a} vs {r.share_b}" for r in Pp[(~Pp.separated_beyond_1_96_se) & (Pp.difference.abs() >= 0.08)].itertuples()) or "none",
         "differences of 8 points or more that do not pass the worst-case bound"],
        ["abstract_vs_team", "; ".join(f"{r.comparison}: {r.gate_label} {r.share_a} vs {r.share_b}{' (separated)' if r.separated_beyond_1_96_se else ''}"
                                       for r in Pp[Pp.comparison.isin(['abstract vs best team', 'abstract vs worst team']) & Pp.gate.isin(['G-AGREE', 'G-VISION', 'G-CASE', 'G-RELATIONSHIP'])].itertuples()),
         "the clean comparison: Q21 against the sales-team questions (Q22, Q23)"],
        ["contact_questions_at_relationship", f"{G[(G.view == VIEWS[2][0]) & (G.gate == 'G-RELATIONSHIP')].share.iloc[0]}; {G[(G.view == VIEWS[4][0]) & (G.gate == 'G-RELATIONSHIP')].share.iloc[0]}",
         "Q24 best contact; Q25 worst contact — the question frames the gate"],
        ["pre_sale_gates_named", "; ".join(f"{v}: {G[(G.view == v) & G.gate.isin(['G-TARGET', 'G-ACCESS'])].respondents.sum()}" for v, _ in VIEWS[:5]), "answers at Target or Access (first contact), respondents"],
    ])

    # ---- visual: dot plot, one row per gate, one marker per view (shape + label, not colour alone)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13.5, 6.2))
    vs = [VIEWS[0][0], VIEWS[1][0], VIEWS[2][0], VIEWS[3][0], VIEWS[4][0]]
    mk = ["o", "^", "s", "v", "D"]
    cl = [lc.INK, lc.C1, lc.C6, lc.C2, lc.C5]
    fc = [lc.INK, lc.C1, "white", lc.C2, "white"]
    for k, v in enumerate(vs):
        d = G[G.view == v].set_index("gate").reindex(GATES)
        yy = np.arange(len(GATES)) + (k - 2) * 0.14
        ax.errorbar(d.share, yy, xerr=[d.share - d.wilson_lo, d.wilson_hi - d.share], fmt=mk[k], color=cl[k], mfc=fc[k], ms=6, lw=0.7, capsize=0,
                    label=f"{v} (n {d.base_respondents.iloc[0]})")
    for i, gate in enumerate(GATES):
        r = G[(G.view == vs[0]) & (G.gate == gate)].iloc[0]
        ax.text(1.02, i, f"abstract {r.share * 100:.0f}% · best {G[(G.view == VIEWS[5][0]) & (G.gate == gate)].share.iloc[0] * 100:.0f}% · "
                f"worst {G[(G.view == VIEWS[6][0]) & (G.gate == gate)].share.iloc[0] * 100:.0f}% (remembered)", fontsize=7.2, color=lc.MUTED, ha="left", va="center", clip_on=False)
    ax.set_yticks(range(len(GATES)))
    ax.set_yticklabels([GL[g] for g in GATES])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of respondents whose answer is placed at the gate (Wilson 95%)")
    ax.legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=3)
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.set_title("Where along the gates decision-makers place what they write: asked in the abstract vs remembering their best and worst", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · QL01 content analysis of the Phase 5 gate layer (05_open_ended/codes.csv; one coder, INFERRED) · respondents with a codable answer in each frame · "
              "Q24/Q25 ask about the relationship, so their answers sit at Relationship by the question's frame · separations beyond 1.96 × worst-case SE in outputs/" + f"{OID}_pairs.csv · written answers only (R08) · no respondent given a level or stakeholder type", y=-0.1)
    lc.save(fig, f"{OID}_gates.svg")
    print(G.pivot_table(index="gate_label", columns="view", values="share").to_string())
    print(sep.to_string())


if __name__ == "__main__":
    main()
