#!/usr/bin/env python3
"""L20261230-06 — CM04 correlation of two measures across groups, ROTATED to the door itself as a reading NAMED IN ADVANCE: PT112 (2026-12-29)
reads that the doors others hold (referrals, Q4; screening, Q5) carry no information about what follows the door. On 2026-12-29 the next
reading was named: does the referral's source matter at the door itself? The binned appointments field the lead asked for (Q6) is not paired
by the engine (P20261230-02); the expressible form is the other door the decision-maker holds — answering a salesperson's approach by channel
(Q3). Across the 39 kinds of decision-maker: are the groups more often moved by a referral the groups that more often answer a salesperson
directly — or are the two doors unrelated?

Why this vantage: a vendor's outbound playbook treats referral and direct outreach as substitutes along one 'reachability' score (lexicon L05
prospecting; L07 referral; L06 gatekeeper): reach the reachable. If the groups who answer the phone are not the groups who act on a referral,
there is no single reachability, and each door needs its own map.
Method: Spearman rank correlation across the 39 groups (n >= 25) between the 'Frequently' share of Q4_k ('How often do you initiate a meeting
after the following types of referrals?' — colleague inside, colleague outside, subordinate, superior) and the 'Frequently' share of Q3_j ('How
likely are you to respond to each method of being contacted by a vendor sales person?' — phone, voicemail, email, LinkedIn, Twitter, letter/mail)
(VERBATIM): 24 pairs, each a CM04 combination in valid.csv. Null: 9,999 restricted permutations that relabel groups only within their own
dimension (lab_common.restricted_perm; groups overlap across dimensions, never within one), seed 20261230; two-sided p; BH across the 24 pairs.
Prediction fixed before results (PT112 rotated): P1: fewer than a quarter of the 24 pairs (at most 5) are positive beyond BH. Reported beside
it, not predicted: whether a superior's referral (Q4_4) moves with the direct channels more than a colleague's (Q4_1) — median rho.
Rules: across groups, so the result describes groups, not people (R07, ecological: Robinson 1950); one cut of one item on each side, never a
difference between questions (R01); groups n >= 25 (R05). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261230-06_pairs.csv, _groups.csv, _doors.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L06_cm04_others_doors_and_own_doors.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-06"
SEED, PERMS = 20261230, 9999
Q3 = {"Q3_1": "phone", "Q3_2": "voicemail", "Q3_3": "email", "Q3_4": "LinkedIn", "Q3_5": "Twitter", "Q3_6": "letter/mail"}
Q4 = {"Q4_1": "colleague inside", "Q4_2": "colleague outside", "Q4_3": "subordinate", "Q4_4": "superior"}


def ranks(v):
    from scipy.stats import rankdata
    return rankdata(v)


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    groups = lc.groups39(coh)
    rng = np.random.default_rng(SEED)
    share = {it: np.array([lc.top_share(gp, it, g, [4]) for g in groups]) for it in list(Q3) + list(Q4)}
    G = pd.DataFrame({"cohort": groups, "label": [lc.tagged(g, coh) for g in groups], "dimension": [coh.loc[g, "dimension_id"] for g in groups],
                      "n": [int(coh.loc[g, "n_i"]) for g in groups], **{f"{it}_frequently": np.round(share[it], 4) for it in list(Q3) + list(Q4)}})
    lc.write_csv(G, f"{OID}_groups.csv")
    perms = [lc.restricted_perm(groups, coh, rng) for _ in range(PERMS)]
    rows = []
    for a in Q4:
        ra = ranks(share[a])
        ra = (ra - ra.mean()) / ra.std()
        for b in Q3:
            combo = f"CM04:{b}__topbox+{a}__topbox"
            assert combo in valid, combo
            rb = ranks(share[b])
            rb = (rb - rb.mean()) / rb.std()
            rho = float((ra * rb).mean())
            nul = np.array([float((ra * rb[o]).mean()) for o in perms])
            p = float(min(1.0, 2 * min((1 + (nul >= rho - 1e-12).sum()) / (PERMS + 1), (1 + (nul <= rho + 1e-12).sum()) / (PERMS + 1))))
            rows.append({"referral_item": a, "referral": Q4[a], "channel_item": b, "channel": Q3[b], "rho": round(rho, 4), "null_lo": round(float(np.quantile(nul, 0.025)), 4),
                         "null_hi": round(float(np.quantile(nul, 0.975)), 4), "null_mean": round(float(nul.mean()), 4), "p_restricted": round(p, 5), "groups": len(groups), "combo_id": combo})
    R = pd.DataFrame(rows)
    R["p_bh"] = np.round(lc.bh(R.p_restricted.values), 5)
    R["verdict"] = np.where(R.p_bh < 0.05, np.where(R.rho > 0, "positive (BH)", "negative (BH)"), np.where(R.p_restricted < 0.05, np.where(R.rho > 0, "positive (uncorrected)", "negative (uncorrected)"), ""))
    lc.write_csv(R, f"{OID}_pairs.csv")
    pos_bh = int(((R.p_bh < 0.05) & (R.rho > 0)).sum())
    p1 = "held" if pos_bh <= 5 else "not held"
    med = R.groupby("referral").rho.median()
    lc.write_summary(OID, [
        ["pairs", len(R), f"Q4 referral source × Q3 channel, 'Frequently' shares, across {len(groups)} groups n >= 25"],
        ["rho_range", f"{R.rho.min():+.2f} to {R.rho.max():+.2f}", f"median {R.rho.median():+.2f}; positive {int((R.rho > 0).sum())} of {len(R)}; restricted-null mean median {R.null_mean.median():+.2f}"],
        ["beyond_bh", int((R.p_bh < 0.05).sum()), "; ".join(f"{r.referral} × {r.channel} ρ {r.rho:+.2f} (BH {r.p_bh:.4f})" for r in R[R.p_bh < 0.05].sort_values("p_bh").itertuples()) or "none"],
        ["uncorrected", int((R.p_restricted < 0.05).sum()), "; ".join(f"{r.referral} × {r.channel} ρ {r.rho:+.2f} (p {r.p_restricted:.4f})" for r in R[(R.p_restricted < 0.05) & (R.p_bh >= 0.05)].itertuples()) or "none"],
        ["p1_others_doors_unrelated", p1, f"P1 (PT112 rotated): {pos_bh} of 24 pairs positive beyond BH (held if at most 5)"],
        ["by_referral", "; ".join(f"{k} median ρ {med[k]:+.2f}" for k in Q4.values()), "median rho with the six channels, per referral source"],
        ["by_channel", "; ".join(f"{v} median ρ {R[R.channel == v].rho.median():+.2f}" for v in Q3.values()), "median rho with the four referral sources, per channel"],
        ["superior_vs_colleague", f"superior {med['superior']:+.2f} vs colleague inside {med['colleague inside']:+.2f}", "reported, not predicted"],
    ])

    # ---- visual: (left) 4 × 6 matrix of rho with the verdict marked in text; (right) the strongest pair as a scatter of the 39 groups
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.6), gridspec_kw={"width_ratios": [1.15, 1]})
    M = np.array([[R[(R.referral_item == a) & (R.channel_item == b)].rho.iloc[0] for b in Q3] for a in Q4])
    im = ax.imshow(M, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    for i, a in enumerate(Q4):
        for j, b in enumerate(Q3):
            r = R[(R.referral_item == a) & (R.channel_item == b)].iloc[0]
            mark = {"positive (BH)": "\n+ BH", "negative (BH)": "\n− BH", "positive (uncorrected)": "\n+?", "negative (uncorrected)": "\n−?"}.get(r.verdict, "")
            ax.text(j, i, f"{r.rho:+.2f}{mark}", ha="center", va="center", fontsize=8.5, fontweight="bold" if "BH" in r.verdict else "normal",
                    color="white" if abs(r.rho) > 0.6 else lc.INK)
    ax.set_xticks(range(len(Q3)))
    ax.set_xticklabels([f"{k}\n{v}" for k, v in Q3.items()], fontsize=8)
    ax.set_yticks(range(len(Q4)))
    ax.set_yticklabels([f"{k} · {v}" for k, v in Q4.items()], fontsize=8)
    ax.set_xlabel("answers a salesperson's approach 'Frequently' (Q3 channel) — the door the decision-maker holds", fontsize=8)
    ax.set_ylabel("initiates a meeting 'Frequently' after a referral (Q4 source)\n— the door others hold", fontsize=8)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01)
    cb.set_label("Spearman ρ across 39 groups", fontsize=8)
    ax.set_title("Do the groups moved by referrals answer salespeople directly?", loc="left", fontsize=10)
    top = R.reindex(R.rho.abs().sort_values(ascending=False).index).iloc[0]
    mk = {d: m for d, m in zip(sorted(G.dimension.unique()), "osD^vP<>*hX")}
    for d in sorted(G.dimension.unique()):
        s = G[G.dimension == d]
        ax2.scatter(s[f"{top.referral_item}_frequently"], s[f"{top.channel_item}_frequently"], marker=mk[d], s=34, facecolor="white", edgecolor=lc.C1, lw=1, label=lc.DIM_TAG.get(d, d))
    ax2.set_xlabel(f"{top.referral_item} 'Frequently' — referral from a {top.referral}", fontsize=8)
    ax2.set_ylabel(f"{top.channel_item} 'Frequently' — responds to {top.channel}", fontsize=8)
    ax2.set_title(f"Largest |ρ|: {top.referral} × {top.channel}, ρ {top.rho:+.2f} (restricted p {top.p_restricted:.3f}, BH {top.p_bh:.3f})", loc="left", fontsize=9.5)
    ax2.legend(fontsize=7, frameon=False, ncol=2, loc="best", title="dimension (marker)", title_fontsize=7)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    lc.footer(fig, f"{OID} · CM04 correlation across groups (register; Robinson 1950 on ecological readings) · 24 engine combinations · restricted permutation null "
              "(relabel within dimension), 9,999 draws, BH across 24 · named in advance from PT112 · describes groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_doors.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
