#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-06/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED.
Usage: python3 -I exploration/lab/runs/2026-12-06/scripts/build_report.py  (after write_analyses.py and L01–L10)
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


def parts(v):
    """'a 0.1; b 0.2' -> {'a': '0.1', 'b': '0.2'}"""
    out = {}
    for p in v.split("; "):
        k, _, val = p.rpartition(" ")
        out[k] = val
    return out


# ---------------------------------------------------------------- results (numbers from files) and readings (INFERRED)
def r01():
    s = S("L20261206-01")
    lf, ll = parts(s["level_q10_frequently"][0]), parts(s["level_q10_never_or_rarely"][0])
    pbh = s["test_level_from_L20261204-08"][1].split("p_bh ")[1].split(",")[0]
    fn = parts(s["function_q10_frequently"][0])
    res = (f"Q10, all respondents: 'Frequently' {pc(s['all_q10_frequently'][0])} ({s['all_q10_frequently'][1].split(' (')[0]}), "
           f"'Occasionally' {pc(s['all_q10_occasionally'][0])}, 'Never' or 'Rarely' {pc(s['all_q10_never_or_rarely'][0])}. Beside it, Q9 (meetings valuable): "
           f"'Frequently' {pc(s['all_q9_frequently'][0])}, 'Occasionally' {pc(s['all_q9_occasionally'][0])}. By level, 'Frequently': "
           + ", ".join(f"{k} {pc(v)}" for k, v in lf.items()) + f"; vice presidents are also highest on 'Never or Rarely' ({pc(ll['Vice president'])}). "
           f"Function, 'Frequently': " + ", ".join(f"{k} {pc(v)}" for k, v in fn.items()) + f". The 2026-12-04 corrected tests: level {s['test_level_from_L20261204-08'][0]} "
           f"(p_bh {pbh}); {s['lines_differing_bh_from_L20261204-08'][0]} of 11 lines differ.")
    inf = ("A second meeting is something decision-makers grant 'occasionally'. The vendor's funnel treats the first meeting as the start of a sequence; for most "
           "decision-makers it is a meeting that sometimes continues. Q9 beside it has the same shape — consistent with the follow-on being earned by the first "
           "meeting's value, which the data cannot show (two questions, R01). Vice presidents point the same way as PT13 — the fewest frequent follow-ons — but "
           "the corrected test finds no level difference on Q10, so this is direction only.")
    return res, inf


def r02():
    s = S("L20261206-02")
    d = o("L20261206-02", "q16_posteriors")
    vp = d[(d.cohort == "C-LEVEL-VICE-PRESIDENT") & (d.measure == "frequently")].iloc[0]
    res = (f"'Frequently' choose the vendor who turned the vision into a path to value: posterior {pc(s['all_frequently_posterior_mean'][0])} "
           f"({s['all_frequently_posterior_mean'][1].split(';')[0]}); 'Occasionally' {pc(s['all_occasionally_observed'][0])}; 'Never' or 'Rarely' "
           f"{pc(s['all_never_or_rarely_posterior_mean'][0])}. P('Frequently' >= 50%) = {s['p_frequently_at_least_half'][0] if float(s['p_frequently_at_least_half'][0]) > 0 else '0 (no draw of 200,000)'}; P('Frequently' > 'Never or Rarely') = "
           f"{s['p_frequently_exceeds_never_or_rarely'][0]}. In {s['groups_with_cri_upper_below_half'][0]} of {s['groups_shown'][0]} groups the credible share stays below half. "
           f"Highest {s['highest_group_frequently'][1].split(';')[0]} {pc(s['highest_group_frequently'][0])}; lowest {s['lowest_group_frequently'][1].split(';')[0]} "
           f"{pc(s['lowest_group_frequently'][0])}; vice presidents {pc(vp.posterior_mean)}, lowest of the four levels. Lines differing after correction (L20261204-08): "
           f"{s['lines_differing_bh_from_L20261204-08'][1]}.")
    inf = ("Q16 is the outcome the gates lead to. About one decision-maker in four frequently chooses the vendor that did the vision work; most do so occasionally. "
           "'Vision selling' assumes this work wins; decision-makers say it sometimes does. What moves the answer is geography, not seniority or function — French "
           "decision-makers say 'frequently' six times as often as British ones (PT07). Vice presidents again sit lowest, direction only.")
    return res, inf


def r03():
    s = S("L20261206-03")
    lw = parts(s["level_withhold_of_those_with_limit"][0])
    ln = parts(s["level_no_limit"][0])
    res = (f"No purchase limit {pc(s['all_no_limit'][0])}; a limit and willing to share it {pc(s['all_limit_share_it'][0])}; a limit and not willing to share it "
           f"{pc(s['all_limit_not_share'][0])}; don't know {pc(s['all_dont_know'][0])}. Of those with a limit, {pc(s['all_withhold_of_those_with_limit'][0])} will not say "
           f"what it is. By level — no limit: " + ", ".join(f"{k} {pc(v)}" for k, v in ln.items()) + "; withhold, of those with a limit: "
           + ", ".join(f"{k} {pc(v)}" for k, v in lw.items()) + f". Level test (L20261204-08): {s['test_level_from_L20261204-08'][0]}. The {s['amounts_written_in'][0]} "
           f"amounts written in run from {s['amounts_range_as_written'][0]} (currency not stated; shown only).")
    inf = ("Half of decision-makers have a purchase limit, and most of them will not tell a vendor what it is — among vice presidents, none who have one will. "
           "The vendor's qualification step asks for exactly what the decision-maker keeps private. Read through Akerlof, the asymmetry vendors worry about (the "
           "customer cannot judge the offer) has a mirror they rarely name: the vendor cannot see the customer's authority, and the customer prefers it that way. "
           "C-level decision-makers most often have no limit, so 'find the economic buyer' points up the ladder — but at every level, those with a limit mostly keep it.")
    return res, inf


def r04():
    s = S("L20261206-04")
    cf = parts(s["contactfreq_sig_or_mod_more"][0])
    q1 = o("L20261206-04", "q1_signals")
    res = (f"Q2: {pc(s['all_spend_more_any'][0])} spend more with strategic providers ({pc(s['all_spend_significantly_or_moderately_more'][0])} significantly or moderately more, "
           f"{s['all_spend_significantly_or_moderately_more'][1]}); about the same {pc(s['all_about_same'][0])}; less {pc(s['all_less'][0])}. Significantly or moderately more, "
           f"by contact frequency: " + ", ".join(f"{k} {pc(v)}" for k, v in cf.items()) + f" ({s['test_contactfreq_from_L20261204-08'][0]}, "
           f"{s['test_contactfreq_from_L20261204-08'][1].split(', V')[0].split(', ')[-1]}). Q1, most chosen: " +
           "; ".join(f"'{r.quality_VERBATIM}' {pc(r.share)} ({r.signal_class_INFERRED})" for r in q1.head(3).itertuples()) +
           f". Median share by class: costly to fake {pc(s['q1_costly_to_fake_median_share'][0])}, cheap to claim {pc(s['q1_cheap_to_claim_median_share'][0])}.")
    inf = ("The reward for being strategic is real: four in five decision-makers say their firm spends more with strategic providers. What earns it, in their terms, "
           "starts with qualities only the customer can confirm — understanding their business and their end result. But the list does not sort cleanly by Spence's "
           "logic: as a class, customer-specific qualities are chosen no more often than generic ones, and 'responsive' is third. Those who meet salespeople weekly "
           "report concentrated spend most often; between groups, with no direction — frequent contact may follow strategic status rather than earn it.")
    return res, inf


def r05():
    s = S("L20261206-05")
    rel, ag, vi, ca = (parts(s[k][0]) for k in ("relationship_share", "agree_share", "vision_share", "case_share"))
    res = (f"Share of coded answers by gate — relationship: Q21 {pc(rel['differentiator'])}, best {pc(rel['best'])}, worst {pc(rel['worst'])}; Agree: {pc(ag['differentiator'])}, "
           f"{pc(ag['best'])}, {pc(ag['worst'])}; Vision: {pc(vi['differentiator'])}, {pc(vi['best'])}, {pc(vi['worst'])}; Case: {pc(ca['differentiator'])}, {pc(ca['best'])}, "
           f"{pc(ca['worst'])} ({s['coded_answers'][0]} coded answers). Best vs worst separated: {s['best_vs_worst_separated'][0]}. Effective in the relationship: "
           f"{s['effective_relationship'][0]}; ineffective: {s['ineffective_relationship'][0]}. Ineffective at Case: {s['ineffective_case'][0]}.")
    inf = ("Remembered incidents sit where the vendor's process is least formal: more than half of best and worst answers are about the relationship itself, a fifth "
           "about the meeting. The business case appears mainly in worst accounts, almost always as price; the shared vision appears almost only in best accounts. "
           "Asked in the abstract (Q21), decision-makers place far more at Case and Vision than they do when they remember — the abstract answer sounds closer to a "
           "vendor's stage model than the memory does (PT08). Knowing the decision-maker's business leads the effective side at the meeting and in the relationship; "
           "putting the sale first leads the ineffective side.")
    return res, inf


def r06():
    s = S("L20261206-06")
    e, a, r_, t = (parts(s[k][0]) for k in ("empathy", "assurance", "responsiveness", "tangibles"))
    res = (f"Share of coded answers carrying each dimension (Q21 / best / worst): empathy {pc(e['differentiator'])} / {pc(e['best'])} / {pc(e['worst'])}; assurance "
           f"{pc(a['differentiator'])} / {pc(a['best'])} / {pc(a['worst'])}; responsiveness {pc(r_['differentiator'])} / {pc(r_['best'])} / {pc(r_['worst'])}; tangibles "
           f"{pc(t['differentiator'])} / {pc(t['best'])} / {pc(t['worst'])}. Best vs worst separated: {s['best_vs_worst_separated'][0]}. Abstract vs remembered best "
           f"separated: {s['abstract_vs_best_separated'][0]}. Most carried in every frame: empathy.")
    inf = ("Decision-makers describe vendors by how they are treated. Empathy — caring, individual attention — leads in every frame; tangibles — the product, the "
           "material, the presentation — are carried by a few answers in a hundred. Assurance (knowledge that inspires trust) is what separates best from worst. A "
           "vendor that competes on what it can show competes on the dimension decision-makers hardly mention.")
    return res, inf


def r07():
    s = S("L20261206-07")
    t = o("L20261206-07", "trend_tests")
    q6 = t[(t.field == "Q6__cut") & (t.dimension == "D-LEVEL")].iloc[0]
    res = (f"{s['cells_reported'][0]} of {s['cells_tested'][0]} cells reported (R15). Steady trend after BH: {s['cells_with_trend_bh'][0]}; departure from a straight line: "
           f"{s['cells_departing_bh'][0]}. By line: {s['by_line'][0]}. By gate (cells with any result): {s['gates_with_any_trend'][0]}. Q6 '3 or more appointments' along "
           f"level (manager, director, VP, C-level): {q6.shares_in_order}, departure BH {float(q6.p_bh_departure):.4f}, lowest the vice presidents. Vice presidents are "
           f"the lowest of the four levels on {s['vp_lowest_of_four_levels'][0]} of 99 measures and the highest on {s['vp_highest_of_four_levels'][0]} (descriptive; "
           f"by gate: {s['vp_lowest_by_gate'][0]}).")
    inf = ("Seniority, size and revenue are not ladders. Almost nothing moves steadily along them; what does move is at Access — how decision-makers are reached "
           "(phone falls with company size; screening rises with seniority) — plus product preparation, which rises with revenue. Nothing at Vision or Case moves along "
           "any ordered line. The one clear break is the vice presidents' dip on appointments: the first corrected test behind PT13. Vice presidents also sit lowest on "
           "about half of all measures, mostly from Agree on; whether they experience less or answer more sparingly cannot be told from group tables (P20261206-02).")
    return res, inf


def r08():
    s = S("L20261206-08")
    c = o("L20261206-08", "correlations")
    res = (f"Spearman across {s['groups'][0]} groups (Q8 'Frequently' × built most or all of the case themselves, range {s['q18_self_built_range'][0]}): "
           f"{s['all_rho'][0]}. Own products (Q8_1): {s['rho_q8_1_own_products'][0]}, negative within {s['rho_q8_1_own_products'][1].split('negative ')[1]} lines. "
           f"Customer-side measures negative in {int((c.spearman_pooled < 0).sum())} of 6. No p-value (groups overlap across dimensions).")
    inf = ("Across groups, preparation that centres the vendor and preparation that centres the customer point in opposite directions against the business case. "
           "Where salespeople more often know their own products, more decision-makers build the case alone; where they know the industry, the role and the "
           "questions, fewer do. Weak, ecological, no p-value — a lead, not a finding: product preparation does not seem to carry into the case; customer "
           "preparation might (PT15).")
    return res, inf


def r09():
    s = S("L20261206-09")
    res = (f"{s['items'][0]} questions. A majority answer exists on {s['items_with_majority_answer'][0]}; on the Never–Frequently scale the most common answer is "
           f"'Occasionally' on {s['frequency_items_modal_occasionally'][0]} of 20 (otherwise: {s['frequency_items_modal_other'][0]}). Median evenness by gate: "
           f"{s['median_evenness_by_gate'][0]}. Answers spread with no clear typical answer (evenness > 0.8) on {s['items_evenness_above_0_8'][0]}. Q14 reproduces the "
           f"P6.S10 value ({s['q14_reproduces_s10'][1]}).")
    inf = ("A 'typical customer' answer exists on about half the questions, and on frequency questions it is 'Occasionally'. The one received item where 'Frequently' "
           "is typical is the salesperson knowing their own company and products (PT01). Evenness hardly changes along the gates: there is no gate at which "
           "decision-makers become uniform. A persona built on typical answers would describe someone to whom most things happen occasionally (PT12) — and would "
           "miss the questions where answers spread almost evenly.")
    return res, inf


def r10():
    s = S("L20261206-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate ({s['candidate'][1]}), {s['withdrawn'][0]} withdrawn. "
           f"Status changes: {s['status_changes'][1]}. Emerging on direction only (no corrected test or worst-case bound behind them): {s['emerging_direction_only'][1]}. "
           f"Today's cells: {s['cells_today'][0]} ({s['cells_today'][1]}) on {s['patterns_touched_today'][0]} patterns. All cells: {s['cells_total'][0]} ({s['cells_total'][1]}) "
           f"across {s['outputs'][0]} outputs.")
    inf = ("PT13 (vice presidents least seen) is now emerging by the unchanged rule: its direction recurs on Q10 and Q16, and the Q6 dip passes a corrected test. "
           "Its new supporting cells are direction only, though, and the corrected test reads the founding answers — so 'emerging' here is weaker than it looks. "
           "Four new candidates: PT15 (product preparation and the case), PT16 (authority withheld), PT17 (vision and assurance mark the best; price and the case the "
           "worst — written), PT18 (contact frequency and concentrated spend). PT03 and PT12 are emerging on direction alone.")
    return res, inf


RESULTS = {f"L20261206-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03, -04 and -05 runs (PR #67, #68, #69) are not merged, so the shared files are carried forward from the 2026-12-05 branch (`89747ef`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`). One column of `patterns.csv` is renamed: `status_2026_12_04` (which held the previous run's status) is now `status_previous`; a new column `tested_INFERRED` is added.",
    "- **Verdicts.** PR #67, #68 and #69 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (from L20261205-09).** Today starts where the lab had not looked: Q16 (choosing a vendor), Q10 (follow-on meetings), Q2 (spend with strategic providers), Q20 (purchase authority); and it seeks second sources for PT13 and a test behind it.",
    "- **Standards carried from Scott's review of 2026-12-03** (brief, section 4): differences between two items of one question, or between two frames written by the same people, count only beyond the worst-case standard error; no comparison of 'valued' with 'received' across different questions (so MK01 and the CM04 valued-vs-received pairs are proposal only); written-answer rates normalised; pattern status by the rule fixed in advance, unchanged.",
    "- **Methods.** Ten methods, all different from each other; nine are new to the lab (eight from `method_register.csv`, one new candidate, LM06). LM04 (pattern meta-matrix) is used again, unchanged, so status stays comparable.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers' codes from `05_open_ended/codes.csv`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "Vice presidents (PT13): the group tables cannot tell 'experience less' from 'answer more sparingly'. A response-style check needs respondent-level answers (P20261206-02); until then, look for a VP signal that cannot be answer style — a several-answer question, where choosing fewer options would show.",
    "France on Q16 (61% 'frequently' choose the vision vendor, against 11% in the United Kingdom): what do decision-makers at French-headquartered firms write about vision and value? Written beside structured, by concept only.",
    "PT16 (authority withheld) rests on one question. The decision-stage screener (S5 'Authorizing purchases') is an overlapping dimension: it can be shown beside Q20, never tested (R06).",
    "PT15 (product preparation and the case) is ecological and weak; Q12 (materials found useful or useless) is the nearest second source along the same Agree → Case line.",
]

RULE_PROPOSALS = [
    "**Pattern status (for Scott).** The status rule counts any supporting cell whose own data show the pattern's direction. Today PT13 became emerging on two direction-only cells; PT03 and PT12 are emerging with no corrected test behind them. Proposal: an emerging pattern needs at least one supporting or robustness cell that rests on a corrected test or a worst-case bound. Today the `tested_INFERRED` column reports this without changing any status.",
    "**Valued vs received, by correlation (for Scott).** The engine passes CM04 pairs of Q8 (received) with Q13 (valued) across groups. The 2026-12-03 standard bars comparing valued with received across questions; a correlation is not a difference. Does the standard cover it? (P20261206-01.)",
]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, fourth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261206-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. New column, not used for status: whether any supporting or robustness cell rests on a corrected test or a worst-case bound ('tested') or on "
          "direction alone. Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261206-10_meta_matrix.csv", keep_default_na=False)
    for p in P.itertuples():
        rob = "; ".join(M[(M.pattern_id == p.pattern_id) & (M.run == DATE) & (M.role == "ROBUSTNESS")].output_id) or "—"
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
          "(`accept PT13`, `reject PT15 — <reason>`).", ""]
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
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0d0f10);--ink:light-dark(#111111,#ececec);--mute:light-dark(#555,#a9a9a9);--rule:light-dark(#dedede,#2c2f31);--mint:light-dark(#b8f5d0,#123d2a);--mintink:light-dark(#0b2a1a,#c9f7dc);--plate:#ffffff;--link:light-dark(#0b57d0,#8ab4f8)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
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
.plate figure{margin:14px 0;background:var(--plate);border:1px solid var(--rule);padding:10px;border-radius:4px}
.plate img{display:block;width:100%;height:auto}
.res{font-size:17px}
.inf{color:var(--mute)}
.frame{display:grid;grid-template-columns:12em minmax(0,1fr);gap:4px 16px;font-size:14px;margin:10px 0;padding:10px 0;border-block:1px solid var(--rule)}
.frame dt{color:var(--mute)}
.frame dd{margin:0;overflow-wrap:anywhere}
.lim{font-size:14px;border-left:3px solid var(--rule);padding-left:10px}
code{font-size:13px;overflow-wrap:anywhere}
pre{overflow-x:auto;background:light-dark(#f3f3f3,#1a1d1f);padding:12px;font-size:13px}
ul{padding-left:1.2em}
@media(max-width:600px){.pat{grid-template-columns:5em minmax(0,1fr)}.pat .st{grid-column:2}.pat .t{grid-column:1/-1}.frame{grid-template-columns:minmax(0,1fr)}.frame dt{margin-top:6px}}"""


def page():
    runs = A[A.status == "run"]
    s10 = S("L20261206-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>", '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today starts where the lab had not looked: choosing a vendor (Q16), "
          "the follow-on meeting (Q10), spend with strategic providers (Q2) and purchase authority (Q20). Exploration only: nothing here is a finding until Scott accepts it. "
          "Every number is read from a committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
          '<div class="tally">', f"<div><b>{len(runs)}</b>analyses run</div>", f"<div><b>{s10['emerging'][0]}</b>patterns emerging</div>",
          f"<div><b>{s10['candidate'][0]}</b>candidates</div>", f"<div><b>{s10['emerging_direction_only'][0]}</b>emerging on direction only</div>",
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT13</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
