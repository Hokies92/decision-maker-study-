#!/usr/bin/env python3
"""build_brief.py — render brief.md as a self-contained page (brief.html), with every chart drawn from committed data.

brief.md holds the prose (every number in it is checked by check_interpretation.py brief.md). Each marker
<!-- chart:NAME --> is replaced by an HTML bar chart built here from 04_analytics_library/outputs/T01/gate_profile.csv
(all respondents, or the named groups); bar lengths and labels come from the data, never from the text.
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/build_brief.py
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402

E = html.escape

CHARTS = {
    "q8": dict(title="Salespeople are frequently prepared on their own products, rarely on the customer's business",
               question="Q8", items=[f"Q8_{i}" for i in range(1, 8)], opts=[4.0], measure="share answering 'Frequently'",
               hi={"Q8_1": "own", "Q8_3": "cust", "Q8_5": "cust", "Q8_4": "cust"}),
    "q11": dict(title="What makes a meeting with a salesperson valuable",
                question="Q11", items=[f"Q11_{i}" for i in range(1, 7)], opts=None, measure="share choosing each (several answers allowed)",
                hi={"Q11_3": "cust", "Q11_1": "cust"}),
    "q13": dict(title="What sets a meeting apart",
                question="Q13", items=[f"Q13_{i}" for i in range(1, 10)], opts=[3.0], measure="share answering 'Important, and a differentiator'",
                hi={"Q13_2": "cust", "Q13_3": "cust"}),
    "q14": dict(title="How decision-makers describe the typical meeting with a salesperson",
                question="Q14", item="Q14", measure="share choosing each description (one answer)", hi_opts={1.0: "own", 2.0: "own", 4.0: "cust", 5.0: "cust"}),
    "q12": dict(title="Vendor material: too much, style over substance — and still useful to half",
                question="Q12", items=[f"Q12_{i}" for i in range(1, 10)], opts=[3.0, 4.0], measure="share who agree or strongly agree",
                hi={"Q12_2": "own", "Q12_4": "own", "Q12_1": "own", "Q12_8": "own", "Q12_5": "cust"}),
    "q15": dict(title="Why decision-makers who were interested did not go ahead",
                question="Q15", items=[f"Q15_{i}" for i in range(1, 7)], opts=None, measure="share choosing each reason (several answers allowed)",
                hi={"Q15_2": "own", "Q15_4": "cust", "Q15_5": "cust", "Q15_3": "cust"}),
    "q9country": dict(title="Meetings rated 'frequently valuable', by headquarters country",
                      question="Q9", item="Q9", opts=[4.0], groups=[lc.ALL, "C-COUNTRY-FRANCE", "C-COUNTRY-GERMANY", "C-COUNTRY-UNITED-STATES", "C-COUNTRY-UNITED-KINGDOM"],
                      measure="share answering 'Frequently' (groups of n ≥ 25 only; Canada, n = 7, not shown)"),
}
LEGEND = {"q8": ("about the vendor", "about the decision-maker"), "q11": (None, "leading pair (order within the pair not established)"),
          "q13": (None, "leading pair, clearly above the rest (order within the pair not established)"),
          "q14": ("product-led", "customer-led"), "q12": ("burden or waste", "useful"), "q15": ("value not visible", "inside the decision-maker's company")}


def chart(name, gp, qm, coh):
    s = CHARTS[name]
    a = gp[gp.cohort == lc.ALL]
    stem = qm[qm.index.str.startswith(s["question"] + "_") | (qm.index == s["question"])].stem.iloc[0]
    rows = []
    if "groups" in s:
        for c in s["groups"]:
            v = float(gp[(gp.cohort == c) & (gp["item"] == s["item"]) & gp.o.isin(s["opts"])].share_f.sum())
            rows.append((f"{'All respondents' if c == lc.ALL else coh.loc[c, 'label']} (n = {coh.loc[c, 'n_i']})", v, "own" if c == lc.ALL else ""))
    elif "items" in s:
        for it in s["items"]:
            x = a[a["item"] == it]
            v = float(x[x.o.isin(s["opts"])].share_f.sum()) if s["opts"] else float(x.share_f.iloc[0])
            rows.append((qm.loc[it, "item_label"], v, s["hi"].get(it, "")))
        rows.sort(key=lambda r: -r[1])
    else:
        x = a[a["item"] == s["item"]].sort_values("o")
        rows = [(r.option_label, float(r.share_f), s["hi_opts"].get(r.o, "")) for r in x.itertuples()]
    mx = max(v for _, v, _ in rows)
    body = "".join(f'<div class="row {k}"><div class="lab">{E(l)}</div><div class="track"><div class="bar" style="width:{v / mx * 100:.1f}%"></div></div>'
                   f'<div class="val">{v:.0%}</div></div>' for l, v, k in rows)
    leg = ""
    if name in LEGEND:
        own_item = f'<span class="li"><span class="sw own"></span>{E(LEGEND[name][0])}</span>' if LEGEND[name][0] else ""
        leg = (f'<div class="leg">{own_item}'
               f'<span class="li"><span class="sw cust"></span>{E(LEGEND[name][1])}</span><span class="li"><span class="sw"></span>other</span></div>')
    return (f'<figure class="chart"><figcaption><b>{E(s["title"])}</b><span>{E(s["question"])}: “{E(stem)}” — {E(s["measure"])}</span></figcaption>'
            f'{leg}{body}<div class="src">Source: decision-maker survey, all 319 respondents unless shown; group-level shares. '
            f'Data: 04_analytics_library/outputs/T01/gate_profile.csv.</div></figure>')


def inline(t):
    t = E(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<i>\1</i>", t)


def render(md, charts):
    out, L, i = [], md.split("\n"), 0
    while i < len(L):
        ln = L[i]
        m = re.match(r"<!-- chart:(\w+) -->", ln)
        if m:
            out.append(charts[m.group(1)])
            i += 1
        elif ln.startswith("```"):
            j = i + 1
            while not L[j].startswith("```"):
                j += 1
            out.append("<pre>" + E("\n".join(L[i + 1:j])) + "</pre>")
            i = j + 1
        elif ln.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                if not re.match(r"^\|[-| ]+\|$", L[i]):
                    rows.append([c.strip() for c in L[i].strip("|").split("|")])
                i += 1
            out.append('<div class="scroll"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:]) + "</tbody></table></div>")
        elif re.match(r"^(\d+\.|-) ", ln):
            tag = "ol" if ln[0].isdigit() else "ul"
            items = []
            while i < len(L) and re.match(r"^(\d+\.|-) ", L[i]):
                items.append(re.sub(r"^(\d+\.|-) ", "", L[i]))
                i += 1
                k = i
                while k < len(L) and not L[k].strip():  # a blank line between items keeps one list
                    k += 1
                if k < len(L) and re.match(r"^(\d+\.|-) ", L[k]) and (L[k][0].isdigit()) == (tag == "ol"):
                    i = k
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        elif ln.startswith("#"):
            lvl = len(ln) - len(ln.lstrip("#"))
            out.append(f"<h{lvl}>{inline(ln[lvl:].strip())}</h{lvl}>")
            i += 1
        elif ln.strip() == "---":  # section rules come from the h2 style
            i += 1
        elif not ln.strip():
            i += 1
        else:
            para = [ln]
            i += 1
            while i < len(L) and L[i].strip() and not re.match(r"^(#|\||```|<!--|---|\d+\. |- )", L[i]):
                para.append(L[i])
                i += 1
            txt = " ".join(para)
            out.append(f'<p class="meta">{inline(txt)}</p>' if txt.startswith(("**Research brief", "Prepared for")) else f"<p>{inline(txt)}</p>")
    return "\n".join(out)


CSS = """
/* VOICE work: a research brief for one decision-maker who will accept or reject each finding
   IDEA the research-firm brief: finding-first headlines, one chart per finding, confidence stated plainly
   PICTURE horizontal bar charts drawn from the data, one accent for the vendor side and one for the customer side
   COLOUR white ground, ink #121212, red #c8102e for the vendor side, slate #2e6f8e for the customer side, pale panels
   TYPE Georgia-family serif headings + system sans text
   LAYOUT single reading column of 760px, charts at the same width; tables scroll on phones */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#11181c);--ink:light-dark(#121212,#e8edef);--muted:light-dark(#5a6166,#a4b0b6);--rule:light-dark(#d9dfe2,#2c3a41);--panel:light-dark(#f2f5f6,#18232a);--own:light-dark(#c8102e,#ff6f7d);--cust:light-dark(#2e6f8e,#7fc0dd);--other:light-dark(#b9c2c7,#4b5a62)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;overflow-x:clip}
main{max-width:800px;margin:0 auto;padding-block:clamp(28px,5vw,64px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
h1,h2,h3{font-family:'Source Serif 4',Georgia,'Times New Roman',serif;font-weight:600;letter-spacing:-.015em;line-height:1.15}
h1{font-size:clamp(30px,4.5vw,44px);margin:0 0 14px}h2{font-size:28px;margin:44px 0 12px;padding-top:18px;border-top:2px solid var(--ink)}h3{font-size:21px;margin:36px 0 10px}
p{margin:0 0 14px}ol,ul{padding-left:22px;margin:0 0 16px}li{margin-bottom:10px}
hr{border:0;border-top:1px solid var(--rule);margin:28px 0}
i{color:var(--muted)}code{font-size:14px;overflow-wrap:anywhere}
.chart{margin:18px 0 22px;padding:16px 16px 12px;background:var(--panel)}
.chart figcaption b{display:block;font-size:17px;line-height:1.35}.chart figcaption span{display:block;color:var(--muted);font-size:14px;margin:4px 0 12px}
.row{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr) 3.2em;gap:10px;align-items:center;margin:7px 0;font-size:14px;line-height:1.3}
.track{height:16px}.bar{height:100%;background:var(--other)}
.row.own .bar{background:var(--own)}.row.cust .bar{background:repeating-linear-gradient(45deg,var(--cust) 0 6px,color-mix(in srgb,var(--cust) 70%,var(--bg)) 6px 9px)}
.row.own .lab,.row.cust .lab{font-weight:600}.val{text-align:right;font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap}
.leg{font-size:13px;color:var(--muted);margin:-4px 0 10px;display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center}
.li{white-space:nowrap}.meta{color:var(--muted);font-size:15px}
.sw{display:inline-block;width:14px;height:10px;margin-right:5px;background:var(--other);vertical-align:middle}.sw.own{background:var(--own)}
.sw.cust{background:repeating-linear-gradient(45deg,var(--cust) 0 4px,color-mix(in srgb,var(--cust) 70%,var(--bg)) 4px 6px)}
.src{font-size:12.5px;color:var(--muted);margin-top:10px}
.scroll{overflow-x:auto;margin:0 0 18px}table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:9px 8px;border-bottom:1px solid var(--rule)}th{font-weight:600;border-bottom:2px solid var(--ink)}
pre{background:var(--panel);padding:12px 14px;overflow-x:auto;font-size:14px}
@media(max-width:600px){body{font-size:16px}.row{grid-template-columns:minmax(0,1fr) 3em;}.row .track{grid-column:1/-1;grid-row:2}.row .val{grid-row:1;grid-column:2}table{font-size:13px}th,td{padding:6px 4px}}
"""


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    qm = lc.rd("01_instrument_reconstruction/question_map.csv").set_index("item_id")
    md = (lc.RUNDIR / "brief.md").read_text(encoding="utf-8")
    charts = {k: chart(k, gp, qm, coh) for k in CHARTS}
    page = ("<title>Decision-Maker Study Brief</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">\n<style>" + CSS + "</style>\n<main>\n"
            + render(md, charts) + "\n</main>\n")
    (lc.RUNDIR / "brief.html").write_text(page, encoding="utf-8")
    print("brief.html written;", len(charts), "charts")


if __name__ == "__main__":
    main()
