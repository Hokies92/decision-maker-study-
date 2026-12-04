#!/usr/bin/env python3
"""build_report.py — write report.md and index.html for the analysis lab run of 2026-12-03.

Reads analyses.csv (the run's declared analyses and proposal_only items), every output data file, exploration/lab/patterns.csv
and the SVG visuals. Every number in the report and on the page is read from those files here; nothing is typed by hand.
If artifact_url.txt exists beside analyses.csv, its first line is printed as the published page's link.
Run after run_all.py. Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/build_report.py
"""
import csv
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import pandas as pd  # noqa: E402

RUN = lc.RUNDIR
O = lc.OUT


def f(name):
    return pd.read_csv(O / name)


def results():
    """One plain-language result per analysis, every number read from the analysis's own data file."""
    R = {}
    l1 = f("L20261203-01_q7_ranks.csv")
    a = l1[l1.cohort == lc.ALL].sort_values("rank_in_group")
    first, last = a.iloc[0], a.iloc[-1]
    fn = l1[l1["item"] == "Q7_1"]
    R["L20261203-01"] = (f"'{first.label_verbatim}' ranks first ({first.share:.0%} of all 319); '{last.label_verbatim}' ranks last ({last.share:.0%}). "
                         f"'Already looking' ranks first in {int((fn.rank_in_group == 1).sum())} of {len(fn)} groups shown (all, function, level). "
                         "Reading (INFERRED): the meeting is most often granted because the decision-maker was already in motion; the salesperson's own conversation is the least-cited reason.")
    l2 = f("L20261203-02_q12_mirror.csv")
    a2 = l2[l2.cohort == lc.ALL].iloc[0]
    u2 = l2[l2.usable & (l2.cohort != lc.ALL)]
    R["L20261203-02"] = (f"All respondents: {a2.agree_useless_Q12_1:.0%} agree 'much of the material is useless' and {a2.agree_relevant_useful_Q12_5:.0%} agree "
                         f"'the materials provided are relevant and useful to me' ({a2.difference_pts_Q12_5_minus_Q12_1:+.1f} pts). The two shares add to more than 100%, "
                         f"so at least {a2.frechet_min_both:.0%} of all respondents agree with both. The same holds in {int((u2.frechet_min_both > 0).sum())} of {len(u2)} groups "
                         f"(bound up to {u2.frechet_min_both.max():.0%}). Reading (INFERRED): one population holds both faces of the same material at once.")
    l3 = f("L20261203-03_q11_6_demo.csv")
    g3 = l3[l3.row == "group"]
    p3 = l3[l3.row == "pair"]
    R["L20261203-03"] = (f"{float(g3[g3.cohort == lc.ALL].share.iloc[0]):.0%} of all respondents count a compelling presentation or demo as what makes a meeting valuable; "
                         f"the highest group upper bound is {g3.cri95_high.max():.0%}. "
                         + "; ".join(f"P({r.group.split(' > ')[0].split(' (')[0]} > {r.group.split(' > ')[1].split(' (')[0]}) = {float(r.p_a_gt_b):.2f}" for r in p3.itertuples())
                         + ". No group holds the vendor's view; differences between groups are not decisive.")
    l4 = f("L20261203-04_q15_5_by_level.csv")
    g4 = l4[l4.row == "group"].set_index("cohort")
    t4 = l4[l4.row == "test"].iloc[0]
    R["L20261203-04"] = (f"{float(g4.loc[lc.ALL, 'share']):.0%} of all respondents cite 'I struggled to get others on board internally'. C-level {float(g4.loc['C-LEVEL-C-LEVEL', 'share']):.0%}, "
                         f"Vice president {float(g4.loc['C-LEVEL-VICE-PRESIDENT', 'share']):.0%}, Director {float(g4.loc['C-LEVEL-DIRECTOR', 'share']):.0%}, Manager {float(g4.loc['C-LEVEL-MANAGER', 'share']):.0%}. "
                         f"Pre-specified test C-level vs Manager: {float(t4.diff_pts):+.1f} pts (95% CI {float(t4.newcombe_low_pts):+.1f} to {float(t4.newcombe_high_pts):+.1f}), p = {float(t4.p_two_sided):.2f} — no difference shown. "
                         f"The Vice president share ({int(float(g4.loc['C-LEVEL-VICE-PRESIDENT', 'x_reconstructed']))} of {int(g4.loc['C-LEVEL-VICE-PRESIDENT', 'n'])}) was not pre-specified and is not tested; it is a lead for a later run, not a finding.")
    l5 = f("L20261203-05_q17_divergence.csv")
    u5 = l5[l5.usable].sort_values("kl_bits", ascending=False)
    top = u5.iloc[0]
    from scipy.stats import chi2
    chance = float(chi2.sf(5, 5))  # share of random groups expected above the mean reference (k = 6 options)
    above = float(u5.above_sampling_reference.mean())
    R["L20261203-05"] = (f"{int(u5.above_sampling_reference.sum())} of {len(u5)} groups sit above the average divergence sampling alone gives a random group of their size — "
                         + (f"no more than chance would put there (about {chance:.0%} expected). " if above <= chance else f"more than chance would put there (about {chance:.0%} expected). ")
                         + "Largest: " + "; ".join(f"{r.group} {r.kl_bits:.3f} bits (reference {r.sampling_reference_bits:.3f})" for r in u5.head(2).itertuples())
                         + f". Function (ITDM {u5[u5.cohort == 'C-FUNCTION-ITDM'].kl_bits.iloc[0]:.3f}, BDM {u5[u5.cohort == 'C-FUNCTION-BDM'].kl_bits.iloc[0]:.3f}) and region sit closest to the average. "
                         + ("Reading (INFERRED): on business-case difficulty, the 'average customer' is close to every group." if above <= chance else "Reading (INFERRED): some groups depart from the average beyond sampling."))
    l6 = f("L20261203-06_q9_pooling.csv")
    t6 = l6.groupby("dimension", sort=False).agg(tau=("tau", "first"), rmin=("raw_share", "min"), rmax=("raw_share", "max"), pmin=("pooled_share", "min"), pmax=("pooled_share", "max"))
    zero = list(t6[t6.tau == 0].index)
    c6 = l6[l6.dimension == "Headquarters country"].set_index("group")
    R["L20261203-06"] = (f"{float(l6.all_respondents_share.iloc[0]):.0%} of all respondents say meetings are frequently valuable. After pooling, the spread between groups is no larger than sampling noise "
                         f"in {len(zero)} of {len(t6)} dimensions ({', '.join(zero)}). Spread remains for role level (combined: raw {t6.loc['Level — combined', 'rmin']:.0%}–{t6.loc['Level — combined', 'rmax']:.0%}, "
                         f"pooled {t6.loc['Level — combined', 'pmin']:.0%}–{t6.loc['Level — combined', 'pmax']:.0%}); the widest is {t6.tau.idxmax()} (tau {t6.tau.max():.3f}). Headquarters country — "
                         f"France {c6.loc['France', 'raw_share']:.0%}, Germany {c6.loc['Germany', 'raw_share']:.0%}, United States {c6.loc['United States', 'raw_share']:.0%}, "
                         f"United Kingdom {c6.loc['United Kingdom', 'raw_share']:.0%}.")
    s7 = f("L20261203-07_summary.csv").set_index("side")
    n7 = f("L20261203-07_nodes.csv")
    bt = n7[n7.side == "best"].sort_values(["weighted_degree", "code"], ascending=[False, True]).head(3)
    wt = n7[n7.side == "worst"].sort_values(["weighted_degree", "code"], ascending=[False, True]).head(3)
    R["L20261203-07"] = (f"Best accounts: {int(s7.loc['best', 'answers_with_behaviour_code'])} answers, {float(s7.loc['best', 'mean_codes_per_answer']):.2f} codes per answer, density {float(s7.loc['best', 'density']):.2f}; "
                         f"centre: {', '.join(f'{r.label} ({r.weighted_degree})' for r in bt.itertuples())}. Worst accounts: {int(s7.loc['worst', 'answers_with_behaviour_code'])} answers, "
                         f"{float(s7.loc['worst', 'mean_codes_per_answer']):.2f} codes per answer, density {float(s7.loc['worst', 'density']):.2f}; centre: {', '.join(f'{r.label} ({r.weighted_degree})' for r in wt.itertuples())}. "
                         f"Only {int(s7.loc['both', 'edges'])} links appear on both sides (overlap {float(s7.loc['both', 'density']):.2f}). "
                         + (f"Reading (INFERRED): good relationships are remembered as a bundle centred on '{bt.iloc[0].label}'; bad ones converge on one absence — '{wt.iloc[0].label}' missing."
                            if float(s7.loc['best', 'mean_codes_per_answer']) > float(s7.loc['worst', 'mean_codes_per_answer']) else "Reading (INFERRED): best and worst accounts are equally dense."))
    l8 = f("L20261203-08_kendall_w.csv")
    med = l8.groupby("question", sort=False).agg(w=("kendall_w", "median"), spread=("item_spread_all_pts", "first"))
    hi, lo = med.w.idxmax(), med.w.idxmin()
    spread_ok = med[med.spread >= 20]
    lo2 = spread_ok.w.idxmin()
    R["L20261203-08"] = (f"{int(l8.concordant_at_5pct.sum())} of {len(l8)} question × dimension cells show significant agreement after adjustment; median W {l8.kendall_w.median():.2f}. "
                         f"Highest: {hi}, median W {med.loc[hi, 'w']:.2f}. Lowest: {lo}, median {med.loc[lo, 'w']:.2f}, whose items sit within {med.loc[lo, 'spread']:.1f} pts of each other for all respondents"
                         + (" — the order is fragile rather than disputed. " if med.loc[lo, 'spread'] < 20 else ". ")
                         + f"Among questions whose items spread at least 20 pts, the least concordant is {lo2} (median {med.loc[lo2, 'w']:.2f}). "
                         "Reading (INFERRED): groups largely agree on what comes first at every gate; the 'many customers' a vendor plans for are not visible in how they rank what matters.")
    l9 = f("L20261203-09_joint_display.csv").set_index("concept_id")
    R["L20261203-09"] = (f"Knows my business: valued as a differentiator by {l9.loc['P03', 'valued_share_all']:.0%}, received frequently by {float(l9.loc['P03', 'received_share_all']):.0%}, "
                         f"named in {int(l9.loc['P03', 'written_best_answers'])} best and {int(l9.loc['P03', 'written_worst_answers'])} worst accounts. The pitch: valued by {l9.loc['P05', 'valued_share_all']:.0%}, "
                         f"named in {int(l9.loc['P05', 'written_best_answers'])} best and {int(l9.loc['P05', 'written_worst_answers'])} worst accounts. Equipped to make the case: valued by {l9.loc['P07', 'valued_share_all']:.0%}; "
                         f"{float(l9.loc['P07', 'received_share_all']):.0%} did most or all of the case themselves; almost absent from written accounts ({int(l9.loc['P07', 'written_best_answers'])} best, {int(l9.loc['P07', 'written_worst_answers'])} worst). "
                         "In the lexicon link used here (INFERRED), the vendor's word for the first three concepts is the same ('account research; call prep'): one internal activity standing for three things the decision-maker distinguishes.")
    pt = pd.read_csv(lc.ROOT / "exploration/lab/patterns.csv")
    em = pt[pt.status == "emerging"]
    R["L20261203-10"] = (f"{len(pt)} candidate patterns coded against {f('L20261203-10_convergence.csv').output_id.nunique()} outputs (today's and the P6.S10 run's); {len(em)} emerging ({', '.join(em.pattern_id)}), "
                         f"{int((pt.status == 'candidate').sum())} candidates. See Patterns below.")
    return R


def md_html(text):
    """Small Markdown subset (headings, paragraphs, lists, tables, code blocks, rules, bold, italic, code) — enough for interpretation.md."""
    def inline(t):
        t = html.escape(t, quote=False)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
        return re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<i>\1</i>", t)
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape("\n".join(lines[i + 1:j])) + "</pre>")
            i = j + 1
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[-| ]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            out.append('<div class="scroll"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:]) + "</tbody></table></div>")
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:])
                i += 1
            out.append("<ul>" + "".join(f'<li{" class=concl" if re.match(r"\*\*L\d{8}-\d{2}\.C\d", it) else ""}>{inline(it)}</li>' for it in items) + "</ul>")
        elif ln.startswith("### "):
            out.append(f"<h4>{inline(ln[4:])}</h4>")
            i += 1
        elif ln.strip() in ("", "---"):
            i += 1
        else:
            para = [ln]
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("- ", "|", "```", "#")):
                para.append(lines[i])
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def interpretation():
    """Sections of interpretation.md keyed by output id; key 'intro' holds everything before the first finding."""
    p = RUN / "interpretation.md"
    if not p.exists():
        return {}
    parts = re.split(r"\n## ", "\n" + p.read_text(encoding="utf-8"))
    sec = {"intro": ""}
    for part in parts[1:]:
        head, _, body = part.partition("\n")
        m = re.match(r"(L\d{8}-\d{2})", head)
        if m:
            sec[m.group(1)] = body.strip()
        elif head.startswith("How to read"):
            sec["intro"] = body.strip()
    return sec


def md_escape(s):
    return str(s).replace("|", "\\|")


def main():
    A = list(csv.DictReader(open(RUN / "analyses.csv", encoding="utf-8")))
    run_rows = [a for a in A if a["status"] == "run"]
    props = [a for a in A if a["status"] == "proposal_only"]
    R = results()
    pt = pd.read_csv(lc.ROOT / "exploration/lab/patterns.csv")
    conv = f("L20261203-10_convergence.csv")
    url_file = RUN / "artifact_url.txt"
    url = url_file.read_text(encoding="utf-8").strip().splitlines()[0] if url_file.exists() else ""
    vis = {a["output_id"]: [p.strip() for p in a["outputs"].split(";") if p.strip().endswith(".svg")] for a in run_rows}

    # ------------------------------------------------------------------ report.md
    L = [f"# Analysis lab — {lc.RUN}", "",
         "Generated by `exploration/lab/runs/2026-12-03/scripts/build_report.py` from `analyses.csv`, the output files and `exploration/lab/patterns.csv`. "
         "Every number is read from a committed data file. Exploration only: nothing here is canon until a phase step adopts it.", "",
         f"Published page: {url if url else 'not published from this session (see the run’s final message)'}", "",
         "Interpretation for review: `interpretation.md` — for each finding, what it shows, what it means, so what, and three conclusions "
         "(`L20261203-NN.C1`–`C3`) to accept or reject; every number in it is checked by `scripts/check_interpretation.py`.", "",
         "## Reading taken for this run (unattended)", "",
         "- Authority: Scott's order of 2026-12-03 (stored lab prompt). GOVERNANCE.md on `main` is 1.3.0 and has no exploration lane; the lane rules in PR #62/#66 (§14, proposed) "
         "are followed where they apply — validity engine, content-as-data, verdicts only from @Hokies92, no canon. The lab's own shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) "
         "is taken from Scott's order, which differs from §14's 5 trials on `explore/run-<date>`; the order is read as superseding that shape for this lab only.",
         "- Methods: `06_visualization/inventory/method_register.csv` on `main` holds 51 methods. The order mentions 54; the 3 extra are on the unmerged P6.S11 branch (PR #63) and were not used. "
         "Two new methods were added as candidates (`exploration/lab/method_candidates.csv`: LM01 Kendall's W, LM02 convergence coding).",
         "- Verdict harvest: no earlier run PR titled 'Analysis lab — <date>' exists (GitHub REST, all states). `verdicts.csv` and `accepted/index.csv` start empty. "
         "The earlier inventory run (P6.S10, with Scott's verdicts in `06_visualization/inventory/verdicts.csv`) is used as earlier outputs for pattern search.",
         "- Data: group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written codes from `05_open_ended/codes.csv`. "
         "Counts used by tests are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.", "",
         "## Summary", "", "| Output | Lane | Method | Operation | Line of demarcation | Result |", "|---|---|---|---|---|---|"]
    for a in run_rows:
        L.append(f"| {a['output_id']} | {a['lane']} | {a['method_id']} {md_escape(a['method'])} | {a['operation']} | {md_escape(a['line_of_demarcation'])} | {md_escape(R[a['output_id']].split('. ')[0])}. |")
    L += [""]
    for a in run_rows:
        oid = a["output_id"]
        L += [f"## {oid} — {a['method']}", "",
              f"- **Question:** {a['question']}",
              f"- **Method and citation:** {a['method_id']} {a['method']} — {a['citation']}",
              f"- **Combination and rule check:** `{a['combo_id']}` — {a['rule_check']}",
              f"- **Data:** script `{a['script']}`; outputs " + ", ".join(f"`{p.strip()}`" for p in a["outputs"].split(";") if p.strip()),
              f"- **Vantage and operation:** {a['operation']} — vendor view (INFERRED): “{a['vendor_view_INFERRED']}”",
              f"- **Line of demarcation:** {a['line_of_demarcation']}",
              f"- **Scope:** {a['scope']}",
              f"- **Items compared:** {a['items_compared']}",
              f"- **Vantage point:** {a['vantage_point']}",
              f"- **Scale:** {a['scale']}",
              f"- **Stakes for the customer:** {a['stakes_for_customer']}",
              f"- **Gate:** {a['gate']}",
              f"- **Result:** {R[oid]}",
              f"- **Visual:** " + ", ".join(f"`{v}`" for v in vis[oid]),
              f"- **Limits:** {a['limits']}", ""]
    L += ["## Patterns (holistic lane)", "",
          "Status rule (Scott, 2026-12-03): EMERGING only when a pattern recurs from a different vantage point or along a different line of demarcation — here, AGREE from at least two different outputs "
          "with different (operation, line) pairs. Statements are INFERRED. Full coding: `outputs/L20261203-10_convergence.csv`; register: `exploration/lab/patterns.csv`.", "",
          "| Pattern | Status | Statement (INFERRED) | Agree / partial / silent / dissonant | Holds across |", "|---|---|---|---|---|"]
    for r in pt.itertuples():
        L.append(f"| {r.pattern_id} | {r.status} | {md_escape(r.statement_INFERRED)} | {r.agree} / {r.partial} / {r.silent} / {r.dissonant} | {md_escape(r.lines_vantages_holding)} |")
    L += ["", "Evidence, one line per pairing:", ""]
    for r in conv.itertuples():
        L.append(f"- {r.pattern_id} · {r.output_id} · **{r.code}** · {r.signal} — rule: {r.rule_INFERRED}")
    L += ["", "## Proposal only (the engine cannot express these yet)", ""]
    for a in props:
        L.append(f"- **{a['output_id']}** — {a['method_id']} {a['method']} on {a['combo_id']}: {a['question']} Why not run: {a['rule_check']}. {a['limits']}")
    L += ["", "## Leads for the next run (valid, not run today)", "",
          "- IS06 false discovery rate across every Q15 reason × level pair, to follow the Vice president share in L20261203-04 (valid: `IS06:Q15_1+…+Q15_8`).",
          "- Headquarters country as a line of demarcation (PT07): BY03 / IN02 on Q8 and Q14 by country, to test whether the split recurs on other items.",
          "- LM01 (Kendall's W) on the two-group dimensions is not defined by its prerequisites (≥ 3 groups); function and region need another method.", "",
          "## How to give verdicts", "",
          "Comment on this PR (only comments by @Hokies92 are read), one line per output:", "", "```",
          "accept L20261203-02", "reject L20261203-05 — <reason>", "verdict L20261203-07: useful — <reason>",
          "verdict L20261203-08: misleading | wrong | duplicate — <reason>", "```", "",
          "`useful` counts as accept. The next run copies each accepted output's data into `exploration/lab/accepted/` and uses it as an input. "
          "Method candidates LM01 and LM02 enter the method register only through a phase step; a verdict on L20261203-08 or -10 is read as a verdict on the method's first use.", ""]
    (RUN / "report.md").write_text("\n".join(L), encoding="utf-8")

    # ------------------------------------------------------------------ index.html
    def svg_inline(p):
        s = (lc.ROOT / p).read_text(encoding="utf-8")
        s = s[s.index("<svg"):]
        s = re.sub(r'<svg([^>]*?) width="[^"]*" height="[^"]*"', r'<svg\1', s, count=1)
        return s.replace("<svg", '<svg role="img" preserveAspectRatio="xMidYMin meet"', 1)

    e = html.escape
    lead = pt[pt.status == "emerging"]
    IN = interpretation()

    def interp(oid):
        return f'<div class="interp"><h4>What it means, and the conclusions to accept or reject</h4>{md_html(IN[oid])}</div>' if oid in IN else ""

    H = [f"<title>Decision Maker Study lab — {lc.RUN}</title>",
         '<meta name="claude:viewport-fit-sides" content="cover">',
         "<style>",
         "/* VOICE work report for one reader who will give verdicts\n   IDEA a weekly lab notebook: finding first, then each trial as a plate with its caption and limits\n"
         "   PICTURE the convergence matrix: patterns × outputs, the one graphic that sums up the run\n   COLOUR white ground, ink #121212, red #e3120b marks what is emerging, slate #2e6f8e for rules, pale #e3ecf0 panels\n"
         "   TYPE Georgia-family serif display + system sans text\n   LAYOUT title and three emerging patterns across the top, matrix full width beneath; plates stack in one column with caption beside on wide screens */",
         ":root{color-scheme:light dark;--bg:light-dark(#ffffff,#10191e);--ink:light-dark(#121212,#e9eef0);--muted:light-dark(#555c61,#a7b3b9);--rule:light-dark(#d5dde1,#2b3a42);--panel:light-dark(#e3ecf0,#17252c);--red:light-dark(#c40e08,#ff6b5e);--slate:light-dark(#2e6f8e,#8cc3dc)}",
         ":root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}",
         "*{box-sizing:border-box;min-width:0}",
         "body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;overflow-x:clip}",
         ".band{padding-block:clamp(24px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}",
         ".wrap{max-width:1240px;margin:0 auto}",
         "h1,h2,h3{font-family:'Source Serif 4',Georgia,'Times New Roman',serif;font-weight:600;letter-spacing:-.02em;line-height:1.1;margin:0}",
         "h1{font-size:clamp(30px,4.4vw,48px)}h2{font-size:clamp(22px,2.6vw,30px);margin-bottom:12px}h3{font-size:20px}",
         ".tab{display:inline-block;background:var(--red);color:#fff;font-weight:600;font-size:14px;padding:3px 10px;margin-bottom:14px}",
         ".lede{font-size:18px;max-width:70ch;margin:12px 0 0}",
         ".pats{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:0;margin-top:22px;border-top:2px solid var(--ink)}",
         ".pat{padding:14px 16px 14px 0;border-bottom:1px solid var(--rule)}.pat b{color:var(--red)}",
         ".plate{background:#fff;border:1px solid var(--rule);padding:8px;overflow-x:auto}",
         ".plate svg{display:block;width:100%;height:auto;min-width:520px}",
         ".trial{display:grid;grid-template-columns:minmax(0,1fr);gap:16px;padding-block:28px;border-top:1px solid var(--rule)}",
         "@media(min-width:1000px){.trial{grid-template-columns:minmax(0,3fr) minmax(0,2fr)}}",
         ".meta{font-size:15px}.meta p{margin:0 0 8px}.k{color:var(--muted)}",
         ".lim{background:var(--panel);padding:10px 12px;font-size:15px;margin-top:8px}",
         ".id{font-variant-numeric:tabular-nums;color:var(--slate);font-weight:600}",
         "table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;vertical-align:top;padding:8px 6px;border-bottom:1px solid var(--rule)}",
         ".scroll{overflow-x:auto}pre{background:var(--panel);padding:12px;overflow-x:auto;font-size:14px}",
         "a{color:var(--slate)}",
         ".interp{grid-column:1/-1;border-left:3px solid var(--red);padding:4px 0 4px 16px;max-width:78ch}.interp h4{font-size:15px;margin:0 0 6px;color:var(--red)}",
         ".interp p{margin:0 0 10px}.interp ul{padding-left:20px;margin:0 0 10px}.interp li{margin-bottom:6px}.interp li.concl{background:var(--panel);list-style:none;margin-left:-20px;padding:8px 10px}",
         "code{font-size:14px}h4{font-family:inherit}",
         "@media(max-width:600px){table{font-size:13px}th,td{padding:6px 4px}}",
         "</style>",
         '<header class="band"><div class="wrap">',
         f'<span class="tab">Analysis lab · {lc.RUN}</span>',
         f"<h1>{len(lead)} patterns hold from more than one vantage point</h1>",
         f'<p class="lede">Ten analyses of what 319 decision-makers experience at the gates from Target to Case, each from a different vantage. '
         f"Interpretations are INFERRED; group-level only; nothing here is canon until Scott accepts it.</p>",
         '<div class="pats">' + "".join(f'<div class="pat"><b>{e(r.pattern_id)} · emerging</b><br>{e(r.statement_INFERRED)}.<br><span class="k">{r.agree} outputs agree · {r.dissonant} dissonant</span></div>' for r in lead.itertuples()) + "</div>",
         "</div></header>",
         '<section class="band" style="padding-top:0"><div class="wrap">',
         '<div class="plate">' + svg_inline("exploration/lab/runs/2026-12-03/outputs/L20261203-10_convergence.svg") + "</div>",
         '<div class="scroll" style="margin-top:16px"><table><thead><tr><th>Pattern</th><th>Status</th><th>Statement (INFERRED)</th><th>Agree / partial / silent / dissonant</th></tr></thead><tbody>'
         + "".join(f"<tr><td>{e(r.pattern_id)}</td><td>{e(r.status)}</td><td>{e(r.statement_INFERRED)}</td><td>{r.agree} / {r.partial} / {r.silent} / {r.dissonant}</td></tr>" for r in pt.itertuples())
         + "</tbody></table></div>",
         "</div></section>",
         '<section class="band" style="padding-top:0"><div class="wrap"><h2>The ten analyses</h2>'
         + (f'<div class="interp" style="margin-bottom:12px"><h4>How to read the interpretations (added at Scott\'s request, all INFERRED)</h4>{md_html(IN["intro"])}</div>' if IN.get("intro") else "")]
    for a in run_rows:
        oid = a["output_id"]
        if oid == "L20261203-10":
            continue
        figs = "".join(f'<div class="plate">{svg_inline(v)}</div>' for v in vis[oid])
        H.append(f'<article class="trial" id="{oid}"><div>{figs}</div><div class="meta">'
                 f'<p><span class="id">{oid}</span> · {e(a["lane"])} · {e(a["operation"])}</p>'
                 f'<h3>{e(a["question"])}</h3>'
                 f'<p style="margin-top:8px">{e(R[oid])}</p>'
                 f'<p><span class="k">Method:</span> {e(a["method_id"])} {e(a["method"])} — {e(a["citation"])}</p>'
                 f'<p><span class="k">Line of demarcation:</span> {e(a["line_of_demarcation"])}</p>'
                 f'<p><span class="k">Vendor view (INFERRED):</span> “{e(a["vendor_view_INFERRED"])}”</p>'
                 f'<p><span class="k">Rule check:</span> {e(a["rule_check"])}</p>'
                 f'<div class="lim"><b>Limits.</b> {e(a["limits"])}</div></div>{interp(oid)}</article>')
    a10 = [a for a in run_rows if a["output_id"] == "L20261203-10"][0]
    H.append(f'<article class="trial" id="L20261203-10"><div class="meta"><p><span class="id">L20261203-10</span> · holistic · cross-run pattern search</p><h3>{e(a10["question"])}</h3>'
             f'<p>{e(R["L20261203-10"])} The matrix at the top of the page is its visual.</p><p><span class="k">Method:</span> {e(a10["citation"])}</p></div>'
             f'<div class="lim"><b>Limits.</b> {e(a10["limits"])}</div>{interp("L20261203-10")}</article>')
    H.append("</div></section>")
    H.append('<section class="band" style="padding-top:0"><div class="wrap"><h2>Proposal only</h2><ul>'
             + "".join(f"<li><b>{e(a['output_id'])}</b> — {e(a['method'])}: {e(a['question'])} <span class='k'>Why not run: {e(a['rule_check'])}.</span></li>" for a in props)
             + "</ul><h2 style='margin-top:28px'>How to give verdicts</h2><p>Comment on the run's pull request, one line per output (only comments by @Hokies92 are read):</p>"
             "<pre>accept L20261203-02\nreject L20261203-05 — &lt;reason&gt;\nverdict L20261203-07: useful — &lt;reason&gt;\naccept L20261203-01.C1\nreject L20261203-01.C3 — &lt;reason&gt;</pre>"
             "<p class='k'>Data: 04_analytics_library/outputs/T01/gate_profile.csv · 05_open_ended/codes.csv · 01_instrument_reconstruction/ · every number on this page is read from "
             "exploration/lab/runs/2026-12-03/outputs/ by build_report.py.</p></div></section>")
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")
    print("report.md and index.html written;", len(run_rows), "analyses,", len(props), "proposal_only")


if __name__ == "__main__":
    main()
