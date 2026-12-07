#!/usr/bin/env python3
"""L20261206-07 — LM06 (new candidate) Cochran–Armitage test for trend along ordered lines: when decision-makers are lined up by
seniority, company size, contact with salespeople or how much their own company sells to businesses, do their answers move
steadily along the line — or do they break from it?

Question: a vendor's segmentation tends to treat seniority and size as ladders: the higher or bigger, the more (or less) of
everything — more authority, harder to reach, more strategic (INFERRED vendor view). Along each ordered line in the cohort
model, which answers rise or fall steadily, and which depart from a straight trend (a group out of line, such as the vice
presidents found least seen in PT13)?
Method: LM06 Cochran–Armitage test for trend in proportions (Cochran 1954; Armitage 1955), with Armitage's partition of the
k−1 df chi-square into a 1-df linear trend and a (k−2)-df departure from trend. Equal-spaced scores 1..k along the order.
Fields: every binary measure with base 319 that the engine passes for a between-group test (IS03 parent item in valid.csv),
read from the Phase 4 gate profile with the derivation rule of the data register (several-answer: share selecting;
frequency: 'Frequently'; agreement and importance: top two; Q13: 'important and a differentiator'; Q18: built the case
themselves, options 4–5), plus three cuts used by earlier runs and named here: Q2 options 1–2 (significantly or moderately
more), Q5 options 3–5 (more than 40% screened, L20261205-03), Q6 options 4+ (3 or more appointments, L20261205-03), Q14
options 1–2 (pitch, S10 IN01). Lines: the five exclusive, tabulated dimensions whose groups have an order (level — combined;
company employees; company revenue; frequency of contact with salespeople; own customers B2C → B2B), using only groups with
n >= 25 (R05; revenue keeps its four usable bands). A cell is reported only when every expected count is >= 5 (R15).
Benjamini–Hochberg across all reported trend tests, and separately across all departure tests. Counts reconstructed as
round(share × n). Groups, not people (R07).
Operation: translation (along an ordered cohort line) across every gate; holistic sweep.
Writes outputs/L20261206-07_trend_tests.csv, outputs/L20261206-07_trend_map.svg, outputs/L20261206-07_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-07"
DIM_SHORT = {"D-LEVEL": "Level (manager → C-level)", "D-EMPLOYEES": "Employees (small → large)", "D-REVENUE": "Revenue (low → high)",
             "D-CONTACTFREQ": "Contact with salespeople (rare → weekly)", "D-SELLSTO": "Own customers (B2C → B2B)"}
EXTRA = {"Q2": ([1, 2], "significantly or moderately more"), "Q5": ([3, 4, 5], "more than 40% screened out"),
         "Q6": (list(range(4, 15)), "3 or more appointments a week"), "Q14": ([1, 2], "agenda is a pitch (options 1–2)"),
         "Q9": ([4], "Frequently"), "Q10": ([4], "Frequently"), "Q16": ([4], "Frequently")}
GATE_ORDER = ["Baseline", "Access", "Agree", "Vision", "Case"]


def fields():
    dr = lc.rd("06_visualization/inventory/data_register.csv")
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    out = []
    for r in dr.itertuples():
        if r.level != "binary" or r.field.startswith("S") or not r.comparable_set.split("|")[2].startswith("319"):
            continue
        parent = r.field.split("__")[0]
        if f"IS03:{parent}" not in valid:
            continue
        out.append((r.field, parent, r.gate, r.field.split("__")[1] if "__" in r.field else "selected"))
    for it, (opts, lab) in EXTRA.items():
        if f"IS03:{it}" in valid:
            gate = dr[dr.field == it].gate.iloc[0]
            out.append((f"{it}__cut", it, gate, lab))
    return out


def share(gp, field, parent, kind, cid):
    q = gp[(gp["item"] == parent) & (gp.cohort == cid)]
    if kind == "selected":
        return float(q.share_f.iloc[0])
    q = q.dropna(subset=["o"])
    if kind == "topbox":
        return float(q[q.o == 4].share_f.sum())
    if kind == "top2":
        lab = q.option_label.str.lower()
        if parent.startswith(("Q3", "Q4", "Q8")):
            return float(q[q.o.isin([3, 4])].share_f.sum())
        # agreement / importance: the two options named 'agree' / 'important' at the positive end
        pos = q[lab.str.contains("strongly agree|^agree|very important|somewhat important", regex=True)]
        return float(pos.share_f.sum())
    if kind == "differentiator":
        return float(q[q.option_label.str.contains("differentiator", case=False)].share_f.sum())
    if kind == "self_built":
        return float(q[q.o.isin([4, 5])].share_f.sum())
    opts, _ = EXTRA[parent]
    return float(q[q.o.isin(opts)].share_f.sum())


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    F = fields()
    rows = []
    for field, parent, gate, kind in F:
        for d, order in lc.ORDERED.items():
            groups = [c for c in order if lc.usable(c, coh)]
            n = np.array([int(coh.loc[c, "n_i"]) for c in groups])
            sh = np.array([share(gp, field, parent, kind, c) for c in groups])
            x = np.round(sh * n)
            t = lc.cochran_armitage(x, n)
            rows.append({"field": field, "item": parent, "gate": gate, "measure": kind if kind not in ("selected",) else "selected",
                         "measure_label": EXTRA[parent][1] if field.endswith("__cut") else kind,
                         "item_text_VERBATIM": lc.short(lc.item_text(parent, qm), 120), "dimension": d, "line": DIM_SHORT[d],
                         "groups_in_order": "; ".join(lc.label(c, coh, short=True) for c in groups), "n": "; ".join(map(str, n)),
                         "shares_in_order": "; ".join(f"{s:.4f}" for s in sh), "z": round(t["z"], 3), "p_trend": t["p_trend"],
                         "chi2_departure": round(t["chi2_departure"], 3), "df_departure": t["df_departure"], "p_departure": t["p_departure"],
                         "min_expected": round(t["min_expected"], 2), "reported": t["expected_ok"],
                         "lowest_group": lc.label(groups[int(np.argmin(sh))], coh, short=True),
                         "highest_group": lc.label(groups[int(np.argmax(sh))], coh, short=True)})
    T = pd.DataFrame(rows)
    rep = T.reported
    T["p_bh_trend"] = np.nan
    T.loc[rep, "p_bh_trend"] = lc.bh(T.loc[rep, "p_trend"].values)
    dep_ok = rep & (T.df_departure > 0)
    T["p_bh_departure"] = np.nan
    T.loc[dep_ok, "p_bh_departure"] = lc.bh(T.loc[dep_ok, "p_departure"].values)

    def cls(r):
        if not r.reported:
            return "not reported (R15)"
        tr = r.p_bh_trend < 0.05
        de = (r.df_departure > 0) and (r.p_bh_departure < 0.05)
        if tr and de:
            return ("rises" if r.z > 0 else "falls") + " + departs"
        if tr:
            return "rises" if r.z > 0 else "falls"
        if de:
            return "departs from trend"
        return "no trend found"
    T["result"] = T.apply(cls, axis=1)
    for c in ["p_trend", "p_departure", "p_bh_trend", "p_bh_departure"]:
        T[c] = T[c].map(lambda v: "" if pd.isna(v) else f"{v:.6f}")
    lc.write_csv(T, f"{OID}_trend_tests.csv")

    R = T[T.reported]
    by_dim = {d: R[R.dimension == d] for d in lc.ORDERED}
    lv = T[T.dimension == "D-LEVEL"]
    vp_low = int((lv.lowest_group == "Vice president").sum())
    vp_high = int((lv.highest_group == "Vice president").sum())
    vp_by_gate = "; ".join(f"{g}: {int((lv[lv.gate == g].lowest_group == 'Vice president').sum())} of {len(lv[lv.gate == g])}" for g in GATE_ORDER)
    sig = R[~R.result.isin(["no trend found"])]
    lc.write_summary(OID, [
        ["fields", len(F), "binary measures, base 319, IS03 parent valid"],
        ["cells_tested", len(T), f"{len(F)} fields × 5 ordered lines"],
        ["cells_reported", int(rep.sum()), "every expected count >= 5 (R15)"],
        ["cells_with_trend_bh", int(R.result.str.contains("rises|falls").sum()), "linear trend, BH < 0.05"],
        ["cells_departing_bh", int(R.result.str.contains("depart").sum()), "departure from trend, BH < 0.05"],
        ["by_line", "; ".join(f"{DIM_SHORT[d]}: {int(x.result.str.contains('rises|falls').sum())} trend, {int(x.result.str.contains('depart').sum())} depart of {len(x)}"
                              for d, x in by_dim.items()), ""],
        ["level_trend_fields", "; ".join(f"{r.field} {r.result} ({r.shares_in_order})" for r in by_dim["D-LEVEL"][by_dim["D-LEVEL"].result.str.contains("rises|falls|depart")].itertuples()) or "none", "manager; director; VP; C-level"],
        ["contact_trend_fields", "; ".join(f"{r.field} {r.result}" for r in by_dim["D-CONTACTFREQ"][by_dim["D-CONTACTFREQ"].result.str.contains("rises|falls|depart")].itertuples()) or "none", ""],
        ["vp_lowest_of_four_levels", vp_low, f"of {len(lv)} level cells (descriptive; one level in four would be lowest by chance about {len(lv) / 4:.0f} times; items within a question are not independent)"],
        ["vp_highest_of_four_levels", vp_high, "descriptive; VP is the smallest level group (n 42), so it is the likeliest to be extreme either way"],
        ["vp_lowest_by_gate", vp_by_gate, "descriptive"],
        ["gates_with_any_trend", "; ".join(f"{g}: {int(R[(R.gate == g)].result.str.contains('rises|falls|depart').sum())} of {len(R[R.gate == g])}" for g in GATE_ORDER), "cells with any BH result, by gate"],
    ])

    # ---- visual: rows = fields with any BH result (others counted in the title); columns = ordered lines; glyph + fill
    lc.setup_plot()
    keep = sorted(set(sig.field), key=lambda f: (GATE_ORDER.index(T[T.field == f].gate.iloc[0]) if T[T.field == f].gate.iloc[0] in GATE_ORDER else 9, f))
    dims = list(lc.ORDERED)
    fig, ax = plt.subplots(figsize=(11.8, 0.34 * max(len(keep), 6) + 2.4))
    sty = {"rises": ("▲", lc.C1, "white"), "falls": ("▼", lc.C2, "white"), "departs from trend": ("∿", "#f0e442", lc.INK),
           "rises + departs": ("▲∿", lc.C1, "white"), "falls + departs": ("▼∿", lc.C2, "white"), "no trend found": ("·", "#f2f2f2", lc.MUTED),
           "not reported (R15)": ("–", "white", lc.MUTED)}
    for yi, f in enumerate(keep):
        for xi, d in enumerate(dims):
            r = T[(T.field == f) & (T.dimension == d)].iloc[0]
            ch, fc, tc = sty[r.result]
            ax.add_patch(plt.Rectangle((xi - 0.46, yi - 0.42), 0.92, 0.84, color=fc, ec=lc.GRID, lw=0.5))
            ab = {"Vice president": "VP", "C-level": "C-level", "Director": "Dir.", "Manager": "Mgr."}.get(r.lowest_group, r.lowest_group[:8])
            ax.text(xi, yi, f"{ch} lowest: {ab}" if "depart" in r.result else ch,
                    ha="center", va="center", fontsize=8 if "depart" not in r.result else 7.2, color=tc, fontweight="bold")
    ax.set_xlim(-0.6, len(dims) - 0.4)
    ax.set_ylim(len(keep) - 0.4, -0.6)
    ax.set_xticks(range(len(dims)))
    ax.set_xticklabels([DIM_SHORT[d].replace(" (", "\n(") for d in dims], fontsize=8.3)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(keep)))
    ax.set_yticklabels([f"{T[T.field == f].gate.iloc[0]} · {f.replace('__cut', '')} {lc.short(T[T.field == f].item_text_VERBATIM.iloc[0], 52)}" for f in keep], fontsize=7.4)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    nt = int(R.result.str.contains("rises|falls").sum())
    nd = int(R.result.str.contains("depart").sum())
    ax.set_title(f"Along ordered lines, {nt} of {len(R)} reported cells move steadily and {nd} break from a straight line (BH < 0.05); "
                 f"{len(F) - len(keep)} of {len(F)} measures show neither on any line", loc="left", fontsize=10, pad=36)
    fig.text(0.01, 0.012, "▲ rises along the order   ▼ falls   ∿ departs from a straight trend (lowest group named)   · no trend found   – not reported (expected count < 5, R15)",
             fontsize=7.8)
    lc.footer(fig, f"{OID} · LM06 Cochran–Armitage trend test with Armitage's partition (Cochran 1954; Armitage 1955) — method candidate · groups n >= 25 only (R05) · "
              "BH across trend tests and across departure tests · groups, not people (R07) · counts reconstructed as round(share × n)", y=0.0)
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    lc.save(fig, f"{OID}_trend_map.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())
    print(sig[["field", "line", "shares_in_order", "z", "p_bh_trend", "p_bh_departure", "result"]].to_string())


if __name__ == "__main__":
    main()
