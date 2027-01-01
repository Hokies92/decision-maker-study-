#!/usr/bin/env python3
"""L20261231-02 — LM41 paired label-swap permutation test of the distance between frame profiles (new method candidate): in the same
people, is what they say sets a vendor apart (Q21, asked in the abstract) closer to what they credit in their best (Q22 / Q24) than to
what they find in their worst (Q23 / Q25) — in every coding layer, not only the behaviours?

Lead named on 2026-12-30 ('Where to look next', fixed before today's results): "PT113 (the abstract answer describes the best vendor)
rests on descriptive shares of one layer. Rotation named now: the same three-frame margins on the SERVQUAL and lexicon layers — does the
abstract answer match the best more than the worst on every layer? Prediction: in each layer the said–credited distance (L1 over codes) is
smaller than the said–found distance."
Why this vantage: a vendor that asks customers 'what sets a vendor apart?' (lexicon L26 win/loss; L03 value proposition) assumes the
answer covers both winning and losing. Rotating the question across five layers of the same answers — what is done (behaviour), the
service dimension (SERVQUAL), the vendor's own concept (lexicon), who is credited (attribution) and how far the answer climbs (means-end)
— tests whether 'the abstract answer is the best vendor's portrait' holds whatever lens is used.
Design (stated before results): unit = the 119 respondents with a codable Q21, a codable best and a codable worst answer (the unit of
L20261230-02). Per layer: presence of each code per person and frame (polarity ignored; 'none' codes S-NONE and A-NONE left out). Margin =
share of the 119 naming the code in the frame. d(said, credited) and d(said, found) = L1 distance between margin vectors. Statistic
delta = d(said, found) − d(said, credited) (> 0: the abstract answer is nearer the best). Null: inside each person the credited and found
sets are swapped with probability 1/2 (under 'said is related alike to best and worst', the two frames are exchangeable within the
person); 9,999 draws, one-sided p, BH across the five layers. Companion (stated before results): per person, whether the abstract answer
shares a code with the best, with the worst — exact McNemar on the discordant people, BH across five.
Predictions (fixed 2026-12-30 for SERVQUAL and lexicon; the other three layers are exploratory rotations): P1 SERVQUAL delta > 0;
P2 lexicon delta > 0 (held = beyond BH; direction only = delta > 0 not beyond BH).
Rules: written answers only, each person compared only with themself; never joined to survey shares (R08); codes INFERRED; no role level
or stakeholder type on any respondent. The study date is not used.
Writes outputs/L20261231-02_layers.csv, _margins.csv, _distance.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L02_lm41_abstract_answer_nearer_best.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import binomtest  # noqa: E402

OID = "L20261231-02"
FR = {"said": ["Q21"], "credited": ["Q22", "Q24"], "found": ["Q23", "Q25"]}
LAYERS = [("behaviour", "Behaviour (what the salesperson does)"), ("servqual", "SERVQUAL (service dimension)"), ("lexicon", "Lexicon (the vendor's concept)"),
          ("attribution", "Attribution (who is credited)"), ("meansend", "Means-end (how far it climbs)")]
DROP = {"S-NONE", "A-NONE"}
PERMS = 9999


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    codable = set(codes[codes.layer == "valence"].answer_id)
    cod = codes[codes.answer_id.isin(codable)]
    has = {f: set(cod[cod["item"].isin(items)].respid) for f, items in FR.items()}
    resp = sorted(has["said"] & has["credited"] & has["found"], key=int)
    idx = {r: i for i, r in enumerate(resp)}
    n = len(resp)
    rng = np.random.default_rng(20261231)
    rows, marg = [], []
    for layer, lab in LAYERS:
        L = cod[(cod.layer == layer) & cod["item"].isin(["Q21", "Q22", "Q23", "Q24", "Q25"]) & ~cod.code.isin(DROP)]
        cs = sorted(L.code.unique())
        ci = {c: j for j, c in enumerate(cs)}
        X = {f: np.zeros((n, len(cs)), bool) for f in FR}
        for f, items in FR.items():
            for r in L[L["item"].isin(items)].itertuples():
                if r.respid in idx:
                    X[f][idx[r.respid], ci[r.code]] = True
        mS, mC, mF = (X[f].mean(0) for f in FR)
        dSC, dSF = float(np.abs(mS - mC).sum()), float(np.abs(mS - mF).sum())
        delta = dSF - dSC
        null = np.empty(PERMS)
        Cb, Fb = X["credited"].astype(float), X["found"].astype(float)
        for k in range(PERMS):
            sw = rng.random(n) < 0.5
            C2 = np.where(sw[:, None], Fb, Cb).mean(0)
            F2 = np.where(sw[:, None], Cb, Fb).mean(0)
            null[k] = np.abs(mS - F2).sum() - np.abs(mS - C2).sum()
        p = float((1 + (null >= delta - 1e-12).sum()) / (PERMS + 1))
        # per-person overlap companion
        oc = (X["said"] & X["credited"]).any(1)
        of = (X["said"] & X["found"]).any(1)
        b, c = int((oc & ~of).sum()), int((~oc & of).sum())
        p_mc = float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0
        rows.append({"layer": layer, "label": lab, "codes": len(cs), "respondents": n, "d_said_credited": round(dSC, 4), "d_said_found": round(dSF, 4),
                     "delta": round(delta, 4), "null_mean": round(float(null.mean()), 4), "null_q975": round(float(np.quantile(null, 0.975)), 4),
                     "p_perm": round(p, 6), "overlap_credited": int(oc.sum()), "overlap_found": int(of.sum()), "credited_only": b, "found_only": c,
                     "p_mcnemar": round(p_mc, 6), "combo_id": f"QL02:CODE:{layer}" + ("; MK03:CODE:servqual" if layer == "servqual" else "")})
        for j, cde in enumerate(cs):
            marg.append({"layer": layer, "code": cde, "share_said": round(float(mS[j]), 4), "share_credited": round(float(mC[j]), 4), "share_found": round(float(mF[j]), 4)})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p_perm.values), 6)
    T["p_mcnemar_bh"] = np.round(lc.bh(T.p_mcnemar.values), 6)
    lc.write_csv(T, f"{OID}_layers.csv")
    M = pd.DataFrame(marg)
    lc.write_csv(M, f"{OID}_margins.csv")

    def verdict(layer):
        r = T[T.layer == layer].iloc[0]
        return "held" if (r.delta > 0 and r.p_bh < 0.05) else ("direction only" if r.delta > 0 else "not held")
    t = T.set_index("layer")
    lc.write_summary(OID, [
        ["respondents", n, "respondents with a codable Q21, a codable best (Q22 or Q24) and a codable worst (Q23 or Q25)"],
        ["distances", "; ".join(f"{r.layer}: said–credited {r.d_said_credited:.2f}, said–found {r.d_said_found:.2f} (delta {r.delta:+.2f}, p {r.p_perm:.4f}, BH {r.p_bh:.4f})" for r in T.itertuples()), "L1 distance between frame margins; delta > 0 = the abstract answer nearer the best"],
        ["nearer_best", f"{int((T.delta > 0).sum())} of {len(T)}", "layers in which the abstract answer is nearer the best"],
        ["beyond_bh", f"{int(((T.delta > 0) & (T.p_bh < 0.05)).sum())} of {len(T)}", "layers with delta > 0 beyond BH (label-swap null)"],
        ["p1_servqual", verdict("servqual"), f"P1 (fixed 2026-12-30): SERVQUAL delta {t.loc['servqual', 'delta']:+.3f}, p {t.loc['servqual', 'p_perm']:.4f}, BH {t.loc['servqual', 'p_bh']:.4f}"],
        ["p2_lexicon", verdict("lexicon"), f"P2 (fixed 2026-12-30): lexicon delta {t.loc['lexicon', 'delta']:+.3f}, p {t.loc['lexicon', 'p_perm']:.4f}, BH {t.loc['lexicon', 'p_bh']:.4f}"],
        ["overlap", "; ".join(f"{r.layer}: shares a code with the best {r.overlap_credited}, with the worst {r.overlap_found} (best only {r.credited_only}, worst only {r.found_only}; McNemar BH {r.p_mcnemar_bh:.4f})" for r in T.itertuples()), "per person, does the abstract answer share a code with the best / the worst"],
    ])

    # ---- visual: two distances per layer, the label-swap null for delta beside it
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.12})
    y = np.arange(len(T))
    for i, r in T.iterrows():
        ax.plot([r.d_said_credited, r.d_said_found], [i, i], color=lc.MUTED, lw=1.2)
        ax.scatter(r.d_said_credited, i, marker="o", s=60, color=lc.C1, zorder=3)
        ax.scatter(r.d_said_found, i, marker="D", s=60, color=lc.C2, zorder=3)
        ax.text(max(r.d_said_credited, r.d_said_found) + 0.03, i, f"{r.d_said_credited:.2f} / {r.d_said_found:.2f}", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(T.label, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("L1 distance between frame profiles\n(share of the 119 naming each code)")
    ax.scatter([], [], marker="o", color=lc.C1, label="abstract ↔ best (credited)")
    ax.scatter([], [], marker="D", color=lc.C2, label="abstract ↔ worst (found)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=8)
    ax.set_xlim(0, max(T.d_said_found.max(), T.d_said_credited.max()) + 0.35)
    for i, r in T.iterrows():
        bx.plot([-r.null_q975, r.null_q975], [i, i], color=lc.GRID, lw=6, solid_capstyle="butt")
        bx.scatter(r.delta, i, marker="s", s=55, color=lc.INK, zorder=3)
        bx.text(max(r.delta, r.null_q975) + 0.02, i, f"Δ {r.delta:+.2f} · BH {r.p_bh:.3f}", va="center", fontsize=8)
    bx.axvline(0, color=lc.MUTED, lw=0.8, ls=":")
    bx.set_yticks(y)
    bx.set_yticklabels([])
    bx.invert_yaxis()
    bx.set_xlabel("Δ = d(abstract, worst) − d(abstract, best)\ngrey band = label-swap null, central 95%")
    bx.set_xlim(min(-T.null_q975.max(), T.delta.min()) - 0.05, max(T.null_q975.max(), T.delta.max()) + 0.45)
    fig.suptitle(f"The abstract answer is nearer the best than the worst in {int((T.delta > 0).sum())} of {len(T)} layers "
                 f"({int(((T.delta > 0) & (T.p_bh < 0.05)).sum())} beyond BH) — same 119 people", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM41 paired label-swap permutation test (new method candidate) · Q21 vs Q22/Q24 vs Q23/Q25, Phase 5 codes (INFERRED), polarity ignored, "
              "S-NONE and A-NONE left out · each person compared only with themself; written answers only, never joined to survey shares (R08) · readings INFERRED", y=-0.02)
    lc.save(fig, f"{OID}_distance.svg")


if __name__ == "__main__":
    main()
