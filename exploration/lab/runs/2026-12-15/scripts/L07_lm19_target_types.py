#!/usr/bin/env python3
"""L20261215-07 — LM19 adjusted Rand index between partitions, with the rest of the Target gate: does ANY 'who they are' question sort the
kinds of decision-maker into the same types as what they experience later?

Lead named on 2026-12-14 for PT45 (who decision-makers are does not sort them the way their experience does): L20261214-06 read one Target
question (S5, decision stages). Today the other Target questions with a CM02 combination are added: S2 (IT level), S3 (business level),
S6 (business decision-makers' stages in IT decisions), S7 (company revenue), S10 (contact with salespeople), S11 (whom the company sells to);
S5 is read again under today's design for comparison.
Design (stated before results): each Target question defines or sits inside some of the published dimensions, so for each Target question
its objects are the 39 groups (n >= 25, 11 non-overlapping dimensions) minus (a) the groups of the dimensions it defines or is asked within
(S2/S3: the three level dimensions; S7: revenue; S10: contact; S11: own customers) and (b) groups with fewer than 25 answers on its base
(S2 is asked of IT decision-makers, S3 and S6 of business decision-makers). For a pair, the objects are the groups kept by both.
Step 1, CM02 (engine combinations CM02:<items> in valid.csv, checked): on those objects, profiles = answer shares minus the all-319 profile,
× √(item base); Ward's method; k = 3 types (k = 4 as robustness). Step 2, LM19: adjusted Rand index (Hubert & Arabie 1985); null = groups
relabelled within their own dimension (restricted permutation, Anderson & ter Braak 2003), 999 seeded draws per pair; BH across pairs.
Pairs: every Target question against every other question of L20261214-06's set (S5, Q1–Q19) and against each other.
Rules: only partitions are compared — no value of one question on an axis with another's (R01). Groups share people; types may come
from who is in a group (R07). No respondent is given a level or stakeholder type.
Writes outputs/L20261215-07_pairs.csv, _types.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.cluster.hierarchy import fcluster, linkage  # noqa: E402
from scipy.special import comb  # noqa: E402

OID = "L20261215-07"
PERMS = 999
GATE_IX = {"Target": 0, "Baseline": 1, "Access": 2, "Agree": 3, "Vision": 4, "Case": 5}
TARGET = ["S2", "S3", "S5", "S6", "S7", "S10", "S11"]
LATER = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "Q10", "Q11", "Q12", "Q13", "Q14", "Q15", "Q16", "Q17", "Q18", "Q19"]
OWN = {"S2": {"D-LEVEL", "D-LEVEL-IT", "D-LEVEL-BUS"}, "S3": {"D-LEVEL", "D-LEVEL-IT", "D-LEVEL-BUS"}, "S7": {"D-REVENUE"}, "S10": {"D-CONTACTFREQ"}, "S11": {"D-SELLSTO"}}
LABEL = {"S2": "S2 IT level", "S3": "S3 business level", "S5": "S5 decision stages", "S6": "S6 business: IT stages", "S7": "S7 revenue", "S10": "S10 contact", "S11": "S11 own customers"}


def combo_items(valid, q):
    for c in valid:
        if not c.startswith("CM02:") or "__" in c:
            continue
        f = c[5:].split("+")
        if f == [q] or all(x.startswith(q + "_") for x in f):
            return c, f
    return None, None


def profile(gp, reg, sc, fields, g):
    v = []
    for f in fields:
        r = reg.loc[f]
        q = gp[(gp["item"] == f) & (gp.cohort == g)]
        if r.answer_format == "several":
            v.append(float(q.share_f.iloc[0]) if q.share_f.notna().any() else 0.0)
        else:
            k = int(sc.loc[r.scale_id, "n_substantive"])
            s = q.dropna(subset=["o"]).set_index("o").share_f
            v += [float(s.get(float(o), 0.0)) for o in range(1, k + 1)]
    return np.nan_to_num(np.array(v))


def base_of(gp, field, g):
    q = gp[(gp["item"] == field) & (gp.cohort == g)]
    b = q.base.iloc[0] if len(q) else ""
    return int(round(float(b))) if b else 0


def fast_ari(a, b):
    ka, kb = a.max() + 1, b.max() + 1
    T = np.zeros((ka, kb))
    np.add.at(T, (a, b), 1)
    s_ij = comb(T, 2).sum()
    s_a = comb(T.sum(1), 2).sum()
    s_b = comb(T.sum(0), 2).sum()
    n2 = comb(len(a), 2)
    e = s_a * s_b / n2
    m = (s_a + s_b) / 2
    return float((s_ij - e) / (m - e)) if m != e else float("nan")


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    valid = lc.rd("06_visualization/inventory/valid.csv").combo_id.tolist()
    groups = lc.groups39(coh)
    dims = {g: coh.loc[g, "dimension_id"] for g in groups}
    meta = {}
    for q in TARGET + LATER:
        combo, fields = combo_items(valid, q)
        assert combo, q
        keep = [g for g in groups if dims[g] not in OWN.get(q, set()) and base_of(gp, fields[0], g) >= lc.MIN_N]
        meta[q] = {"combo": combo, "fields": fields, "keep": keep, "gate": reg.loc[fields[0], "gate"].replace(" (input)", "")}

    gpi = gp.set_index(["item", "cohort"]).sort_index()
    cache = {}

    def prof(q, g):
        if (q, g) not in cache:
            fields = meta[q]["fields"]
            sub = gpi.loc[[(f, g) for f in fields]].reset_index()
            cache[(q, g)] = (profile(sub, reg, sc, fields, g), base_of(sub, fields[0], g))
        return cache[(q, g)]

    def part(q, objs, k):
        allp = prof(q, lc.ALL)[0]
        P = np.array([(prof(q, g)[0] - allp) * np.sqrt(prof(q, g)[1]) for g in objs])
        return (fcluster(linkage(P, method="ward"), k, criterion="maxclust") - 1).astype(int)

    rng = np.random.default_rng(20261215)
    pairs = [(t, x) for t in TARGET for x in LATER] + [(TARGET[i], TARGET[j]) for i in range(len(TARGET)) for j in range(i + 1, len(TARGET))]
    rows = []
    for qa, qb in pairs:
        objs = [g for g in meta[qa]["keep"] if g in meta[qb]["keep"]]
        rec = {"question_a": qa, "gate_a": meta[qa]["gate"], "question_b": qb, "gate_b": meta[qb]["gate"], "gate_distance": abs(GATE_IX[meta[qa]["gate"]] - GATE_IX[meta[qb]["gate"]]),
               "objects": len(objs), "objects_dims": "; ".join(sorted({lc.DIM_TAG[dims[g]] for g in objs})), "combo_a": meta[qa]["combo"], "combo_b": meta[qb]["combo"]}
        if len(objs) < 8:
            rec["note"] = "fewer than 8 groups kept by both: not compared"
            rows.append(rec)
            continue
        blocks = [np.array([i for i, g in enumerate(objs) if dims[g] == d]) for d in dict.fromkeys(dims[g] for g in objs)]
        for k in (3, 4):
            x, y = part(qa, objs, k), part(qb, objs, k)
            obs = fast_ari(x, y)
            null = np.empty(PERMS)
            for t in range(PERMS):
                idx = np.arange(len(objs))
                for bl in blocks:
                    idx[bl] = bl[rng.permutation(len(bl))]
                null[t] = fast_ari(x, y[idx])
            rec.update({f"ari_k{k}": round(obs, 4), f"null_median_k{k}": round(float(np.median(null)), 4), f"p_k{k}": (1 + int((null >= obs - 1e-12).sum())) / (PERMS + 1)})
        rows.append(rec)
    D = pd.DataFrame(rows)
    ok = D.ari_k3.notna()
    for k in (3, 4):
        D.loc[ok, f"p_bh_k{k}"] = lc.bh(D.loc[ok, f"p_k{k}"].values).round(5)
        D[f"excess_k{k}"] = (D[f"ari_k{k}"] - D[f"null_median_k{k}"]).round(4)
    lc.write_csv(D, f"{OID}_pairs.csv")

    E = D[ok]
    tl = E[E.question_b.isin(LATER)]
    by_t = tl.groupby("question_a").agg(pairs=("p_k3", "size"), below05=("p_k3", lambda p: int((p < 0.05).sum())), bh=("p_bh_k3", lambda p: int((p < 0.05).sum())),
                                        mean_excess=("excess_k3", "mean"), objects=("objects", "max"))
    tt = E[E.question_b.isin(TARGET)]
    top = E.sort_values("excess_k3", ascending=False).head(6)
    lc.write_summary(OID, [
        ["pairs", len(D), f"compared {int(ok.sum())}; Target × later {len(tl)}; Target × Target {len(tt)}"],
        ["objects_by_question", "; ".join(f"{q} {len(meta[q]['keep'])}" for q in TARGET), "groups kept per Target question (definitional dimensions and n < 25 removed)"],
        ["target_vs_later", "; ".join(f"{q}: {int(r.below05)}/{int(r.pairs)} p<0.05, BH {int(r.bh)}, mean excess {r.mean_excess:+.3f}" for q, r in by_t.iterrows()), "k = 3"],
        ["target_vs_later_p05_total", int((tl.p_k3 < 0.05).sum()), f"of {len(tl)}; about {0.05 * len(tl):.0f} expected by chance; BH {int((tl.p_bh_k3 < 0.05).sum())}; k = 4: p<0.05 {int((tl.p_k4 < 0.05).sum())}"],
        ["target_vs_target", "; ".join(f"{r.question_a}–{r.question_b} {r.ari_k3:+.3f} (p {r.p_k3:.3f})" for r in tt.itertuples()), ""],
        ["most_concordant", "; ".join(f"{r.question_a}–{r.question_b} {r.ari_k3:.3f} (null {r.null_median_k3:.3f}, p {r.p_k3:.3f}, BH {r.p_bh_k3:.3f})" for r in top.itertuples()), ""],
        ["s5_today", f"{int((tl[tl.question_a == 'S5'].p_k3 < 0.05).sum())} of {int((tl.question_a == 'S5').sum())} p<0.05", "S5 again under today's design (2026-12-14: no match beyond chance)"],
    ])

    # ---- visual: Target questions (rows) × later questions (cols), excess ARI with markers; * p<0.05, ** BH
    lc.setup_plot()
    cols = LATER + [t for t in TARGET]
    Mx = np.full((len(TARGET), len(cols)), np.nan)
    lab = [[""] * len(cols) for _ in TARGET]
    for r in E.itertuples():
        for a, b in ((r.question_a, r.question_b), (r.question_b, r.question_a)):
            if a in TARGET and b in cols:
                i, j = TARGET.index(a), cols.index(b)
                Mx[i, j] = r.excess_k3
                lab[i][j] = f"{r.excess_k3:+.2f}" + ("**" if r.p_bh_k3 < 0.05 else ("*" if r.p_k3 < 0.05 else ""))
    fig, ax = plt.subplots(figsize=(14, 4.8))
    lim = float(np.nanmax(np.abs(Mx)))
    im = ax.imshow(Mx, cmap="PuOr_r", vmin=-lim, vmax=lim, aspect="auto")
    for i in range(len(TARGET)):
        for j in range(len(cols)):
            if lab[i][j]:
                ax.text(j, i, lab[i][j], ha="center", va="center", fontsize=6.6, color=lc.INK, fontweight="bold" if "*" in lab[i][j] else "normal")
            elif cols[j] == TARGET[i]:
                ax.text(j, i, "—", ha="center", va="center", fontsize=8, color=lc.MUTED)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([f"{q} · {meta[q]['gate']}" for q in cols], rotation=60, ha="right", fontsize=7.6)
    ax.set_yticks(range(len(TARGET)))
    ax.set_yticklabels([f"{LABEL[t]} ({len(meta[t]['keep'])} groups)" for t in TARGET], fontsize=8)
    ax.axvline(len(LATER) - 0.5, color=lc.INK, lw=1)
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.01)
    cb.set_label("ARI minus null median (k = 3)", fontsize=8)
    ax.set_title("Do 'who they are' questions (Target) sort the kinds of decision-maker into the same types as later questions?  * p < 0.05   ** holds after BH", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · CM02 Ward types per question on the groups each pair keeps (definitional dimensions and n < 25 removed, stated before results) → LM19 adjusted Rand index "
              "(Hubert & Arabie 1985) · null: groups relabelled within their own dimension, 999 draws · BH across pairs · groups, not people (R07)", y=-0.08)
    lc.save(fig, f"{OID}_types.svg")
    print(by_t.to_string())
    print(top[["question_a", "question_b", "objects", "ari_k3", "null_median_k3", "p_k3", "p_bh_k3"]].to_string())


if __name__ == "__main__":
    main()
