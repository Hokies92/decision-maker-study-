#!/usr/bin/env python3
"""L20261214-07 — NS03 code co-occurrence network, across two coding layers: when decision-makers credit or blame the SALESPERSON, the
VENDOR ORGANISATION or the PRODUCT, which behaviours travel with each — and is the map of the worst the mirror of the map of the best?

Earlier NS03 networks (2026-12-03, -08, -12) linked behaviours with behaviours. This one links two layers coded on the same answers
(Phase 5, one coder, INFERRED): attribution (whom the answer credits or blames: A-SALESPERSON, A-VENDOR, A-PRODUCT) and behaviour.
Engine combinations NS03:CODE:attribution and NS03:CODE:behaviour are in valid.csv (checked).
Unit: one codable answer (carries a valence code) to Q22–Q25; best = Q22 (MOST effective sales teams) and Q24 (BEST relationships),
worst = Q23 and Q25. Tie weight = answers that carry both codes. Lift = observed ÷ expected under independence (row total × column
total ÷ answers). Null: attribution sets shuffled across answers within the frame (keeps every answer's behaviours and the frame's
attribution mix), 4,999 seeded draws; two-sided p per tie; BH within frame. Ties shown when observed >= 3 answers.
Mirror: the best map and the worst map are drawn side by side on the same layout; a behaviour's 'side' = share of its tie weight going
to the salesperson rather than the vendor organisation.
Limits: answers by the same respondent (Q22 and Q24, or Q23 and Q25) are not independent — the answer-level null is optimistic by an
unknown amount; one coder; written answers only (R08); no respondent given a role level or stakeholder type.
Writes outputs/L20261214-07_ties.csv, _sides.csv, _network.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261214-07"
PERMS = 4999
FR = {"Q22": "best", "Q24": "best", "Q23": "worst", "Q25": "worst"}
ATT = ["A-SALESPERSON", "A-VENDOR", "A-PRODUCT"]
ATT_LAB = {"A-SALESPERSON": "the salesperson", "A-VENDOR": "the vendor organisation", "A-PRODUCT": "the product"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert {"NS03:CODE:attribution", "NS03:CODE:behaviour"} <= valid
    codes = lc.rd("05_open_ended/codes.csv")
    fr = lc.rd("05_open_ended/coding_frame.csv")
    lab = dict(zip(fr.code, fr.label))
    codes = codes[codes["item"].isin(FR)]
    cod = codes[codes.layer == "valence"][["answer_id", "item"]].drop_duplicates()
    cod["frame"] = cod["item"].map(FR)
    att = codes[(codes.layer == "attribution") & codes.answer_id.isin(cod.answer_id) & codes.code.isin(ATT)]
    beh = codes[(codes.layer == "behaviour") & codes.answer_id.isin(cod.answer_id)]
    behs = sorted(beh.code.unique())
    rng = np.random.default_rng(20261214)
    rows, sides = [], []
    for frame in ["best", "worst"]:
        ids = sorted(cod[cod.frame == frame].answer_id)
        ix = {a: i for i, a in enumerate(ids)}
        A = np.zeros((len(ids), len(ATT)), int)
        B = np.zeros((len(ids), len(behs)), int)
        for r in att[att.answer_id.isin(ix)].itertuples():
            A[ix[r.answer_id], ATT.index(r.code)] = 1
        for r in beh[beh.answer_id.isin(ix)].itertuples():
            B[ix[r.answer_id], behs.index(r.code)] = 1
        N = len(ids)
        obs = A.T @ B
        exp = np.outer(A.sum(0), B.sum(0)) / N
        ge = np.zeros_like(obs, float)
        le = np.zeros_like(obs, float)
        for _ in range(PERMS):
            nb = A[rng.permutation(N)].T @ B
            ge += nb >= obs
            le += nb <= obs
        p = np.minimum(1.0, 2 * np.minimum((ge + 1) / (PERMS + 1), (le + 1) / (PERMS + 1)))
        keep = [(i, j) for i in range(len(ATT)) for j in range(len(behs)) if obs[i, j] >= 3]
        padj = lc.bh([p[i, j] for i, j in keep])
        for (i, j), pa in zip(keep, padj):
            rows.append({"frame": frame, "answers_in_frame": N, "attribution": ATT[i], "attribution_label": ATT_LAB[ATT[i]], "behaviour_code": behs[j],
                         "behaviour": lab.get(behs[j], behs[j]), "answers_both": int(obs[i, j]), "expected": round(float(exp[i, j]), 3),
                         "lift": round(float(obs[i, j] / exp[i, j]), 3) if exp[i, j] else float("nan"), "p_two": round(float(p[i, j]), 4),
                         "p_bh_frame": round(float(pa), 4), "holds_after_bh": bool(pa < 0.05)})
        for j, b in enumerate(behs):
            s, v = int(obs[0, j]), int(obs[1, j])
            if s + v >= 5:
                sides.append({"frame": frame, "behaviour_code": b, "behaviour": lab.get(b, b), "salesperson": s, "vendor_organisation": v,
                              "product": int(obs[2, j]), "share_to_salesperson": round(s / (s + v), 4)})
    T = pd.DataFrame(rows)
    Sd = pd.DataFrame(sides)
    lc.write_csv(T, f"{OID}_ties.csv")
    lc.write_csv(Sd, f"{OID}_sides.csv")
    piv = Sd.pivot_table(index="behaviour", columns="frame", values="share_to_salesperson")
    both = piv.dropna()
    flips = both[((both.best - 0.5) * (both.worst - 0.5)) < 0]
    hold = T[T.holds_after_bh]

    def frame_line(f):
        q = T[(T.frame == f) & (T.p_two < 0.05)].sort_values("lift", ascending=False)
        return "; ".join(f"{r.attribution_label} × {r.behaviour} {r.answers_both} (lift {r.lift:.2f}, p {r.p_two:.3f})" for r in q.itertuples()) or "none"

    att_share = att[["answer_id", "code"]].merge(cod[["answer_id", "frame"]], on="answer_id").groupby(["frame", "code"]).answer_id.nunique().unstack(fill_value=0)
    lc.write_summary(OID, [
        ["answers", f"best {int((cod.frame == 'best').sum())}; worst {int((cod.frame == 'worst').sum())}", "codable answers to Q22/Q24 and Q23/Q25"],
        ["attribution_mix", "; ".join(f"{f}: " + ", ".join(f"{ATT_LAB[c]} {int(att_share.loc[f, c])}" for c in ATT if c in att_share.columns) for f in att_share.index), "answers carrying each attribution"],
        ["ties_tested", len(T), "ties with >= 3 answers"],
        ["ties_p_below_05", int((T.p_two < 0.05).sum()), "; ".join(f"{f} {int(((T.frame == f) & (T.p_two < 0.05)).sum())}" for f in ["best", "worst"])],
        ["ties_holding_bh", len(hold), "; ".join(f"{r.frame}: {r.attribution_label} × {r.behaviour} (lift {r.lift:.2f})" for r in hold.itertuples()) or "none"],
        ["best_ties", frame_line("best"), "p < 0.05, by lift"],
        ["worst_ties", frame_line("worst"), "p < 0.05, by lift"],
        ["side_flips", len(flips), "; ".join(f"{b} (best {r.best:.2f} → worst {r.worst:.2f})" for b, r in flips.iterrows()) or "none"],
        ["behaviours_both_frames", len(both), "behaviours with >= 5 salesperson+vendor answers in both frames"],
        ["side_correlation", round(float(both.best.corr(both.worst, method="spearman")), 4) if len(both) > 2 else "n/a", "Spearman of share-to-salesperson, best vs worst, across behaviours"],
    ])

    # ---- visual: two panels; behaviours on a vertical axis ordered by best-side share; x = share to salesperson; marker size = answers
    lc.setup_plot()
    order = piv.assign(o=piv.best.fillna(piv.worst)).sort_values("o").index.tolist()
    fig, ax = plt.subplots(figsize=(11, 0.33 * len(order) + 2))
    for k, (f, m, col) in enumerate([("best", "o", lc.C1), ("worst", "s", lc.C2)]):
        q = Sd[Sd.frame == f].set_index("behaviour")
        for yi, b in enumerate(order):
            if b in q.index:
                r = q.loc[b]
                ax.scatter(r.share_to_salesperson, yi + (-0.15 if f == "best" else 0.15), s=12 + 6 * (r.salesperson + r.vendor_organisation), marker=m,
                           facecolor=col if f == "best" else "white", edgecolor=col, lw=1.3, label=f if yi == 0 or b == order[0] else None, zorder=3)
    for yi, b in enumerate(order):
        if b in both.index:
            ax.plot([both.loc[b, "best"], both.loc[b, "worst"]], [yi - 0.15, yi + 0.15], color=lc.GRID, lw=1.5, zorder=1)
    ax.axvline(0.5, color=lc.INK, ls=":", lw=0.8)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([("⇄ " if b in flips.index else "") + b for b in order], fontsize=8)
    ax.set_xlim(-0.03, 1.03)
    ax.set_xlabel("share of the answers that pin the behaviour on the salesperson (0 = all on the vendor organisation, 1 = all on the salesperson)")
    h = [plt.Line2D([], [], marker="o", ls="none", color=lc.C1, label="best / most effective (Q22, Q24)"),
         plt.Line2D([], [], marker="s", ls="none", mfc="white", mec=lc.C2, label="worst / least effective (Q23, Q25)")]
    ax.legend(handles=h, fontsize=8, frameon=False, loc="lower right")
    ax.set_title("Whom the behaviour is pinned on — the salesperson or the vendor organisation — in the best and in the worst (⇄ = changes side)", loc="left", fontsize=10)
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    lc.footer(fig, f"{OID} · NS03 co-occurrence of attribution and behaviour codes in the same answer (Phase 5 codes, one coder, INFERRED) · marker area ∝ answers · "
              "behaviours with >= 5 answers naming the salesperson or the vendor · tie tests in the data file (answer-level permutation, 4,999 draws; BH within frame) · written answers only", y=0.0)
    lc.save(fig, f"{OID}_network.svg")
    print(Sd.to_string())


if __name__ == "__main__":
    main()
