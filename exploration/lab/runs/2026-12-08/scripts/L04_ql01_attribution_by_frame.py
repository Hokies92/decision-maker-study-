#!/usr/bin/env python3
"""L20261208-04 — QL01 qualitative content analysis, attribution layer: whom do decision-makers credit or blame — the vendor
organisation, the salesperson, the product, or their own company — when they write in the abstract, about their best, and about
their worst?

Questions (VERBATIM, abridged): Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'which 3
companies have sales teams you find MOST / LEAST effective … why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier
relationships, who is your primary point of contact … and why?'.
Method: QL01 qualitative content analysis (Mayring 2014; register method, valid.csv QL01:CODE:attribution), read on the Phase 5
attribution layer (Weiner 1985: who is credited or blamed). One coder (INFERRED), blind-checked in Phase 5.
Unit: the respondent within a frame — a decision-maker attributes to X in a frame if any of their codable answers in that frame
carries the code (codable = carries a valence code). Frames: differentiator (Q21), best (Q22 + Q24), worst (Q23 + Q25); the five
questions are also shown one by one, because the wording of Q22–Q25 asks about sales teams and points of contact (a limit on
any frame contrast). Mirror (best ↔ worst) and translation (abstract → remembered). Frames are separated only beyond the
worst-case standard error (the same people write several frames; 2026-12-03 standard). Written answers only — no survey share on
the same axis (R08). No respondent is given a role level or stakeholder type.
A second vantage for PT08 (abstract in capability nouns vs remembered in people and conduct; so far lexical: L20261204-06, -07)
and PT14 (best as 'we', worst as 'they'; so far pronouns: L20261205-06).
Writes outputs/L20261208-04_attribution.csv, outputs/L20261208-04_frame_pairs.csv, outputs/L20261208-04_attribution.svg,
outputs/L20261208-04_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L04_ql01_attribution_by_frame.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-04"
CODES = ["A-VENDOR", "A-SALESPERSON", "A-PRODUCT", "A-OWN", "A-NONE"]
FR = ["differentiator", "best", "worst"]
ITEMS = ["Q21", "Q22", "Q24", "Q23", "Q25"]


def main():
    codes, base, codable = lc.written_frames()
    fr = lc.rd("05_open_ended/coding_frame.csv")
    lab = dict(zip(fr.code, fr.label))
    att = codes[codes.layer == "attribution"]
    rows = []
    for unit, key, levels, basef in [("frame", "f", FR, lambda k: int(base[k])),
                                     ("question", "item", ITEMS, lambda k: int(codable[codable.answer_id.str.startswith(k + "-")].respid.nunique()))]:
        for lv in levels:
            n = basef(lv)
            for c in CODES:
                k = att[(att[key] == lv) & (att.code == c)].respid.nunique()
                lo, hi = lc.wilson(k / n, n)
                rows.append({"unit": unit, "level": lv, "code": c, "label": lab.get(c, c), "respondents": k, "base": n, "share": round(k / n, 4),
                             "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_attribution.csv")

    F = T[T.unit == "frame"].set_index(["level", "code"])
    prs = []
    for a, b in itertools.combinations(FR, 2):
        for c in CODES:
            ra, rb = F.loc[(a, c)], F.loc[(b, c)]
            pa, pb, se, sep = lc.frame_sep(ra.respondents, ra.base, rb.respondents, rb.base)
            prs.append({"frame_a": a, "frame_b": b, "code": c, "share_a": round(pa, 4), "share_b": round(pb, 4), "worst_case_se": round(se, 4),
                        "separated": sep, "higher": a if pa > pb else b})
    # matched wording: Q22 vs Q23 (sales teams), Q24 vs Q25 (point of contact)
    Q = T[T.unit == "question"].set_index(["level", "code"])
    for a, b in [("Q22", "Q23"), ("Q24", "Q25"), ("Q21", "Q22"), ("Q21", "Q23"), ("Q21", "Q24"), ("Q21", "Q25")]:
        for c in CODES:
            ra, rb = Q.loc[(a, c)], Q.loc[(b, c)]
            pa, pb, se, sep = lc.frame_sep(ra.respondents, ra.base, rb.respondents, rb.base)
            prs.append({"frame_a": a, "frame_b": b, "code": c, "share_a": round(pa, 4), "share_b": round(pb, 4), "worst_case_se": round(se, 4),
                        "separated": sep, "higher": a if pa > pb else b})
    PR = pd.DataFrame(prs)
    lc.write_csv(PR, f"{OID}_frame_pairs.csv")

    def sh(f, c):
        return F.loc[(f, c), "share"]

    def seps(a, b):
        s = PR[(PR.frame_a == a) & (PR.frame_b == b) & PR.separated]
        return "; ".join(f"{lab[r.code]} ({r.higher})" for r in s.itertuples()) or "none"
    lc.write_summary(OID, [
        ["base_differentiator", int(base["differentiator"]), "decision-makers with a codable Q21 answer"],
        ["base_best", int(base["best"]), "codable Q22 or Q24"],
        ["base_worst", int(base["worst"]), "codable Q23 or Q25"],
        ["differentiator_profile", "; ".join(f"{lab[c]} {sh('differentiator', c):.3f}" for c in CODES), "share of decision-makers"],
        ["best_profile", "; ".join(f"{lab[c]} {sh('best', c):.3f}" for c in CODES), ""],
        ["worst_profile", "; ".join(f"{lab[c]} {sh('worst', c):.3f}" for c in CODES), ""],
        ["sep_differentiator_best", int(PR[(PR.frame_a == "differentiator") & (PR.frame_b == "best")].separated.sum()), seps("differentiator", "best")],
        ["sep_differentiator_worst", int(PR[(PR.frame_a == "differentiator") & (PR.frame_b == "worst")].separated.sum()), seps("differentiator", "worst")],
        ["sep_best_worst", int(PR[(PR.frame_a == "best") & (PR.frame_b == "worst")].separated.sum()), seps("best", "worst")],
        ["sep_q22_q23", int(PR[(PR.frame_a == "Q22") & (PR.frame_b == "Q23")].separated.sum()), seps("Q22", "Q23") + " — matched wording: sales teams"],
        ["sep_q24_q25", int(PR[(PR.frame_a == "Q24") & (PR.frame_b == "Q25")].separated.sum()), seps("Q24", "Q25") + " — matched wording: point of contact"],
        ["salesperson_by_question", "; ".join(f"{it} {Q.loc[(it, 'A-SALESPERSON'), 'share']:.3f}" for it in ITEMS), "share of decision-makers answering the question"],
        ["vendor_by_question", "; ".join(f"{it} {Q.loc[(it, 'A-VENDOR'), 'share']:.3f}" for it in ITEMS), ""],
        ["product_by_question", "; ".join(f"{it} {Q.loc[(it, 'A-PRODUCT'), 'share']:.3f}" for it in ITEMS), ""],
        ["sep_q21_vs_each", "; ".join(f"{b}: {int(PR[(PR.frame_a == 'Q21') & (PR.frame_b == b)].separated.sum())}" for b in ["Q22", "Q23", "Q24", "Q25"]),
         "attributions separated between Q21 and each remembered question (of 5)"],
        ["own_company", f"differentiator {sh('differentiator', 'A-OWN'):.3f}; best {sh('best', 'A-OWN'):.3f}; worst {sh('worst', 'A-OWN'):.3f}",
         "decision-makers who credit or blame their own company"],
    ])

    # ---- visual: grouped horizontal bars, frames as hatch + marker, labelled values
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.8), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    sty = {"differentiator": (lc.C6, "", "Q21 differentiator (abstract)"), "best": (lc.C1, "", "best (Q22 + Q24)"), "worst": ("white", "////", "worst (Q23 + Q25)")}
    y = np.arange(len(CODES))
    for k, f in enumerate(FR):
        col, hat, labf = sty[f]
        v = [sh(f, c) * 100 for c in CODES]
        ax.barh(y + (k - 1) * 0.27, v, height=0.25, color=col, ec=lc.C2 if f == "worst" else col, hatch=hat, label=f"{labf}, n {int(base[f])}")
        for i, vv in enumerate(v):
            ax.text(vv + 0.8, i + (k - 1) * 0.27, f"{vv:.0f}%", va="center", fontsize=7.6)
    ax.set_yticks(y)
    ax.set_yticklabels([lab[c] for c in CODES])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of decision-makers in the frame whose answers attribute to …")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title("Frames (respondent within frame)", loc="left", fontsize=9.5)
    ax = axes[1]
    for k, it in enumerate(ITEMS):
        v = [Q.loc[(it, c), "share"] * 100 for c in CODES]
        mk = {"Q21": "o", "Q22": "s", "Q24": "D", "Q23": "v", "Q25": "^"}[it]
        ax.plot(v, y, mk, ms=7, mfc="white" if it in ("Q23", "Q25") else lc.INK, color=lc.INK, label=f"{it} (n {int(Q.loc[(it, CODES[0]), 'base'])})", alpha=0.85)
    ax.set_yticks(y)
    ax.set_yticklabels([])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.set_xlabel("% of decision-makers answering the question")
    ax.legend(loc="lower right", fontsize=8, frameon=False, title="filled = best/abstract; open = worst", title_fontsize=7.5)
    ax.set_title("Question by question (wording differs: Q22/23 sales teams; Q24/25 contacts)", loc="left", fontsize=9.5)
    fig.suptitle(f"Whom decision-makers credit and blame follows the question asked, not best vs worst — best vs worst separated on "
                 f"{int(PR[(PR.frame_a == 'best') & (PR.frame_b == 'worst')].separated.sum())} of 5 attributions;\nsales-team questions (Q22/Q23) name the vendor "
                 f"organisation, contact questions (Q24/Q25) the salesperson; in the abstract (Q21) decision-makers split between the two", x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · QL01 qualitative content analysis, attribution layer (Mayring 2014; Weiner 1985) · one coder (INFERRED), blind-checked in Phase 5 · "
              "codable answers only · frames separated only beyond the worst-case SE (same people write several frames) · written answers only (R08) · "
              "no role level or stakeholder type on any respondent", y=0.0)
    fig.tight_layout(rect=(0, 0.04, 1, 0.92))
    lc.save(fig, f"{OID}_attribution.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
