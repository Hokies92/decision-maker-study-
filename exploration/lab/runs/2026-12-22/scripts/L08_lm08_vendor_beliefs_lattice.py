#!/usr/bin/env python3
"""L20261222-08 — LM08 formal concept analysis of the vendor's own vocabulary: twenty runs on, from which vantage points has the lab
held each vendor belief up against what decision-makers report — and which beliefs has it never examined?

Question (holistic; cross-run; inversion). Each lab analysis names the vendor view it holds up to the data ('vendor view (INFERRED)'),
usually by an entry of the asymmetry lexicon (01_instrument_reconstruction/asymmetry_lexicon.csv, L01–L28: the vendor's term beside the
decision-maker's words). Inverted, the lab's own record becomes the object: for each vendor belief, at which gates and with which
operations (identity, inversion, mirror, rotation, translation) has it been examined, and has an output that examined it supported a
pattern now emerging? Formal concept analysis returns every maximal set of beliefs that share a maximal set of vantages — and the
beliefs no analysis has touched.
Method: LM08 (method candidate, exploration/lab/method_candidates.csv; Wille 1982; Ganter & Wille 1999), prerequisites as listed:
objects and attributes read only from committed lab files and registers; coding rules below; withdrawn patterns excluded; no
decision-maker data read. Objects: the 28 lexicon entries. A belief is linked to an analysis when the analysis's vendor_view_INFERRED
names its entry id (regex 'L' + two digits, the lexicon's own ids) — catalogues of every run 2026-12-03 to 2026-12-21 (snapshotted
in inputs/, checksums in inputs/inputs_manifest.csv) and today's catalogue (analyses.csv). Attributes (fixed before results):
'gate:<G>' for each gate the analysis's gate field names (ranges such as 'Baseline → Case' and 'All gates' expanded along Target,
Baseline, Access, Agree, Vision, Case; 'written' when the gate or line names written answers); 'op:<operation>' for each operation
named; 'emerging' when the analysis is a SUPPORTS cell of a pattern that is emerging in the 2026-12-21 pattern list (meta-matrix of
L20261221-10); 'home' when the analysis reaches the lexicon entry's own gate. Concepts by closure over all object subsets
(every intersection of object intents, which is closed; Ganter & Wille 1999, ch. 2); the context is small (28 × 14).
Writes outputs/L20261222-08_context.csv, _concepts.csv, _lattice.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L08_lm08_vendor_beliefs_lattice.py  (after write_analyses.py)
"""
import glob
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261222-08"
GATES = ["Target", "Baseline", "Access", "Agree", "Vision", "Case"]
OPS = ["identity", "inversion", "mirror", "rotation", "translation"]
ATTRS = [f"gate:{g}" for g in GATES] + ["gate:written"] + [f"op:{o}" for o in OPS] + ["home", "emerging"]


def gates_of(text):
    t = text.replace("–", "→").replace("->", "→")
    found = set()
    if re.search(r"\ball\b|all gates|cross-gate|relationship", t, re.I):
        found |= set(GATES[1:])
    for m in re.finditer(r"(Target|Baseline|Access|Agree|Vision|Case)\s*→\s*(Target|Baseline|Access|Agree|Vision|Case)", t):
        a, b = sorted((GATES.index(m.group(1)), GATES.index(m.group(2))))
        found |= set(GATES[a:b + 1])
    for g in GATES:
        if re.search(rf"\b{g}\b", t):
            found.add(g)
    return found


def main():
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv")
    files = sorted(glob.glob(str(lc.INP / "from_*" / "analyses.csv")))
    A = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False).assign(run=Path(f).parent.name[5:]) for f in files] +
                  [pd.read_csv(lc.RUNDIR / "analyses.csv", dtype=str, keep_default_na=False).assign(run=lc.RUN)], ignore_index=True)
    A = A[(A.status == "run") & (A.output_id != OID)]
    M = lc.rd("exploration/lab/runs/2026-12-22/inputs/from_2026-12-21/L20261221-10_meta_matrix.csv")
    P = lc.rd("exploration/lab/runs/2026-12-22/inputs/from_2026-12-21/patterns.csv").set_index("pattern_id")
    emerging = set(P[P.status == "emerging"].index)
    sup_em = set(M[(M.role == "SUPPORTS") & M.pattern_id.isin(emerging)].output_id)
    home = {r.entry_id: r.group for r in lex.itertuples()}
    links = []
    for r in A.itertuples():
        ids = sorted(set(re.findall(r"\bL(\d\d)\b", r.vendor_view_INFERRED)))
        if not ids:
            continue
        gs = gates_of(r.gate + " ; " + r.line_of_demarcation)
        written = bool(re.search(r"written|Q21|Q22|Q23|Q24|Q25", r.gate + " " + r.line_of_demarcation))
        ops = {o for o in OPS if o in r.operation}
        for i in ids:
            e = f"L{i}"
            if e not in home:
                continue
            h = home[e]
            links.append({"entry_id": e, "output_id": r.output_id, "run": r.run, "gates": "; ".join(g for g in GATES if g in gs), "written": written,
                          "operations": "; ".join(sorted(ops)), "home_reached": h in gs or (h in ("Relationship", "Not yes") and written),
                          "supports_emerging": r.output_id in sup_em})
    Lk = pd.DataFrame(links)
    ctx = []
    for e in lex.itertuples():
        x = Lk[Lk.entry_id == e.entry_id]
        row = {"entry_id": e.entry_id, "lexicon_group": e.group, "concept": e.concept, "vendor_term": e.vendor_term, "analyses": len(x),
               "runs": x.run.nunique() if len(x) else 0, "output_ids": "; ".join(x.output_id)}
        for g in GATES:
            row[f"gate:{g}"] = bool(len(x) and x.gates.str.contains(rf"\b{g}\b").any())
        row["gate:written"] = bool(len(x) and x.written.any())
        for o in OPS:
            row[f"op:{o}"] = bool(len(x) and x.operations.str.contains(o).any())
        row["home"] = bool(len(x) and x.home_reached.any())
        row["emerging"] = bool(len(x) and x.supports_emerging.any())
        ctx.append(row)
    C = pd.DataFrame(ctx)
    lc.write_csv(C, f"{OID}_context.csv")

    # all formal concepts: closure of every intersection of object intents (plus the full attribute set)
    intents = {e: frozenset(a for a in ATTRS if C.set_index("entry_id").loc[e, a]) for e in C.entry_id}
    objs = list(intents)

    def extent(B):
        return frozenset(o for o in objs if B <= intents[o])

    found = {frozenset(ATTRS)}
    for o in objs:
        found |= {B & intents[o] for B in found} | {intents[o]}
    concepts = sorted({(extent(B), B) for B in found}, key=lambda c: (-len(c[1]), sorted(c[0])))
    K = pd.DataFrame([{"concept_no": i + 1, "extent_size": len(e), "intent_size": len(b), "extent": "; ".join(sorted(e)), "intent": "; ".join(a for a in ATTRS if a in b)}
                      for i, (e, b) in enumerate(concepts)])
    lc.write_csv(K, f"{OID}_concepts.csv")

    never = C[C.analyses == 0]
    seen = C[C.analyses > 0]
    one_op = seen[seen[[f"op:{o}" for o in OPS]].sum(axis=1) == 1]
    no_home = seen[~seen.home]
    no_em = seen[~seen.emerging]
    pair_none = [f"{a}+{b}" for i, a in enumerate(ATTRS) for b in ATTRS[i + 1:] if not ((C[a]) & (C[b])).any()]
    lc.write_summary(OID, [
        ["beliefs", len(C), "lexicon entries L01–L28 (objects)"],
        ["analyses_linked", f"{Lk.output_id.nunique()} analyses; {len(Lk)} links", f"of {len(A)} analyses run 2026-12-03 to today; linked when the vendor view names a lexicon id"],
        ["never_examined", len(never), "; ".join(f"{r.entry_id} {r.concept}" for r in never.itertuples()) or "none"],
        ["most_examined", "; ".join(f"{r.entry_id} {r.analyses}" for r in seen.sort_values(['analyses', 'entry_id'], ascending=[False, True]).head(5).itertuples()), "analyses per belief"],
        ["one_operation_only", len(one_op), "; ".join(f"{r.entry_id} ({[o for o in OPS if r[f'op:{o}']][0]})" for _, r in one_op.iterrows()) or "none"],
        ["home_gate_never_reached", len(no_home), "; ".join(f"{r.entry_id} ({r.lexicon_group})" for r in no_home.itertuples()) or "none"],
        ["no_emerging_support", len(no_em), "; ".join(f"{r.entry_id}" for r in no_em.itertuples()) or "none"],
        ["identity_examined", int(C["op:identity"].sum()), "beliefs examined at least once from the vendor's own vantage (identity)"],
        ["concepts", len(K), "formal concepts of the 28 × 14 context (including top and bottom)"],
        ["attribute_pairs_never_together", len(pair_none), "; ".join(pair_none[:12])],
    ])

    # ---- visual: the formal context as a cross table (beliefs × vantages), beliefs sorted by number of attributes; ✕ marks, counts at right
    lc.setup_plot()
    C["nattr"] = C[ATTRS].sum(axis=1)
    S = C.sort_values(["nattr", "analyses", "entry_id"], ascending=[False, False, True]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(13, 11))
    for i, r in S.iterrows():
        for j, a in enumerate(ATTRS):
            if r[a]:
                ax.add_patch(plt.Rectangle((j - 0.45, i - 0.4), 0.9, 0.8, color=lc.C1 if a.startswith("gate") else (lc.C3 if a.startswith("op") else lc.C2), alpha=0.25))
                ax.text(j, i, "✕", ha="center", va="center", fontsize=8.5, color=lc.INK)
        ax.text(len(ATTRS) - 0.2, i, f"{r.analyses} analyses", va="center", fontsize=7.2)
    ax.set_xticks(range(len(ATTRS)))
    ax.set_xticklabels([a.replace("gate:", "").replace("op:", "") for a in ATTRS], rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(S)))
    ax.set_yticklabels([f"{r.entry_id} {lc.short(r.vendor_term, 34)} ({r.lexicon_group})" for r in S.itertuples()], fontsize=7.4)
    ax.set_xlim(-0.6, len(ATTRS) + 1.4)
    ax.set_ylim(len(S) - 0.5, -0.8)
    for x in (6.5, 11.5):
        ax.axvline(x, color=lc.INK, lw=0.8)
    ax.text(3, -0.75, "gates examined", ha="center", fontsize=8, fontweight="bold")
    ax.text(9, -0.75, "operations used", ha="center", fontsize=8, fontweight="bold")
    ax.text(12.5, -0.75, "reach", ha="center", fontsize=8, fontweight="bold")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title(f"The vendor's beliefs, as the lab has examined them (20 runs): {len(seen)} of {len(C)} examined; {len(never)} never; "
                 f"{int(C['op:identity'].sum())} ever read from the vendor's own vantage; {len(K)} formal concepts", loc="left", fontsize=9.6, pad=20)
    lc.footer(fig, f"{OID} · LM08 formal concept analysis (Wille 1982; Ganter & Wille 1999; method candidate) · objects: asymmetry-lexicon entries (vendor terms VERBATIM from "
                   "the lexicon, INFERRED there); attributes from the lab's catalogues 2026-12-03 to today and the 2026-12-21 meta-matrix · 'home' = the entry's own gate reached; "
                   "'emerging' = an output that examined it supports a pattern emerging on 2026-12-21 · ✕ marks, not colour alone · no decision-maker data read", y=0.02)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    lc.save(fig, f"{OID}_lattice.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value", "note"]].to_string())


if __name__ == "__main__":
    main()
