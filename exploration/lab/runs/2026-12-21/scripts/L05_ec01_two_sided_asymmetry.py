#!/usr/bin/env python3
"""L20261221-05 — Information asymmetry (EC01, interpretive lens): who knows what the other side does not — the salesperson's knowledge
of the vendor's side and of the decision-maker's side (Q8, Agree) beside the decision-maker's purchase limit and whether they will share it
(Q20, Case), in every kind of decision-maker.

Question (analytical; inversion). The vendor's frame of information asymmetry runs one way: the customer arrives researched, so the vendor
must close the information gap about the customer (lexicon L11: account research; call prep). Akerlof's lens asks for both sides: what each
party holds that the other lacks. From the decision-maker's side, the salesperson arrives knowing its own products and seldom the
decision-maker's business; the decision-maker holds the purchase limit the vendor qualifies on, and mostly keeps it. Does each side hold
the half the other needs — and in every kind of decision-maker?

Method: EC01 information asymmetry (register, interpretive lens; Akerlof 1970). R12: the lens states no quantity of its own — every number
shown is a measured share from the gate profile with its Wilson 95% interval (IS01): Q8_1 and Q8_3 'Frequently' (top box); Q20 'Yes,
purchase limit and I'm not willing to share' (option 3), 'Yes … willing to share' (option 2), 'No purchase limit' (option 1); and, inside
Q20 alone, the share not willing to share among those with a limit = option 3 / (options 2 + 3) — one question, one base (R01 not engaged).
Nothing is added, subtracted or divided across Q8 and Q20 (R01); the two questions sit side by side as two panels of one lens. Each group is
read against itself; groups below 25 are shown only (R05). Combinations EC01:Q8_1__topbox, EC01:Q8_3__topbox, EC01:Q20_PurchaseLimit
(valid.csv, valid_with_condition R12).
Writes outputs/L20261221-05_sides.csv, _asymmetry.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L05_ec01_two_sided_asymmetry.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-05"
COMBOS = ["EC01:Q8_1__topbox", "EC01:Q8_3__topbox", "EC01:Q20_PurchaseLimit"]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for c in COMBOS:
        assert c in valid, c
    groups = [lc.ALL] + lc.groups39(coh)
    rows = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        k_prod = lc.top_share(gp, "Q8_1", g, [4])
        k_bus = lc.top_share(gp, "Q8_3", g, [4])
        none = lc.top_share(gp, "Q20_PurchaseLimit", g, [1])
        share = lc.top_share(gp, "Q20_PurchaseLimit", g, [2])
        keep = lc.top_share(gp, "Q20_PurchaseLimit", g, [3])
        dk = lc.top_share(gp, "Q20_PurchaseLimit", g, [4])
        with_limit = share + keep
        r = {"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n,
             "vendor_knows_own_products_Q8_1": round(k_prod, 4), "vendor_knows_my_business_Q8_3": round(k_bus, 4),
             "no_limit_Q20_1": round(none, 4), "limit_shared_Q20_2": round(share, 4), "limit_kept_Q20_3": round(keep, 4), "dont_know_Q20_4": round(dk, 4),
             "kept_among_with_limit": round(keep / with_limit, 4) if with_limit > 0 else np.nan, "with_limit_n_reconstructed": int(round(with_limit * n))}
        for key, val in [("Q8_1", k_prod), ("Q8_3", k_bus), ("Q20_3", keep)]:
            lo, hi = lc.wilson(val, n)
            r[f"{key}_lo"], r[f"{key}_hi"] = round(lo, 4), round(hi, 4)
        m = r["with_limit_n_reconstructed"]
        lo, hi = lc.wilson(r["kept_among_with_limit"], m) if m else (np.nan, np.nan)
        r["kept_among_with_limit_lo"], r["kept_among_with_limit_hi"] = round(lo, 4), round(hi, 4)
        r["kept_majority_among_with_limit"] = bool(m >= lc.MIN_N and lo > 0.5)
        r["business_known_minority"] = bool(r["Q8_3_hi"] < 0.5)
        rows.append(r)
    D = pd.DataFrame(rows)
    D["combo_ids"] = "; ".join(COMBOS)
    D["wording_VERBATIM"] = (f"Q8 '{lc.stem('Q8_1', qm)}' — Q8_1 '{lc.item_text('Q8_1', qm)}'; Q8_3 '{lc.item_text('Q8_3', qm)}' ('Frequently'); "
                             f"Q20 '{lc.stem('Q20_PurchaseLimit', qm)}' — options as in the gate profile")
    lc.write_csv(D, f"{OID}_sides.csv")
    a = D[D.cohort == lc.ALL].iloc[0]
    U = D[D.cohort != lc.ALL]
    lvl = D[D.dimension == "D-LEVEL"]
    fn = D[D.dimension == "D-FUNCTION"]
    lc.write_summary(OID, [
        ["vendor_side_all_319", f"knows own products {a.vendor_knows_own_products_Q8_1:.3f} ({a.Q8_1_lo:.3f}–{a.Q8_1_hi:.3f}); knows my business {a.vendor_knows_my_business_Q8_3:.3f} ({a.Q8_3_lo:.3f}–{a.Q8_3_hi:.3f})",
         "Q8 'Frequently' (Agree)"],
        ["decision_maker_side_all_319", f"no limit {a.no_limit_Q20_1:.3f}; limit shared {a.limit_shared_Q20_2:.3f}; limit kept {a.limit_kept_Q20_3:.3f}; don't know {a.dont_know_Q20_4:.3f}",
         "Q20 (Case)"],
        ["kept_among_with_limit_all_319", f"{a.kept_among_with_limit:.3f}", f"Q20 option 3 / (options 2 + 3), one question; Wilson {a.kept_among_with_limit_lo:.3f}–{a.kept_among_with_limit_hi:.3f}; "
                                                                          f"{a.with_limit_n_reconstructed} with a limit (reconstructed)"],
        ["groups", len(U), "groups (n >= 25) in the 11 non-overlapping dimensions"],
        ["business_known_minority_groups", int(U.business_known_minority.sum()), "groups where 'knows my specific business' is a minority beyond the Wilson interval"],
        ["kept_majority_groups", int(U.kept_majority_among_with_limit.sum()), "groups where most of those with a limit keep it (Wilson lower bound above half, at least 25 with a limit)"],
        ["both_sides_groups", int((U.business_known_minority & U.kept_majority_among_with_limit).sum()), "groups where both hold: the salesperson seldom knows the business and the limit is mostly kept"],
        ["kept_range", f"{U.kept_among_with_limit.min():.2f}–{U.kept_among_with_limit.max():.2f}", "kept among those with a limit, across the groups"],
        ["business_range", f"{U.vendor_knows_my_business_Q8_3.min():.2f}–{U.vendor_knows_my_business_Q8_3.max():.2f}", "knows my business 'Frequently', across the groups"],
        ["level", "; ".join(f"{coh.loc[r.cohort, 'label']} business {r.vendor_knows_my_business_Q8_3:.2f} / limit kept {r.kept_among_with_limit:.2f} (no limit {r.no_limit_Q20_1:.2f})" for r in lvl.itertuples()),
         "Q8_3 'Frequently' / Q20 kept among those with a limit"],
        ["function", "; ".join(f"{coh.loc[r.cohort, 'label']} business {r.vendor_knows_my_business_Q8_3:.2f} / limit kept {r.kept_among_with_limit:.2f}" for r in fn.itertuples()), ""],
        ["lowest_kept", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.kept_among_with_limit:.2f}" for r in U.sort_values(['kept_among_with_limit', 'cohort']).head(3).itertuples()),
         "groups where those with a limit most often share it"],
    ])

    # ---- visual: two panels, same group order; left: what the salesperson knows (two markers); right: the decision-maker's limit (stacked, hatched)
    lc.setup_plot()
    P = pd.concat([D[D.cohort == lc.ALL], U.sort_values(["kept_among_with_limit", "cohort"], ascending=[False, True])])
    fig = plt.figure(figsize=(15.5, 14))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.15], wspace=0.08)
    ax, bx = fig.add_subplot(gs[0]), fig.add_subplot(gs[1], sharey=None)
    y = np.arange(len(P))
    for key, lo, hi, m, c, lab in [("vendor_knows_own_products_Q8_1", "Q8_1_lo", "Q8_1_hi", "D", lc.C2, "knows their company and products (Q8_1)"),
                                   ("vendor_knows_my_business_Q8_3", "Q8_3_lo", "Q8_3_hi", "o", lc.C1, "knows my specific business (Q8_3)")]:
        ax.errorbar(P[key], y, xerr=[P[key] - P[lo], P[hi] - P[key]], fmt=m, color=c, mec=lc.INK, ms=6, capsize=2, lw=1, label=lab)
    ax.axvline(0.5, color=lc.INK, lw=0.7, ls="--")
    ax.set_yticks(y)
    ax.set_yticklabels([lc.tagged(c, coh, 30) for c in P.cohort], fontsize=7.4)
    ax.set_ylim(len(P) - 0.5, -1.2)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Share of the group: salespeople 'Frequently' arrive … (Q8, Agree)")
    ax.legend(fontsize=7.6, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    ax.set_title("What the salesperson brings", loc="left", fontsize=10, pad=30)
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    left = np.zeros(len(P))
    for key, c, hat, lab in [("limit_kept_Q20_3", lc.C2, "xx", "limit, not willing to share"), ("limit_shared_Q20_2", lc.C3, "//", "limit, willing to share"),
                             ("no_limit_Q20_1", "#e0e0e0", "", "no purchase limit"), ("dont_know_Q20_4", "white", "..", "don't know / not applicable")]:
        bx.barh(y, P[key], left=left, color=c, hatch=hat, edgecolor=lc.INK, lw=0.4, label=lab)
        left = left + P[key].values
    for yi, r in enumerate(P.itertuples()):
        bx.text(1.01, yi, f"{r.kept_among_with_limit:.2f}", va="center", fontsize=7.2)
    bx.text(1.01, -1.0, "kept among\nthose with\na limit", fontsize=7, va="bottom")
    bx.set_yticks(y)
    bx.set_yticklabels([])
    bx.set_ylim(len(P) - 0.5, -1.2)
    bx.set_xlim(0, 1)
    bx.set_xlabel("Share of the group (Q20 'Do you have a purchase limit? If so, what is it?', Case)")
    bx.legend(fontsize=7.4, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    bx.set_title("What the decision-maker holds back", loc="left", fontsize=10, pad=30)
    fig.suptitle("Information asymmetry runs both ways: the salesperson knows the vendor's side, the decision-maker keeps the limit (two questions side by side, never combined)",
                 x=0.01, ha="left", fontsize=10.5, y=0.995)
    lc.footer(fig, f"{OID} · EC01 information asymmetry (Akerlof 1970), interpretive lens: every number is a measured share (R12) · Q8 and Q20 never added, subtracted or divided (R01) · "
                   "Wilson 95% intervals · groups sorted by 'kept among those with a limit' · marker shapes and hatches, not colour alone · groups, not people (R07)", y=0.06)
    lc.save(fig, f"{OID}_asymmetry.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
