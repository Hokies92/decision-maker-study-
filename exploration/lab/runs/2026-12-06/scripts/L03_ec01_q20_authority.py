#!/usr/bin/env python3
"""L20261206-03 — EC01 Information asymmetry: who knows the decision-maker's purchase authority?

Question: a vendor qualifies a deal by finding the 'economic buyer' and their 'signing authority' (lexicon L22, vendor terms,
INFERRED). Q20 asks the decision-maker directly: 'Do you have a purchase limit? If so, what is it?' How much of that
authority do decision-makers hold, and how much of it are they willing to let a vendor know?
Method: EC01 information asymmetry (Akerlof 1970) as an interpretive lens (R12: it states no quantity of its own). The numbers
are the Q20 answer distribution (DS01, Agresti 2013) in all respondents and in the groups of two non-overlapping lines
(level — combined; function), plus one within-question share: of those who have a limit, the share not willing to share it
(options 2–3 of the same question, same people — no arithmetic across questions, R01). The engine does not allow an interval
on this nominal field (IS01:Q20_PurchaseLimit rejected, R02), so no interval is drawn. The 23 amounts written in by those
willing to share (Q20_2) are below n = 25 (R05): they are shown as they are, on their own panel, with no statistic; the
currency is not stated in the source (MISSING).
Operation: inversion (the vendor's qualification term against what the decision-maker discloses).
Line of demarcation: what the vendor needs to know vs what the decision-maker tells; rotation by role level and function.
Combinations: EC01:Q20_PurchaseLimit, DS01:Q20_PurchaseLimit (valid.csv). Q20_2 is shown only (DS01:Q20_2 rejected, R05).
Writes outputs/L20261206-03_q20_authority.csv, outputs/L20261206-03_q20_amounts.csv, outputs/L20261206-03_q20_authority.svg,
outputs/L20261206-03_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-03"
ITEM = "Q20_PurchaseLimit"
GROUPS = [lc.ALL, "C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER", "C-FUNCTION-ITDM", "C-FUNCTION-BDM"]
DIFFMAP = "exploration/lab/runs/2026-12-06/inputs/from_2026-12-04/L20261204-08_difference_map.csv"
SHORT = {1: "No purchase limit", 2: "Limit, willing to share", 3: "Limit, not willing to share", 4: "Don't know / not applicable"}


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    rows = []
    for cid in GROUPS:
        n = int(coh.loc[cid, "n_i"])
        q = gp[(gp["item"] == ITEM) & (gp.cohort == cid)].dropna(subset=["o"]).sort_values("o")
        sh = {int(r.o): r.share_f for r in q.itertuples()}
        for r in q.itertuples():
            rows.append({"cohort": cid, "group": lc.label(cid, coh), "n": n, "option": int(r.o), "option_label_VERBATIM": r.option_label,
                         "share": round(r.share_f, 4), "count_reconstructed": int(round(r.share_f * n)), "cite": r.cite})
        lim = sh[2] + sh[3]
        rows.append({"cohort": cid, "group": lc.label(cid, coh), "n": n, "option": "2+3", "option_label_VERBATIM": "has a purchase limit (options 2 and 3)",
                     "share": round(lim, 4), "count_reconstructed": int(round(lim * n)), "cite": "derived within Q20"})
        rows.append({"cohort": cid, "group": lc.label(cid, coh), "n": n, "option": "3 of 2+3",
                     "option_label_VERBATIM": "of those with a limit: not willing to share it", "share": round(sh[3] / lim, 4) if lim else "",
                     "count_reconstructed": "", "cite": "derived within Q20 (same question, same people)"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q20_authority.csv")

    a2 = gp[(gp["item"] == "Q20_2") & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
    A = pd.DataFrame({"amount_as_written_VERBATIM": a2.option_label.values, "share_of_23": a2.share_f.round(4).values,
                      "count_reconstructed": [int(round(s * 23)) for s in a2.share_f], "cite": a2.cite.values})
    A["note"] = "n = 23 < 25: shown, not analysed (R05); currency not stated in the source (MISSING)"
    lc.write_csv(A, f"{OID}_q20_amounts.csv")

    def g(cid, opt):
        return float(D[(D.cohort == cid) & (D.option.astype(str) == str(opt))].share.iloc[0])

    dm = lc.rd(DIFFMAP)
    dm = dm[dm["item"] == ITEM].drop_duplicates(["dimension"])
    tl = dm[dm.dimension == "D-LEVEL"].iloc[0]
    lvl = GROUPS[1:5]
    lc.write_summary(OID, [
        ["all_no_limit", g(lc.ALL, 1), "Q20 option 1"],
        ["all_limit_share_it", g(lc.ALL, 2), "option 2"],
        ["all_limit_not_share", g(lc.ALL, 3), "option 3"],
        ["all_dont_know", g(lc.ALL, 4), "option 4"],
        ["all_has_limit", g(lc.ALL, "2+3"), "options 2 + 3"],
        ["all_withhold_of_those_with_limit", g(lc.ALL, "3 of 2+3"), "option 3 / (2 + 3), same question"],
        ["level_no_limit", "; ".join(f"{lc.label(c, coh, short=True)} {g(c, 1):.4f}" for c in lvl), "shares, not compared here"],
        ["level_withhold_of_those_with_limit", "; ".join(f"{lc.label(c, coh, short=True)} {g(c, '3 of 2+3'):.4f}" for c in lvl), ""],
        ["function_no_limit", f"ITDM {g('C-FUNCTION-ITDM', 1):.4f}; BDM {g('C-FUNCTION-BDM', 1):.4f}", ""],
        ["test_level_from_L20261204-08", tl.result, f"chi2 {tl.chi2}, df {tl.df}, p {tl.p}, p_bh {tl.p_bh}"],
        ["amounts_written_in", int(A.count_reconstructed.sum()), "Q20_2: shown only (R05); currency MISSING"],
        ["amounts_range_as_written", f"{A.amount_as_written_VERBATIM.iloc[0]} to {A.amount_as_written_VERBATIM.iloc[-1]}", "no statistic computed (R05)"],
    ])

    # ---- visual: left — stacked bars by group; right — the 23 written amounts as a strip (own axis, no statistic)
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.4), gridspec_kw={"width_ratios": [2.2, 1]})
    col = {1: lc.C3, 2: lc.C6, 3: lc.C2, 4: "#bdbdbd"}
    hat = {1: "", 2: "..", 3: "//", 4: "xx"}
    order = GROUPS[::-1]
    for yi, cid in enumerate(order):
        left = 0.0
        for o in [1, 2, 3, 4]:
            s = g(cid, o) * 100
            ax.barh(yi, s, left=left, color=col[o], hatch=hat[o], edgecolor="white", lw=0.6, label=SHORT[o] if yi == 0 else None)
            if s >= 5:
                ax.text(left + s / 2, yi, f"{s:.0f}%", ha="center", va="center", fontsize=8, color=lc.INK,
                        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
            left += s
        ax.text(101.5, yi, f"{g(cid, '3 of 2+3') * 100:.0f}%", va="center", fontsize=8.5, fontweight="bold")
    ax.text(101.5, len(order) - 0.35, "withhold,\nof those\nwith a limit", fontsize=7.2, va="bottom")
    ax.axhline(len(order) - 1.5, color=lc.MUTED, lw=0.5, ls=":")
    ax.axhline(1.5, color=lc.MUTED, lw=0.5, ls=":")
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{'All respondents' if c == lc.ALL else lc.label(c, coh, short=True)} (n {int(coh.loc[c, 'n_i'])})" for c in order], fontsize=8.5)
    ax.set_xlim(0, 112)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("Share of the group (%) — Q20 'Do you have a purchase limit? If so, what is it?'")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.32), ncol=2, fontsize=8, frameon=False)
    ax.set_title(f"{g(lc.ALL, '2+3') * 100:.0f}% have a purchase limit; {g(lc.ALL, '3 of 2+3') * 100:.0f}% of them will not say what it is", loc="left", fontsize=10.2)
    # strip of written amounts (log scale, one dot per answer)
    ys = []
    xs = []
    for r in A.itertuples():
        v = float(r.amount_as_written_VERBATIM)
        for k in range(r.count_reconstructed):
            xs.append(v)
            ys.append(k)
    ax2.scatter(xs, ys, marker="o", s=42, facecolor=lc.C6, edgecolor=lc.INK, lw=0.6)
    ax2.set_xscale("log")
    ax2.set_xlim(1.5e4, 2e7)
    ax2.set_xticks([3e4, 1e5, 3e5, 1e6, 3e6, 1e7])
    ax2.set_xticklabels(["30k", "100k", "300k", "1m", "3m", "10m"])
    ax2.xaxis.set_minor_locator(plt.NullLocator())
    ax2.set_ylim(-1, 8)
    ax2.set_yticks(range(0, 8))
    ax2.set_ylabel("answers at this amount (stacked)")
    ax2.set_xlabel("limit as written (currency not stated)")
    ax2.grid(axis="x", color=lc.GRID, lw=0.6)
    ax2.set_title(f"The {int(A.count_reconstructed.sum())} who shared it (n < 25: shown, not analysed)", loc="left", fontsize=9.5)
    lc.footer(fig, f"{OID} · EC01 information asymmetry (Akerlof 1970) as a lens, no quantity of its own (R12) · numbers: DS01 shares of Q20 and one share within Q20 "
              f"(same people) · no interval: IS01 is not valid on this nominal field (R02) · groups not compared here: L20261204-08 level test {tl.result} (p_bh {tl.p_bh}) · "
              "Q20_2 amounts: 23 answers, below n = 25 (R05), own panel · group-level data", y=-0.04)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.save(fig, f"{OID}_q20_authority.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
