"""lab_common.py — shared readers, statistics and drawing defaults for the analysis lab run of 2026-12-05.

Reads only committed data. Group-level results come from the Phase 4 gate profile (one row per item × option × group);
groups and dimensions from the Phase 1 cohort model; written answers and codes from Phase 5. Every script in this
folder imports this module after putting its own folder on sys.path (they run with `python3 -I`).

Rules carried here (06_visualization/inventory/rules.csv):
    R01  no arithmetic between results of different questions or answer formats  -> callers compare within one question
    R05  groups below n = 25 are shown but never compared                         -> usable()
    R06  tests use groups that do not overlap                                     -> exclusive_dims()
    R07  links across groups describe groups, not people                          -> stated on every visual
    R15  a chi-square test is reported only when every expected count >= 5       -> chi_test()
Standards adopted after Scott's review of the 2026-12-03 run (brief, section 4):
    - a difference between two items of one question is called robust only if it exceeds 1.96 × the worst-case
      standard error for two shares from the same people (bound_check(); Cauchy–Schwarz bound)
    - many tests are corrected together (Benjamini–Hochberg, bh())
    - written-answer rates are normalised by length (per 1,000 words) before frames are compared
No respondent is given a role level or stakeholder type anywhere in this run. The study date is not used.
"""
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RUN = "2026-12-05"
ROOT = Path(__file__).resolve().parents[5]
RUNDIR = Path(__file__).resolve().parents[1]
OUT = RUNDIR / "outputs"
INP = RUNDIR / "inputs"
ALL = "C-L-ALL-RESPONDENTS"
MIN_N = 25
GATE_ORDER = ["TARGET", "BASELINE", "ACCESS", "AGREE", "VISION", "CASE"]

# Okabe–Ito palette (colour-blind safe); every visual also uses labels, markers or hatching, never colour alone.
INK = "#1a1a1a"
MUTED = "#5f5f5f"
GRID = "#d9d9d9"
C1, C2, C3, C4, C5, C6 = "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"
BG = "#ffffff"


def rd(p):
    return pd.read_csv(ROOT / p, dtype=str, keep_default_na=False)


def gate_profile():
    g = rd("04_analytics_library/outputs/T01/gate_profile.csv")
    g["share_f"] = pd.to_numeric(g.share, errors="coerce")
    g["o"] = pd.to_numeric(g.option, errors="coerce")
    return g


def cohorts():
    c = rd("01_instrument_reconstruction/cohorts.csv").set_index("cohort_id")
    c["n_i"] = c.n.astype(int)
    return c


def dimensions():
    return rd("01_instrument_reconstruction/cohort_dimensions.csv").set_index("dimension_id")


def exclusive_dims():
    d = dimensions()
    return [i for i in d.index if d.loc[i, "membership"] == "exclusive" and d.loc[i, "tabulated"] == "yes"]


def usable(cid, coh=None):
    coh = cohorts() if coh is None else coh
    return int(coh.loc[cid, "n_i"]) >= MIN_N


def label(cid, coh=None, dims=None, short=False):
    coh = cohorts() if coh is None else coh
    dims = dimensions() if dims is None else dims
    if cid == ALL:
        return "All respondents"
    d = coh.loc[cid, "dimension_id"]
    return coh.loc[cid, "label"] if short else f"{coh.loc[cid, 'label']} ({dims.loc[d, 'name']})"


def question_map():
    return rd("01_instrument_reconstruction/question_map.csv")


def item_text(item, qm=None):
    """VERBATIM item wording from the question map (option or sub-item text); falls back to the stem."""
    qm = question_map() if qm is None else qm
    r = qm[qm.item_id == item]
    if len(r):
        return r.iloc[0].item_label or r.iloc[0].stem or item
    return item


def stem(item, qm=None):
    qm = question_map() if qm is None else qm
    r = qm[qm.item_id == item]
    return r.iloc[0].stem if len(r) else ""


# ---------------------------------------------------------------- statistics
def bound_check(a, b, n):
    """Difference of two shares answered by the same n people. Returns (|a-b|, worst-case SE, robust?).
    Worst-case SE = (sd_a + sd_b) / sqrt(n): the standard error if the two answers were perfectly opposed within
    respondents (Cauchy–Schwarz). Robust = the difference exceeds 1.96 × that bound, whatever the correlation."""
    sd = math.sqrt(a * (1 - a)) + math.sqrt(b * (1 - b))
    se_max = sd / math.sqrt(n)
    return abs(a - b), se_max, abs(a - b) > 1.96 * se_max


def wilson(p, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def bh(p):
    """Benjamini–Hochberg adjusted p-values (Benjamini & Hochberg 1995)."""
    p = np.asarray(p, float)
    m = len(p)
    if m == 0:
        return p
    o = np.argsort(p)
    adj = np.empty_like(p)
    run = 1.0
    for rank, i in enumerate(o[::-1]):
        run = min(run, p[i] * m / (m - rank))
        adj[i] = run
    return adj


def chi_test(table):
    """Chi-square test of homogeneity on a groups × categories table of counts. Columns with zero total are dropped.
    Returns dict with chi2, df, p, min_expected, expected_ok (R15), cramers_v."""
    from scipy.stats import chi2_contingency
    T = np.asarray(table, float)
    T = T[:, T.sum(axis=0) > 0]
    T = T[T.sum(axis=1) > 0, :]
    if T.shape[0] < 2 or T.shape[1] < 2:
        return None
    chi2, p, dof, exp = chi2_contingency(T, correction=False)
    v = math.sqrt(chi2 / (T.sum() * (min(T.shape) - 1)))
    return {"chi2": float(chi2), "df": int(dof), "p": float(p), "min_expected": float(exp.min()),
            "expected_ok": bool(exp.min() >= 5), "cramers_v": float(v), "n": int(T.sum())}


def detectable_w(n, df, power=0.8, alpha=0.05):
    """Smallest effect size w (Cohen 1988; equals Cramér's V for a 2-column table) that a chi-square test with this n and
    df detects with the given power — used to read a null result as 'no difference of at least this size' only."""
    from scipy.optimize import brentq
    from scipy.stats import chi2, ncx2
    crit = chi2.ppf(1 - alpha, df)
    lam = brentq(lambda l: ncx2.sf(crit, df, l) - power, 1e-6, 500)
    return math.sqrt(lam / n)


def counts(gp, item, cohort, n, options=None):
    """Counts reconstructed as round(share × n) for every option of a one-answer or grid item (the source holds shares)."""
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)].dropna(subset=["o"]).sort_values("o")
    if options is not None:
        q = q[q.o.isin(options)]
    return [int(round(float(s) * n)) for s in q.share_f]


# ---------------------------------------------------------------- drawing
def setup_plot():
    plt.rcParams.update({
        "svg.hashsalt": "lab-" + RUN,
        "svg.fonttype": "none",
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "text.color": INK,
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "text.parse_math": False,  # labels contain '$' (revenue bands); never read them as math
        "hatch.linewidth": 0.6,
    })


def save(fig, name):
    """SVG with a white background baked in (legible on light and dark pages), no timestamp: byte-identical re-runs."""
    path = OUT / name
    fig.savefig(path, format="svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    return path


def footer(fig, text, y=-0.01):
    fig.text(0.01, y, text, ha="left", va="top", fontsize=7.5, color=MUTED, wrap=True)


def write_csv(df, name):
    path = OUT / name
    df.to_csv(path, index=False, lineterminator="\n")
    return path


def write_summary(oid, rows):
    """One small file per analysis: metric, value, note. The report and page read their headline numbers from here."""
    def fmt(x):
        if isinstance(x, (bool, np.bool_)):
            return str(bool(x))
        if isinstance(x, (int, np.integer)):
            return str(int(x))
        if isinstance(x, (float, np.floating)):
            return str(int(x)) if float(x).is_integer() and abs(x) >= 1 else f"{float(x):.4g}" if abs(x) < 1 else f"{float(x):.4f}".rstrip("0").rstrip(".")
        return str(x)
    df = pd.DataFrame([[m, fmt(v), n] for m, v, n in rows], columns=["metric", "value", "note"])
    df.insert(0, "output_id", oid)
    return write_csv(df, f"{oid}_summary.csv")


# Verbatim fragments of long stems, for axis labels only (the data files carry the full VERBATIM wording).
FRAGMENT = {
    "Q9": "…meetings with sales people are valuable…",
    "Q10": "…how often do you accept follow-on meetings?",
    "Q14": "…how would you characterize their agenda…",
    "Q16": "…choose a vendor who has worked with you to turn a vision into a clear path to value?",
}


def fragment(item, qm=None):
    return FRAGMENT.get(item) or item_text(item, qm)


def short(s, k=48):
    s = str(s)
    return s if len(s) <= k else s[: k - 1].rstrip() + "…"
