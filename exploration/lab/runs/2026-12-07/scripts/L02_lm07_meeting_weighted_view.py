#!/usr/bin/env python3
"""L20261207-02 — LM07 size-biased (weighted) distribution: a vendor learns about decision-makers from the meetings it gets.
Who is in those meetings, compared with who the decision-makers are?

Method: LM07 (new method candidate, exploration/lab/method_candidates.csv) — size-biased sampling and weighted distributions
(Patil & Rao 1978; Cox 1969; the inspection and friendship paradoxes, Feld 1991). If a unit is observed with probability
proportional to a size x, the observed distribution is f_w(x) = x·f(x) / E[X]. Here x is Q6, the vendor appointments a
decision-maker accepts in a typical week: a meeting drawn at random from all accepted appointments comes from a decision-maker
with probability proportional to x. Inversion operation: the vendor's sample (meetings) set against the decision-makers'
population (the 319 asked).
Model assumption (INFERRED, stated on the visual): a vendor's meetings are drawn from all the appointments decision-makers
accept, in proportion to how many each accepts. Decision-makers who accept none are never met.
Computed: (1) the share of decision-makers and the share of appointments at each Q6 value (all respondents), with and without
the single largest answer (80 a week); (2) within each non-overlapping dimension, each group's share of decision-makers
(n_g / N) and of appointments (n_g·mean_g / Σ n·mean), with a 95% percentile bootstrap interval (groups resampled
independently, 10,000 times, fixed seed) — every group of the dimension enters the totals; groups below n = 25 are shown, never
compared (R05). Group-level: the meeting share describes groups, not people (R07). No respondent is given a role level or
stakeholder type; Q6 is weighted by itself only — no other question's result is weighted (R01; see proposal P20261207-02).
Writes outputs/L20261207-02_meeting_weighted.csv, outputs/L20261207-02_group_mix.csv, outputs/L20261207-02_meeting_weighted.svg,
outputs/L20261207-02_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L02_lm07_meeting_weighted_view.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-02"
B = 10000
BINS = [(0, 0, "0"), (1, 1, "1"), (2, 2, "2"), (3, 3, "3"), (4, 4, "4"), (5, 5, "5"), (6, 10, "6–10"), (11, 20, "11–20"), (21, 999, "21+")]
SHOW_DIMS = ["D-LEVEL", "D-REGION", "D-CONTACTFREQ", "D-FUNCTION", "D-SELLSTO"]


def answers(gp, cid, n):
    q = gp[(gp["item"] == "Q6") & (gp.cohort == cid)].dropna(subset=["o"]).sort_values("o")
    vals = q.option_label.astype(float).to_numpy()
    cnt = np.array([int(round(float(s) * n)) for s in q.share_f])
    return np.repeat(vals, cnt)


def weighted_table(x, tag):
    rows = []
    tot = x.sum()
    for lo, hi, lab in BINS:
        m = (x >= lo) & (x <= hi)
        rows.append({"basis": tag, "appointments_a_week": lab, "decision_makers": int(m.sum()), "share_of_decision_makers": m.mean(),
                     "appointments": float(x[m].sum()), "share_of_appointments": x[m].sum() / tot})
    return rows


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    rng = np.random.default_rng(20261207)
    N = int(coh.loc[lc.ALL, "n_i"])
    x = answers(gp, lc.ALL, N)
    x_wo = np.delete(x, np.argmax(x))
    W = pd.DataFrame(weighted_table(x, "all 319") + weighted_table(x_wo, "without the largest answer"))
    for c in ["share_of_decision_makers", "share_of_appointments"]:
        W[c] = W[c].round(4)
    lc.write_csv(W, f"{OID}_meeting_weighted.csv")

    # Lorenz: smallest share of decision-makers that accounts for half the appointments
    def top_half(v):
        s = np.sort(v)[::-1]
        k = int(np.searchsorted(np.cumsum(s), s.sum() / 2) + 1)
        return k / len(v)

    rows = []
    for d in lc.exclusive_dims():
        cids = list(coh.index[coh.dimension_id == d])
        xs = {c: answers(gp, c, int(coh.loc[c, "n_i"])) for c in cids}
        xs = {c: v for c, v in xs.items() if len(v)}
        if len(xs) < 2:
            continue
        tot_n = sum(len(v) for v in xs.values())
        tot_a = sum(v.sum() for v in xs.values())
        boots = {c: rng.choice(v, size=(B, len(v)), replace=True).sum(axis=1) for c, v in xs.items()}
        bt = sum(boots.values())
        for c, v in xs.items():
            sh = boots[c] / bt
            rows.append({"dimension": d, "dimension_name": dims.loc[d, "name"], "cohort": c, "group": lc.label(c, coh, dims, short=True), "n": len(v),
                         "usable": len(v) >= lc.MIN_N, "mean_q6": round(v.mean(), 4), "share_of_decision_makers": round(len(v) / tot_n, 4),
                         "share_of_appointments": round(v.sum() / tot_a, 4), "appt_share_lo": round(float(np.percentile(sh, 2.5)), 4),
                         "appt_share_hi": round(float(np.percentile(sh, 97.5)), 4),
                         "representation_index": round((v.sum() / tot_a) / (len(v) / tot_n), 4)})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_group_mix.csv")

    w = W[W.basis == "all 319"].set_index("appointments_a_week")
    w2 = W[W.basis != "all 319"].set_index("appointments_a_week")
    low_dm = w.loc[["0", "1"], "share_of_decision_makers"].sum()
    low_ap = w.loc[["0", "1"], "share_of_appointments"].sum()
    low_ap2 = w2.loc[["0", "1"], "share_of_appointments"].sum()
    hi_dm = w.loc[["5", "6–10", "11–20", "21+"], "share_of_decision_makers"].sum()
    hi_ap = w.loc[["5", "6–10", "11–20", "21+"], "share_of_appointments"].sum()
    hi_ap2 = w2.loc[["5", "6–10", "11–20", "21+"], "share_of_appointments"].sum()
    Gu = G[G.usable]
    over = Gu[Gu.appt_share_lo > Gu.share_of_decision_makers]
    under = Gu[Gu.appt_share_hi < Gu.share_of_decision_makers]
    lv = G[G.dimension == "D-LEVEL"].set_index("group")
    rg = G[G.dimension == "D-REGION"].set_index("group")
    lc.write_summary(OID, [
        ["never_met_share", w.loc["0", "share_of_decision_makers"], "accept no appointments in a typical week: absent from every vendor's meetings"],
        ["low_0_1_share_of_decision_makers", low_dm, "accept none or one a week"],
        ["low_0_1_share_of_appointments", low_ap, f"without the largest answer: {low_ap2:.4f}"],
        ["high_5plus_share_of_decision_makers", hi_dm, "accept five or more a week"],
        ["high_5plus_share_of_appointments", hi_ap, f"without the largest answer: {hi_ap2:.4f}"],
        ["largest_answer_share_of_appointments", round(x.max() / x.sum(), 4), f"one decision-maker answering {int(x.max())} a week"],
        ["top_share_for_half_of_appointments", round(top_half(x), 4), f"without the largest answer: {top_half(x_wo):.4f}"],
        ["mean_seen_by_population", round(x.mean(), 4), "E[X]: appointments a week, averaged over decision-makers"],
        ["mean_seen_from_meetings", round((x ** 2).sum() / x.sum(), 4), f"E[X²]/E[X]: averaged over meetings; without the largest answer {(x_wo ** 2).sum() / x_wo.sum():.2f}"],
        ["level_mix", "; ".join(f"{g} {lv.loc[g, 'share_of_decision_makers']:.3f}→{lv.loc[g, 'share_of_appointments']:.3f}" for g in ["Manager", "Director", "Vice president", "C-level"]),
         "share of decision-makers → share of appointments; intervals in group_mix.csv"],
        ["region_mix", "; ".join(f"{g} {rg.loc[g, 'share_of_decision_makers']:.3f}→{rg.loc[g, 'share_of_appointments']:.3f} ({rg.loc[g, 'appt_share_lo']:.3f}–{rg.loc[g, 'appt_share_hi']:.3f})" for g in rg.index), ""],
        ["groups_over_represented", len(over), "; ".join(f"{r.group} ({r.dimension_name})" for r in over.itertuples()) or "none"],
        ["groups_under_represented", len(under), "; ".join(f"{r.group} ({r.dimension_name})" for r in under.itertuples()) or "none"],
        ["groups_usable", len(Gu), "n >= 25; interval excludes the group's share of decision-makers = over- or under-represented in meetings"],
    ])

    # ---- visual: (a) people vs appointments by Q6 value; (b) group mix for five dimensions
    lc.setup_plot()
    fig = plt.figure(figsize=(12.5, 8.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.25], wspace=0.55)
    ax = fig.add_subplot(gs[0])
    labs = [b[2] for b in BINS]
    yy = np.arange(len(labs))
    ax.barh(yy - 0.2, w.loc[labs, "share_of_decision_makers"] * 100, height=0.38, color=lc.C1, label="share of decision-makers")
    ax.barh(yy + 0.2, w.loc[labs, "share_of_appointments"] * 100, height=0.38, color="white", ec=lc.C2, hatch="////", label="share of appointments (what a vendor meets)")
    for i, lab in enumerate(labs):
        ax.text(w.loc[lab, "share_of_decision_makers"] * 100 + 0.8, i - 0.2, f"{w.loc[lab, 'share_of_decision_makers'] * 100:.0f}%", va="center", fontsize=7.5)
        ax.text(w.loc[lab, "share_of_appointments"] * 100 + 0.8, i + 0.2, f"{w.loc[lab, 'share_of_appointments'] * 100:.0f}%", va="center", fontsize=7.5, color=lc.C2)
    ax.set_yticks(yy)
    ax.set_yticklabels(labs)
    ax.invert_yaxis()
    ax.set_ylabel("Appointments accepted in a typical week (Q6)")
    ax.set_xlabel("% (all 319)")
    ax.set_xlim(0, 45)
    ax.legend(loc="upper right", fontsize=7.8)
    ax.set_title(f"(a) {low_dm * 100:.0f}% of decision-makers accept none or one a week;\nthey are {low_ap * 100:.0f}% of the meetings a vendor gets",
                 loc="left", fontsize=9.5)
    bx = fig.add_subplot(gs[1])
    S = G[G.dimension.isin(SHOW_DIMS)].copy()
    S["o"] = S.dimension.map({d: i for i, d in enumerate(SHOW_DIMS)})
    S = S.sort_values(["o"], kind="stable").reset_index(drop=True)
    y = np.arange(len(S))
    for i, r in S.iterrows():
        mk = "o" if r.usable else "x"
        bx.plot(r.share_of_decision_makers * 100, i, "|", color=lc.INK, ms=14, mew=2)
        bx.hlines(i, r.appt_share_lo * 100, r.appt_share_hi * 100, color=lc.C2, lw=2)
        bx.plot(r.share_of_appointments * 100, i, mk, color=lc.C2, ms=6, mfc=lc.C2 if r.usable else "none")
    bx.set_yticks(y)
    bx.set_yticklabels([f"{r.group} (n {r.n})" + ("" if r.usable else " — shown, not compared") for r in S.itertuples()], fontsize=7.6)
    prev = None
    for i, r in S.iterrows():
        if r.dimension != prev:
            bx.axhline(i - 0.5, color=lc.GRID, lw=0.8)
            bx.text(101, i - 0.1, r.dimension_name, fontsize=7, color=lc.MUTED, ha="right", va="top")
        prev = r.dimension
    bx.invert_yaxis()
    bx.set_xlim(0, 101)
    bx.set_xlabel("% within the dimension")
    bx.set_title("(b) Each group's share of decision-makers (black bar) and of\nappointments (orange dot, 95% bootstrap interval)", loc="left", fontsize=9.5)
    fig.suptitle("What a vendor meets is not who decision-makers are: meetings over-represent those who take many", x=0.01, ha="left", fontsize=11.5, y=0.98)
    lc.footer(fig, f"{OID} · LM07 size-biased (weighted) distribution, f_w(x) = x·f(x)/E[X] (Patil & Rao 1978) — method candidate · Q6 'In a typical week, how many vendor sales "
              "person appointments do you accept?' (VERBATIM), counts round(share × n) · model (INFERRED): a vendor's meetings are drawn from all accepted appointments, "
              f"in proportion · one answer of {int(x.max())} a week is {x.max() / x.sum() * 100:.0f}% of all appointments; without it, decision-makers taking none or one are "
              f"{low_ap2 * 100:.0f}% of meetings · groups describe groups, not people (R07); groups below n = 25 shown, not compared (R05)", y=0.04)
    lc.save(fig, f"{OID}_meeting_weighted.svg")
    print(W.to_string())
    print(G[G.dimension.isin(SHOW_DIMS + ["D-COUNTRY"])].to_string())


if __name__ == "__main__":
    main()
