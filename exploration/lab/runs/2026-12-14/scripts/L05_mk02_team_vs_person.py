#!/usr/bin/env python3
"""L20261214-05 — MK02 satisfiers and dissatisfiers, rotated: does the same behaviour win or lose a sales TEAM (Q22 most / Q23 least
effective) as it wins or loses the PERSON who carries the relationship (Q24 best / Q25 worst primary contact)?

On 2026-12-07 (L20261207-04) MK02 pooled team and person into one 'best' and one 'worst'. PT25 (candidate) and PT33 (candidate) read
that decision-makers judge the team and the person by different things. This output keeps MK02 and its rules unchanged and rotates the
vantage: classification run twice, once within the team questions and once within the person questions, then the two classifications
set side by side.
Method: MK02 (method register; Johnston 1995; Kano et al. 1984). Classification fixed before the counts were read (unchanged from
L20261207-04):
    dissatisfier  worst share > best share beyond the worst-case standard error, worst >= 3%
    satisfier     best share > worst share beyond the worst-case standard error, best >= 3%
    both sides    not separated, best >= 5% and worst >= 5%
    rare          otherwise
Worst-case SE = sd_best/√n_best + sd_worst/√n_worst (the same people write both; lab_common.frame_sep).
Unit: the respondent within a question pair — named if any codable answer (carries a valence code) in that pair carries the
behaviour code. Data: Phase 5 behaviour codes (one coder, INFERRED; blind-checked in Phase 5). Written answers only (R08); no
respondent is given a role level or stakeholder type.
Writes outputs/L20261214-05_classes.csv, _rotation.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261214-05"
PAIRS = {"team": ("Q22", "Q23"), "person": ("Q24", "Q25")}
ORDER = ["satisfier", "both sides", "dissatisfier", "rare"]


def classify(pb, nb, pw, nw):
    _, _, se, sep = lc.frame_sep(pb * nb, nb, pw * nw, nw)
    if sep and pw > pb and pw >= 0.03:
        return "dissatisfier", se, sep
    if sep and pb > pw and pb >= 0.03:
        return "satisfier", se, sep
    if not sep and pb >= 0.05 and pw >= 0.05:
        return "both sides", se, sep
    return "rare", se, sep


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    fr = lc.rd("05_open_ended/coding_frame.csv")
    lab = dict(zip(fr.code, fr.label))
    codes = codes[codes["item"].isin(["Q22", "Q23", "Q24", "Q25"])]
    codable = codes[codes.layer == "valence"][["answer_id", "respid", "item"]].drop_duplicates()
    base = codable.groupby("item").respid.nunique()
    beh = codes[(codes.layer == "behaviour") & codes.answer_id.isin(codable.answer_id)]
    named = beh.groupby(["code", "item"]).respid.nunique().unstack(fill_value=0)
    rows = []
    for b in sorted(named.index):
        r = {"code": b, "behaviour": lab.get(b, b)}
        for k, (qb, qw) in PAIRS.items():
            kb, kw = int(named.loc[b].get(qb, 0)), int(named.loc[b].get(qw, 0))
            nb, nw = int(base[qb]), int(base[qw])
            cls, se, sep = classify(kb / nb, nb, kw / nw, nw)
            r.update({f"{k}_best_resp": kb, f"{k}_worst_resp": kw, f"{k}_n_best": nb, f"{k}_n_worst": nw, f"{k}_share_best": round(kb / nb, 4),
                      f"{k}_share_worst": round(kw / nw, 4), f"{k}_worst_case_se": round(se, 4), f"{k}_class": cls})
        r["same_class"] = r["team_class"] == r["person_class"]
        rows.append(r)
    K = pd.DataFrame(rows)
    lc.write_csv(K, f"{OID}_classes.csv")
    nonrare = K[(K.team_class != "rare") | (K.person_class != "rare")]
    moved = nonrare[~nonrare.same_class]
    xt = pd.crosstab(K.team_class, K.person_class).reindex(index=ORDER, columns=ORDER, fill_value=0)

    def lst(q):
        return "; ".join(f"{r.behaviour} (team {r.team_class}, person {r.person_class})" for r in q.itertuples()) or "none"

    def cls_list(k, c):
        q = K[K[f"{k}_class"] == c].sort_values(f"{k}_share_best", ascending=False)
        return "; ".join(f"{r.behaviour} {r[f'{k}_share_best'] * 100:.0f}%/{r[f'{k}_share_worst'] * 100:.0f}%" for _, r in q.iterrows()) or "none"

    lc.write_summary(OID, [
        ["bases", f"Q22 {base['Q22']}; Q23 {base['Q23']}; Q24 {base['Q24']}; Q25 {base['Q25']}", "respondents with at least one codable answer"],
        ["behaviours", len(K), ""],
        ["team_satisfiers", int((K.team_class == "satisfier").sum()), cls_list("team", "satisfier") + " (best/worst)"],
        ["team_dissatisfiers", int((K.team_class == "dissatisfier").sum()), cls_list("team", "dissatisfier")],
        ["person_satisfiers", int((K.person_class == "satisfier").sum()), cls_list("person", "satisfier")],
        ["person_dissatisfiers", int((K.person_class == "dissatisfier").sum()), cls_list("person", "dissatisfier")],
        ["non_rare_behaviours", len(nonrare), "classed other than rare in at least one of the two"],
        ["same_class", int(nonrare.same_class.sum()), f"of {len(nonrare)} non-rare behaviours"],
        ["moved", len(moved), lst(moved)],
        ["opposite_class", int(((nonrare.team_class == 'satisfier') & (nonrare.person_class == 'dissatisfier')).sum() + ((nonrare.team_class == 'dissatisfier') & (nonrare.person_class == 'satisfier')).sum()), "satisfier on one side, dissatisfier on the other"],
        ["crosstab", "; ".join(f"team {i} × person {j}: {xt.loc[i, j]}" for i in ORDER for j in ORDER if xt.loc[i, j]), ""],
    ])

    # ---- visual: two dumbbell panels sharing rows (non-rare behaviours); class written beside each row
    lc.setup_plot()
    S = nonrare.assign(o=nonrare.team_class.map({c: i for i, c in enumerate(ORDER)})).sort_values(["o", "team_share_best"], ascending=[True, False]).reset_index(drop=True)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 0.34 * len(S) + 1.8), sharey=True)
    for ax, k in zip(axes, ["team", "person"]):
        for i, r in S.iterrows():
            b, w = r[f"{k}_share_best"], r[f"{k}_share_worst"]
            ax.plot([b, w], [i, i], color=lc.GRID, lw=2, zorder=1)
            ax.plot(b, i, "o", color=lc.C1, ms=6, zorder=2, label="best / most effective" if i == 0 else None)
            ax.plot(w, i, "s", mfc="white", mec=lc.C2, mew=1.4, ms=6, zorder=2, label="worst / least effective" if i == 0 else None)
            ax.text(0.53, i, r[f"{k}_class"], va="center", fontsize=7.4, fontweight="bold" if r[f"{k}_class"] in ("satisfier", "dissatisfier") else "normal")
        q = PAIRS[k]
        ax.set_title(f"{'Sales team' if k == 'team' else 'Primary contact'} ({q[0]} vs {q[1]})", loc="left", fontsize=10)
        ax.set_xlim(0, 0.68)
        ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
        ax.set_xticklabels(["0", "10%", "20%", "30%", "40%", "50%"])
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_xlabel("share of respondents naming the behaviour")
    axes[0].set_yticks(range(len(S)))
    axes[0].set_yticklabels([("≠ " if not r.same_class else "") + r.behaviour for r in S.itertuples()], fontsize=8)
    axes[0].set_ylim(len(S) - 0.5, -0.7)
    axes[1].legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.45, 1.07), ncol=2)
    fig.suptitle(f"Does a behaviour win or lose the team as it wins or loses the person? {len(moved)} of {len(nonrare)} behaviours change class (marked ≠)", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · MK02 satisfiers / dissatisfiers (Johnston 1995; Kano et al. 1984), rules unchanged from L20261207-04, run within each question pair · "
              "separation beyond the worst-case standard error · behaviour codes one coder (INFERRED) · written answers only, no survey share on the same axis (R08)", y=0.0)
    lc.save(fig, f"{OID}_rotation.svg")
    print(K[["behaviour", "team_class", "person_class"]].to_string())


if __name__ == "__main__":
    main()
