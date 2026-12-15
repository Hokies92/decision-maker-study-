#!/usr/bin/env python3
"""Carried from L20261207-10 (explore/lab-2026-12-07) unchanged except: input is today's meta-matrix; the Target gate (S5) is an
attribute because S5 entered the evidence today. Seven runs later the lattice is redrawn on 47 patterns (was 21).

L20261214-10 — LM08 formal concept analysis of the lab's own evidence: which readings are seen from the same set of vantage
points, and which combinations of vantage point has no reading yet come from?

Method: LM08 (new method candidate, exploration/lab/method_candidates.csv) — formal concept analysis (Wille 1982; Ganter &
Wille 1999). A formal context is a binary table of objects × attributes; a formal concept is a pair (extent, intent) where the
extent is every object holding all attributes of the intent and the intent is every attribute shared by all objects of the
extent. Concepts are ordered by inclusion into a lattice. Holistic lane, cross-run: the objects are the lab's patterns (not
withdrawn); the attributes are the vantages their SUPPORTS and ROBUSTNESS cells were seen from, read from today's meta-matrix
(outputs/L20261214-09_meta_matrix.csv):
    op:<operation>      identity, inversion, mirror, rotation, translation (split from the cell's operation)
    form:<form>         structured or written (written = the cell's questions are Q21–Q25)
    gate:<gate>         the gates of the cell's source questions (06_visualization/inventory/data_register.csv; Q21–Q25 'written')
    line:<kind>         kind of line of demarcation, by keyword from the cell's line text (INFERRED rules, listed in LINE_RULES)
    colour:written      a COLOUR cell: written answers set beside a structured pattern (shown, never counted)
MIRROR and CONTRASTS cells give no attribute; COLOUR cells give only 'colour:written'. Concepts are found by closing
the set of object intents under intersection (exact for a finite context). Also reported: pairs of attributes that no
pattern holds together — combinations of vantage point the lab has not yet produced a reading from (where to look next).
This analyses the lab's evidence, not decision-makers; statements are INFERRED. No respondent is given a role level or
stakeholder type.
Writes outputs/L20261214-10_context.csv, outputs/L20261214-10_concepts.csv, outputs/L20261214-10_unseen_pairs.csv,
outputs/L20261214-10_concepts.svg, outputs/L20261214-10_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-14/scripts/L10_lm08_formal_concepts.py  (after L09)
"""
import itertools
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261214-10"
OPS = ["identity", "inversion", "mirror", "rotation", "translation"]
LINE_RULES = [  # (attribute, keywords in the line text, case-insensitive) — INFERRED classification
    ("line:cohort", ["non-overlapping dimension", "role level", "level;", "level", "country", "function", "contact frequency", "company size", "region", "revenue",
                     "stakeholder type", "cohort", "groups", "geograph", "headquarters"]),
    ("line:best-worst", ["best", "worst", "positive vs negative"]),
    ("line:abstract-remembered", ["abstract", "remembered", "stated criteria"]),
    ("line:valued-received", ["valued", "important vs", "differentiator"]),
    ("line:vendor-vs-decision-maker", ["vendor", "salesperson action", "what the vendor", "share of wallet", "meetings vs"]),
    ("line:gates", ["gate", "→", "access", "agree", "vision"]),
]
GATE_ORDER = ["gate:Target", "gate:Baseline", "gate:Access", "gate:Agree", "gate:Vision", "gate:Case", "gate:written"]


def qnums(text):
    out = set()
    t = re.sub(r"\(.*?\)", "", str(text))
    for a, b in re.findall(r"Q(\d+)\s*[–-]\s*Q?(\d+)", t):
        out |= set(range(int(a), int(b) + 1))
    t2 = re.sub(r"Q(\d+)\s*[–-]\s*Q?(\d+)", "", t)
    out |= {int(x) for x in re.findall(r"Q(\d+)", t2)}
    return out


def main():
    M = lc.rd("exploration/lab/runs/2026-12-14/outputs/L20261214-09_meta_matrix.csv")
    P = lc.rd("exploration/lab/patterns.csv")
    reg = lc.rd("06_visualization/inventory/data_register.csv")
    tg = {}
    for r in reg.itertuples():
        m = re.match(r"T-Q(\d+)$", r.thread)
        if m and r.gate and r.kind == "item":
            tg.setdefault(int(m.group(1)), r.gate)
    for q in range(21, 26):
        tg[q] = "written"
    tg["S5"] = "Target"  # added 2026-12-14: the Target gate enters the evidence (S5, L20261214-01 and -06)
    objs = list(P[P.status != "withdrawn"].pattern_id)
    cells = M[M.role.isin(["SUPPORTS", "ROBUSTNESS"]) & M.pattern_id.isin(objs)]
    attrs = {o: set() for o in objs}
    for c in M[(M.role == "COLOUR") & M.pattern_id.isin(objs)].itertuples():
        attrs[c.pattern_id].add("colour:written")
    for c in cells.itertuples():
        a = attrs[c.pattern_id]
        for op in OPS:
            if op in c.operation:
                a.add(f"op:{op}")
        qs = qnums(c.questions)
        written = bool(qs) and all(q >= 21 for q in qs)
        if re.search(r"(?<![A-Za-z])S5(?![0-9])", str(c.questions)):
            a.add("gate:Target")
        a.add("form:written" if written else "form:structured")
        for q in qs:
            if q in tg:
                a.add(f"gate:{tg[q]}")
        lt = c.line_of_demarcation.lower()
        for name, kws in LINE_RULES:
            if any(k in lt for k in kws):
                a.add(name)
    A = [f"op:{o}" for o in OPS] + ["form:structured", "form:written", "colour:written"] + GATE_ORDER + [r[0] for r in LINE_RULES]
    A = [x for x in A if any(x in attrs[o] for o in objs)]
    ctx = pd.DataFrame([[int(x in attrs[o]) for x in A] for o in objs], index=objs, columns=A)
    ctx.index.name = "pattern_id"
    lc.write_csv(ctx.reset_index(), f"{OID}_context.csv")

    # concepts: close object intents under intersection, add the top (all attributes) intent
    intents = {frozenset(attrs[o]) for o in objs}
    closed = set(intents) | {frozenset(A)}
    changed = True
    while changed:
        changed = False
        for x, y in itertools.combinations(list(closed), 2):
            z = x & y
            if z not in closed:
                closed.add(z)
                changed = True
    rows = []
    for it in closed:
        ext = [o for o in objs if it <= attrs[o]]
        rows.append({"extent_size": len(ext), "intent_size": len(it), "extent": "; ".join(ext), "intent": "; ".join(a for a in A if a in it),
                     "emerging_in_extent": sum(P.set_index("pattern_id").loc[e, "status"] == "emerging" for e in ext)})
    C = pd.DataFrame(rows).sort_values(["extent_size", "intent_size", "intent"], ascending=[False, False, True]).reset_index(drop=True)
    C.insert(0, "concept_id", [f"K{i + 1:02d}" for i in range(len(C))])
    lc.write_csv(C, f"{OID}_concepts.csv")

    # attribute pairs never held together by any pattern
    un = []
    for a, b in itertools.combinations(A, 2):
        if a.split(":")[0] == b.split(":")[0] and a.split(":")[0] in ("form", "op", "gate", "line"):
            continue
        k = int(((ctx[a] == 1) & (ctx[b] == 1)).sum())
        if k == 0:
            un.append({"attribute_a": a, "attribute_b": b, "patterns_holding_both": 0, "patterns_with_a": int(ctx[a].sum()), "patterns_with_b": int(ctx[b].sum())})
    U = pd.DataFrame(un)
    lc.write_csv(U, f"{OID}_unseen_pairs.csv")

    st = P.set_index("pattern_id").status
    em = [o for o in objs if st[o] == "emerging"]
    nontriv = C[(C.extent_size >= 2) & (C.intent_size >= 2)]
    big = nontriv.sort_values(["extent_size", "intent_size"], ascending=False).head(6)
    emw = [o for o in em if ctx.loc[o].get("form:written", 0) == 1]
    wr_only = [o for o in objs if ctx.loc[o].get("form:written", 0) == 1 and ctx.loc[o].get("form:structured", 0) == 0]
    both = [o for o in objs if ctx.loc[o].get("form:written", 0) == 1 and ctx.loc[o].get("form:structured", 0) == 1]
    def kind(x):
        return x.split(":")[0]
    unseen_ops = U[[{kind(a), kind(b)} == {"op", "gate"} for a, b in zip(U.attribute_a, U.attribute_b)]] if len(U) else U
    unseen_lines = U[[{kind(a), kind(b)} == {"line", "gate"} for a, b in zip(U.attribute_a, U.attribute_b)]] if len(U) else U
    lc.write_summary(OID, [
        ["objects", len(objs), "patterns, not withdrawn"],
        ["attributes", len(A), "; ".join(A)],
        ["concepts", len(C), "formal concepts, including top and bottom"],
        ["attribute_frequency", "; ".join(f"{a} {int(ctx[a].sum())}" for a in A), "patterns holding each attribute"],
        ["largest_nontrivial_concepts", "; ".join(f"{r.concept_id} [{r.intent}] → {r.extent}" for r in big.itertuples()), ">= 2 patterns sharing >= 2 attributes"],
        ["patterns_written_only", len(wr_only), "; ".join(wr_only)],
        ["patterns_structured_and_written", len(both), (("; ".join(both)) or "none") + " — by design: written evidence never supports a structured pattern (R08; Scott 2026-12-03)"],
        ["emerging_with_written_support", len(emw), "; ".join(emw) or "none"],
        ["unseen_pairs", len(U), "attribute pairs no pattern holds together"],
        ["unseen_operation_gate_pairs", len(unseen_ops), "; ".join(f"{r.attribute_a} × {r.attribute_b}" for r in unseen_ops.itertuples())],
        ["unseen_line_gate_pairs", len(unseen_lines), "; ".join(f"{r.attribute_a} × {r.attribute_b}" for r in unseen_lines.itertuples())],
        ["structured_with_written_colour", int(ctx["colour:written"].sum()) if "colour:written" in ctx else 0,
         "; ".join(o for o in objs if "colour:written" in ctx and ctx.loc[o, "colour:written"]) + " — written evidence sits beside these structured patterns as colour"],
        ["emerging_intent_sizes", "; ".join(f"{o} {int(ctx.loc[o].sum())}" for o in em), "number of vantage attributes behind each emerging pattern"],
    ])

    # ---- visual: (a) the cross-table, patterns ordered by status and intent size; (b) operation × gate occupancy
    lc.setup_plot()
    fig = plt.figure(figsize=(14.5, 9.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[2.15, 1], wspace=0.38)
    ax = fig.add_subplot(gs[0])
    order = sorted(objs, key=lambda o: ({"emerging": 0, "candidate": 1}[st[o]], -int(ctx.loc[o].sum()), o))
    for yi, o in enumerate(order):
        for xi, a in enumerate(A):
            if ctx.loc[o, a]:
                ax.add_patch(plt.Rectangle((xi - 0.38, yi - 0.38), 0.76, 0.76, color=lc.C1 if st[o] == "emerging" else lc.MUTED))
            else:
                ax.add_patch(plt.Rectangle((xi - 0.06, yi - 0.06), 0.12, 0.12, color=lc.GRID))
    ax.set_xlim(-0.6, len(A) - 0.4)
    ax.set_ylim(len(order) - 0.4, -0.6)
    ax.set_xticks(range(len(A)))
    ax.set_xticklabels(A, rotation=60, ha="left", rotation_mode="anchor", fontsize=7.8)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{o} {st[o][:3].upper()} · {lc.short(P.set_index('pattern_id').loc[o, 'statement_INFERRED'], 46)}" for o in order], fontsize=7.4)
    for b in [5, 8, 8 + len([a for a in A if a.startswith('gate:')])]:
        ax.axvline(b - 0.5, color=lc.INK, lw=0.6)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xlabel("(a) Formal context: each pattern × the vantages its evidence came from\n(blue square = emerging pattern holds the attribute; grey = candidate)",
                  fontsize=9, loc="left")
    bx = fig.add_subplot(gs[1])
    gates = [a for a in A if a.startswith("gate:")]
    ops = [a for a in A if a.startswith("line:")]
    occ = np.array([[int(((ctx[o] == 1) & (ctx[g] == 1)).sum()) for g in gates] for o in ops])
    for i in range(len(ops)):
        for j in range(len(gates)):
            v = occ[i, j]
            bx.add_patch(plt.Rectangle((j - 0.45, i - 0.45), 0.9, 0.9, facecolor="white" if v == 0 else lc.C1, alpha=1 if v == 0 else min(0.25 + v / occ.max() * 0.75, 1),
                                       ec=lc.INK, lw=0.5, hatch="////" if v == 0 else ""))
            bx.text(j, i, str(v) if v else "none", ha="center", va="center", fontsize=8.5 if v else 7, color="white" if v and v / occ.max() > 0.5 else lc.INK,
                    fontweight="bold" if v else "normal")
    bx.set_xlim(-0.5, len(gates) - 0.5)
    bx.set_ylim(len(ops) - 0.5, -0.5)
    bx.set_xticks(range(len(gates)))
    bx.set_xticklabels([g.split(":")[1] for g in gates], rotation=30, ha="right", fontsize=8)
    bx.set_yticks(range(len(ops)))
    bx.set_yticklabels([o.split(":")[1].replace("-", " ").replace("vendor vs decision maker", "vendor vs\ndecision-maker").replace("abstract remembered", "abstract vs\nremembered").replace("valued received", "valued vs\nreceived").replace("best worst", "best vs worst") for o in ops], fontsize=8)
    for sp in bx.spines.values():
        sp.set_visible(False)
    bx.set_title("(b) Patterns holding both the line of demarcation and the gate\n(hatched 'none' = no reading yet from that vantage)", loc="left", fontsize=9.5)
    fig.suptitle(f"The lab's {len(objs)} readings rest on {len(A)} vantages; {len(unseen_lines)} line × gate combinations have produced no reading yet",
                 x=0.01, ha="left", fontsize=11, y=1.03)
    lc.footer(fig, f"{OID} · LM08 formal concept analysis (Wille 1982; Ganter & Wille 1999) — method candidate · objects: patterns (exploration/lab/patterns.csv); attributes "
              "from SUPPORTS and ROBUSTNESS cells of outputs/L20261214-09_meta_matrix.csv (colour, mirror and contrast cells give none) · gate from the data register; "
              f"line kinds by keyword (INFERRED) · {len(C)} formal concepts in outputs/L20261214-10_concepts.csv · analyses the lab's evidence, not decision-makers", y=0.01)
    lc.save(fig, f"{OID}_concepts.svg")
    print(ctx.to_string())
    print(big.to_string())
    print(unseen_ops.to_string())
    print(unseen_lines.to_string())


if __name__ == "__main__":
    main()
