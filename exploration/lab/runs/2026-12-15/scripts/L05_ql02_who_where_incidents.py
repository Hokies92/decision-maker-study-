#!/usr/bin/env python3
"""L20261215-05 — QL02 critical incident technique, read as WHO acts × WHERE along the gates × effective or ineffective: when decision-makers
remember their most and least effective sales teams, is the salesperson blamed at the meeting and the vendor organisation credited after the sale?

Lead named on 2026-12-14 for PT44 / PT46 (credit and blame land on different shoulders): read the gate codes of the same answers. The gate
layer of the primary-contact questions (Q24/Q25) is set by the question — nearly every answer sits at 'Relationship' (L20261215-04) — so
the lead is read where gates vary: the sales-team questions Q22 (most effective) and Q23 (least effective). Critical incidents (Flanagan
1954) are located by two Phase 5 layers of the same answer: attribution (A-SALESPERSON, A-VENDOR; A-PRODUCT and A-OWN shown) and gate.
Test, stated before results: within each frame, answers attributed to exactly one of salesperson / vendor organisation, crossed with the gate
(Agree; Vision or Case; Relationship; none) — chi-square of homogeneity reported only if every expected count >= 5 (R15); else Fisher's exact
test on Agree vs every other gate (2 × 2). Answers attributed to both are shown, not tested (one answer cannot sit in two rows of a test).
Mirror: the share of salesperson-attributed answers placed at the meeting, best vs worst, separated only beyond 1.96 × the worst-case SE
(lab_common.frame_sep). Contact questions (Q24/Q25) shown for the attribution mix only. Written answers only (R08); one coder (INFERRED).
Writes outputs/L20261215-05_incidents.csv, _tests.csv, _who_where.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-05"
GB = {"G-AGREE": "Agree (meeting)", "G-VISION": "Vision or Case", "G-CASE": "Vision or Case", "G-RELATIONSHIP": "Relationship", "G-NONE": "no gate named",
      "G-TARGET": "Target or Access", "G-ACCESS": "Target or Access"}
GORDER = ["Target or Access", "Agree (meeting)", "Vision or Case", "Relationship", "no gate named"]
WHO = {"A-SALESPERSON": "salesperson", "A-VENDOR": "vendor organisation", "A-PRODUCT": "product", "A-OWN": "own company"}
FRAMES = [("Q22", "most effective sales team"), ("Q23", "least effective sales team"), ("Q24", "best relationship: contact"), ("Q25", "worst relationship: contact")]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "QL02:CODE:attribution" in valid and "QL02:CODE:gate" in valid
    codes, base, codable = lc.written_frames()
    rows = []
    for item, fname in FRAMES:
        c = codes[codes["item"] == item]
        for aid, a in c.groupby("answer_id"):
            who = sorted({WHO[x] for x in a[a.layer == "attribution"].code if x in WHO})
            gate = a[(a.layer == "gate") & (a.primary == "True")].code
            gate = GB[gate.iloc[0]] if len(gate) else "no gate named"
            rows.append({"answer_id": aid, "respid": a.respid.iloc[0], "item": item, "frame": fname, "who": " + ".join(who) if who else "none coded",
                         "single_who": who[0] if len(who) == 1 else ("both" if set(who) >= {"salesperson", "vendor organisation"} else ("+".join(who) if who else "none")),
                         "gate": gate, "behaviours": "; ".join(sorted(a[a.layer == "behaviour"].code))})
    A = pd.DataFrame(rows)
    lc.write_csv(A.drop(columns=["respid"]), f"{OID}_incidents.csv")

    from scipy.stats import fisher_exact
    tests = []
    for item, fname in FRAMES[:2]:
        d = A[(A["item"] == item) & A.single_who.isin(["salesperson", "vendor organisation"])]
        tab = pd.crosstab(d.single_who, d.gate).reindex(index=["salesperson", "vendor organisation"], columns=[g for g in GORDER if g != "Target or Access"], fill_value=0)
        ct = lc.chi_test(tab.to_numpy())
        rec = {"frame": fname, "item": item, "answers_tested": int(tab.to_numpy().sum()), "table": " | ".join(f"{w}: " + ", ".join(f"{g} {tab.loc[w, g]}" for g in tab.columns) for w in tab.index)}
        if ct and ct["expected_ok"]:
            rec.update({"test": "chi-square 2 × 4", "stat": round(ct["chi2"], 3), "df": ct["df"], "p": f"{ct['p']:.4g}", "min_expected": round(ct["min_expected"], 2), "effect": f"Cramér's V {ct['cramers_v']:.3f}"})
        else:
            t2 = np.array([[tab.loc[w, "Agree (meeting)"], tab.loc[w].sum() - tab.loc[w, "Agree (meeting)"]] for w in tab.index])
            orr, p = fisher_exact(t2)
            rec.update({"test": f"Fisher exact, Agree vs other gates (2 × 4 failed R15: min expected {ct['min_expected']:.2f})" if ct else "Fisher exact", "stat": "", "df": "",
                        "p": f"{p:.4g}", "min_expected": "", "effect": f"odds ratio (salesperson vs organisation, at the meeting) {orr:.3f}"})
        tests.append(rec)
    # mirror: salesperson-attributed answers at the meeting, best vs worst (answers; worst-case SE)
    sp = {}
    for item, fname in FRAMES[:2]:
        d = A[(A["item"] == item) & A.who.str.contains("salesperson")]
        sp[item] = (int((d.gate == "Agree (meeting)").sum()), len(d))
    vo = {}
    for item, fname in FRAMES[:2]:
        d = A[(A["item"] == item) & A.who.str.contains("vendor organisation")]
        vo[item] = (int((d.gate == "Relationship").sum()), len(d))
    p1, p2, se, sep = lc.frame_sep(sp["Q22"][0], sp["Q22"][1], sp["Q23"][0], sp["Q23"][1])
    q1, q2, se2, sep2 = lc.frame_sep(vo["Q22"][0], vo["Q22"][1], vo["Q23"][0], vo["Q23"][1])
    tests.append({"frame": "best vs worst (team)", "item": "Q22 vs Q23", "answers_tested": sp["Q22"][1] + sp["Q23"][1], "test": "worst-case SE separation",
                  "table": f"salesperson-attributed answers at the meeting: best {sp['Q22'][0]}/{sp['Q22'][1]}, worst {sp['Q23'][0]}/{sp['Q23'][1]}",
                  "stat": round(p1 - p2, 4), "effect": f"worst-case SE {se:.4f}; separated {sep}"})
    tests.append({"frame": "best vs worst (team)", "item": "Q22 vs Q23", "answers_tested": vo["Q22"][1] + vo["Q23"][1], "test": "worst-case SE separation",
                  "table": f"organisation-attributed answers at Relationship: best {vo['Q22'][0]}/{vo['Q22'][1]}, worst {vo['Q23'][0]}/{vo['Q23'][1]}",
                  "stat": round(q1 - q2, 4), "effect": f"worst-case SE {se2:.4f}; separated {sep2}"})
    T = pd.DataFrame(tests)
    lc.write_csv(T, f"{OID}_tests.csv")

    def mix(item):
        d = A[A["item"] == item]
        return "; ".join(f"{k} {v}" for k, v in d.who.value_counts().items())

    def cross(item):
        d = A[(A["item"] == item) & A.single_who.isin(["salesperson", "vendor organisation"])]
        t = pd.crosstab(d.single_who, d.gate)
        return "; ".join(f"{w} at {g} {int(t.loc[w, g])}" for w in t.index for g in GORDER if g in t.columns and t.loc[w, g] > 0)
    top_sp_meeting_worst = A[(A["item"] == "Q23") & A.who.str.contains("salesperson") & (A.gate == "Agree (meeting)")].behaviours.str.split("; ").explode().value_counts().head(5)
    lc.write_summary(OID, [
        ["answers", "; ".join(f"{i} {int((A['item'] == i).sum())}" for i, _ in FRAMES), "codable answers per question"],
        ["who_mix", " | ".join(f"{i}: {mix(i)}" for i, _ in FRAMES), "attribution codes per answer"],
        ["team_best_cross", cross("Q22"), "answers attributed to exactly one of salesperson / organisation, by gate"],
        ["team_worst_cross", cross("Q23"), ""],
        ["test_best", f"{T.iloc[0].test}: p {T.iloc[0].p}", T.iloc[0].effect],
        ["test_worst", f"{T.iloc[1].test}: p {T.iloc[1].p}", T.iloc[1].effect],
        ["salesperson_at_meeting", f"best {sp['Q22'][0]}/{sp['Q22'][1]} ({p1:.3f}); worst {sp['Q23'][0]}/{sp['Q23'][1]} ({p2:.3f})", f"worst-case SE {se:.4f}; separated {sep}"],
        ["organisation_at_relationship", f"best {vo['Q22'][0]}/{vo['Q22'][1]} ({q1:.3f}); worst {vo['Q23'][0]}/{vo['Q23'][1]} ({q2:.3f})", f"worst-case SE {se2:.4f}; separated {sep2}"],
        ["worst_salesperson_meeting_behaviours", "; ".join(f"{k} {v}" for k, v in top_sp_meeting_worst.items()), "behaviour codes in the worst team answers blamed on the salesperson at the meeting"],
        ["contact_gate_relationship", f"Q24 {(A[A['item'] == 'Q24'].gate == 'Relationship').mean():.3f}; Q25 {(A[A['item'] == 'Q25'].gate == 'Relationship').mean():.3f}", "contact questions: the gate is set by the question"],
    ])

    # ---- visual: per frame, stacked bars of gate within each 'who' (salesperson / organisation / both); counts labelled; hatching by gate
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8), sharey=True, gridspec_kw={"wspace": 0.15})
    hatch = {"Target or Access": "xx", "Agree (meeting)": "", "Vision or Case": "..", "Relationship": "//", "no gate named": "\\\\"}
    col = {"Target or Access": lc.C4, "Agree (meeting)": lc.C2, "Vision or Case": lc.C5, "Relationship": lc.C1, "no gate named": "#bbbbbb"}
    whos = ["salesperson", "vendor organisation", "both", "product"]
    for ax, (item, fname) in zip(axes, FRAMES[:2]):
        d = A[A["item"] == item]
        yy = np.arange(len(whos))
        left = np.zeros(len(whos))
        tot = np.array([max(1, int((d.single_who == w).sum())) for w in whos], float)
        # answers attributed only to the product appear in 'product'; product together with others are left out of the bars (counted in the data file)
        for g in GORDER:
            v = np.array([int(((d.single_who == w) & (d.gate == g)).sum()) for w in whos], float)
            ax.barh(yy, v / tot, left=left, color=col[g], hatch=hatch[g], edgecolor=lc.INK, lw=0.4, label=g)
            for i, (l, x, c) in enumerate(zip(left, v / tot, v)):
                if c >= 3:
                    ax.text(l + x / 2, i, f"{int(c)}", ha="center", va="center", fontsize=7.5, color="white" if g in ("Agree (meeting)", "Relationship") else lc.INK)
            left += v / tot
        for i, w in enumerate(whos):
            ax.text(1.01, i, f"n {int((d.single_who == w).sum())}", va="center", fontsize=8, clip_on=False)
        ax.set_yticks(yy)
        ax.set_yticklabels(whos)
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        ax.set_title(f"{item} — {fname}", loc="left", fontsize=9.5)
        ax.set_xlabel("share of the answers attributed to …, by gate (counts in bars)", fontsize=8.5)
    axes[1].legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(-0.1, -0.16), ncol=5)
    fig.suptitle("Who is credited or blamed, and where along the gates: remembered most and least effective sales teams", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · QL02 critical incidents (Flanagan 1954) located by two Phase 5 layers of the same answer (attribution × primary gate; one coder, INFERRED) · "
              "'both' = answer attributed to salesperson and organisation (shown, not tested) · tests in outputs/" + f"{OID}_tests.csv · written answers only (R08)", y=-0.1)
    lc.save(fig, f"{OID}_who_where.svg")
    print(T.to_string())


if __name__ == "__main__":
    main()
