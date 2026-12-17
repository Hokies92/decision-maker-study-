#!/usr/bin/env python3
"""L20261216-05 — IS04 chi-square test of homogeneity by industry: the vendor's vertical playbook taken at its word, gate by gate.

Identity, then rotation. A vendor organises by vertical ('financial services buyers want…'). The study publishes seven industry groups.
Taken at its word, the vertical should separate what decision-makers report from Baseline to Case. Industry has never been the focal line of
a lab run. For calibration (rotation, fixed before results) the same procedure is run on three other keys of the vendor's map: level
(combined), function, and headquarters region.

Method: IS04 (Agresti 2013, §3.2) on every one-answer and grid item with an IS04 combination in valid.csv (Q2–Q20), groups n >= 25 (R05;
Media, Entertainment, and Leisure, 14, shown only), one dimension at a time (R06). R15: a test is reported only when every expected count is
>= 5; fallback fixed before results: the item's most common answer among all 319 against every other answer (2 columns); if that still
fails, the item is not tested for that dimension. BH within each dimension. Effect size Cramér's V; the smallest effect each test could
detect with 80% power (Cohen's w) is reported so that 'no difference' reads 'no difference of at least this size'.
Counts reconstructed as round(share × base). Groups, not people (R07).
Writes outputs/L20261216-05_tests.csv, _industry.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261216-05"
DIMS = {"D-INDUSTRY7": "industry (vertical)", "D-LEVEL": "level (combined)", "D-FUNCTION": "function (IT vs business)", "D-REGION": "headquarters region"}
GATE_NAME = {"BASELINE": "Baseline", "ACCESS": "Access", "AGREE": "Agree", "VISION": "Vision", "CASE": "Case"}


def main():
    valid = lc.rd("06_visualization/inventory/valid.csv")
    items = [c.split(":", 1)[1] for c in valid.combo_id if c.startswith("IS04:Q")]
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    gpi = gp.set_index(["item", "cohort"]).sort_index()
    gate_of = gp.drop_duplicates("item").set_index("item").gate.str.upper()
    rows = []
    for dim, dname in DIMS.items():
        groups = [c for c in coh.index if coh.loc[c, "dimension_id"] == dim]
        for it in items:
            allq = gpi.loc[(it, lc.ALL)].dropna(subset=["o"]).sort_values("o")
            opts = list(allq.o)
            modal = float(allq.set_index("o").share_f.idxmax())
            use, tab, shown = [], [], []
            for g in groups:
                q = gpi.loc[(it, g)].dropna(subset=["o"]).set_index("o")
                base = int(round(float(q.base.iloc[0])))
                cnt = [int(round(float(q.share_f.get(o, 0.0)) * base)) for o in opts]
                if base >= lc.MIN_N:
                    use.append(g)
                    tab.append(cnt)
                else:
                    shown.append(f"{coh.loc[g, 'label']} ({base})")
            if len(use) < 2:
                continue
            T = np.array(tab)
            res = lc.chi_test(T)
            form = "full"
            if res is None or not res["expected_ok"]:
                k = opts.index(modal)
                T2 = np.column_stack([T[:, k], T.sum(1) - T[:, k]])
                res = lc.chi_test(T2)
                form = "modal vs rest"
                if res is None or not res["expected_ok"]:
                    rows.append({"dimension": dname, "item": it, "gate": GATE_NAME.get(gate_of[it], gate_of[it]), "item_VERBATIM": lc.short(lc.stem(it, qm) + (" — " + lc.item_text(it, qm) if "_" in it else ""), 160),
                                 "groups": len(use), "form": "not tested (R15)", "chi2": np.nan, "df": np.nan, "p": np.nan, "cramers_v": np.nan, "detectable_w": np.nan,
                                 "min_expected": round(res["min_expected"], 2) if res else np.nan, "modal_answer": modal, "shown_only": "; ".join(shown)})
                    continue
            rows.append({"dimension": dname, "item": it, "gate": GATE_NAME.get(gate_of[it], gate_of[it]), "item_VERBATIM": lc.short(lc.stem(it, qm) + (" — " + lc.item_text(it, qm) if "_" in it else ""), 160),
                         "groups": len(use), "form": form, "chi2": round(res["chi2"], 4), "df": res["df"], "p": float(f"{res['p']:.6g}"), "cramers_v": round(res["cramers_v"], 4),
                         "detectable_w": round(lc.detectable_w(res["n"], res["df"]), 4), "min_expected": round(res["min_expected"], 2), "modal_answer": modal, "shown_only": "; ".join(shown)})
    D = pd.DataFrame(rows)
    D["p_bh"] = np.nan
    for dname in DIMS.values():
        m = (D.dimension == dname) & D.p.notna()
        D.loc[m, "p_bh"] = [float(f"{x:.6g}") for x in lc.bh(D.loc[m, "p"])]
    lc.write_csv(D, f"{OID}_tests.csv")

    def tal(dname):
        d = D[D.dimension == dname]
        t = d[d.p.notna()]
        return d, t, t[t.p_bh < 0.05], t[t.p < 0.05]

    out = []
    for dname in DIMS.values():
        d, t, s, u = tal(dname)
        out.append([f"{dname.split(' ')[0]}_tested", len(t), f"of {len(d)} items; full table {int((t.form == 'full').sum())}, modal vs rest {int((t.form == 'modal vs rest').sum())}; "
                    f"BH < 0.05: {len(s)}; unadjusted p < 0.05: {len(u)}; median V {t.cramers_v.median():.3f}; median detectable w {t.detectable_w.median():.3f}"])
    d, t, s, u = tal(DIMS["D-INDUSTRY7"])
    out += [["industry_bh", len(s), "; ".join(f"{r.item} ({r.gate}) V {r.cramers_v:.2f} BH {r.p_bh:.3g}" for r in s.itertuples()) or "none"],
            ["industry_unadjusted", len(u), "; ".join(f"{r.item} ({r.gate}) V {r.cramers_v:.2f} p {r.p:.3g}" for r in u.sort_values('p').itertuples()) or "none"],
            ["industry_by_gate", "; ".join(f"{g} {int((t.gate == g).sum())} tested, {int((u.gate == g).sum())} p<0.05" for g in GATE_NAME.values()), ""],
            ["industry_groups", "; ".join(f"{coh.loc[c, 'label']} {coh.loc[c, 'n']}" for c in coh.index if coh.loc[c, 'dimension_id'] == 'D-INDUSTRY7'), "Media, Entertainment, and Leisure (14) shown only"],
            ["expected_false_positives", round(0.05 * len(t), 1), "unadjusted tests at 0.05 expected by chance alone, industry"]]
    lc.write_summary(OID, out)

    # ---- visual: per dimension, one row of items ordered by gate; mark = -log10 p (BH-adjusted), marker by form; threshold line
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 5.8))
    order = [i for g in GATE_NAME for i in items if GATE_NAME.get(gate_of[i]) == GATE_NAME[g]]
    x = {it: k for k, it in enumerate(order)}
    sty = {DIMS["D-INDUSTRY7"]: ("o", lc.C2, 70), DIMS["D-LEVEL"]: ("s", lc.C1, 34), DIMS["D-FUNCTION"]: ("^", lc.C3, 34), DIMS["D-REGION"]: ("D", lc.C4, 34)}
    for dname, (m, c, s) in sty.items():
        d = D[(D.dimension == dname) & D.p.notna()]
        ax.scatter([x[i] for i in d["item"]], -np.log10(d.p_bh.clip(lower=1e-12)), marker=m, color=c, edgecolors=lc.INK, lw=0.5, s=s, label=dname, zorder=3 if "industry" in dname else 2,
                   alpha=1 if "industry" in dname else 0.8)
        nt = D[(D.dimension == dname) & D.p.isna()]
        ax.scatter([x[i] for i in nt["item"]], [-0.15] * len(nt), marker="|", color=c, s=40)
    ax.axhline(-np.log10(0.05), color=lc.INK, lw=0.9, ls="--")
    ax.text(len(order) - 0.5, -np.log10(0.05) + 0.06, "BH-adjusted p = 0.05", ha="right", fontsize=8)
    k0 = 0
    for g in GATE_NAME.values():
        k = sum(1 for i in order if GATE_NAME.get(gate_of[i]) == g)
        if k:
            ax.axvline(k0 - 0.5, color=lc.GRID, lw=0.8)
            ax.text(k0 + k / 2 - 0.5, 4.9, g, ha="center", fontsize=9, color=lc.MUTED)
            k0 += k
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(order, rotation=90, fontsize=7.2)
    ax.set_ylabel("−log10 BH-adjusted p (higher = groups differ more surely)")
    ax.set_ylim(-0.4, 6)
    ax.legend(loc="upper left", fontsize=8, frameon=False, ncol=4)
    ax.set_title("Does the vertical separate what decision-makers report? Industry against three other keys, item by item (Baseline → Case)", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IS04 chi-square of homogeneity per item and dimension (R15: full table, else the all-319 modal answer vs the rest; '|' at the bottom = not testable) · BH within each "
                   "dimension · industry groups n >= 25: six of seven · counts reconstructed · groups, not people (R07)", y=-0.07)
    lc.save(fig, f"{OID}_industry.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
