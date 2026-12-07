#!/usr/bin/env python3
"""L20261206-04 — EC04 Signalling: what does a vendor earn by being strategic, and which qualities can signal it?

Question: vendors chase 'share of wallet' and 'account expansion' (lexicon L04, INFERRED). Q2 asks decision-makers whether
their firm 'generally spend[s] more money with strategic providers than with other vendors'. How large is the reward, and
which qualities in Q1 ('What qualities make a vendor a strategic, value-added provider?') could credibly signal that a vendor
deserves it — the costly-to-fake ones (understanding a business) or the cheap-to-claim ones (scale, reach)?
Method: EC04 signalling (Spence 1973) as an interpretive lens (R12: no quantity of its own). Numbers: DS01 distribution of Q2
in all respondents and in the groups of the line on which Q2 differs after correction in L20261204-08 (frequency of contact
with salespeople); IS01 Wilson interval for the 'significantly or moderately more' share; Q1 option shares (DS02) on their own
panel. Q1 and Q2 are different questions: two panels, never combined (R01). The classification of each Q1 quality as
'costly to fake' (requires knowledge of this customer, shown over time) or 'cheap to claim' (true of the vendor whatever the
customer) is a judgement, tagged INFERRED, in CLASS below (not blind: the Q1 shares were published the day before).
Operation: inversion (the vendor's reward term 'share of wallet' read from the decision-maker's side: what earns it).
Line of demarcation: what a vendor can say about itself vs what only the customer can confirm; rotation by contact frequency.
Combinations: EC04:Q2, DS01:Q2, IS01:Q2, EC04:Q1_1 … EC04:Q1_10, DS02:Q1_1 … DS02:Q1_10 (valid.csv).
Writes outputs/L20261206-04_q2_reward.csv, outputs/L20261206-04_q1_signals.csv, outputs/L20261206-04_strategic_reward.svg,
outputs/L20261206-04_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-04"
DIFFMAP = "exploration/lab/runs/2026-12-06/inputs/from_2026-12-04/L20261204-08_difference_map.csv"
GROUPS = [lc.ALL] + lc.ORDERED["D-CONTACTFREQ"]
# INFERRED judgement. Criterion: does the quality need knowledge of THIS customer, shown over time, so that only the customer can
# confirm it ('costly to fake'), or is it a trait any vendor can assert about itself ('cheap to claim')? Not blind: the Q1 shares
# were published by the 2026-12-05 run (L20261205-01) before this was written. Q1_8 mixes both ('our business' + 'capabilities')
# and is put with 'costly to fake' because it names the customer's business.
CLASS = {
    "Q1_1": "costly to fake", "Q1_2": "costly to fake", "Q1_3": "costly to fake", "Q1_4": "cheap to claim", "Q1_5": "costly to fake",
    "Q1_6": "cheap to claim", "Q1_7": "cheap to claim", "Q1_8": "costly to fake", "Q1_9": "cheap to claim", "Q1_10": "cheap to claim",
}


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    rows = []
    for cid in GROUPS:
        n = int(coh.loc[cid, "n_i"])
        q = gp[(gp["item"] == "Q2") & (gp.cohort == cid)].dropna(subset=["o"]).sort_values("o")
        for r in q.itertuples():
            rows.append({"cohort": cid, "group": lc.label(cid, coh), "n": n, "option": int(r.o), "option_label_VERBATIM": r.option_label,
                         "share": round(r.share_f, 4), "count_reconstructed": int(round(r.share_f * n)), "cite": r.cite})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q2_reward.csv")

    def s2(cid, opts):
        return float(D[(D.cohort == cid) & D.option.isin(opts)].share.sum())

    q1 = gp[(gp["item"].isin(list(CLASS))) & (gp.cohort == lc.ALL)]  # several-answer: one row per item, share selecting it
    Q1 = pd.DataFrame([{"item": r.item, "quality_VERBATIM": lc.item_text(r.item, qm), "share": round(r.share_f, 4),
                        "wilson_lo": round(lc.wilson(r.share_f, 319)[0], 4), "wilson_hi": round(lc.wilson(r.share_f, 319)[1], 4),
                        "signal_class_INFERRED": CLASS[r.item], "cite": r.cite} for r in q1.itertuples()]).sort_values("share", ascending=False)
    lc.write_csv(Q1, f"{OID}_q1_signals.csv")

    a_more = s2(lc.ALL, [1, 2, 3])
    a_sig = s2(lc.ALL, [1, 2])
    lo, hi = lc.wilson(a_sig, 319)
    dm = lc.rd(DIFFMAP)
    dm = dm[dm["item"] == "Q2"].drop_duplicates(["dimension"])
    differs = dm[dm.result == "differs (BH)"]
    tc = dm[dm.dimension == "D-CONTACTFREQ"].iloc[0]
    costly = Q1[Q1.signal_class_INFERRED == "costly to fake"]
    cheap = Q1[Q1.signal_class_INFERRED == "cheap to claim"]
    lc.write_summary(OID, [
        ["all_spend_more_any", a_more, "Q2 options 1–3 (significantly, moderately or somewhat more)"],
        ["all_spend_significantly_or_moderately_more", a_sig, f"Wilson {lo:.4f}–{hi:.4f} (IS01)"],
        ["all_about_same", s2(lc.ALL, [4]), ""],
        ["all_less", s2(lc.ALL, [5, 6]), ""],
        ["contactfreq_sig_or_mod_more", "; ".join(f"{lc.label(c, coh, short=True)} {s2(c, [1, 2]):.4f}" for c in GROUPS[1:]), "shares; the line was tested in L20261204-08"],
        ["test_contactfreq_from_L20261204-08", tc.result, f"chi2 {tc.chi2}, df {tc.df}, p {tc.p}, p_bh {tc.p_bh}, V {tc.cramers_v}"],
        ["lines_differing_bh_from_L20261204-08", len(differs), "; ".join(differs.line) or "none"],
        ["q1_top_quality", Q1.iloc[0].share, f"{Q1.iloc[0]['item']} '{Q1.iloc[0].quality_VERBATIM}' ({Q1.iloc[0].signal_class_INFERRED})"],
        ["q1_costly_to_fake_median_share", round(float(costly.share.median()), 4), f"{len(costly)} qualities (class INFERRED)"],
        ["q1_cheap_to_claim_median_share", round(float(cheap.share.median()), 4), f"{len(cheap)} qualities (class INFERRED); medians shown side by side, not tested"],
        ["q1_top3_classes", "; ".join(Q1.head(3).signal_class_INFERRED), "the three most chosen qualities"],
    ])

    # ---- visual: left — Q2 by contact frequency (stacked); right — Q1 shares marked by signal class (two panels, R01)
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6), gridspec_kw={"width_ratios": [1.15, 1]})
    opts = list(range(1, 7))
    col = {1: lc.C1, 2: lc.C6, 3: "#9ecae1", 4: "#d9d9d9", 5: "#fdae6b", 6: lc.C2}
    hat = {1: "", 2: "..", 3: "", 4: "xx", 5: "//", 6: "\\\\"}
    names = {o: D[D.option == o].option_label_VERBATIM.iloc[0] for o in opts}
    order = GROUPS[::-1]
    for yi, cid in enumerate(order):
        left = 0.0
        for o in opts:
            s = s2(cid, [o]) * 100
            ax.barh(yi, s, left=left, color=col[o], hatch=hat[o], edgecolor="white", lw=0.6, label=names[o] if yi == 0 else None)
            if s >= 6:
                ax.text(left + s / 2, yi, f"{s:.0f}%", ha="center", va="center", fontsize=8, color="white" if o == 1 else lc.INK)
            left += s
    ax.axhline(len(order) - 1.5, color=lc.MUTED, lw=0.5, ls=":")
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{'All respondents' if c == lc.ALL else lc.short(lc.label(c, coh, short=True), 30)} (n {int(coh.loc[c, 'n_i'])})" for c in order], fontsize=8.3)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share (%) — Q2 'Does your firm generally spend more money with strategic providers…?'")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.42), ncol=2, fontsize=7.6, frameon=False)
    ax.set_title(f"The reward: {a_more * 100:.0f}% spend more with strategic providers", loc="left", fontsize=10)
    Qp = Q1.iloc[::-1]
    for yi, r in enumerate(Qp.itertuples()):
        c = r.signal_class_INFERRED == "costly to fake"
        ax2.plot([r.wilson_lo * 100, r.wilson_hi * 100], [yi, yi], color=lc.C3 if c else lc.MUTED, lw=1.2)
        ax2.plot(r.share * 100, yi, "o" if c else "D", color=lc.C3 if c else lc.MUTED, mfc=lc.C3 if c else "white", ms=6)
        ax2.text(r.wilson_hi * 100 + 1, yi, f"{r.share * 100:.0f}%", va="center", fontsize=7.8)
    ax2.set_yticks(range(len(Qp)))
    ax2.set_yticklabels([lc.short(t, 46) for t in Qp.quality_VERBATIM], fontsize=7.8)
    ax2.set_xlim(0, 65)
    ax2.grid(axis="x", color=lc.GRID, lw=0.6)
    ax2.set_xlabel("Share choosing the quality (Wilson 95%) — Q1")
    ax2.plot([], [], "o", color=lc.C3, label="costly to fake: needs knowledge of this customer (INFERRED)")
    ax2.plot([], [], "D", color=lc.MUTED, mfc="white", label="cheap to claim: true of the vendor whatever the customer (INFERRED)")
    ax2.legend(loc="lower center", bbox_to_anchor=(0.3, -0.36), fontsize=7.4, frameon=False)
    ax2.set_title("What earns it: qualities that make a vendor strategic", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · EC04 signalling (Spence 1973) as a lens, no quantity of its own (R12) · numbers: DS01 / IS01 on Q2, DS02 on Q1 · Q1 and Q2 are different "
              f"questions: two panels, never combined (R01) · contact frequency is the one line on which Q2 differs after BH in L20261204-08 (p_bh {tc.p_bh}) · "
              "signal classes are a judgement (INFERRED) · group-level data", y=-0.05)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.save(fig, f"{OID}_strategic_reward.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())
    print(Q1.to_string())


if __name__ == "__main__":
    main()
