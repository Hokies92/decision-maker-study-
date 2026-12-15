#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-14/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-13 run (commit d3171f1).
Usage: python3 -I exploration/lab/runs/2026-12-14/scripts/build_report.py  (after write_analyses.py and L01–L10)
"""
import base64
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import pandas as pd  # noqa: E402

RUN = lc.RUNDIR
DATE = lc.RUN
A = pd.read_csv(RUN / "analyses.csv", keep_default_na=False)
P = pd.read_csv(lc.ROOT / "exploration/lab/patterns.csv", keep_default_na=False)
MC = pd.read_csv(lc.ROOT / "exploration/lab/method_candidates.csv", keep_default_na=False)
URL = (RUN / "artifact_url.txt").read_text().strip() if (RUN / "artifact_url.txt").exists() else ""


def S(oid):
    s = pd.read_csv(lc.OUT / f"{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def o(oid, name):
    return pd.read_csv(lc.OUT / f"{oid}_{name}.csv", keep_default_na=False)


def pc(x, d=0):
    return f"{float(x) * 100:.{d}f}%"


def pcs(lst):
    """'Q19_6 0.392; Q19_2 0.367' -> 'Q19_6 39%; Q19_2 37%' (formatting only; values from the summary file)."""
    return "; ".join(f"{k} {pc(v)}" for k, v in (x.strip().rsplit(" ", 1) for x in lst.split(";")))


def after(note, key):
    return note.split(key, 1)[1].strip() if key in note else note


# ---------------------------------------------------------------- results (numbers from files) and readings (INFERRED)
def r01():
    s = S("L20261214-01")
    res = (f"Of the {s['authorizers'][0]} decision-makers who authorize purchases, by level: {s['authorizers_by_level'][0]}; C-level share {s['authorizers_c_level_share'][0]} "
           f"({s['authorizers_c_level_share'][1]}). Share in each stage by level — budgets: {s['budgets_by_level'][0]}; requirements: {s['requirements_by_level'][0]}; "
           f"choosing vendors: {s['choosing_by_level'][0]}; authorizing: {s['authorizing_by_level'][0]}; RFP: {s['rfp_by_level'][0]}. Credible pairs (P >= 0.975 or <= 0.025): "
           f"{s['credible_pairs'][0]} of {s['pairs'][0]} ({s['credible_pairs_combined'][0]} {s['credible_pairs_combined'][1]}). {s['c_vs_director_authorizing'][0]}; "
           f"{s['director_vs_manager_authorizing'][0]}; {s['c_vs_director_choosing'][0]}.")
    inf = ("Seen from the decision-maker's side, the 'economic buyer' is not a person at the top. Choosing vendors and defining requirements are shared about "
           "evenly from manager to C-level; authorizing purchases is about as common for directors and vice presidents as for C-level decision-makers, and "
           "drops only at manager. Budgets and the RFP are what gather toward the top. Among these 319, four in five of those who authorize purchases are "
           "below C-level, and directors alone are about half of all who authorize. A vendor that goes only to the top meets one in five of the people who sign (new candidate PT42). The "
           "composition reflects this sample's level mix, not the market's.")
    return res, inf


def r02():
    s = S("L20261214-02")
    res = (f"{s['pairs'][0]} pairs across {s['groups'][0]} groups. Q11_3 × Q8_5 (business issues): Spearman {s['issues'][0]} ({s['issues'][1]}). Q11_5 × Q8_4 (role): "
           f"{s['role'][0]} ({s['role'][1]}). Both negative: {s['both_negative'][0]}; one-sided p below 0.05: {s['one_sided_below_05'][0]} {s['one_sided_below_05'][1]}.")
    inf = ("PT35 does not carry from 'sets a vendor apart' to 'makes a meeting valuable'. Both correlations lean the predicted way, but neither is "
           "distinguishable from relabelling groups within their dimension. Where understanding the customer is common, it may stop being a differentiator "
           "(2026-12-12, -13) without stopping being what makes a meeting worth the time. Table stakes still count; they just stop separating vendors. "
           "That reading is about groups, not people.")
    return res, inf


def r03():
    s = S("L20261214-03")
    res = (f"Vice presidents (combined): {s['vp_all'][0]}; {s['vp_all'][1]}. Smallest valid merger {s['vp_valid_merged_p'][0]} ({s['vp_valid_merged_p'][1]}). "
           f"By partner: {s['vp_by_partner'][0]}. By gate: {s['vp_by_gate'][0]}. Business vice presidents: {s['bus_vp_all'][0]}; {s['bus_vp_all'][1]}. Control — "
           f"each level as focal: {s['control_levels'][0]}. IT: {s['control_it'][0]}. Lowest single items: {s['vp_lowest_item_p'][0]}.")
    inf = ("The vice presidents' lean is real in direction (they lean worse in nearly every comparison) but thin as evidence once nothing is assumed about how "
           "a person's answers hang together: the averaging mergers do not reach 0.05, and the one that does (Bonferroni) rests on the single smallest item p — material "
           "'written for people like me' or 'what I was looking for' (Q12_6, Q12_7) — and does not survive the cost of having picked it. The control changes "
           "the reading: IT directors lean worse at least as strongly, combined directors also pass the smallest merger, and the C-level leans worse in few "
           "comparisons at all. The clearer shape is a top that "
           "reports the better experience (new candidate PT43) rather than a vice-president trough (PT39 meets a limit). Whether this is experience or answer "
           "style is unknown (R04).")
    return res, inf


def r04():
    s = S("L20261214-04")
    res = (f"All 319, received from salespeople: {s['all_319_received'][0]} — credibly modal in {s['all_319_received_credibly_modal'][0]} {s['all_319_received_credibly_modal'][1]}. "
           f"Done by decision-makers: {s['all_319_done'][0]} — credibly modal in {s['all_319_done_credibly_modal'][0]} {s['all_319_done_credibly_modal'][1]}. Groups: received "
           f"{s['groups_received'][0]}; done {s['groups_done'][0]}. 'Frequently' more likely than not the largest answer: {s['frequently_modal_all_319'][0]}. Modal in no group: "
           f"{s['items_modal_in_no_group'][0]}.")
    inf = ("PT12 now has a tested cell. What decision-makers receive about themselves — preparation on their business, role, issues and questions, relevant "
           "examples, a valuable meeting — is credibly 'Occasionally' as a whole answer, across most kinds of decision-maker. The one thing salespeople "
           "'Frequently' arrive with is knowledge of their own company and products (Q8_1), modal 'Frequently' in every group. The mirror on the decision-maker's "
           "own side is not uniform: they 'Frequently' respond to phone and email, but take follow-on meetings, act on referrals and choose the vendor who "
           "turned a vision into a path 'Occasionally'. The vendor's 'we do that' is the customer's 'sometimes'.")
    return res, inf


def r05():
    s = S("L20261214-05")
    res = (f"Bases: {s['bases'][0]}. Team (Q22 vs Q23) — satisfiers: {s['team_satisfiers'][1]}; dissatisfiers: {s['team_dissatisfiers'][1]}. Person (Q24 vs Q25) — "
           f"satisfiers: {s['person_satisfiers'][1]}; dissatisfiers: {s['person_dissatisfiers'][1]}. Same class in {s['same_class'][0]} {s['same_class'][1]}; moved: "
           f"{s['moved'][0]}. Opposite class: {s['opposite_class'][0]}.")
    inf = ("Two things hold for team and person alike: putting the customer's needs before the sale is what loses, and solving the problem is what wins. "
           "Beyond that the sales team is won by what it brings — insight and ideas, product quality and product knowledge, partnership — while the person "
           "is won by staying (continuity and a long relationship) and by bringing the vendor's organisation to the customer, a behaviour the lexicon "
           "records as having no customer-side word (L27, new candidate PT44). Lack of competence and of respect lose the person; respect, not competence, loses the team. Nothing that wins on one "
           "side loses on the other: different behaviours, not one scale.")
    return res, inf


def r06():
    s = S("L20261214-06")
    res = (f"{s['questions'][0]} questions ({s['questions'][1]}), {s['pairs'][0]} pairs. Median ARI {s['median_ari_k3'][0]} ({s['median_ari_k3'][1]}). Beyond the null at "
           f"p < 0.05: {s['p_below_05_k3'][0]} {s['p_below_05_k3'][1]}; after BH {s['concordant_bh_k3'][0]} (k = 4: {s['concordant_bh_k4'][0]}). By gate distance: "
           f"{s['by_gate_distance'][0]}. Target (S5): {s['target_s5_pairs'][0]} ({s['target_s5_pairs'][1]}). Most concordant: {s['most_concordant'][0]}.")
    inf = ("Seen as types rather than maps, the groups keep their company along the gates — but locally. Questions at Access, Agree and Vision sort the "
           "kinds of decision-maker into much the same types (the material question, Q12, sits at the centre), and the match fades the further apart two "
           "questions sit along the gates, to nothing between the ends. The decisions decision-makers take part in (Target) sort them into types that match "
           "no later question: who they are on a vendor's targeting list does not tell which experience they will report (new candidate PT45). Robustness "
           "for PT30; for PT34, the answers do follow the gate order, loosely.")
    return res, inf


def r07():
    s = S("L20261214-07")
    res = (f"Answers: {s['answers'][0]}; attribution: {s['attribution_mix'][0]}. {s['ties_tested'][0]} ties tested; p < 0.05: {s['ties_p_below_05'][0]} ({s['ties_p_below_05'][1]}); "
           f"after BH {s['ties_holding_bh'][0]}: {s['ties_holding_bh'][1]}. Worst, p < 0.05: {s['worst_ties'][0]}. Behaviours that change side best → worst: "
           f"{s['side_flips'][0]} ({s['side_flips'][1]}). Best vs worst side, Spearman across {s['behaviours_both_frames'][0]} behaviours: {s['side_correlation'][0]}.")
    inf = ("Credit and blame are pinned on different shoulders. In the best accounts the salesperson is credited with being empowered to decide, with bringing "
           "the vendor's organisation and with continuity; the organisation is credited with price, product, insight and partnership. In the worst, the "
           "salesperson is more often blamed for not knowing the business, being unprepared and putting the sale first — the last two credited mostly to "
           "the organisation when they go well — while the organisation is blamed for price, flexibility, ease and broken promises. Which side a behaviour lands on "
           "in the best says little about where it lands in the worst (new candidate PT46).")
    return res, inf


def r08():
    s = S("L20261214-08")
    res = (f"{s['concepts'][0]} concepts; {s['outputs'][0]} outputs ({s['outputs'][1]}); {s['ties'][0]} ties. Spearman, lab vs written attention: {s['spearman_written_vs_lab'][0]} "
           f"({s['spearman_written_vs_lab'][1]}). Most examined: {s['top_lab_attention'][0]}. Most written: {s['top_written_attention'][0]}. Written about, rarely "
           f"examined: {s['written_not_examined'][1]}. Examined, not written about: {s['examined_not_written'][1]}. Never examined before today: {s['never_examined_before_today'][1]}.")
    inf = ("The lab has its own observer problem. Its most-examined vendor concept is 'who the right people are' (persona, target account) — something "
           "decision-makers never write about — while what they write about most (what makes a vendor worth it; who carries the relationship) has been put to "
           "them by a handful of outputs. Concepts decision-makers raise unprompted — being helped, the salesperson working their own company on the "
           "customer's behalf, risk — were barely or never examined (the second first today). Written attention partly follows what the open questions asked (Q21 asks "
           "what differentiates; Q24–Q25 ask about the primary contact), so this is a reading about where to look, not about value (new candidate PT47).")
    return res, inf


def r09():
    s = S("L20261214-09")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No status changes among existing patterns by the fixed rule; six new candidates. PT12 ('occasionally') gains its first tested cell, so only PT15 "
           "remains emerging on direction alone. Five patterns meet a limit: PT35 stops at the differentiator, PT39 is not particular to vice presidents, PT12 "
           "has two items where 'Frequently' rules (own products; phone and email), PT25's split does not cover putting the sale first, and PT34's 'not by "
           "gate' is softened by types that fade with gate distance.")
    return res, inf


def r10():
    s = S("L20261214-10")
    res = (f"{s['objects'][0]} patterns × {s['attributes'][0]} vantage attributes; {s['concepts'][0]} formal concepts. Patterns resting only on written answers: "
           f"{s['patterns_written_only'][0]}; on both written and structured: {s['patterns_structured_and_written'][0]}. Attribute pairs no pattern holds: {s['unseen_pairs'][0]}. "
           f"Line × gate never seen: {s['unseen_line_gate_pairs'][1]}. Operation × gate never seen: {s['unseen_operation_gate_pairs'][1]}.")
    inf = ("Seven runs after the first lattice the lab's evidence is thick along cohort lines at Agree and Vision and blind in predictable places: no reading yet "
           "compares best with worst at Target, Baseline, Access or Agree, or the abstract with the remembered at any structured gate (those lines live in the written answers), nothing values "
           "against receives at Target or in the written answers, and the Target gate entered the evidence only today. The two halves of the evidence still do "
           "not meet: no pattern rests on both structured and written cells (by rule, written beside structured is colour).")
    return res, inf


RESULTS = {f"L20261214-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}

def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -13 runs (PR #67–#77) are not merged, so the shared files are carried forward from the 2026-12-13 branch (`d3171f1`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#77 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-13: PT35 on another question (here Q11 against Q8, CM04 — the only two engine pairs); PT39 by a test that pools items without assuming their correlation (here new LM18); PT37 (Q15_2 against Q18) is not expressible — the engine holds no CM04 combination with Q15 (proposal P20261214-01). The PT40 lead (keyness against the lexicon by frame) was not taken: L20261204-07 already read the lexicon by frame. New vantages: the Target gate, never read by the lab (S5, BY02); 'Occasionally' as a whole answer (BY01, Dirichlet) for PT12's first tested cell; team against person (MK02 rotated); whom credit and blame are pinned on (NS03 across two coding layers); types rather than maps along the gates (new LM19); the lab's own attention against decision-makers' (LM09 inverted); and the vantage lattice redrawn (LM08).",
    "- **Changes made after seeing results (stated, exploratory).** Visual layout only: axis labels, legends and footers moved on L20261214-03, -04, -05, -07 and -08 after the first renders were checked; the log axis of -03 and the symlog axis of -08 were replaced by fixed ticks and a square-root scale because the first render printed raw tick code. L20261214-08: today's own vendor view for -08 was made not to cite a lexicon concept so that the analysis does not count itself. No result, threshold or item set was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; fields from `06_visualization/inventory/data_register.csv`; written codes from `05_open_ended/codes.csv` and `coding_frame.csv`; the vendor concepts from `01_instrument_reconstruction/asymmetry_lexicon.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT42 (signing authority below the top): read authority beside the purchase limit (Q20) by level — IS04 or BY02 on Q20_PurchaseLimit within level — and S6 (business decision-makers' part in IT decisions) by business level, so the reading does not rest on S5 alone.",
    "PT43 (the top reports the better experience): the same merger at Access (Q3–Q7) and Baseline (Q1, Q2) — is the C-level advantage a property of the meeting onward, or of every gate?",
    "PT45 (who they are does not sort them like what they experience): LM19 with the other Target items (S2, S3, S7, S10, S11, which have CM02 entries) — does any Target question sort the groups like Access to Vision does?",
    "PT44 / PT46 (the person brings the organisation; blame lands on the salesperson): the gate codes of the same answers — do the person's credited behaviours sit at Vision and Case (after the sale) and the blamed ones at Agree (the meeting)?",
    "Unseen vantages (L20261214-10): valued vs received at Target, and best vs worst at any structured gate — the second exists only where a structured question asks for best and worst, which none does; a proposal for Scott, not a lab task.",
    "PT02, PT15 and PT23 (carried): still awaiting `accept` or `reject — <reason>`.",
]

RULE_PROPOSALS = [
    "**Merging without a dependence assumption (for Scott).** L20261214-03 shows that a count of signs across correlated items (PT39) reads stronger than the evidence allows once dependence is not assumed. Proposal: any lab statement that pools several items from the same people must use a merger valid under arbitrary dependence (LM18) or say 'direction only'.",
    "**Self-comparison control (for Scott).** L20261214-03 ran every level as the focal group and found the VP reading not particular. Proposal: a reading about one group ('X answers lower') needs the same statistic for every group of its dimension beside it.",
    "**Lexicon citation (for Scott).** L20261214-08 counts the lab's attention from vendor views; about four in ten outputs cite no concept (outputs/L20261214-08_summary.csv). Proposal: every output's vendor view cites at least one lexicon concept or says 'none' — so the lab's attention can be audited against decision-makers'.",
    "**Engine gaps (carried, one added).** No CM04 or QL04 combination with any Q15 item (PT37 lead, today); QL04 has no Q14 entry; IS05 and CM01 have no written-code entries; IS03 has no Q20 entry. Proposal: add these through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**Ecological bounds (for Scott; proposal P20261214-02).** Fréchet–Hoeffding bounds would show how little a group-level correlation (PT35) says about people, but the lower bound adds two questions' shares, which R01 forbids. A rule decision: allow bounds (not point values) across two questions answered by the same group?",
    "**New method candidates (for Scott).** LM18 (merging p-values under arbitrary dependence) and LM19 (adjusted Rand index between partitions, restricted permutation null) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted. LM04, LM08 and LM09 were used again unchanged.",
    "**Carried from earlier runs.** Subsample null when a group is set against a whole that contains it (2026-12-13); draws sized so BH is reachable (2026-12-13); an emerging pattern needing two methods or two question pairs (PT35, 2026-12-13); an emerging pattern needing at least one tested cell (2026-12-06; now only PT15 is emerging on direction alone).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twelfth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
    if URL:
        L += [f"**Published page (private until shared):** {URL}", ""]
    L += ["## Reading taken (unattended run)", ""] + READING + ["",
          "## Analyses", "", "| Output | Lane | Method | Operation | Line of demarcation | Result |", "|---|---|---|---|---|---|"]
    for r in runs.itertuples():
        res, _ = RESULTS[r.output_id]()
        L.append(f"| {r.output_id} | {r.lane} | {r.method_id} {r.method} | {r.operation} | {r.line_of_demarcation} | {lc.short(res, 220)} |")
    L.append("")
    for r in runs.itertuples():
        res, inf = RESULTS[r.output_id]()
        L += [f"### {r.output_id} — {r.method}", "", f"**Question.** {r.question}", "",
              f"- **Method and citation:** {r.method_id} {r.method}. {r.citation}",
              f"- **Combination and rule check:** `{r.combo_id}` — {r.rule_check}",
              f"- **Data:** script `{r.script}`; outputs " + ", ".join(f"`{p.strip()}`" for p in r.outputs.split(";")),
              f"- **Operation:** {r.operation} · **Line of demarcation:** {r.line_of_demarcation} · **Gate:** {r.gate}",
              f"- **Scope:** {r.scope}", f"- **Items compared:** {r.items_compared}", f"- **Vantage point:** {r.vantage_point}", f"- **Scale:** {r.scale}",
              f"- **Stakes for the customer:** {r.stakes_for_customer}", f"- **Vendor view (INFERRED):** {r.vendor_view_INFERRED}", "",
              f"**Result.** {res}", "", f"**Reading (INFERRED).** {inf}", "",
              "**Visual:** " + ", ".join(f"`{p}`" for p in svgs(r)), "", f"**Limits.** {r.limits}", ""]
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261214-09_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261214-09_meta_matrix.csv", keep_default_na=False)
    for p in P.itertuples():
        rob = "; ".join(sorted(set(M[(M.pattern_id == p.pattern_id) & (M.run == DATE) & (M.role == "ROBUSTNESS")].output_id))) or "—"
        L.append(f"| {p.pattern_id} | {p.status} ({p.status_previous}) | {p.tested_INFERRED} | {p.statement_INFERRED} | {p.output_ids_supporting or '—'} | {rob} | "
                 f"{p.output_ids_contrasting or '—'} | {p.status_reason} |")
    L += ["", "## Rule-change proposals (nothing changes until Scott merges a fix/ branch)", ""] + [f"- {x}" for x in RULE_PROPOSALS]
    L += ["", "## Where to look next", ""] + [f"- {x}" for x in NEXT]
    L += ["", "## Proposal only", ""]
    for r in A[A.status == "proposal_only"].itertuples():
        L.append(f"- **{r.output_id}** — {r.method} ({r.method_id}; {r.citation}). {r.question} Why not run: {r.rule_check}. {r.limits}")
    L += ["", "## New method candidates (for Scott)", ""]
    for m in MC.itertuples():
        L.append(f"- **{m.method_id}** {m.method} — {m.citation}. Status: {m.status}.")
    L += ["", "## How to accept or reject", "",
          "Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):", "", "```",
          f"accept {runs.iloc[0].output_id}", f"reject {runs.iloc[1].output_id} — <reason>", f"verdict {runs.iloc[2].output_id}: useful|misleading|wrong|duplicate — <reason>", "```", "",
          "Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id "
          "(`accept PT29`, `reject PT30 — <reason>`).", ""]
    (RUN / "report.md").write_text("\n".join(L), encoding="utf-8")


# ---------------------------------------------------------------- index.html
def svg_uri(path):
    t = (lc.ROOT / path).read_text(encoding="utf-8")
    t = t.replace("font-family: 'DejaVu Sans'", "font-family: 'DejaVu Sans', Verdana, 'Bitstream Vera Sans', Arial, sans-serif")
    return "data:image/svg+xml;base64," + base64.b64encode(t.encode("utf-8")).decode("ascii")


def e(x):
    return html.escape(str(x), quote=True)


CSS = """/* VOICE work: a lab notebook for one reader who checks every number
   IDEA a printed research plate: finding, figure, frame, limits
   PICTURE each analysis's own figure, full column width, on a white plate
   COLOUR white ground, black ink, mint field for the headline, one blue for links
   TYPE Space Grotesk 700 + Inter
   LAYOUT title band with the patterns tally; then one plate per analysis; phone: single column */
:root{color-scheme:light;--bg:#ffffff;--ink:#111111;--mute:#555555;--rule:#dedede;--mint:#b8f5d0;--mintink:#0b2a1a;--plate:#ffffff;--link:#0b57d0;--pre:#f3f3f3}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--bg:#0d0f10;--ink:#ececec;--mute:#a9a9a9;--rule:#2c2f31;--mint:#123d2a;--mintink:#c9f7dc;--link:#8ab4f8;--pre:#1a1d1f}}
:root[data-theme=dark]{color-scheme:dark;--bg:#0d0f10;--ink:#ececec;--mute:#a9a9a9;--rule:#2c2f31;--mint:#123d2a;--mintink:#c9f7dc;--link:#8ab4f8;--pre:#1a1d1f}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
a{color:var(--link)}
h1,h2,h3{font-family:'Space Grotesk',Inter,sans-serif;letter-spacing:-.02em;line-height:1.1;margin:0 0 .4em}
h1{font-size:clamp(30px,4.4vw,48px)}
h2{font-size:clamp(22px,2.6vw,30px);margin-top:1.2em}
h3{font-size:20px}
.band{padding-block:clamp(24px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1160px;margin:0 auto}
.head{background:var(--mint);color:var(--mintink)}
.head p{max-width:70ch;margin:.4em 0}
.tally{display:grid;grid-template-columns:repeat(auto-fit,minmax(9em,1fr));gap:12px;margin-top:20px}
.tally div{border-top:2px solid currentColor;padding-top:6px}
.tally b{display:block;font:700 clamp(28px,3.4vw,40px)/1 'Space Grotesk',sans-serif}
.pat{display:grid;grid-template-columns:5.5em 11em minmax(0,1fr);gap:4px 14px;padding:10px 0;border-bottom:1px solid var(--rule)}
.pat .s{font-weight:700}
.toc{display:grid;grid-template-columns:repeat(auto-fit,minmax(16em,1fr));gap:8px 18px;margin:12px 0;padding:0;list-style:none;font-size:15px}
.plate{border-top:2px solid var(--ink);padding-top:18px;margin-top:40px}
.plate figure{margin:14px 0;background:var(--plate);border:1px solid var(--rule);padding:10px;border-radius:4px;overflow-x:auto}
.plate img{display:block;width:100%;height:auto;min-width:560px}
.res{font-size:17px}
.inf{color:var(--mute)}
.frame{display:grid;grid-template-columns:12em minmax(0,1fr);gap:4px 16px;font-size:14px;margin:10px 0;padding:10px 0;border-block:1px solid var(--rule)}
.frame dt{color:var(--mute)}
.frame dd{margin:0;overflow-wrap:anywhere}
.lim{font-size:14px;border-left:3px solid var(--rule);padding-left:10px}
code{font-size:13px;overflow-wrap:anywhere}
pre{overflow-x:auto;background:var(--pre);padding:12px;font-size:13px}
ul{padding-left:1.2em}
@media(max-width:600px){.pat{grid-template-columns:5em minmax(0,1fr)}.pat .st{grid-column:2}.pat .t{grid-column:1/-1}.frame{grid-template-columns:minmax(0,1fr)}.frame dt{margin-top:6px}}"""


def page():
    runs = A[A.status == "run"]
    s9 = S("L20261214-09")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today starts where the lab had never looked — who in the "
          "decision-maker's company sets budgets, chooses vendors and authorizes purchases — then turns 'what is common stops setting a vendor apart' from the "
          "differentiator to the valuable meeting, merges the vice presidents' leans without assuming how answers hang together, reads 'Occasionally' as a whole "
          "answer, and asks whether the same behaviour wins the sales team and the person. Five holistic views: whether every question sorts the kinds of "
          "decision-maker into the same types, whom credit and blame are pinned on, whether the lab looks where decision-makers write, the pattern matrix, and "
          "the lattice of vantages. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a "
          "committed script; readings marked INFERRED are interpretation.</p>",
          '<div class="tally">', f"<div><b>{len(runs)}</b>analyses run</div>", f"<div><b>{s9['emerging'][0]}</b>patterns emerging</div>",
          f"<div><b>{s9['candidate'][0]}</b>candidates</div>", f"<div><b>{s9['emerging_direction_only'][0]}</b>emerging on direction only</div>",
          f"<div><b>{len(A[A.status == 'proposal_only'])}</b>proposals not run</div>", "</div></div></header>"]
    H += ['<main class="band"><div class="wrap">', "<h2>Today's analyses</h2>", '<ul class="toc">']
    H += [f'<li><a href="#{e(r.output_id.lower())}">{e(r.output_id[-2:])} · {e(r.method)}</a> <span class="inf">({e(r.lane)})</span></li>' for r in runs.itertuples()]
    H += ["</ul>", "<h2>Patterns that recur from another vantage point</h2>",
          "<p>Emerging means supported by outputs from at least two vantage points or lines, on at least two different questions. A new view of answers already "
          "behind a pattern counts as robustness, not support. Written answers beside the survey are colour and never count. 'Direction only' means no cell behind "
          "the pattern rests on a corrected test or a worst-case bound.</p>"]
    for p in P.itertuples():
        was = "" if p.status == p.status_previous else f" (was {p.status_previous})"
        tst = "" if p.status == "withdrawn" else (" · tested" if p.tested_INFERRED == "yes" else " · direction only")
        H.append(f'<div class="pat"><span class="s">{e(p.pattern_id)}</span><span class="st">{e(p.status)}{e(was)}{e(tst)}</span><span class="t">{e(p.statement_INFERRED)} '
                 f'<span class="inf">— supporting: {e(p.output_ids_supporting or "none")}{"; limits: " + e(p.output_ids_contrasting) if p.output_ids_contrasting else ""}</span></span></div>')
    for r in runs.itertuples():
        res, inf = RESULTS[r.output_id]()
        H += [f'<section class="plate" id="{e(r.output_id.lower())}">', f"<h3>{e(r.output_id)} · {e(r.question)}</h3>", f'<p class="res">{e(res)}</p>',
              f'<p class="inf"><b>Reading (INFERRED).</b> {e(inf)}</p>']
        for sv in svgs(r):
            H.append(f'<figure><img src="{svg_uri(sv)}" alt="{e(r.output_id)}: {e(r.method)} — {e(lc.short(r.question, 120))}" loading="lazy"></figure>')
        H += ['<dl class="frame">', f"<dt>Method</dt><dd>{e(r.method_id)} {e(r.method)} — {e(r.citation)}</dd>",
              f"<dt>Operation · line</dt><dd>{e(r.operation)} · {e(r.line_of_demarcation)} · gate {e(r.gate)}</dd>",
              f"<dt>Scope</dt><dd>{e(r.scope)}</dd>", f"<dt>Items compared</dt><dd>{e(r.items_compared)}</dd>", f"<dt>Vantage point</dt><dd>{e(r.vantage_point)}</dd>",
              f"<dt>Scale</dt><dd>{e(r.scale)}</dd>", f"<dt>Stakes for the customer</dt><dd>{e(r.stakes_for_customer)}</dd>",
              f"<dt>Vendor view (INFERRED)</dt><dd>{e(r.vendor_view_INFERRED)}</dd>", f"<dt>Rule check</dt><dd>{e(r.rule_check)}</dd>",
              f"<dt>Data</dt><dd><code>{e(r.script)}</code></dd>", "</dl>", f'<p class="lim"><b>Limits.</b> {e(r.limits)}</p>', "</section>"]
    H += ["<h2>Rule-change proposals</h2>", "<ul>"] + [f"<li>{e(x.replace('**', ''))}</li>" for x in RULE_PROPOSALS] + ["</ul>"]
    H += ["<h2>Where to look next</h2>", "<ul>"] + [f"<li>{e(x)}</li>" for x in NEXT] + ["</ul>"]
    H += ["<h2>Proposals not run</h2>", "<ul>"] + [f"<li><b>{e(r.output_id)}</b> {e(r.method)}: {e(r.question)} <span class='inf'>Why not: {e(r.rule_check)}.</span></li>"
                                                     for r in A[A.status == "proposal_only"].itertuples()] + ["</ul>"]
    H += ["<h2>How to accept or reject</h2>", "<p>Comment on the run's pull request, one line per output or pattern. Only comments from Scott's account are read.</p>",
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT42</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
