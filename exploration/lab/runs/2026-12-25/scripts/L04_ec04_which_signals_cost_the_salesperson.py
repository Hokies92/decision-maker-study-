#!/usr/bin/env python3
"""L20261225-04 — EC04 signalling (interpretive lens): in the meeting, do decision-makers value the signals that cost a salesperson
work on this customer — and are those the signals salespeople bring?

Question (inversion). From the vendor's side the meeting is where the vendor signals its quality: the demo, the product story, the case
study. Signalling theory (Spence 1973) says a signal is believed only when it is costly to fake — when a weak sender could not afford to
send it. Inverted to the decision-maker's side: which meeting qualities could any salesperson produce, and which require work on this
customer? Which do decision-makers say make a meeting valuable (Q11), and which do salespeople arrive with (Q8)?
Classes (authored before reading, INFERRED): costly to fake — Q11_1 helps me think how to solve a business problem; Q11_3 shows they
understand my business issues; Q11_4 shares insights I did not consider; Q11_5 understands my role and my problems; Q8_3 knowledgeable
about my specific business; Q8_4 can relate to my role; Q8_5 understands my issues and where they can help; Q8_6 prepared for my
questions. Cheap (any vendor can produce) — Q11_6 the presentation or demo was compelling; Q8_1 knowledgeable about their company and
products; Q8_7 has relevant examples or case studies. Not classed — Q11_2 a picture of a future vision; Q8_2 knowledgeable about my
industry (could be either).
Design (stated before results): all 319; Q11 share selecting, Q8 share 'Frequently' (top box; 'Frequently or occasionally' shown). Each
costly item against each cheap item INSIDE one question, as a difference of two shares of the same people, robust only beyond 1.96 × the
worst-case standard error (standard of 2026-12-03); never across Q8 and Q11 (R01), never summed (R03). Rotation by the vendor's persona
key: IS03 IT vs business on each Q11 and Q8 item, BH across 13.
The lens states no quantity of its own (R12): every number is a measured share (DS02, DS03) or a test (IS03). Gates Baseline and Agree
only (R13): both questions sit at Agree. Groups, not people (R07). No respondent is given a role level or stakeholder type.
Writes outputs/L20261225-04_items.csv, _pairs.csv, _signals.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L04_ec04_which_signals_cost_the_salesperson.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261225-04"
CLS = {"Q11_1": "costly", "Q11_3": "costly", "Q11_4": "costly", "Q11_5": "costly", "Q11_6": "cheap", "Q11_2": "not classed",
       "Q8_3": "costly", "Q8_4": "costly", "Q8_5": "costly", "Q8_6": "costly", "Q8_1": "cheap", "Q8_7": "cheap", "Q8_2": "not classed"}
IT, BUS = "C-FUNCTION-ITDM", "C-FUNCTION-BDM"


def dscombo(a, b):
    x, y = sorted([a, b], key=lambda i: int(i.split("_")[1]))
    return f"DS07:{x}+{y}" if a.startswith("Q11") else f"DS07:{x}__topbox+{y}__topbox"


def main():
    gp, qm = lc.gate_profile(), lc.question_map()
    items = []
    for it, c in CLS.items():
        q = it.split("_")[0]
        opts = None if q == "Q11" else [4]
        k, n = lc.k_of(gp, it, lc.ALL, opts)
        ki, ni = lc.k_of(gp, it, IT, opts)
        kb, nb = lc.k_of(gp, it, BUS, opts)
        pp = (ki + kb) / (ni + nb)
        se = (pp * (1 - pp) * (1 / ni + 1 / nb)) ** 0.5
        p = float(2 * norm.sf(abs(ki / ni - kb / nb) / se)) if se > 0 else 1.0
        items.append({"question": q, "item": it, "item_text_VERBATIM": lc.item_text(it, qm), "class_INFERRED": c, "reading": "selected" if q == "Q11" else "Frequently",
                      "share_all": round(k / n, 4), "n_all": n, "top2_all": round(lc.top_share(gp, it, lc.ALL, [3, 4]), 4) if q == "Q8" else "",
                      "share_itdm": round(ki / ni, 4), "share_bdm": round(kb / nb, 4), "it_minus_bus": round(ki / ni - kb / nb, 4), "p_function": round(p, 5),
                      "combo_id": f"IS03:{it}" if q == "Q11" else f"IS03:{it}"})
    I = pd.DataFrame(items)
    I["p_function_bh"] = [round(x, 5) for x in lc.bh(I.p_function)]
    lc.write_csv(I, f"{OID}_items.csv")
    pairs = []
    for q in ["Q11", "Q8"]:
        s = I[I.question == q].set_index("item")
        for a in s[s.class_INFERRED == "costly"].index:
            for b in s[s.class_INFERRED == "cheap"].index:
                d, se, rob = lc.bound_check(s.loc[a, "share_all"], s.loc[b, "share_all"], 319)
                pairs.append({"question": q, "costly": a, "cheap": b, "share_costly": s.loc[a, "share_all"], "share_cheap": s.loc[b, "share_all"],
                              "costly_minus_cheap": round(s.loc[a, "share_all"] - s.loc[b, "share_all"], 4), "worst_case_se": round(se, 4), "robust": rob,
                              "combo_id": dscombo(a, b)})
    Pp = pd.DataFrame(pairs)
    lc.write_csv(Pp, f"{OID}_pairs.csv")
    p11, p8 = Pp[Pp.question == "Q11"], Pp[Pp.question == "Q8"]
    lc.write_summary(OID, [
        ["base", 319, "all respondents; IT 160, business 159"],
        ["q11_valued", "; ".join(f"{r.item} {r.share_all:.2f} ({r.class_INFERRED})" for r in I[I.question == 'Q11'].sort_values('share_all', ascending=False).itertuples()), "share selecting"],
        ["q8_received", "; ".join(f"{r.item} {r.share_all:.2f} ({r.class_INFERRED})" for r in I[I.question == 'Q8'].sort_values('share_all', ascending=False).itertuples()), "share 'Frequently'"],
        ["q11_costly_above_cheap", f"{int((p11.costly_minus_cheap > 0).sum())} of {len(p11)}; robust {int((p11.robust & (p11.costly_minus_cheap > 0)).sum())}",
         "valued: costly item above the cheap item (worst-case bound, same people)"],
        ["q8_costly_above_cheap", f"{int((p8.costly_minus_cheap > 0).sum())} of {len(p8)}; robust {int((p8.robust & (p8.costly_minus_cheap > 0)).sum())}",
         "received: costly preparation above cheap preparation"],
        ["q8_cheap_above_costly", f"{int((p8.costly_minus_cheap < 0).sum())} of {len(p8)}; robust {int((p8.robust & (p8.costly_minus_cheap < 0)).sum())}",
         "received: cheap preparation above costly"],
        ["largest_valued_gap", "; ".join(f"{r.costly}−{r.cheap} {r.costly_minus_cheap:+.2f}" for r in p11.sort_values('costly_minus_cheap', ascending=False).head(2).itertuples()), ""],
        ["largest_received_gap", "; ".join(f"{r.costly}−{r.cheap} {r.costly_minus_cheap:+.2f}" for r in p8.sort_values('costly_minus_cheap').head(2).itertuples()), ""],
        ["function_tests", len(I), "IS03 IT vs business, BH across 13"],
        ["function_bh_below_05", int((I.p_function_bh < 0.05).sum()), "; ".join(f"{r.item} IT {r.share_itdm:.2f} / bus {r.share_bdm:.2f}" for r in I[I.p_function_bh < 0.05].itertuples()) or "none"],
        ["function_p_below_05", int((I.p_function < 0.05).sum()), "; ".join(f"{r.item} {r.it_minus_bus:+.3f} (p {r.p_function:.3f})" for r in I[I.p_function < 0.05].itertuples()) or "none"],
        ["demo", f"Q11_6 IT {I.set_index('item').loc['Q11_6', 'share_itdm']:.2f} / bus {I.set_index('item').loc['Q11_6', 'share_bdm']:.2f}", "the cheap signal, by function"],
    ])

    # ---- visual: two panels (valued, received); bars per item, hatched = cheap, solid = costly, open = not classed
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2))
    sty = {"costly": dict(color=lc.C1, hatch=None), "cheap": dict(color="white", hatch="///"), "not classed": dict(color="#e0e0e0", hatch=None)}
    for ax, q, ttl, xl in [(axes[0], "Q11", "Valued — Q11 'What would you consider a valuable meeting…?'", "share selecting (all 319)"),
                           (axes[1], "Q8", "Received — Q8 'how often are they prepared…'", "share 'Frequently' (all 319)")]:
        s = I[I.question == q].sort_values("share_all", ascending=False)
        for k, r in enumerate(s.itertuples()):
            ax.barh(k, r.share_all, height=0.62, edgecolor=lc.INK, lw=0.7, **sty[r.class_INFERRED])
            ax.text(r.share_all + 0.01, k, f"{r.share_all:.2f} · {r.class_INFERRED}", va="center", fontsize=8)
        ax.set_yticks(range(len(s)))
        ax.set_yticklabels([f"{r.item} · {lc.short(r.item_text_VERBATIM, 46)}" for r in s.itertuples()], fontsize=8)
        ax.set_ylim(len(s) - 0.5, -0.6)
        ax.set_xlim(0, 0.95)
        ax.set_xlabel(xl)
        ax.set_title(ttl, loc="left", fontsize=9)
    axes[0].barh([], [], color=lc.C1, edgecolor=lc.INK, label="costly to fake: needs work on this customer (INFERRED)")
    axes[0].barh([], [], color="white", hatch="///", edgecolor=lc.INK, label="cheap: any vendor can produce it (INFERRED)")
    axes[0].barh([], [], color="#e0e0e0", edgecolor=lc.INK, label="not classed")
    axes[0].legend(fontsize=7.5, frameon=False, loc="lower right")
    fig.suptitle("Signals in the meeting: which ones cost the salesperson work on this customer — and which do decision-makers value, and receive?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · EC04 signalling (Spence 1973), interpretive lens: it states no quantity of its own (R12) · classes authored before reading (INFERRED) · costly vs cheap compared item by item inside one question "
              "against the worst-case standard error, never across Q8 and Q11 (R01) · IS03 IT vs business in the data file · groups, not people (R07)", y=0.02)
    lc.save(fig, f"{OID}_signals.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
