#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-04/report.md and index.html from committed files only:
analyses.csv (authored frame), each output's summary and data files (every number), patterns.csv, method_candidates.csv.
Result sentences are templates filled from the data files; interpretation sentences are authored and tagged INFERRED.
The page embeds every visual (SVG, as a data URI) with its caption and limits. If artifact_url.txt exists, its link is
printed in both. Re-runs byte-identical.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/build_report.py   (after L01–L10)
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


# ---------------------------------------------------------------- results (numbers from files) and readings (INFERRED)
def r01():
    s, d, c = S("L20261204-01"), o("L20261204-01", "country_family"), o("L20261204-01", "response_style_control")
    fam = d[d.role == "family"]
    sig = fam[fam.differs_after_bh.astype(str) == "True"]
    lst = "; ".join(f"{r.item} ('{lc.short(lc.fragment(r.item), 60)}': highest {r.highest_country}, lowest {r.lowest_country}"
                    + (", tested as top band vs rest" if r.banding.startswith("fallback") else "") + f", V {r.cramers_v})" for r in sig.itertuples())
    no = ", ".join(fam[fam.differs_after_bh.astype(str) != "True"]["item"])
    ref = d[d.role != "family"].iloc[0]
    ukc = int((c.highest_country == "United Kingdom").sum())
    res = (f"{s['family_significant_after_bh'][0]} of {s['family_tests'][0]} pre-set measures differ by headquarters country after correction: {lst}. "
           f"No difference: {no}. The 2026-12-03 reference (Q9) re-runs at p {ref.p}. Control items: France is the most critical of the four countries on "
           f"{s['control_items_where_france_highest'][0]} of 4 negatively worded material items; the United Kingdom on {ukc}.")
    inf = ("The country result partly replicates. Country matters for whether meetings are worth it and lead to more (Q9, Q10) and for parts of "
           "preparation, but no country leads across the board, and the typical agenda (Q14) does not differ at all. The control does not settle "
           "response style: France is among the least critical of vendor material, which fits either a better experience or a more favourable way of "
           "answering; the United Kingdom is the most critical on material and the least likely to find meetings frequently valuable. For a vendor, "
           "headquarters country is a line worth testing for meeting follow-through, not a reason to change the agenda.")
    return res, inf


def r02():
    s = S("L20261204-02")
    res = (f"At 'frequently', salespeople know their own company and products for {pc(s['topbox_Q8_1'][0])} of decision-makers and 'my specific business' "
           f"for {pc(s['topbox_Q8_3'][0])} (gap {s['gap_topbox_pts'][0]} points, {s['gap_topbox_pts'][1]}). At 'occasionally or frequently' the shares are "
           f"{pc(s['top2_Q8_1'][0])} and {pc(s['top2_Q8_3'][0])} (gap {s['gap_top2_pts'][0]} points, {s['gap_top2_pts'][1]}). The gap is positive at both "
           f"thresholds in {s['groups_gap_positive_both_thresholds'][0]} of {s['groups'][0]} groups. {pc(s['bottom2_Q8_3'][0])} say salespeople never or "
           f"rarely know their specific business. Every item reaches at least {pc(s['min_items_top2'][0])} at 'occasionally or more'; "
           f"{s['rank_changes'][0]} of 7 items change rank when the line moves.")
    inf = ("Both readings describe the same answers. At the vendor's threshold, preparation on the customer's business looks like a solved problem; at "
           "the threshold a decision-maker relies on, about one in four can count on it. Which line a vendor reports decides whether it sees a problem at all.")
    return res, inf


def r03():
    s = S("L20261204-03")
    res = (f"{s['median_occasionally'][0]} of {s['items'][0]} items have median 'occasionally'. Only {s['median_frequently'][1].replace('; ', ' and ')} reach "
           f"'frequently' ({s['borderline_items'][1].split(';')[0]} is borderline); {s['median_rarely_or_never'][1].replace('; ', ' and ')} sit at 'rarely' or 'never'. "
           f"Meetings are frequently valuable for {pc(s['Q9_frequently'][0])}, follow-on meetings frequently accepted by {pc(s['Q10_frequently'][0])}, and a vendor "
           f"who turned a vision into a clear path to value frequently chosen by {pc(s['Q16_frequently'][0])}. {s['items_median_same_in_every_group'][0]} items keep the "
           f"same median in every one of the 39 groups; {s['max_groups_with_other_median'][1]} (borderline) flips in {s['max_groups_with_other_median'][0]}.")
    inf = ("From first contact to the path to value, the experience is intermittent rather than absent: most of what decision-makers describe happens "
           "sometimes. The two things that happen 'frequently' are the salesperson knowing their own products and the decision-maker answering email. "
           "Items on different questions are placed side by side here, never subtracted.")
    return res, inf


def r04():
    s, d = S("L20261204-04"), o("L20261204-04", "q13_table_stakes").set_index("item")
    q19 = o("L20261204-04", "q19_very_important")
    def it(i):
        return f"{i} '{lc.short(d.loc[i, 'wording_VERBATIM'], 60)}' ({pc(d.loc[i, 'important_and_differentiator'])} differentiator)"
    res = (f"{s['q13_differentiator_class'][0]} of 9 qualities are differentiators: {'; '.join(it(i) for i in s['q13_differentiator_class'][1].split('; '))}. "
           f"{s['q13_table_stakes_class'][0]} are table stakes: {'; '.join(it(i) for i in s['q13_table_stakes_class'][1].split('; '))}. "
           f"{s['q13_split_class'][0]} are split. At least {pc(s['q13_important_any_min'][0])} call every quality important. Importance and differentiation rank "
           f"items alike (Spearman {s['q13_spearman_importance_vs_differentiator'][0]}, {s['q13_spearman_importance_vs_differentiator'][1]}). Q19: "
           f"'{lc.short(q19.iloc[0].wording_VERBATIM, 70)}' is most often very important ({pc(q19.iloc[0].very_important)}), but no item is separable from its neighbour.")
    inf = ("Two things a vendor would call its craft — running the meeting as a conversation rather than a deck, and teaching or changing the "
           "decision-maker's mind — are expected, not distinguishing. What sets a vendor apart is plainer: a meeting that is focused, and about the "
           "decision-maker's business problem rather than only the product. This is stated importance, not observed choice.")
    return res, inf


def r05():
    s = S("L20261204-05")
    res = (f"{s['tests_differ_after_bh'][0]} of {s['tests'][0]} reason × line tests differ after correction (smallest adjusted p {s['smallest_p_bh'][0]}, "
           f"{s['smallest_p_bh'][1]}). Differences of effect size w {s['detectable_w_range'][0]} or more would have been found 80% of the time. All respondents: "
           f"pursued with a different vendor {pc(s['Q15_1_all'][0])}; could not envision how the value would be delivered {pc(s['Q15_2_all'][0])}; reasons inside "
           f"the decision-maker's company {'–'.join(pc(x) for x in s['inside_reasons_range_all'][0].split('–'))}.")
    inf = ("Why interested decision-makers walk away does not change with how often they meet salespeople, with company size, or between IT and "
           "business decision-makers. Losing to another vendor and not seeing how value will be delivered lead everywhere; the internal reasons hold "
           "everywhere too. The null result rules out differences of moderate size only; small ones may exist.")
    return res, inf


def r06():
    s, k = S("L20261204-06"), o("L20261204-06", "keyness")
    key = k[k.key.astype(str) == "True"]
    kb = ", ".join(key[(key.comparison.str.endswith("best_Q22_Q24")) & (key.leans == "stated_Q21")].word)
    kw = ", ".join(key[(key.comparison.str.endswith("worst_Q23_Q25")) & (key.leans == "stated_Q21")].word)
    res = (f"Text: Q21 {s['tokens_stated_Q21'][0]} words ({s['tokens_stated_Q21'][1]}), best {s['tokens_best'][0]} ({s['tokens_best'][1]}), worst "
           f"{s['tokens_worst'][0]} ({s['tokens_worst'][1]}), after removing vendor names and {s['prompt_words_removed'][0]} words of the questions' own wording. "
           f"Key words (p < 0.0001) lean to the stated answers: against best accounts {kb}; against worst accounts {kw}. Only "
           f"{s['key_words_leaning_to_accounts'][0]} key word leans to the accounts ({s['key_words_leaning_to_accounts'][1]}, worst). Indicative words (p < 0.01): "
           f"stated — {s['indicative_words_leaning_to_stated'][1]}; best — {s['indicative_words_leaning_to_best'][1]}; worst — {s['indicative_words_leaning_to_worst'][1]}.")
    inf = ("Asked in the abstract what differentiates a vendor, decision-makers answer in capability nouns — ability, knowledge, understanding, price, "
           "and some of the vendor's own words (product, solution, value, presentation). Remembering real sales teams, they describe conduct and "
           "people: responsive, professional; poor, slow, hard to deal with; the rep. Part of the contrast is the form of the question: Q21 invites a "
           "short list.")
    return res, inf


def r07():
    s, f = S("L20261204-07"), o("L20261204-07", "frames").set_index("frame")
    t = o("L20261204-07", "terms")
    top = t[t.hits_total.astype(int) > 0].sort_values("hits_total", ascending=False)
    res = (f"{s['lexicon_terms_ever_used'][0]} of {s['dictionary_terms'][0]} distinct vendor terms ever appear in {s['total_words'][1]} "
           f"({s['total_words'][0]} words): {s['total_hits'][0]} uses in {s['answers_with_any_term'][0]} answers. Most used: "
           + ", ".join(f"{r.vendor_term} {r.hits_total}" for r in top.head(5).itertuples())
           + f". Rate per 1,000 words: stated (Q21) {f.loc['differentiator', 'per_1000_words']} ({f.loc['differentiator', 'ci_lo']}–{f.loc['differentiator', 'ci_hi']}), "
           f"best {f.loc['best', 'per_1000_words']} ({f.loc['best', 'ci_lo']}–{f.loc['best', 'ci_hi']}), worst {f.loc['worst', 'per_1000_words']} "
           f"({f.loc['worst', 'ci_lo']}–{f.loc['worst', 'ci_hi']}). None of the Access, Baseline or 'not yes' terms appears. 'buyer' and 'buying': "
           f"{s['buyer_buying_hits'][0]} uses. Prompt echoes left out: {s['echo_hits_excluded'][0]}.")
    inf = ("Decision-makers do not describe their experience in the vendor's process vocabulary. The few vendor words they use are generic "
           "(solution, partner) and appear most when they answer in the abstract. The vocabulary for reaching them, and for deals that die, is absent — "
           "partly because no written question asked about first contact.")
    return res, inf


def r08():
    s = S("L20261204-08")
    res = (f"{s['differ_after_bh'][0]} of {s['testable'][0]} group comparisons differ after correction ({s['differ_after_bh'][1]}); {s['p05_unadjusted'][0]} reach "
           f"p < 0.05 before correction ({s['p05_unadjusted'][1]}). Access: {s['access_share_differ'][1]} ({pc(s['access_share_differ'][0])}); all other gates: "
           f"{s['other_gates_share_differ'][1]} ({pc(s['other_gates_share_differ'][0], 1)}). By line: {s['lines_with_any_difference'][1]}; function, industry and "
           f"business decision-maker level: none. Strongest: {s['strongest'][0]} ({s['strongest'][1]}). A typical test detects w {s['median_detectable_w'][0]} at 80% power.")
    inf = ("Where groups of decision-makers differ, they differ in how they are reached — which channels they answer, how many appointments they "
           "take, how much is screened out — and mostly by geography and level. From the meeting onward, almost every group answers alike. "
           "Segmenting by function or industry changes nothing measurable here.")
    return res, inf


def r09():
    d = o("L20261204-09", "clustering_vs_noise").set_index("question")
    def g(q):
        r = d.loc[q]
        return f"silhouette {r.silhouette} vs noise 95th percentile {r.null_q95} (p {r.p_vs_null}; {'beyond noise' if str(r.beyond_noise) == 'True' else 'within noise'})"
    res = (f"Access (Q3): {g('Q3')}; the separate cluster holds {d.loc['Q3', 'small_clusters'].split(': ', 1)[1]}. Agree (Q8): {g('Q8')}. Vision (Q13): {g('Q13')}.")
    inf = ("Distinct types of decision-maker appear only at Access, and there the type is seniority: C-level groups answer every contact channel more "
           "often. On preparation and on what sets a meeting apart, the published groups are no more different than random groups of the same size "
           "would be. Personas built on firmographics would describe noise from the meeting onward.")
    return res, inf


def r10():
    s = S("L20261204-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate ({s['candidate'][1]}), "
           f"{s['withdrawn'][0]} withdrawn ({s['withdrawn'][1]}). {s['cells'][0]} evidence cells ({s['cells'][1]}) across {s['outputs'][0]} outputs ({s['outputs'][1]}).")
    inf = "See the patterns section. Each statement is INFERRED; 'emerging' means it recurred under the rule, not that it is a finding."
    return res, inf


RESULTS = {"L20261204-01": r01, "L20261204-02": r02, "L20261204-03": r03, "L20261204-04": r04, "L20261204-05": r05,
           "L20261204-06": r06, "L20261204-07": r07, "L20261204-08": r08, "L20261204-09": r09, "L20261204-10": r10}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, second run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
    if URL:
        L += [f"**Published page (private until shared):** {URL}", ""]
    L += ["## Reading taken (unattended run)", "",
          "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's own shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
          "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 run (PR #67) is not merged, so its shared files are carried forward here: `exploration/lab/patterns.csv` and `method_candidates.csv` on this branch contain everything from that run, revised. If both PRs are merged, this branch's versions of those two files supersede the earlier ones.",
          "- **Verdicts.** PR #67 has no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet. The 2026-12-03 brief records a review by Scott in chat on 2026-12-04; its standards are applied here (next point), but no verdict line was given.",
          "- **Standards carried from that review** (brief, section 4): differences between two items of one question count only beyond the worst-case standard error for answers from the same people; no comparison of 'valued' with 'received' across different questions; written-answer rates normalised by length; null results reported with the effect size they could have detected; pattern status by a rule fixed in advance that does not count the same evidence twice.",
          "- **Methods.** `06_visualization/inventory/method_register.csv` on `main` holds 51 methods (the order mentions 54; the other 3 are on the unmerged P6.S11 branch, PR #63, and were not used). Today's ten methods are all different from each other and from the 2026-12-03 run's: eight from the register, two new candidates (LM03, LM04) in `exploration/lab/method_candidates.csv`.",
          "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`. Counts used by tests are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
          "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`).", "",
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261204-10_meta_matrix.csv` holds every evidence cell). A pattern is EMERGING only when "
          "supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; two methods "
          "on the same answers count once; written answers beside structured ones are colour and never count. Statements are INFERRED.", "",
          "| Pattern | Status | Statement (INFERRED) | Supporting | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|"]
    for p in P.itertuples():
        L.append(f"| {p.pattern_id} | {p.status} | {p.statement_INFERRED} | {p.output_ids_supporting or '—'} | {p.output_ids_contrasting or '—'} | {p.status_reason} |")
    L += ["", "Changes from 2026-12-03: PT02 restated (shared from Agree to Case; differences at Access and by geography); PT05 restated after the "
          "review's ranking check; PT06 withdrawn (answer length); PT07 restated (geography, no single country higher). New: PT08–PT12.", "",
          "## Proposal only", ""]
    for r in A[A.status == "proposal_only"].itertuples():
        L.append(f"- **{r.output_id}** — {r.method} ({r.method_id}; {r.citation}). {r.question} Why not run: {r.rule_check}. {r.limits}")
    L += ["", "## New method candidates (for Scott)", ""]
    for m in MC.itertuples():
        L.append(f"- **{m.method_id}** {m.method} — {m.citation}. Status: {m.status}.")
    L += ["", "## How to accept or reject", "",
          "Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):", "", "```",
          f"accept {runs.iloc[0].output_id}", f"reject {runs.iloc[1].output_id} — <reason>", f"verdict {runs.iloc[2].output_id}: useful|misleading|wrong|duplicate — <reason>", "```", "",
          "Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id "
          "(`accept PT12`, `reject PT10 — <reason>`).", ""]
    (RUN / "report.md").write_text("\n".join(L), encoding="utf-8")


# ---------------------------------------------------------------- index.html
def svg_uri(path):
    t = (lc.ROOT / path).read_text(encoding="utf-8")
    t = t.replace("font-family: 'DejaVu Sans'", "font-family: 'DejaVu Sans', Verdana, 'Bitstream Vera Sans', Arial, sans-serif")
    return "data:image/svg+xml;base64," + base64.b64encode(t.encode("utf-8")).decode("ascii")


def e(x):
    return html.escape(str(x), quote=True)


def page():
    runs = A[A.status == "run"]
    em = P[P.status == "emerging"]
    css = """/* VOICE work: a lab notebook for one reader who checks every number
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
.pat{display:grid;grid-template-columns:5.5em 7em minmax(0,1fr);gap:4px 14px;padding:10px 0;border-bottom:1px solid var(--rule)}
.pat .s{font-weight:700}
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
    H = [f"<title>Decision Maker Study lab — {DATE}</title>", '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{css}</style>"]
    s10 = S("L20261204-10")
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Exploration only: nothing here is a finding until Scott accepts it. "
          "Every number is read from a committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
          '<div class="tally">', f"<div><b>{len(runs)}</b>analyses run</div>", f"<div><b>{s10['emerging'][0]}</b>patterns emerging</div>",
          f"<div><b>{s10['candidate'][0]}</b>candidates</div>", f"<div><b>{s10['withdrawn'][0]}</b>withdrawn</div>",
          f"<div><b>{len(A[A.status == 'proposal_only'])}</b>proposals not run</div>", "</div></div></header>"]
    H += ['<main class="band"><div class="wrap">', "<h2>Patterns that recur from another vantage point</h2>",
          "<p>Emerging means supported by outputs from at least two vantage points or lines, on at least two different questions. Written answers beside the survey are colour and never count.</p>"]
    for p in P.itertuples():
        H.append(f'<div class="pat"><span class="s">{e(p.pattern_id)}</span><span class="st">{e(p.status)}</span><span class="t">{e(p.statement_INFERRED)} '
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
    H += ["<h2>Proposals not run</h2>", "<ul>"] + [f"<li><b>{e(r.output_id)}</b> {e(r.method)}: {e(r.question)} <span class='inf'>Why not: {e(r.rule_check)}.</span></li>"
                                                     for r in A[A.status == "proposal_only"].itertuples()] + ["</ul>"]
    H += ["<h2>How to accept or reject</h2>", "<p>Comment on the run's pull request, one line per output or pattern. Only comments from Scott's account are read.</p>",
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT12</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
