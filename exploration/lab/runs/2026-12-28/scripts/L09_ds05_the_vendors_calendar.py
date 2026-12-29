#!/usr/bin/env python3
"""L20261228-09 — DS05 mean of a count, read from the vendor's calendar and then inverted: a vendor counts the meetings it gets; a
decision-maker counts as one person. Of all the vendor sales appointments the 319 accept in a typical week, how many are accepted by a few
of them — and is that concentration a trait of every kind of decision-maker?

Lead: PT19 (candidate, 2026-12-07, direction only): what a vendor meets is not who decision-makers are — modelled by group composition.
Today the same answer (Q6) is read inside the distribution itself, as a Lorenz curve, and inside each kind of decision-maker.
Design (stated before results): Q6 'In a typical week, how many vendor sales person appointments do you accept?' (VERBATIM), the 14 values
the source tabulates (0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 12, 15, 20, 80); counts reconstructed round(share × base); DS05 mean per group (engine
combination DS05:Q6). Concentration (Lorenz 1905; Gini 1912): share of all appointments accepted by the top 10% and top 20% of the
decision-makers in a group, the share accepted by those who take one or none, and the Gini coefficient of appointments across people
(ties split evenly within a value). Uncertainty for all 319: multinomial bootstrap of the 319 answers, 4,999 seeded draws (seed 20261228),
95% percentile intervals. Sensitivity named before results: everything repeated without the single answer of 80 a week. Groups: the 39
groups n >= 25, descriptive only (groups overlap across lines; R07). No prediction about direction is made.
Rules: one question (R01); groups n >= 25 (R05); groups, not people (R07). Counts reconstructed from rounded shares. No respondent is given
a role level or stakeholder type. The study date is not used.
Writes outputs/L20261228-09_distribution.csv, _groups.csv, _lorenz.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L09_ds05_the_vendors_calendar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261228-09"
SEED, DRAWS = 20261228, 4999
ITEM = "Q6"


def values_and_counts(gp, g):
    q = gp[(gp["item"] == ITEM) & (gp.cohort == g)].dropna(subset=["o"]).sort_values("o")
    vals = [float(v) for v in q.option_label]
    n = lc.base_n(gp, ITEM, g)
    return np.array(vals), np.array([int(round(float(s) * n)) for s in q.share_f]), n


def conc(vals, cnt):
    """Lorenz quantities from a value distribution (people sorted from most to fewest appointments; ties split evenly)."""
    x = np.repeat(vals, cnt)
    tot = x.sum()
    xs = np.sort(x)[::-1]
    n = len(xs)
    cum = np.cumsum(xs) / tot

    def top(q):
        k = q * n
        i = int(np.floor(k))
        part = cum[i - 1] if i > 0 else 0.0
        if i < n:
            part += (k - i) * xs[i] / tot
        return float(part)
    return {"people": n, "appointments": float(tot), "mean": float(tot / n), "top10": top(0.10), "top20": top(0.20), "top50": top(0.50),
            "one_or_none_share_people": float((x <= 1).mean()), "one_or_none_share_appts": float(x[x <= 1].sum() / tot), "gini": lc.gini(x)}


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "DS05:Q6" in valid
    vals, cnt, n = values_and_counts(gp, lc.ALL)
    D = pd.DataFrame({"value": vals, "count_reconstructed": cnt, "share_people": np.round(cnt / cnt.sum(), 4), "appointments": vals * cnt,
                      "share_appointments": np.round(vals * cnt / (vals * cnt).sum(), 4)})
    D["combo_id"] = "DS05:Q6"
    lc.write_csv(D, f"{OID}_distribution.csv")
    full = conc(vals, cnt)
    keep = vals < 80
    trim = conc(vals[keep], cnt[keep])
    rng = np.random.default_rng(SEED)
    p = cnt / cnt.sum()
    bs = {k: [] for k in ("mean", "top10", "top20", "gini")}
    for _ in range(DRAWS):
        c = rng.multinomial(cnt.sum(), p)
        r = conc(vals, c)
        for k in bs:
            bs[k].append(r[k])
    ci = {k: (float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))) for k, v in bs.items()}
    rows = []
    for g in lc.groups39(coh):
        v, c, m = values_and_counts(gp, g)
        r = conc(v, c)
        kk = v < 80
        rt = conc(v[kk], c[kk]) if c[~kk].sum() else r
        rows.append({"cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": m, "people_reconstructed": r["people"],
                     "mean": round(r["mean"], 4), "top10": round(r["top10"], 4), "top20": round(r["top20"], 4), "gini": round(r["gini"], 4),
                     "one_or_none_people": round(r["one_or_none_share_people"], 4), "one_or_none_appts": round(r["one_or_none_share_appts"], 4),
                     "has_80": bool(c[~kk].sum() > 0), "mean_without_80": round(rt["mean"], 4), "top20_without_80": round(rt["top20"], 4), "combo_id": "DS05:Q6"})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_groups.csv")
    lc.write_summary(OID, [
        ["all_319", f"mean {full['mean']:.2f} a week [{ci['mean'][0]:.2f}, {ci['mean'][1]:.2f}]; appointments {full['appointments']:.0f} from {full['people']} people",
         f"without the one answer of 80: mean {trim['mean']:.2f}, appointments {trim['appointments']:.0f}"],
        ["top10", f"{full['top10']:.3f} [{ci['top10'][0]:.3f}, {ci['top10'][1]:.3f}]", f"share of all appointments accepted by the 10% who accept most; without 80: {trim['top10']:.3f}"],
        ["top20", f"{full['top20']:.3f} [{ci['top20'][0]:.3f}, {ci['top20'][1]:.3f}]", f"top 20%; without 80: {trim['top20']:.3f}"],
        ["top50", f"{full['top50']:.3f}", f"top half; without 80: {trim['top50']:.3f}"],
        ["gini", f"{full['gini']:.3f} [{ci['gini'][0]:.3f}, {ci['gini'][1]:.3f}]", f"without 80: {trim['gini']:.3f}"],
        ["one_or_none", f"{full['one_or_none_share_people']:.3f} of people; {full['one_or_none_share_appts']:.3f} of appointments",
         f"those who accept one or none in a typical week; without 80: {trim['one_or_none_share_appts']:.3f} of appointments"],
        ["groups_top20_range", f"{G.top20.min():.3f} to {G.top20.max():.3f}", f"lowest {G.loc[G.top20.idxmin(), 'label']}; highest {G.loc[G.top20.idxmax(), 'label']}; median {G.top20.median():.3f}"],
        ["groups_top20_without_80", f"{G.top20_without_80.min():.3f} to {G.top20_without_80.max():.3f}", f"median {G.top20_without_80.median():.3f}"],
        ["groups_above_40pct", int((G.top20_without_80 >= 0.4).sum()), f"of {len(G)} groups where the top 20% accept at least 40% of the group's appointments (without 80)"],
        ["groups_mean_range", f"{G.mean_without_80.min():.2f} to {G.mean_without_80.max():.2f}", f"lowest {G.loc[G.mean_without_80.idxmin(), 'label']}; highest {G.loc[G.mean_without_80.idxmax(), 'label']} (without 80)"],
        ["has_80", "; ".join(G[G.has_80].label), "groups containing the single answer of 80"],
    ])

    # ---- visual: (left) Lorenz curve for all 319, with and without 80; (right) every group's top-20% share (without 80) as a dot strip
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 7.2), gridspec_kw={"width_ratios": [1, 1.25]})
    for vv, cc, ls, lab in ((vals, cnt, "-", "all 319"), (vals[keep], cnt[keep], "--", "without the one answer of 80")):
        x = np.sort(np.repeat(vv, cc))
        L = np.concatenate([[0], np.cumsum(x) / x.sum()])
        P = np.linspace(0, 1, len(L))
        ax.plot(P, L, color=lc.C1 if ls == "-" else lc.C2, ls=ls, lw=2, label=lab)
    ax.plot([0, 1], [0, 1], color=lc.MUTED, lw=0.8, ls=":")
    ax.axvline(0.8, color=lc.GRID, lw=0.8)
    ax.text(0.79, 0.04, f"the 20% who accept most:\n{full['top20']:.0%} of appointments\n({trim['top20']:.0%} without 80)", ha="right", fontsize=8)
    ax.set_xlabel("decision-makers, from fewest to most appointments accepted (cumulative share)")
    ax.set_ylabel("cumulative share of all appointments accepted")
    ax.set_title(f"Lorenz curve of a typical week's appointments, all 319 (Gini {full['gini']:.2f}; {trim['gini']:.2f} without 80)", loc="left", fontsize=9.5)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    dims = list(dict.fromkeys(G.dimension))
    for i, d in enumerate(dims):
        x = G[G.dimension == d]
        bx.scatter(x.top20_without_80, [i] * len(x), marker="o", s=34, facecolor="white", edgecolor=lc.C1, lw=1)
        for r in x.itertuples():
            bx.text(r.top20_without_80, i + 0.22, lc.short(r.label.split(' · ')[0], 12), fontsize=5.6, rotation=35, ha="left")
    bx.axvline(trim["top20"], color=lc.INK, lw=0.8, ls="--")
    bx.text(trim["top20"], len(dims) - 0.3, f"all 319: {trim['top20']:.2f}", ha="center", fontsize=7.5)
    bx.set_yticks(range(len(dims)))
    bx.set_yticklabels([lc.DIM_TAG.get(d, d) for d in dims], fontsize=8)
    bx.set_ylim(len(dims) - 0.2, -0.6)
    bx.set_xlabel("share of the group's appointments accepted by its top 20% (without the answer of 80)")
    bx.set_title("Inside every kind of decision-maker (39 groups n >= 25)", loc="left", fontsize=9.5)
    fig.suptitle("The vendor's calendar, inverted: a few decision-makers accept many of the meetings vendors get — in every kind of decision-maker?", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.footer(fig, f"{OID} · DS05 mean of a count (engine combination DS05:Q6) with Lorenz concentration (Lorenz 1905; Gini 1912) · counts round(share × base) · multinomial "
              "bootstrap 4,999 draws for all 319 · sensitivity without the single answer of 80 named before results · groups overlap across lines, described only (R07)", y=0.012)
    lc.save(fig, f"{OID}_lorenz.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
