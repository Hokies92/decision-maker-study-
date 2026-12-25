#!/usr/bin/env python3
"""L20261224-07 — LM28 Mantel test, unchanged, on group sets with the built-in structure taken out: when the groups that are complements of
each other or nested inside each other are removed, do the questions still place the kinds of decision-maker near and far alike?

Question (holistic; topology across questions; rotation of the group set). PT84 (2026-12-22) reads that no segment stays a segment; on
2026-12-23 (L20261223-08) the distances between the 39 groups were alike across 97 of 171 question pairs beyond BH — a contrast to PT84.
A lead named that day: part of that shared distance may be built in, because the 39 groups include complements (ITDM / BDM; Europe /
North America, whose profiles mirror each other around all 319) and nested or crossed groups (countries inside regions; IT and business
levels inside function × level). Remove them and see how much of the shared distance survives.
Design (stated before results): profiles, distances, Mantel statistic and restricted null exactly as L20261223-08 (LM28 unchanged:
answer shares minus all 319 × √base per group within one question; Euclidean distance; Pearson r of upper triangles; group labels permuted
only within their own dimension; 999 seeded draws per pair, seed 20261224; one-sided p; BH across 171 pairs). Two reduced sets fixed in
advance: A 'one per complement' = the 39 groups minus BDM and North America (37); B 'no nesting or crossing' = A minus the region
dimension and the IT and business level dimensions (countries, combined levels, ITDM, industry, employees, revenue, contact, sells-to
kept). Unweighted profiles (no √base) as robustness, as on 2026-12-23. Yesterday's full-set r and BH result per pair are read unchanged
from inputs/from_2026-12-23/L20261223-08_pairs.csv (checksum in inputs/inputs_manifest.csv).
Rules: only structures are compared, no value of one question is placed on an axis with another's (R01); groups below 25 never enter
(R05); groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261224-07_pairs.csv, _sets.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L07_lm28_mantel_without_built_in_structure.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-07"
SEED = 20261224
PERMS = 999
QS = [f"Q{i}" for i in range(1, 20)]
PREV = "exploration/lab/runs/2026-12-24/inputs/from_2026-12-23/L20261223-08_pairs.csv"
DROP_A = {"C-FUNCTION-BDM", "C-REGION-NORTH-AMERICA"}
DROP_DIMS_B = {"D-REGION", "D-LEVEL-IT", "D-LEVEL-BUS"}


def combo_items(valid, q):
    for c in valid:
        if not c.startswith("CM02:") or "__" in c:
            continue
        f = c[5:].split("+")
        if f == [q] or all(x.startswith(q + "_") for x in f):
            return c, f
    return None, None


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    valid = lc.rd("06_visualization/inventory/valid.csv").combo_id.tolist()
    g39 = lc.groups39(coh)
    sets = {"full (2026-12-23)": g39,
            "A one per complement": [g for g in g39 if g not in DROP_A],
            "B no nesting or crossing": [g for g in g39 if g not in DROP_A and coh.loc[g, "dimension_id"] not in DROP_DIMS_B]}
    gpi = gp.set_index(["item", "cohort"]).sort_index()

    def vec(fields, g):
        v, base = [], None
        for f in fields:
            r = reg.loc[f]
            q = gpi.loc[(f, g)]
            q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
            base = base or int(round(float(q.base.iloc[0])))
            if r.answer_format == "several":
                v.append(float(q.share_f.iloc[0]))
            else:
                k = int(sc.loc[r.scale_id, "n_substantive"])
                s = q.dropna(subset=["o"]).set_index("o").share_f
                v += [float(s.get(float(o), 0.0)) for o in range(1, k + 1)]
        return np.nan_to_num(np.array(v, float)), base

    fields_of, combo_of, gate_of = {}, {}, {}
    for q in QS:
        combo, fields = combo_items(valid, q)
        assert combo, q
        fields_of[q], combo_of[q] = fields, combo
        gate_of[q] = reg.loc[fields[0], "gate"].replace(" (input)", "")
    prev = pd.read_csv(lc.ROOT / PREV).set_index(["q_a", "q_b"])
    rng = np.random.default_rng(SEED)
    rows = []
    for sname, groups in list(sets.items())[1:]:
        dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
        blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
        n = len(groups)
        iu = np.triu_indices(n, 1)
        Dm, Du = {}, {}
        for q in QS:
            allp = vec(fields_of[q], lc.ALL)[0]
            V = [vec(fields_of[q], g) for g in groups]
            P = np.array([(v - allp) * np.sqrt(b) for v, b in V])
            Pu = np.array([v - allp for v, b in V])
            Dm[q] = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
            Du[q] = np.sqrt(((Pu[:, None, :] - Pu[None, :, :]) ** 2).sum(-1))

        def restricted():
            o = np.arange(n)
            for b in blocks:
                o[b] = rng.permutation(b)
            return o
        perms = [restricted() for _ in range(PERMS)]

        def mt(A, B):
            x = A[iu]
            x = (x - x.mean()) / x.std()

            def r_of(M):
                y = M[iu]
                return float((x * (y - y.mean()) / y.std()).mean())
            r = r_of(B)
            null = np.array([r_of(B[np.ix_(o, o)]) for o in perms])
            return r, float((1 + (null >= r - 1e-12).sum()) / (PERMS + 1))
        for a, b in itertools.combinations(QS, 2):
            r, p = mt(Dm[a], Dm[b])
            ru, pu = mt(Du[a], Du[b])
            rows.append({"set": sname, "n_groups": n, "q_a": a, "q_b": b, "gate_a": gate_of[a], "gate_b": gate_of[b], "mantel_r": round(r, 4), "p": round(p, 4),
                         "mantel_r_unweighted": round(ru, 4), "p_unweighted": round(pu, 4),
                         "mantel_r_full_20261223": float(prev.loc[(a, b), "mantel_r"]), "p_bh_full_20261223": float(prev.loc[(a, b), "p_bh"]),
                         "combo_a": combo_of[a], "combo_b": combo_of[b]})
    D = pd.DataFrame(rows)
    D["p_bh"] = np.nan
    D["p_bh_unweighted"] = np.nan
    for s in D.set.unique():
        m = D.set == s
        D.loc[m, "p_bh"] = np.round(lc.bh(D.loc[m, "p"].values), 4)
        D.loc[m, "p_bh_unweighted"] = np.round(lc.bh(D.loc[m, "p_unweighted"].values), 4)
    lc.write_csv(D, f"{OID}_pairs.csv")

    full = D[D.set == "A one per complement"]
    full_sig = int((full.p_bh_full_20261223 < 0.05).sum())
    out = [["pairs", 171, "19 questions Q1–Q19, per set"],
           ["full_set_20261223", f"39 groups: median r {full.mantel_r_full_20261223.median():.4f}; beyond BH {full_sig} of 171", "read unchanged from L20261223-08"]]
    for s in ["A one per complement", "B no nesting or crossing"]:
        d = D[D.set == s]
        sig = d.p_bh < 0.05
        kept = int((sig & (d.p_bh_full_20261223 < 0.05)).sum())
        key = "set_A" if s.startswith("A") else "set_B"
        out.append([key, f"{int(d.n_groups.iloc[0])} groups: median r {d.mantel_r.median():.4f}; beyond BH {int(sig.sum())} of 171; of yesterday's {full_sig} still beyond BH {kept}",
                    f"unweighted: median r {d.mantel_r_unweighted.median():.4f}; beyond BH {int((d.p_bh_unweighted < 0.05).sum())}; "
                    f"r lower than the full set in {int((d.mantel_r < d.mantel_r_full_20261223).sum())} of 171 pairs"])
        out.append([key + "_retained_share", round(kept / full_sig, 4) if full_sig else float("nan"), "share of yesterday's pairs beyond BH that stay beyond BH"])
        top = d.sort_values(["mantel_r", "q_a"], ascending=[False, True]).head(4)
        out.append([key + "_highest", "; ".join(f"{r.q_a}×{r.q_b} {r.mantel_r:.3f} (full {r.mantel_r_full_20261223:.3f})" for r in top.itertuples()), ""])
        g = d.assign(same=d.gate_a == d.gate_b).groupby("same").mantel_r.mean()
        out.append([key + "_same_vs_different_gate", f"{g.get(True, float('nan')):.4f} vs {g.get(False, float('nan')):.4f}", "mean Mantel r, same gate vs different gates (descriptive)"])
    lc.write_summary(OID, out)

    # ---- visual: (left) yesterday's full-set r against each reduced set's r per pair; (right) count of pairs beyond BH per set and weighting
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14, 6.2), gridspec_kw={"width_ratios": [1.25, 1]})
    mk = {"A one per complement": ("o", lc.C1), "B no nesting or crossing": ("^", lc.C2)}
    for s, (m, c) in mk.items():
        d = D[D.set == s]
        sig = d.p_bh < 0.05
        ax.scatter(d.mantel_r_full_20261223[sig], d.mantel_r[sig], marker=m, s=30, facecolor=c, edgecolor=lc.INK, lw=0.4, label=f"set {s} — beyond BH")
        ax.scatter(d.mantel_r_full_20261223[~sig], d.mantel_r[~sig], marker=m, s=24, facecolor="white", edgecolor=c, lw=0.9, label=f"set {s} — not beyond BH")
    lo = float(min(D.mantel_r.min(), D.mantel_r_full_20261223.min())) - 0.05
    hi = float(max(D.mantel_r.max(), D.mantel_r_full_20261223.max())) + 0.05
    ax.plot([lo, hi], [lo, hi], color=lc.MUTED, ls="--", lw=0.8)
    ax.text(hi, hi, " same as full set", fontsize=7.5, color=lc.MUTED, va="bottom", ha="right")
    ax.set_xlabel("Mantel r with all 39 groups (L20261223-08)")
    ax.set_ylabel("Mantel r with the reduced set (today)")
    ax.grid(color=lc.GRID, lw=0.5)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    ax.set_title("Each dot is one of the 171 question pairs", loc="left", fontsize=9.5)
    cats, vals, hat = [], [], []
    cats.append("39 groups\n(2026-12-23)")
    vals.append(full_sig)
    hat.append("")
    for s in ["A one per complement", "B no nesting or crossing"]:
        d = D[D.set == s]
        cats += [f"{s.split(' ', 1)[0]} weighted\n({int(d.n_groups.iloc[0])} groups)", f"{s.split(' ', 1)[0]} unweighted\n({int(d.n_groups.iloc[0])} groups)"]
        vals += [int((d.p_bh < 0.05).sum()), int((d.p_bh_unweighted < 0.05).sum())]
        hat += ["", "//"]
    bars = bx.bar(range(len(cats)), vals, color=[lc.MUTED, lc.C1, lc.C1, lc.C2, lc.C2], edgecolor=lc.INK, lw=0.6)
    for bar, h, v in zip(bars, hat, vals):
        bar.set_hatch(h)
        bx.text(bar.get_x() + bar.get_width() / 2, v + 2, str(v), ha="center", fontsize=9)
    bx.set_xticks(range(len(cats)))
    bx.set_xticklabels(cats, fontsize=7.8)
    bx.set_ylim(0, 180)
    bx.axhline(171 * 0.05, color=lc.MUTED, ls=":", lw=0.8)
    bx.text(-0.45, 171 * 0.05 + 2, "chance (5% of 171)", fontsize=7, color=lc.MUTED, ha="left")
    bx.set_ylabel("question pairs with alike distances beyond BH (of 171)")
    bx.set_title("How much shared distance survives when built-in structure is removed", loc="left", fontsize=9.5)
    fig.suptitle("Do the questions still place the kinds of decision-maker alike once complements and nested groups are removed?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.footer(fig, f"{OID} · LM28 Mantel test (Mantel 1967; Legendre & Legendre 2012), unchanged from L20261223-08 · restricted permutations within dimension "
              "(Anderson & ter Braak 2003), 999 per pair, BH across 171 per set · set A drops BDM and North America; set B also drops the region and the IT and business level "
              "dimensions · structures compared, no values across questions (R01) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_sets.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
