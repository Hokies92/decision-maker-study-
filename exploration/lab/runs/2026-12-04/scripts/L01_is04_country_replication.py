#!/usr/bin/env python3
"""L20261204-01 — IS04 chi-square test of homogeneity by headquarters country: does the 2026-12-03 country result replicate?

Why: the 2026-12-03 brief (Finding 6, 'new, needs confirming') found one significant group difference among nine
groupings — 'meetings are frequently valuable' (Q9) by headquarters country (France 35%, UK 4%). The brief named what
would confirm or overturn it: 'the same country pattern on related measures (Q10 follow-on meetings, Q14 meeting
agenda, Q8 preparation)'. This script runs exactly that family, fixed before looking at the results.

Combinations (valid.csv, valid_with_condition R06): IS04:Q10, IS04:Q14, IS04:Q8_1 … IS04:Q8_7.
Operation: ROTATION — the same line of demarcation (country) turned onto other items and gates (Agree, Vision).
Groups: France, Germany, United Kingdom, United States (n >= 25; Canada n = 7 shown nowhere in tests, R05).
Bands fixed in advance: frequency items Never+Rarely / Occasionally / Frequently; Q14 options 1 / 2 / 3 / 4+5.
If any expected count is below 5 (R15) the item falls back to 'top category vs rest' and says so.
Family: 9 tests, Benjamini–Hochberg (IS06 logic) inside the family. Q9 is re-run as the reference, outside the family.
Response-style control (Harzing 2006): a country that ticks the top box more on everything would also lead on
negatively worded items. Control set, fixed in advance: Q12_1, Q12_2, Q12_4, Q12_8 (agree + strongly agree) — the
vendor material is useless, too much, style over substance, scanned and thrown away. Reported, not tested.
Counts are reconstructed as round(share × n). Group-level only; no respondent is given a country, level or function.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L01_is04_country_replication.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261204-01"
COUNTRIES = ["C-COUNTRY-FRANCE", "C-COUNTRY-GERMANY", "C-COUNTRY-UNITED-KINGDOM", "C-COUNTRY-UNITED-STATES"]
FAMILY = ["Q10", "Q14"] + [f"Q8_{i}" for i in range(1, 8)]
REFERENCE = ["Q9"]
FREQ_BANDS = [[1.0, 2.0], [3.0], [4.0]]
Q14_BANDS = [[1.0], [2.0], [3.0], [4.0, 5.0]]
CONTROL = ["Q12_1", "Q12_2", "Q12_4", "Q12_8"]


def table(gp, coh, item, bands):
    T = []
    for c in COUNTRIES:
        n = int(coh.loc[c, "n_i"])
        q = gp[(gp["item"] == item) & (gp.cohort == c)].set_index("o").share_f
        T.append([round(sum(float(q.get(o, 0.0)) for o in b) * n) for b in bands])
    return np.array(T, float)


def top_share(gp, item, cohort, opts):
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)].set_index("o").share_f
    return float(sum(float(q.get(o, 0.0)) for o in opts))


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    rows = []
    for item in FAMILY + REFERENCE:
        bands = Q14_BANDS if item == "Q14" else FREQ_BANDS
        top_opts = [4.0, 5.0] if item == "Q14" else [4.0]
        top_label = "try to understand / partner (options 4–5)" if item == "Q14" else "Frequently"
        res = lc.chi_test(table(gp, coh, item, bands))
        banding = "4 bands" if item == "Q14" else "3 bands"
        if not res["expected_ok"]:
            res = lc.chi_test(table(gp, coh, item, [[o for b in bands[:-1] for o in b], bands[-1]]))
            banding = "fallback: top band vs rest"
        r = {"item": item, "gate": gp[gp["item"] == item].gate.iloc[0], "wording_VERBATIM": lc.item_text(item, qm),
             "role": "family" if item in FAMILY else "reference (2026-12-03 result)", "banding": banding,
             "band_shown": top_label}
        for c in COUNTRIES:
            r[f"top_{coh.loc[c, 'label'].replace(' ', '_')}"] = round(top_share(gp, item, c, top_opts), 4)
        r.update({"chi2": round(res["chi2"], 3), "df": res["df"], "p": res["p"], "min_expected": round(res["min_expected"], 2),
                  "expected_ok": res["expected_ok"], "cramers_v": round(res["cramers_v"], 3), "n": res["n"]})
        rows.append(r)
    D = pd.DataFrame(rows)
    fam = D.role == "family"
    ok = fam & D.expected_ok
    D["p_bh_family"] = np.nan
    D.loc[ok, "p_bh_family"] = lc.bh(D.loc[ok, "p"].values)
    D["p"] = D.p.round(5)
    D["p_bh_family"] = D.p_bh_family.round(5)
    D["differs_after_bh"] = D.p_bh_family < 0.05
    tops = [c for c in D.columns if c.startswith("top_")]
    D["highest_country"] = D[tops].idxmax(axis=1).str.replace("top_", "").str.replace("_", " ")
    D["lowest_country"] = D[tops].idxmin(axis=1).str.replace("top_", "").str.replace("_", " ")
    lc.write_csv(D, f"{OID}_country_family.csv")

    C = []
    for item in CONTROL:
        r = {"item": item, "wording_VERBATIM": lc.item_text(item, qm), "measure": "Agree + Strongly agree"}
        for c in COUNTRIES:
            r[f"agree_{coh.loc[c, 'label'].replace(' ', '_')}"] = round(top_share(gp, item, c, [3.0, 4.0]), 4)
        C.append(r)
    C = pd.DataFrame(C)
    ags = [c for c in C.columns if c.startswith("agree_")]
    C["highest_country"] = C[ags].idxmax(axis=1).str.replace("agree_", "").str.replace("_", " ")
    lc.write_csv(C, f"{OID}_response_style_control.csv")

    famD = D[fam]
    n_sig = int(famD.differs_after_bh.sum())
    n_test = int(famD.expected_ok.sum())
    fr_high = int((famD.highest_country == "France").sum())
    ref = D[D.role != "family"].iloc[0]
    lc.write_summary(OID, [
        ["family_tests", len(famD), "Q10, Q14, Q8_1–Q8_7; fixed before looking"],
        ["family_testable_after_R15", n_test, "expected counts >= 5 (with fallback banding where needed)"],
        ["family_significant_after_bh", n_sig, "Benjamini–Hochberg within the family, alpha 0.05"],
        ["family_items_where_france_highest", fr_high, "top band share"],
        ["reference_Q9_p", ref.p, "re-run of the 2026-12-03 result, 3 bands"],
        ["control_items_where_france_highest", int((C.highest_country == "France").sum()), "of 4 negatively worded Q12 items"],
    ])

    # ---- visual: dot plot of top-band share by country, per item, with test result on the right
    lc.setup_plot()
    P = D.copy()
    P["label"] = [f"{it} · {lc.short(lc.fragment(it, qm), 46)}" for it in P["item"]]
    fig, (ax, axr) = plt.subplots(1, 2, figsize=(10.5, 6.4), gridspec_kw={"width_ratios": [3.2, 1.25]}, sharey=True)
    markers = {"France": ("o", lc.C1), "Germany": ("s", lc.C2), "United Kingdom": ("^", lc.C3), "United States": ("D", lc.C4)}
    for k, (cname, (m, col)) in enumerate(markers.items()):
        col_id = "top_" + cname.replace(" ", "_")
        ax.scatter(P[col_id] * 100, range(len(P)), marker=m, s=46, facecolor=col if k % 2 == 0 else "none", edgecolor=col, lw=1.4, label=cname, zorder=3)
    for y in range(len(P)):
        ax.axhline(y, color=lc.GRID, lw=0.6, zorder=0)
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels(P.label, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("% of the country's respondents in the top band — 'Frequently' (Q14: options 4–5)")
    ax.set_xlim(0, 80)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=4, fontsize=8, frameon=False, title="Headquarters country", title_fontsize=8)
    ax.axhline(len(P) - 1.5, color=lc.INK, lw=0.8, ls=":")
    ax.text(79, len(P) - 1.05, "reference: the 2026-12-03 result", ha="right", fontsize=7.5, color=lc.MUTED)
    for y, r in enumerate(P.itertuples()):
        if r.role == "family":
            txt = (f"p(BH) {r.p_bh_family:.3f}" if r.expected_ok else "not testable (R15)") + f"\nV {r.cramers_v:.2f}"
            mark = ("differs" if r.differs_after_bh else "no difference") + (" (top band vs rest)" if r.banding.startswith("fallback") else "")
        else:
            txt = f"p {r.p:.4f}\nV {r.cramers_v:.2f}"
            mark = "reference"
        axr.text(0.02, y, f"{mark}: {txt.replace(chr(10), ' · ')}", va="center", fontsize=7.8,
                 fontweight="bold" if r.differs_after_bh else "normal")
    axr.set_xlim(0, 1)
    axr.axis("off")
    ax.set_title(f"Does the country difference in meeting value recur on related measures? {n_sig} of {len(famD)} pre-set tests differ after correction",
                 loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IS04 chi-square test of homogeneity (Agresti 2013), Benjamini–Hochberg within a family of 9 fixed in advance · "
              "data: 04_analytics_library/outputs/T01/gate_profile.csv; counts = round(share × n) · groups: headquarters country, n = 54, 54, 54, 150 "
              "(Canada n = 7 excluded, R05) · unit: share of a country's respondents · describes groups, not people (R07)", y=-0.075)
    lc.save(fig, f"{OID}_country_family.svg")
    print(OID, "significant", n_sig, "of", len(famD), "france highest", fr_high)
    print(D[["item", "banding", "p", "p_bh_family", "cramers_v", "highest_country", "lowest_country"]].to_string())
    print(C.to_string())


if __name__ == "__main__":
    main()
