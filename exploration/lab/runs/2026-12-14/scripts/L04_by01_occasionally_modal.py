#!/usr/bin/env python3
"""L20261214-04 — BY01 posterior for a share, extended to the whole answer (Dirichlet): is 'Occasionally' the decision-maker's typical
experience — credibly, item by item and group by group — and is it the same for what they do as for what they receive?

PT12 (emerging, but on direction only): 'Most of what decision-makers experience from salespeople happens "occasionally" — enough for
a vendor to say "we do that", not enough for a decision-maker to count on it.' No supporting cell yet rests on a test or a posterior
threshold. This output gives one.
Method: BY01 (method register; Gelman et al. 2013) — the beta-binomial posterior for one share, taken to its multinomial form: a
Dirichlet(1 + counts) posterior over the four frequency answers (Never, Rarely, Occasionally, Frequently) of one item in one group;
P('Occasionally' is the largest share) by seeded Monte Carlo (20,000 draws). Threshold stated before results: P >= 0.975 'credibly
modal'; P <= 0.025 'credibly not modal'. Each group read on its own (no group compared with another: R05, R06 not engaged).
Items (every BY01:<item> combination is in valid.csv, checked): what decision-makers RECEIVE from salespeople — Q8_1…Q8_7 (prepared),
Q9 (meetings valuable); what decision-makers THEMSELVES DO — Q3_1…Q3_6 (respond to a contact method), Q4_1…Q4_4 (initiate a meeting
after a referral), Q10 (accept a follow-on meeting), Q16 (choose the vendor who turned a vision into a path to value). The split is
the operation (mirror: received vs done), authored before results (INFERRED).
Scope: all 319 and the 39 published groups (n >= 25, 11 non-overlapping dimensions). Counts reconstructed as round(share × base).
Writes outputs/L20261214-04_posteriors.csv, _modal.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261214-04"
RECEIVED = [f"Q8_{i}" for i in range(1, 8)] + ["Q9"]
DONE = [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + ["Q10", "Q16"]
CAT = ["Never", "Rarely", "Occasionally", "Frequently"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for it in RECEIVED + DONE:
        assert f"BY01:{it}" in valid, it
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    rows = []
    seed = 20261214
    for it in RECEIVED + DONE:
        for g in groups:
            q = gp[(gp["item"] == it) & (gp.cohort == g)].dropna(subset=["o"])
            base = int(round(float(q.base.astype(float).iloc[0])))
            sh = {int(o): float(s) for o, s in zip(q.o, q.share_f)}
            c = [int(round(sh.get(o, 0.0) * base)) for o in (1, 2, 3, 4)]
            pm = lc.dirichlet_modal(c, seed=seed)
            seed += 1
            obs_mode = CAT[int(np.argmax(c))]
            rows.append({"combo_id": f"BY01:{it}", "item": it, "role_INFERRED": "received from salespeople" if it in RECEIVED else "done by the decision-maker",
                         "gate": q.gate.iloc[0], "item_label_VERBATIM": lc.item_text(it, qm) or lc.stem(it, qm), "cohort": g, "group": lc.label(g, coh),
                         "n": sum(c), **{f"count_{k.lower()}": v for k, v in zip(CAT, c)}, "observed_mode": obs_mode,
                         "share_occasionally": round(c[2] / sum(c), 4), "p_occasionally_modal": round(float(pm[2]), 4),
                         "p_frequently_modal": round(float(pm[3]), 4), "p_rarely_modal": round(float(pm[1]), 4),
                         "verdict": "credibly modal" if pm[2] >= 0.975 else ("credibly not modal" if pm[2] <= 0.025 else "unsettled")})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_posteriors.csv")
    A = D[D.cohort == lc.ALL]
    Gs = D[D.cohort != lc.ALL]

    def tally(role):
        q = Gs[Gs.role_INFERRED == role]
        return q, f"{int((q.verdict == 'credibly modal').sum())} of {len(q)} item × group cells credibly modal; {int((q.verdict == 'credibly not modal').sum())} credibly not; {int((q.verdict == 'unsettled').sum())} unsettled"

    qr, tr = tally("received from salespeople")
    qd, td = tally("done by the decision-maker")
    per_item = Gs.groupby("item").apply(lambda q: int((q.verdict == "credibly modal").sum()), include_groups=False)
    lc.write_summary(OID, [
        ["items", len(RECEIVED) + len(DONE), f"received {len(RECEIVED)}; done {len(DONE)}"],
        ["all_319_received", "; ".join(f"{r.item} {r.share_occasionally:.3f} (P {r.p_occasionally_modal:.3f})" for r in A[A.role_INFERRED == 'received from salespeople'].itertuples()), "share 'Occasionally' (P it is the largest answer)"],
        ["all_319_done", "; ".join(f"{r.item} {r.share_occasionally:.3f} (P {r.p_occasionally_modal:.3f})" for r in A[A.role_INFERRED == 'done by the decision-maker'].itertuples()), ""],
        ["all_319_received_credibly_modal", int((A[A.role_INFERRED == 'received from salespeople'].verdict == 'credibly modal').sum()), f"of {len(RECEIVED)}"],
        ["all_319_done_credibly_modal", int((A[A.role_INFERRED == 'done by the decision-maker'].verdict == 'credibly modal').sum()), f"of {len(DONE)}"],
        ["groups_received", tr, "39 groups"],
        ["groups_done", td, "39 groups"],
        ["received_not_modal_cells", "; ".join(f"{r.item} {r.group.split(' (')[0]} ({r.observed_mode})" for r in qr[qr.verdict == 'credibly not modal'].itertuples()) or "none", ""],
        ["items_modal_in_every_group", "; ".join(i for i, v in per_item.items() if v == 39) or "none", ""],
        ["items_modal_in_no_group", "; ".join(i for i, v in per_item.items() if v == 0) or "none", ""],
        ["frequently_modal_all_319", "; ".join(f"{r.item} (P {r.p_frequently_modal:.3f})" for r in A[A.p_frequently_modal >= 0.5].itertuples()) or "none", "items where 'Frequently' is more likely than not the largest answer"],
    ])

    # ---- visual: item rows, 39 group columns; glyph per verdict (filled circle, cross, dot) — not colour alone
    lc.setup_plot()
    items = RECEIVED + DONE
    cols = [g for g in groups if g != lc.ALL]
    fig, ax = plt.subplots(figsize=(15, 8.5))
    for yi, it in enumerate(items):
        for xi, g in enumerate([lc.ALL] + cols):
            r = D[(D["item"] == it) & (D.cohort == g)].iloc[0]
            x = xi
            if r.verdict == "credibly modal":
                ax.plot(x, yi, "o", ms=8, color=lc.C1)
            elif r.verdict == "credibly not modal":
                ax.plot(x, yi, "X", ms=8, color=lc.C2)
            else:
                ax.plot(x, yi, ".", ms=7, color=lc.MUTED)
        n_mod = int((Gs[Gs["item"] == it].verdict == "credibly modal").sum())
        ax.text(len(cols) + 1.2, yi, f"{n_mod}/39", va="center", fontsize=8)
    ax.axhline(len(RECEIVED) - 0.5, color=lc.INK, lw=0.8)
    ax.text(len(cols) + 3.2, (len(RECEIVED) - 1) / 2, "received from\nsalespeople", va="center", fontsize=8.5, fontweight="bold")
    ax.text(len(cols) + 3.2, len(RECEIVED) + (len(DONE) - 1) / 2, "done by the\ndecision-maker", va="center", fontsize=8.5, fontweight="bold")
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{it} · {lc.short(lc.item_text(it, qm) or lc.fragment(it, qm), 40)}" for it in items], fontsize=7.8)
    ax.set_xticks(range(len(cols) + 1))
    ax.set_xticklabels([lc.tagged(g, coh) for g in [lc.ALL] + cols], rotation=70, ha="right", fontsize=6.6)
    ax.axvline(0.5, color=lc.MUTED, lw=0.6)
    ax.set_xlim(-0.6, len(cols) + 5.5)
    ax.set_ylim(len(items) - 0.4, -0.6)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("Is 'Occasionally' the typical answer? ● credibly the largest answer (P ≥ 0.975)   ✕ credibly not (P ≤ 0.025)   · unsettled", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · BY01 extended to a Dirichlet(1 + counts) posterior over Never / Rarely / Occasionally / Frequently; 20,000 seeded draws per cell · each group read on "
              "its own, never compared · counts reconstructed from published shares · 'received' vs 'done' authored before results (INFERRED) · group shares, no respondent given a level", y=-0.1)
    lc.save(fig, f"{OID}_modal.svg")
    print(A[["item", "share_occasionally", "p_occasionally_modal", "verdict"]].to_string())
    print(per_item.to_string())


if __name__ == "__main__":
    main()
