#!/usr/bin/env python3
"""L20261208-05 — BY02 probability one group's share exceeds another's: is the salesperson's agenda centred on the vendor for
every kind of decision-maker, or do some groups meet a different salesperson?

Question: Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your
interactions? Please pick the one …' (VERBATIM, abridged; one answer of five). Fixed before reading the shares: 'centred on the
vendor' = options 1–2 ('They only want to tell me about their products and services and present what they do.'; 'They listen
for a key word or two so they can launch into a prepared pitch about how they relate to that topic.'); 'centred on the
customer' = options 4–5 ('They try to understand our challenges and offer suggestions …'; 'They are genuinely interested in
partnering with us …'). Option 3 sits between and is in neither.
Method: BY02 (Gelman et al. 2013; register method, valid.csv BY02:Q14): for every pair of usable groups (n >= 25) inside one
non-overlapping dimension, Pr(share_A > share_B) under independent Beta(1 + k, 1 + n − k) posteriors (uniform prior), by
Monte Carlo (200,000 draws, fixed seed). Groups of different dimensions are never compared (R06); groups below n = 25 are shown
in the data file, never compared (R05). Counts reconstructed as round(share × n). Rotation of PT01 (the room organised around the
vendor) and PT02 (beyond Access the experience is shared) through every line; mirror: the customer-centred side read the same
way. A pair is called 'clear' when Pr > 0.975 or < 0.025 (both tails, fixed in advance); with many pairs, some clear pairs are
expected by chance (reported: the count expected if no group differed, 5% of pairs).
Writes outputs/L20261208-05_groups.csv, outputs/L20261208-05_pairs.csv, outputs/L20261208-05_agenda.svg,
outputs/L20261208-05_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L05_by02_q14_agenda_every_line.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-05"
DRAWS = 200000
SIDES = {"vendor_centred": [1.0, 2.0], "customer_centred": [4.0, 5.0]}


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    rng = np.random.default_rng(20261208)
    rows = []
    for c, d in [(lc.ALL, "ALL")] + [(c, d) for d in lc.exclusive_dims() for c in coh.index[coh.dimension_id == d]]:
        n = int(coh.loc[c, "n_i"])
        q = gp[(gp["item"] == "Q14") & (gp.cohort == c)].dropna(subset=["o"]).set_index("o").share_f
        cnt = {o: int(round(float(q.get(o, 0)) * n)) for o in [1.0, 2.0, 3.0, 4.0, 5.0]}
        r = {"cohort": c, "dimension": d, "dimension_name": "All respondents" if d == "ALL" else dims.loc[d, "name"],
             "group": lc.label(c, coh, dims, short=True), "n": n, "usable": n >= lc.MIN_N}
        for side, opts in SIDES.items():
            k = sum(cnt[o] for o in opts)
            b = lc.beta_post(k, n)
            r[f"{side}_k"] = k
            r[f"{side}_share"] = round(k / n, 4)
            r[f"{side}_post_lo"] = round(b["lo"], 4)
            r[f"{side}_post_hi"] = round(b["hi"], 4)
        rows.append(r)
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_groups.csv")

    prs = []
    U = G[G.usable & (G.dimension != "ALL")]
    for d, g in U.groupby("dimension", sort=False):
        for a, b in itertools.combinations(g.itertuples(), 2):
            for side in SIDES:
                ka, kb = getattr(a, f"{side}_k"), getattr(b, f"{side}_k")
                xa = rng.beta(1 + ka, 1 + a.n - ka, DRAWS)
                xb = rng.beta(1 + kb, 1 + b.n - kb, DRAWS)
                p = float((xa > xb).mean())
                prs.append({"dimension": d, "dimension_name": a.dimension_name, "side": side, "group_a": a.group, "group_b": b.group, "n_a": a.n, "n_b": b.n,
                            "share_a": getattr(a, f"{side}_share"), "share_b": getattr(b, f"{side}_share"), "pr_a_greater": round(p, 4),
                            "clear": bool(p > 0.975 or p < 0.025)})
    PR = pd.DataFrame(prs)
    lc.write_csv(PR, f"{OID}_pairs.csv")

    allr = G[G.dimension == "ALL"].iloc[0]
    vc = PR[PR.side == "vendor_centred"]
    cc = PR[PR.side == "customer_centred"]

    def clear_list(x):
        s = x[x.clear]
        return "; ".join(f"{r.group_a if r.pr_a_greater > 0.5 else r.group_b} > {r.group_b if r.pr_a_greater > 0.5 else r.group_a} ({r.dimension_name}; "
                         f"{max(r.pr_a_greater, 1 - r.pr_a_greater):.3f})" for r in s.itertuples()) or "none"
    more_vc = int((U.vendor_centred_share > U.customer_centred_share).sum())
    lc.write_summary(OID, [
        ["all_vendor_centred", allr.vendor_centred_share, f"options 1–2, all 319; 95% posterior {allr.vendor_centred_post_lo:.3f}–{allr.vendor_centred_post_hi:.3f}"],
        ["all_customer_centred", allr.customer_centred_share, f"options 4–5; 95% posterior {allr.customer_centred_post_lo:.3f}–{allr.customer_centred_post_hi:.3f}"],
        ["groups_usable", len(U), ""],
        ["groups_vendor_above_customer", more_vc, f"of {len(U)}: vendor-centred share above customer-centred share"],
        ["vendor_centred_range", f"{U.vendor_centred_share.min():.4f} to {U.vendor_centred_share.max():.4f}",
         f"lowest {U.loc[U.vendor_centred_share.idxmin(), 'group']} ({U.loc[U.vendor_centred_share.idxmin(), 'dimension_name']}); highest {U.loc[U.vendor_centred_share.idxmax(), 'group']} ({U.loc[U.vendor_centred_share.idxmax(), 'dimension_name']})"],
        ["pairs", len(vc), "pairs of usable groups within a dimension, per side"],
        ["pairs_clear_vendor_centred", int(vc.clear.sum()), clear_list(vc)],
        ["pairs_clear_customer_centred", int(cc.clear.sum()), clear_list(cc)],
        ["pairs_clear_expected_by_chance", round(0.05 * len(vc), 1), "per side, if no group differed (two-tailed 0.025 each side)"],
    ])

    # ---- visual: dot + posterior interval per usable group, both sides, grouped by dimension
    lc.setup_plot()
    P = pd.concat([G[G.dimension == "ALL"], U]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(11.2, 12.5))
    y = np.arange(len(P))
    for i, r in P.iterrows():
        ax.plot([r.vendor_centred_post_lo * 100, r.vendor_centred_post_hi * 100], [i - 0.15] * 2, color=lc.C2, lw=2)
        ax.plot(r.vendor_centred_share * 100, i - 0.15, "s", color=lc.C2, ms=5.5)
        ax.plot([r.customer_centred_post_lo * 100, r.customer_centred_post_hi * 100], [i + 0.15] * 2, color=lc.C1, lw=2, ls=(0, (2, 1)))
        ax.plot(r.customer_centred_share * 100, i + 0.15, "o", color="white", mec=lc.C1, mew=1.6, ms=5.5)
    prev = None
    for i, r in P.iterrows():
        if r.dimension != prev and i:
            ax.axhline(i - 0.5, color=lc.GRID, lw=0.6)
        prev = r.dimension
    ax.axvline(allr.vendor_centred_share * 100, color=lc.C2, lw=0.8, ls=":")
    ax.axvline(allr.customer_centred_share * 100, color=lc.C1, lw=0.8, ls=":")
    ax.set_yticks(y)
    ax.set_yticklabels([("All respondents" if r.dimension == "ALL" else f"{lc.short(r.group, 30)} · {lc.short(r.dimension_name, 34)}") + f" (n {r.n})" for r in P.itertuples()], fontsize=7.6)
    ax.invert_yaxis()
    ax.set_xlim(0, 90)
    ax.grid(axis="x", color=lc.GRID, lw=0.4)
    ax.set_xlabel("% of the group (95% posterior interval, Beta(1 + k, 1 + n − k))")
    ax.plot([], [], "s-", color=lc.C2, label="agenda centred on the vendor (Q14 options 1–2: present their products; pitch on a key word)")
    ax.plot([], [], "o--", color=lc.C1, mfc="white", label="agenda centred on the customer (options 4–5: understand our challenges; partner with us)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=8, frameon=False)
    fig.suptitle(f"Q14: the salesperson's agenda is centred on the vendor more often than on the customer in {more_vc} of {len(U)} groups; within a line, "
                 f"{int(vc.clear.sum())} of {len(vc)} pairs differ clearly\n(about {0.05 * len(vc):.0f} expected by chance if no group differed)",
                 x=0.01, ha="left", fontsize=10)
    lc.footer(fig, f"{OID} · BY02 Pr(group A > group B) under Beta posteriors (Gelman et al. 2013) · pairs only within one non-overlapping dimension (R06); "
              "groups n >= 25 (R05) · 'clear' = Pr > 0.975 or < 0.025, fixed in advance · option 3 ('legitimately interested in trying to help us understand how "
              "their products … would work') in neither side · counts reconstructed as round(share × n)", y=0.004)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_agenda.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
