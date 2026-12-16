#!/usr/bin/env python3
"""L20261215-01 — IS02 source significance flags at the Target gate, read as given (identity) and re-tested under the lab's rules.

The lab has never read the Target gate through the publisher's own eyes. The source tables carry a significance comment for each
Target item × banner dimension (02_data_inventory/significance.csv): this is how the study's author saw who the decision-makers are —
how their decision stages (S5; S6 for business decision-makers in IT decisions), level, company size and contact with salespeople differ
across the published groups. Identity: take that reading as given. Then re-test each flagged or unflagged cell under the lab's rules:
groups below n = 25 on the item's own base dropped (R05), non-overlapping groups of one dimension only (R06), chi-square of homogeneity
on reconstructed counts reported only when every expected count is >= 5 (R15), Benjamini–Hochberg across all re-tests (IS06).
Effect size: Cramér's V and the uncertainty coefficient U = I(group; answer) / H(answer) — the share of the uncertainty about the
answer removed by knowing the group (Theil 1970), descriptive only.
Cells excluded before results (definitional): an item crossed with the dimension it defines or is asked within (S2 IT level × the level
and function dimensions; S3 likewise; S6, asked of business decision-makers only, × function and IT level; S7 revenue × revenue;
S8 employees × employees; S10 contact × contact; S11 own customers × own customers). Items: every Target item with an IS02 combination
in valid.csv (S2, S3, S2_S3_combined, S5_1–S5_5, S6_1–S6_5, S7_Revenue, S8_Bucketed, S10, S11); S5_6, S6_6, S6_7 (zero everywhere) skipped.
Writes outputs/L20261215-01_flags.csv, _flags.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-01"
ITEMS = ["S5_1", "S5_2", "S5_3", "S5_4", "S5_5", "S6_1", "S6_2", "S6_3", "S6_4", "S6_5", "S2", "S3", "S2_S3_combined", "S7_Revenue", "S8_Bucketed", "S10", "S11"]
DIMS = ["D-FUNCTION", "D-LEVEL-IT", "D-LEVEL-BUS", "D-LEVEL", "D-COUNTRY", "D-REGION", "D-INDUSTRY7", "D-EMPLOYEES", "D-REVENUE", "D-CONTACTFREQ", "D-SELLSTO"]
DEFINITIONAL = {
    "S2": {"D-FUNCTION", "D-LEVEL-IT", "D-LEVEL-BUS", "D-LEVEL"}, "S3": {"D-FUNCTION", "D-LEVEL-IT", "D-LEVEL-BUS", "D-LEVEL"},
    "S2_S3_combined": {"D-LEVEL", "D-LEVEL-IT", "D-LEVEL-BUS"}, "S7_Revenue": {"D-REVENUE"}, "S8_Bucketed": {"D-EMPLOYEES"},
    "S10": {"D-CONTACTFREQ"}, "S11": {"D-SELLSTO"},
    **{f"S6_{i}": {"D-FUNCTION", "D-LEVEL-IT"} for i in range(1, 6)},
}
DIM_SHORT = lc.DIM_TAG
ITEM_SHORT = {"S5_1": "S5_1 budgets", "S5_2": "S5_2 requirements", "S5_3": "S5_3 choosing vendors", "S5_4": "S5_4 authorizing", "S5_5": "S5_5 RFP",
              "S6_1": "S6_1 IT budgets (bus.)", "S6_2": "S6_2 IT strategy (bus.)", "S6_3": "S6_3 IT vendors (bus.)", "S6_4": "S6_4 IT purchases (bus.)",
              "S6_5": "S6_5 IT projects (bus.)", "S2": "S2 IT level", "S3": "S3 business level", "S2_S3_combined": "S2/S3 level (combined)",
              "S7_Revenue": "S7 revenue", "S8_Bucketed": "S8 employees", "S10": "S10 contact with salespeople", "S11": "S11 own customers"}


def table(gp, item, groups, several):
    rows, used = [], []
    for g in groups:
        q = gp[(gp["item"] == item) & (gp.cohort == g)]
        if q.empty or q.share_f.isna().all():
            continue
        base = int(round(float(q.base.iloc[0]))) if q.base.iloc[0] else 0
        if base < lc.MIN_N:
            continue
        if several:
            s = float(q.share_f.iloc[0])
            k = int(round(s * base))
            rows.append([k, base - k])
        else:
            q = q.dropna(subset=["o"]).sort_values("o")
            rows.append([int(round(float(s) * base)) for s in q.share_f])
        used.append(g)
    return np.array(rows, float), used


def unc_coef(T):
    T = T[:, T.sum(0) > 0]
    N = T.sum()
    pj = T.sum(0) / N
    pi = T.sum(1) / N
    P = T / N
    with np.errstate(divide="ignore", invalid="ignore"):
        mi = np.nansum(P * np.log(P / np.outer(pi, pj)))
    h = -np.sum(pj[pj > 0] * np.log(pj[pj > 0]))
    return float(mi / h) if h > 0 else float("nan")


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sig = lc.rd("02_data_inventory/significance.csv")
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    rows = []
    for it in ITEMS:
        assert f"IS02:{it}" in valid, it
        several = reg.loc[it, "answer_format"] == "several" if it in reg.index else it.startswith(("S5_", "S6_"))
        for d in DIMS:
            src = sig[(sig.block_item_id == it) & (sig.dimension_id == d)]
            state = src.state.iloc[0] if len(src) else "no flag in source"
            rec = {"item": it, "item_short": ITEM_SHORT[it], "item_label_VERBATIM": lc.item_text(it, qm), "dimension_id": d, "dimension": DIM_SHORT[d],
                   "source_state": state, "source_cell": f"{src.sheet.iloc[0]}!{src.cell.iloc[0]}" if len(src) else ""}
            if it in DEFINITIONAL and d in DEFINITIONAL[it]:
                rec.update({"lab_status": "definitional (excluded before results)"})
                rows.append(rec)
                continue
            groups = [c for c in coh.index if coh.loc[c, "dimension_id"] == d]
            T, used = table(gp, it, groups, several)
            rec["groups_n25"] = len(used)
            rec["groups"] = "; ".join(f"{coh.loc[g, 'label']} ({int(T[i].sum())})" for i, g in enumerate(used))
            if len(used) < 2:
                rec["lab_status"] = "not testable (fewer than 2 groups with n >= 25)"
                rows.append(rec)
                continue
            ct = lc.chi_test(T)
            if ct is None:
                rec["lab_status"] = "not testable (degenerate table)"
                rows.append(rec)
                continue
            rec.update({"chi2": round(ct["chi2"], 3), "df": ct["df"], "p": ct["p"], "min_expected": round(ct["min_expected"], 2),
                        "r15_expected_ok": ct["expected_ok"], "cramers_v": round(ct["cramers_v"], 4), "uncertainty_coefficient": round(unc_coef(T), 4),
                        "n_tested": ct["n"], "lab_status": "tested" if ct["expected_ok"] else "R15 fails (expected count < 5): not reported as a test"})
            rows.append(rec)
    D = pd.DataFrame(rows)
    t = D.lab_status == "tested"
    D.loc[t, "p_bh"] = lc.bh(D.loc[t, "p"].values)
    D["p"] = D.p.map(lambda x: "" if pd.isna(x) else f"{x:.5g}")
    D["p_bh"] = D.p_bh.map(lambda x: "" if pd.isna(x) else f"{x:.5g}")

    def verdict(r):
        if r.lab_status != "tested":
            return "source " + ("flag" if r.source_state == "significant" else r.source_state) + " · lab: " + r.lab_status.split(" (")[0]
        lab = float(r.p_bh) < 0.05
        src = r.source_state == "significant"
        return {(True, True): "both: differ", (True, False): "source only", (False, True): "lab only", (False, False): "neither"}[(src, lab)]
    D["agreement"] = D.apply(verdict, axis=1)
    lc.write_csv(D, f"{OID}_flags.csv")

    T_ = D[D.lab_status == "tested"]
    src_sig = D[D.source_state == "significant"]
    defin = D[D.lab_status.str.startswith("definitional")]
    s5 = T_[T_["item"].str.startswith("S5_")]
    s6 = T_[T_["item"].str.startswith("S6_")]

    def lst(df):
        return "; ".join(f"{r.item_short} × {r.dimension} (V {r.cramers_v}, U {r.uncertainty_coefficient}, BH p {float(r.p_bh):.3g})" for r in df.itertuples()) or "none"
    both = T_[T_.agreement == "both: differ"]
    src_only = T_[T_.agreement == "source only"]
    lab_only = T_[T_.agreement == "lab only"]
    src_sig_nontest = src_sig[src_sig.lab_status != "tested"]
    s5_max = s5.sort_values("uncertainty_coefficient", ascending=False).head(3)
    lc.write_summary(OID, [
        ["cells", len(D), f"{len(ITEMS)} items × {len(DIMS)} dimensions"],
        ["definitional", len(defin), "excluded before results"],
        ["source_flags", len(src_sig), "source comment 'significant relationship'"],
        ["source_flags_on_definitional", int((defin.source_state == 'significant').sum()), "flags the source places on an item crossed with the dimension it defines"],
        ["tested", len(T_), "n >= 25 groups, R06, R15 met"],
        ["r15_fails", int(D.lab_status.str.startswith("R15").sum()), "expected count < 5: no test reported"],
        ["both_differ", len(both), lst(both)],
        ["source_only", len(src_only), lst(src_only)],
        ["lab_only", len(lab_only), lst(lab_only)],
        ["neither", int((T_.agreement == "neither").sum()), ""],
        ["source_flag_not_testable", len(src_sig_nontest), "; ".join(f"{r.item_short} × {r.dimension} ({r.lab_status.split(' (')[0]})" for r in src_sig_nontest.itertuples()) or "none"],
        ["s5_tested", len(s5), f"BH < 0.05: {int((s5.p_bh.astype(float) < 0.05).sum())}"],
        ["s5_largest_u", "; ".join(f"{r.item_short} × {r.dimension} U {r.uncertainty_coefficient}" for r in s5_max.itertuples()), "largest uncertainty coefficients for decision stages"],
        ["s5_median_u", round(float(s5.uncertainty_coefficient.median()), 4), "median share of the uncertainty about a decision stage removed by knowing the group"],
        ["s6_tested", len(s6), f"BH < 0.05: {int((s6.p_bh.astype(float) < 0.05).sum())}"],
    ])

    # ---- visual: items × dimensions grid; glyph = agreement (letters and shapes, not colour alone)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.5, 8.2))
    sty = {"both: differ": ("●", lc.C1), "source only": ("S", lc.C2), "lab only": ("L", lc.C3), "neither": ("·", lc.MUTED)}
    for yi, it in enumerate(ITEMS):
        for xi, d in enumerate(DIMS):
            r = D[(D["item"] == it) & (D.dimension_id == d)].iloc[0]
            if r.lab_status.startswith("definitional"):
                ax.add_patch(plt.Rectangle((xi - 0.45, yi - 0.4), 0.9, 0.8, facecolor="#eeeeee", edgecolor="none", hatch="///"))
                if r.source_state == "significant":
                    ax.text(xi, yi, "s", ha="center", va="center", fontsize=8, color=lc.MUTED)
                continue
            if r.lab_status == "tested":
                ch, col = sty[r.agreement]
                ax.text(xi, yi - 0.02, ch, ha="center", va="center", fontsize=13 if ch == "●" else 11, color=col, fontweight="bold")
                ax.text(xi, yi + 0.33, f"V {r.cramers_v:.2f}", ha="center", va="center", fontsize=6, color=lc.MUTED)
            else:
                ax.text(xi, yi, "?" if r.source_state == "significant" else "–", ha="center", va="center", fontsize=10, color=lc.C2 if r.source_state == "significant" else lc.MUTED)
    ax.set_xticks(range(len(DIMS)))
    ax.set_xticklabels([DIM_SHORT[d] for d in DIMS], rotation=30, ha="right")
    ax.set_yticks(range(len(ITEMS)))
    ax.set_yticklabels([ITEM_SHORT[i] for i in ITEMS])
    ax.set_xlim(-0.6, len(DIMS) - 0.4)
    ax.set_ylim(len(ITEMS) - 0.5, -0.6)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    for y in (4.5, 9.5):
        ax.axhline(y, color=lc.GRID, lw=0.8)
    ax.set_title("Who decision-makers are, as the study's publisher flagged it (Target gate) — and what survives n ≥ 25, expected ≥ 5 and BH", loc="left", fontsize=10.5)
    fig.text(0.01, 0.015, "●  flagged by the source and holds (BH p < 0.05)    S  flagged by the source only    L  holds in the lab only    ·  neither    "
             "?  source flag, not testable here (groups < 25 or expected < 5)    –  no flag, not testable    hatched: definitional (s = source flag on it)    V = Cramér's V", fontsize=8)
    lc.footer(fig, f"{OID} · IS02 source significance flags (02_data_inventory/significance.csv) re-tested: chi-square of homogeneity on reconstructed counts (round(share × base)), "
              "non-overlapping groups of one dimension, n >= 25 on the item's base (R05, R06), every expected count >= 5 (R15), Benjamini–Hochberg across re-tests · groups, not people", y=0.0)
    lc.save(fig, f"{OID}_flags.svg")
    print(D[["item", "dimension", "source_state", "lab_status", "p_bh", "cramers_v", "uncertainty_coefficient", "agreement"]].to_string())


if __name__ == "__main__":
    main()
