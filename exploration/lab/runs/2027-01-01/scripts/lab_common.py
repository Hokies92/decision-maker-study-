"""lab_common.py — shared readers, statistics and drawing defaults for the analysis lab run of 2027-01-01
(carried unchanged from the 2026-12-31 run, commit 58ede7e, which carried the 2026-12-30 to -08 runs; additions marked "added 2026-12-19"
… "added 2026-12-31" as before; RUN changed today and one helper added, marked "added 2027-01-01").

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

RUN = "2027-01-01"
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


# ---------------------------------------------------------------- added 2026-12-06
ORDERED = {
    # exclusive, tabulated dimensions whose groups have a natural order (low -> high); groups below n = 25 dropped by callers
    "D-LEVEL": ["C-LEVEL-MANAGER", "C-LEVEL-DIRECTOR", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-C-LEVEL"],
    "D-EMPLOYEES": ["C-EMPLOYEES-1-0000-TO-4-999-EMPLOYEES", "C-EMPLOYEES-5-000-TO-19-999-EMPLOYEES", "C-EMPLOYEES-20-000-EMPLOYEES"],
    "D-REVENUE": ["C-REVENUE-LESS-THAN-50-MILLION", "C-REVENUE-50-MILLION-TO-99-9-MILLION", "C-REVENUE-100-MILLION-TO-499-9-MILLION",
                  "C-REVENUE-500-MILLION-TO-749-9-MILLION", "C-REVENUE-750-MILLION-TO-999-9-MILLION", "C-REVENUE-1-BILLION-TO-4-9-BILLION",
                  "C-REVENUE-5-BILLION-TO-9-9-BILLION", "C-REVENUE-10-BILLION-OR-GREATER"],
    "D-CONTACTFREQ": ["C-CONTACTFREQ-BETWEEN-ONCE-A-QUARTER-OR-ON", "C-CONTACTFREQ-BETWEEN-ONCE-A-MONTH-AND-ONC", "C-CONTACTFREQ-ONCE-A-WEEK-OR-MORE-OFTEN"],
    "D-SELLSTO": ["C-SELLSTO-EXCLUSIVELY-CONSUMERS", "C-SELLSTO-MOSTLY-CONSUMERS-BUT-SOME-BU", "C-SELLSTO-CONSUMERS-AND-BUSINESSES-ROU",
                  "C-SELLSTO-MOSTLY-BUSINESSES", "C-SELLSTO-EXCLUSIVELY-BUSINESSES"],
}


def cochran_armitage(x, n, scores=None):
    """Cochran–Armitage test for a linear trend in proportions across ordered groups (Cochran 1954; Armitage 1955), with the
    partition of the k−1 df chi-square into trend (1 df) and departure from trend (k−2 df). x = successes, n = group sizes.
    Returns dict: z (sign = direction along the order), chi2_trend, p_trend, chi2_total, chi2_departure, df_departure,
    p_departure, min_expected, expected_ok (R15)."""
    from scipy.stats import chi2 as _chi2, norm
    x = np.asarray(x, float)
    n = np.asarray(n, float)
    k = len(x)
    t = np.arange(1, k + 1, dtype=float) if scores is None else np.asarray(scores, float)
    N, X = n.sum(), x.sum()
    pbar = X / N
    exp_min = float(min((n * pbar).min(), (n * (1 - pbar)).min()))
    T = float((t * (x - n * pbar)).sum())
    var = pbar * (1 - pbar) * float((n * t * t).sum() - (n * t).sum() ** 2 / N)
    z = T / math.sqrt(var) if var > 0 else float("nan")
    chi_tr = z * z
    chi_tot = float((((x - n * pbar) ** 2) / (n * pbar * (1 - pbar))).sum()) if 0 < pbar < 1 else float("nan")
    dep = max(chi_tot - chi_tr, 0.0)
    return {"z": z, "chi2_trend": chi_tr, "p_trend": float(2 * norm.sf(abs(z))), "chi2_total": chi_tot,
            "chi2_departure": dep, "df_departure": k - 2, "p_departure": float(_chi2.sf(dep, k - 2)) if k > 2 else float("nan"),
            "min_expected": exp_min, "expected_ok": bool(exp_min >= 5)}


def beta_post(k, n, a=1.0, b=1.0):
    """Beta(a + k, b + n − k) posterior for a share (uniform prior unless stated): mean and 95% equal-tailed interval."""
    from scipy.stats import beta
    A, B = a + k, b + n - k
    return {"mean": A / (A + B), "lo": float(beta.ppf(0.025, A, B)), "hi": float(beta.ppf(0.975, A, B)), "A": A, "B": B}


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


# ---------------------------------------------------------------- added 2026-12-08
FRAME = {"Q21": "differentiator", "Q22": "best", "Q24": "best", "Q23": "worst", "Q25": "worst"}


def written_frames():
    """Phase 5 codes for Q21–Q25 with the frame (differentiator / best / worst) and the codable base: an answer is codable when it
    carries a valence code (the 748-answer base of the data register). Returns (codes restricted to codable answers, base by frame
    = respondents with at least one codable answer in the frame). No respondent is given a role level or stakeholder type."""
    codes = rd("05_open_ended/codes.csv")
    codes = codes[codes["item"].isin(FRAME)].copy()
    codes["f"] = codes["item"].map(FRAME)
    codable = codes[codes.layer == "valence"][["answer_id", "respid", "f"]].drop_duplicates()
    base = codable.groupby("f").respid.nunique()
    return codes[codes.answer_id.isin(codable.answer_id)], base, codable


def frame_sep(k1, n1, k2, n2):
    """Two frames written by (partly) the same people: shares, worst-case SE (sd1/sqrt(n1) + sd2/sqrt(n2)) and separation beyond
    1.96 × that bound — the standard adopted at the 2026-12-03 review (as in L20261207-04)."""
    p1, p2 = k1 / n1, k2 / n2
    se = math.sqrt(p1 * (1 - p1)) / math.sqrt(n1) + math.sqrt(p2 * (1 - p2)) / math.sqrt(n2)
    return p1, p2, se, abs(p1 - p2) > 1.96 * se


def gini(x):
    """Gini coefficient of a non-negative vector (Gini 1912), via the sorted-rank formula."""
    x = np.sort(np.asarray(x, float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return float("nan")
    i = np.arange(1, n + 1)
    return float((2 * (i * x).sum()) / (n * x.sum()) - (n + 1) / n)


# ---------------------------------------------------------------- added 2026-12-11
def groups39(coh=None):
    """All usable groups (n >= 25) in the exclusive, tabulated dimensions, in dimension order — the set every earlier run used."""
    coh = cohorts() if coh is None else coh
    return [c for d in exclusive_dims() for c in coh.index if coh.loc[c, "dimension_id"] == d and usable(c, coh)]


def share_table(gp, item, groups, options):
    """groups × options table of shares for one item (missing option -> 0)."""
    q = gp[(gp["item"] == item) & (gp.cohort.isin(groups))].dropna(subset=["o"])
    T = q.pivot_table(index="cohort", columns="o", values="share_f", aggfunc="first").reindex(index=groups, columns=options).fillna(0.0)
    return T


def procrustes_r(X, Y):
    """Symmetric orthogonal Procrustes statistic (Gower 1971; Jackson 1995 PROTEST): both configurations centred and scaled to unit
    sum of squares; m2 = 1 - (sum of singular values of X'Y)^2; r = sqrt(1 - m2) = sum of singular values. Rotation and reflection free."""
    X = np.asarray(X, float) - np.asarray(X, float).mean(0)
    Y = np.asarray(Y, float) - np.asarray(Y, float).mean(0)
    X = X / np.sqrt((X ** 2).sum())
    Y = Y / np.sqrt((Y ** 2).sum())
    k = max(X.shape[1], Y.shape[1])
    if X.shape[1] < k:
        X = np.hstack([X, np.zeros((X.shape[0], k - X.shape[1]))])
    if Y.shape[1] < k:
        Y = np.hstack([Y, np.zeros((Y.shape[0], k - Y.shape[1]))])
    s = np.linalg.svd(X.T @ Y, compute_uv=False)
    return float(s.sum())


# ---------------------------------------------------------------- added 2026-12-12
def expand(counts):
    """Reconstructed counts per ordered category -> array of category scores 1..k (pseudo-respondents of one group)."""
    return np.repeat(np.arange(1, len(counts) + 1), counts)


def ordinal_dominance(x, y):
    """Agresti's ordinal superiority / Cliff's delta between two independent groups on one ordinal answer (Agresti 1980; Cliff 1993):
    delta = P(X > Y) - P(Y > X), ties allowed; test by Brunner–Munzel (2000), which allows ties and unequal variances.
    x, y = reconstructed counts per ordered category (same categories)."""
    from scipy.stats import brunnermunzel
    x, y = np.asarray(x, float), np.asarray(y, float)
    cy_below = np.concatenate([[0.0], np.cumsum(y)[:-1]])
    cy_above = y.sum() - np.cumsum(y)
    gt = float((x * cy_below).sum())
    lt = float((x * cy_above).sum())
    tot = x.sum() * y.sum()
    d = (gt - lt) / tot
    bm = brunnermunzel(expand(x.astype(int)), expand(y.astype(int)))
    return {"delta": d, "p_x_gt_y": gt / tot, "p_y_gt_x": lt / tot, "p_tie": 1 - (gt + lt) / tot, "bm_stat": float(bm.statistic), "p": float(bm.pvalue)}


def hill(counts, q):
    """Hill number of order q (Hill 1973): q=0 richness, q=1 exp(Shannon), q=2 inverse Simpson. counts = abundance per code."""
    c = np.asarray(counts, float)
    c = c[c > 0]
    p = c / c.sum()
    if q == 0:
        return float(len(p))
    if q == 1:
        return float(np.exp(-(p * np.log(p)).sum()))
    return float((p ** q).sum() ** (1 / (1 - q)))


def coverage(counts):
    """Good–Turing sample coverage estimate C = 1 - f1/n (Good 1953; Chao & Jost 2012)."""
    c = np.asarray(counts, float)
    n = c.sum()
    return float(1 - (c == 1).sum() / n) if n else float("nan")


def beta_gt(k1, n1, k2, n2, a=1.0, b=1.0, grid=4001):
    """P(p1 > p2) for independent Beta(a+k, b+n-k) posteriors (uniform prior), by numerical integration on a fine grid."""
    from scipy.stats import beta
    t = np.linspace(0, 1, grid)
    f1 = beta.pdf(t, a + k1, b + n1 - k1)
    F2 = beta.cdf(t, a + k2, b + n2 - k2)
    return float(np.trapezoid(f1 * F2, t))


# ---------------------------------------------------------------- added 2026-12-14
def merge_p(p):
    """Merging p-values valid under ANY dependence among them (no assumption about how the tests are correlated):
    Vovk & Wang (2020), Biometrika 107(4), 791-808: twice the arithmetic mean (min(1, 2*mean p)) and e times the geometric mean
    (min(1, e*GM)); Bonferroni (m * min p) for reference; Cauchy combination (Liu & Xie 2020, JASA 115(529), 393-402), which is
    only asymptotically valid under dependence and is reported as a sensitivity, never as the decision."""
    from scipy.stats import cauchy
    p = np.clip(np.asarray(p, float), 1e-300, 1.0)
    m = len(p)
    t = float(np.mean(np.tan((0.5 - p) * np.pi)))
    return {"m": m, "arith2": float(min(1.0, 2 * p.mean())), "geom_e": float(min(1.0, math.e * math.exp(np.log(p).mean()))),
            "bonferroni": float(min(1.0, m * p.min())), "cauchy": float(cauchy.sf(t)), "share_below_05": float((p < 0.05).mean())}


def dirichlet_modal(counts, draws=20000, seed=20261214, a=1.0):
    """Posterior probability that each category is the largest, under a Dirichlet(a + counts) posterior for a multinomial share
    vector (the multinomial extension of the beta-binomial; Gelman et al. 2013, §3.4). Seeded Monte Carlo: byte-identical re-runs."""
    rng = np.random.default_rng(seed)
    x = rng.dirichlet(np.asarray(counts, float) + a, size=draws)
    top = x.argmax(axis=1)
    return np.bincount(top, minlength=len(counts)) / draws


def ari(a, b):
    """Adjusted Rand index between two partitions of the same objects (Hubert & Arabie 1985, Journal of Classification 2, 193-218)."""
    from math import comb
    a, b = list(a), list(b)
    la, lb = sorted(set(a)), sorted(set(b))
    T = np.array([[sum(1 for x, y in zip(a, b) if x == i and y == j) for j in lb] for i in la])
    s_ij = sum(comb(int(v), 2) for v in T.flat)
    s_a = sum(comb(int(v), 2) for v in T.sum(1))
    s_b = sum(comb(int(v), 2) for v in T.sum(0))
    n2 = comb(len(a), 2)
    exp = s_a * s_b / n2
    mx = (s_a + s_b) / 2
    return float((s_ij - exp) / (mx - exp)) if mx != exp else float("nan")


DIM_TAG = {"D-FUNCTION": "function", "D-LEVEL": "level", "D-LEVEL-IT": "IT level", "D-LEVEL-BUS": "bus. level", "D-REVENUE": "revenue",
           "D-EMPLOYEES": "employees", "D-COUNTRY": "country", "D-REGION": "region", "D-CONTACTFREQ": "contact", "D-SELLSTO": "sells to",
           "D-INDUSTRY7": "industry"}


def tagged(cid, coh=None, k=26):
    """Short axis label: group label plus a short dimension tag (added 2026-12-14), e.g. 'Director · IT level'."""
    coh = cohorts() if coh is None else coh
    if cid == ALL:
        return "All 319"
    return short(f"{coh.loc[cid, 'label']} · {DIM_TAG.get(coh.loc[cid, 'dimension_id'], coh.loc[cid, 'dimension_id'])}", k)


# ---------------------------------------------------------------- added 2026-12-16
def mantel_haenszel(strata):
    """Mantel–Haenszel common odds ratio across 2 × 2 strata (Mantel & Haenszel 1959, JNCI 22(4), 719–748), the MH chi-square
    (continuity-corrected, 1 df), the Robins–Breslow–Greenland variance of log OR (Robins, Breslow & Greenland 1986, Biometrics 42(2),
    311–323) and the Breslow–Day test of homogeneity with Tarone's correction (Breslow & Day 1980; Tarone 1985, Biometrika 72(1), 91–95).
    strata = list of (a, b, c, d): a = exposed with outcome, b = exposed without, c = unexposed with, d = unexposed without.
    Returns dict: or_mh, ci (95%), chi2_mh, p_mh, bd_chi2, bd_df, p_bd, min_expected (smallest expected cell over strata)."""
    from scipy.optimize import brentq
    from scipy.stats import chi2 as _chi2
    S = [tuple(float(x) for x in s) for s in strata]
    num = sum(a * d / (a + b + c + d) for a, b, c, d in S)
    den = sum(b * c / (a + b + c + d) for a, b, c, d in S)
    orm = num / den if den > 0 else float("inf")
    # MH chi-square
    ea = sum((a + b) * (a + c) / (a + b + c + d) for a, b, c, d in S)
    va = sum((a + b) * (c + d) * (a + c) * (b + d) / ((a + b + c + d) ** 2 * (a + b + c + d - 1)) for a, b, c, d in S)
    A = sum(s[0] for s in S)
    chi_mh = (abs(A - ea) - 0.5) ** 2 / va if va > 0 else float("nan")
    # RBG variance
    P = [(a + d) / (a + b + c + d) for a, b, c, d in S]
    Q = [(b + c) / (a + b + c + d) for a, b, c, d in S]
    R = [a * d / (a + b + c + d) for a, b, c, d in S]
    Sx = [b * c / (a + b + c + d) for a, b, c, d in S]
    sR, sS = sum(R), sum(Sx)
    if sR > 0 and sS > 0:
        v = (sum(p * r for p, r in zip(P, R)) / (2 * sR ** 2) + sum(p * s + q * r for p, q, r, s in zip(P, Q, R, Sx)) / (2 * sR * sS)
             + sum(q * s for q, s in zip(Q, Sx)) / (2 * sS ** 2))
        lo, hi = math.exp(math.log(orm) - 1.96 * math.sqrt(v)), math.exp(math.log(orm) + 1.96 * math.sqrt(v))
    else:
        lo = hi = float("nan")
    # Breslow–Day with Tarone correction
    bd, sa, sea, sva, mins = 0.0, 0.0, 0.0, 0.0, float("inf")
    for a, b, c, d in S:
        n1, m1, N = a + b, a + c, a + b + c + d
        lo_a, hi_a = max(0.0, m1 - (N - n1)), min(n1, m1)
        mins = min(mins, n1 * m1 / N, n1 * (N - m1) / N, (N - n1) * m1 / N, (N - n1) * (N - m1) / N)
        if not (orm > 0 and math.isfinite(orm)) or hi_a <= lo_a:
            continue
        f = lambda x: x * (N - n1 - m1 + x) - orm * (n1 - x) * (m1 - x)
        try:
            ex = brentq(f, lo_a + 1e-9, hi_a - 1e-9)
        except ValueError:
            continue
        var = 1 / (1 / ex + 1 / (n1 - ex) + 1 / (m1 - ex) + 1 / (N - n1 - m1 + ex))
        bd += (a - ex) ** 2 / var
        sa += a
        sea += ex
        sva += var
    bd_t = bd - (sa - sea) ** 2 / sva if sva > 0 else float("nan")
    k = len(S)
    return {"or_mh": orm, "ci_lo": lo, "ci_hi": hi, "chi2_mh": chi_mh, "p_mh": float(_chi2.sf(chi_mh, 1)) if math.isfinite(chi_mh) else float("nan"),
            "bd_chi2": bd_t, "bd_df": k - 1, "p_bd": float(_chi2.sf(bd_t, k - 1)) if math.isfinite(bd_t) else float("nan"), "min_expected": mins}


def odds_ratio(a, b, c, d):
    """Crude odds ratio of one 2 × 2 table with a Woolf 95% interval (0.5 added to every cell only when a cell is zero)."""
    if min(a, b, c, d) == 0:
        a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
    o = (a * d) / (b * c)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return o, math.exp(math.log(o) - 1.96 * se), math.exp(math.log(o) + 1.96 * se)


def corpus():
    """Phase 5 written answers (05_open_ended/corpus.csv): one row per answer; text is the decision-maker's own wording (VERBATIM).
    No respondent is given a role level or stakeholder type; respid is used only to count respondents."""
    c = rd("05_open_ended/corpus.csv")
    c["text"] = c.text.str.strip()
    return c


# ---------------------------------------------------------------- added 2026-12-19
def frechet(a, b):
    """Fréchet–Hoeffding bounds on the joint share of two yes/no answers given by the same people, from their margins alone
    (Fréchet 1951; Hoeffding 1940; partial identification, Manski 2003): max(0, a + b − 1) <= P(A and B) <= min(a, b).
    Returns (lower, upper). No assumption about how the two answers go together within a person (R04: none can be made)."""
    return max(0.0, a + b - 1.0), min(a, b)


def top_share(gp, item, cohort, opts):
    """Sum of option shares for one grid item and group (e.g. agree + strongly agree)."""
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)].dropna(subset=["o"])
    return float(q[q.o.isin([float(o) for o in opts])].share_f.sum())


# ---------------------------------------------------------------- added 2026-12-20
def curveball(rows, rng, swaps):
    """Curveball randomisation of a binary incidence matrix given as a list of sets (one per row): keeps every row's and every column's
    number of ones (Strona, Nappo, Boccacci, Fattorini & San-Miguel-Ayanz 2014, Nature Communications 5, 4114). Moved here unchanged from
    L20261219-09 so two of today's scripts share one implementation."""
    rows = [set(r) for r in rows]
    n = len(rows)
    for _ in range(swaps):
        i, j = rng.choice(n, 2, replace=False)
        a, b = rows[i], rows[j]
        ua, ub = sorted(a - b), sorted(b - a)
        if not ua or not ub:
            continue
        pool = ua + ub
        rng.shuffle(pool)
        k = len(ua)
        shared = a & b
        rows[i] = shared | set(pool[:k])
        rows[j] = shared | set(pool[k:])
    return rows


def nodf(M):
    """NODF nestedness of a binary matrix (Almeida-Neto, Guimarães, Guimarães, Loyola & Ulrich 2008, Oikos 117(8), 1227–1239), in the
    order given: for every pair of rows (i above j) with fill(i) > fill(j), the share of j's ones that i also holds; 0 when fills are
    equal; same for columns (left above right). Returns (NODF, NODF_rows, NODF_cols), each 0–100."""
    import numpy as _np
    M = _np.asarray(M, bool)

    def part(X):
        f = X.sum(1)
        tot, k = 0.0, 0
        for i in range(X.shape[0]):
            for j in range(i + 1, X.shape[0]):
                k += 1
                if f[i] > f[j] and f[j] > 0:
                    tot += (X[i] & X[j]).sum() / f[j]
        return 100.0 * tot / k if k else float("nan"), tot, k

    r, tr, kr = part(M)
    c, tc, kc = part(M.T)
    return 100.0 * (tr + tc) / (kr + kc) if (kr + kc) else float("nan"), r, c


# ---------------------------------------------------------------- added 2026-12-21
def ca(N):
    """Correspondence analysis of a non-negative table (Greenacre 2017): standardized residuals S = (P − rc') / sqrt(rc'), SVD; principal
    row coordinates F and column coordinates G. Moved here unchanged from L20261220-06 so two of today's scripts share one implementation."""
    P = N / N.sum()
    r = P.sum(1)
    c = P.sum(0)
    keep = c > 0
    P, c = P[:, keep], c[keep]
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    return {"sv": sv, "inertia": float((sv ** 2).sum()), "F": (U * sv) / np.sqrt(r)[:, None], "G": (Vt.T * sv) / np.sqrt(c)[:, None], "r": r, "c": c, "keep": keep}


def concat_counts(gp, items, groups, options, base_item=None):
    """groups × (items × options) table of counts reconstructed as round(share × base) for a grid question (as in L20261220-06); base from the
    first item's gate-profile base per group. Returns (N, cols, base)."""
    bi = base_item or items[0]
    base = {g: int(round(float(gp[(gp["item"] == bi) & (gp.cohort == g)].base.iloc[0]))) for g in list(groups) + [ALL]}
    T = gp[gp["item"].isin(items)].dropna(subset=["o"]).set_index(["cohort", "item", "o"]).share_f
    cols = [(it, o) for it in items for o in options]
    N = np.array([[round(float(T.get((g, it, float(o)), 0.0)) * base[g]) for it, o in cols] for g in groups], float)
    allc = {it: np.array([round(float(T.get((ALL, it, float(o)), 0.0)) * base[ALL]) for o in options], dtype=np.int64) for it in items}
    return N, cols, base, allc


# ---------------------------------------------------------------- added 2026-12-22
def tastle_wierman(p):
    """Tastle & Wierman (2007) consensus of an ordinal share distribution: Cns = 1 + sum p_i log2(1 - |X_i - mu| / d),
    X_i = 1..k, d = k - 1. 1 = all in one category; 0 = split evenly between the two extremes."""
    p = np.asarray(p, float)
    if p.sum() <= 0:
        return float("nan")
    p = p / p.sum()
    x = np.arange(1, len(p) + 1, dtype=float)
    mu = float((p * x).sum())
    d = x[-1] - x[0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(p > 0, p * np.log2(1 - np.abs(x - mu) / d), 0.0)
    return float(1 + t.sum())


def entropy_bits(p):
    p = np.asarray(p, float)
    p = p[p > 0]
    p = p / p.sum()
    return float(-(p * np.log2(p)).sum())


def substantive(gp, item, cohort):
    """Share distribution over the substantive options of a one-answer or grid item (response_scales.csv n_substantive),
    renormalised; returns (shares, labels)."""
    reg = rd("06_visualization/inventory/data_register.csv")
    sc = rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    sid = reg[reg.field == item].scale_id.iloc[0]
    k = int(sc.loc[sid, "n_substantive"])
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)].dropna(subset=["o"]).sort_values("o")
    q = q[q.o <= k]
    s = q.share_f.values.astype(float)
    return (s / s.sum() if s.sum() > 0 else s), list(q.option_label)


def sel_share(gp, item, cohort):
    """Share selecting one option of a several-answer question (one row per item and group, no option code)."""
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)]
    return float(q.share_f.iloc[0])


# ---------------------------------------------------------------- added 2026-12-23
def mantel(D1, D2, rng, perms=9999):
    """Mantel test (Mantel 1967; Legendre & Legendre 2012, §10.5.1): Pearson r between the upper triangles of two square distance
    matrices on the same objects; null = rows and columns of D2 permuted together (objects relabelled); one-sided p for r > 0.
    Returns (r, p, null mean, null 95th percentile)."""
    n = D1.shape[0]
    iu = np.triu_indices(n, 1)
    a = D1[iu]
    a = (a - a.mean()) / a.std()

    def r_of(D):
        b = D[iu]
        return float((a * (b - b.mean()) / b.std()).mean())
    r = r_of(D2)
    null = np.empty(perms)
    for i in range(perms):
        o = rng.permutation(n)
        null[i] = r_of(D2[np.ix_(o, o)])
    return r, float((1 + (null >= r - 1e-12).sum()) / (perms + 1)), float(null.mean()), float(np.quantile(null, 0.95))


def lexicon():
    """Vendor vocabulary (01_instrument_reconstruction/asymmetry_lexicon.csv), indexed by entry id."""
    return rd("01_instrument_reconstruction/asymmetry_lexicon.csv").set_index("entry_id")


# ---------------------------------------------------------------- added 2026-12-24
def tost_two_prop(k1, n1, k2, n2, margin):
    """Two one-sided tests (TOST) for equivalence of two independent shares within ±margin (Schuirmann 1987, J. Pharmacokinet.
    Biopharm. 15(6), 657–680; Lakens 2017, Soc. Psychol. Personal. Sci. 8(4), 355–362), Wald z with unpooled SE. Equivalence is
    concluded when both one-sided p < alpha, i.e. the 90% CI of p1 − p2 lies inside (−margin, +margin). Also returns the
    ordinary two-sided z test of difference (pooled SE) so every pair is classed: equivalent / different / inconclusive.
    Returns dict: d, se, p_tost (max of the two one-sided p), ci90 (lo, hi), p_diff."""
    from scipy.stats import norm
    p1, p2 = k1 / n1, k2 / n2
    d = p1 - p2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    se = max(se, 1e-9)
    p_lo = float(norm.sf((d + margin) / se))   # H0: d <= -margin
    p_hi = float(norm.cdf((d - margin) / se))  # H0: d >= +margin
    pp = (k1 + k2) / (n1 + n2)
    se0 = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2)) if 0 < pp < 1 else float("nan")
    p_diff = float(2 * norm.sf(abs(d) / se0)) if se0 == se0 and se0 > 0 else 1.0
    return {"d": d, "se": se, "p_tost": max(p_lo, p_hi), "ci90": (d - 1.645 * se, d + 1.645 * se), "p_diff": p_diff}


def dominance(X):
    """Product order on the rows of X (objects × indicators, every indicator oriented so that larger = the better experience): row i
    is at least row j when X[i] >= X[j] on every indicator, strictly above when also > on at least one (Brüggemann & Patil 2011).
    Returns a boolean matrix G with G[i, j] = i strictly above j. Ties on every indicator are 'equivalent' and not counted."""
    X = np.asarray(X, float)
    ge = (X[:, None, :] >= X[None, :, :]).all(axis=2)
    gt = (X[:, None, :] > X[None, :, :]).any(axis=2)
    return ge & gt


def poset_stats(X):
    """Comparable pairs, incomparable pairs, maximal and minimal elements, and the height (longest chain) of the product order on X."""
    G = dominance(X)
    n = G.shape[0]
    comp = int(sum(1 for i in range(n) for j in range(i + 1, n) if G[i, j] or G[j, i]))
    pairs = n * (n - 1) // 2
    maximal = [i for i in range(n) if not G[:, i].any()]
    minimal = [i for i in range(n) if not G[i, :].any()]
    order = np.argsort(-G.sum(1))
    h = np.ones(n, int)
    for i in sorted(range(n), key=lambda k: G[k].sum()):
        below = np.where(G[i])[0]
        if len(below):
            h[i] = 1 + max(h[b] for b in below)
    return {"comparable": comp, "pairs": pairs, "incomparable": pairs - comp, "maximal": maximal, "minimal": minimal,
            "height": int(h.max()), "levels": h, "G": G, "order": order}


# ---------------------------------------------------------------- added 2026-12-25
def base_n(gp, item, cohort):
    """The published base of one item for one group (gate-profile base column), as an integer."""
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)]
    return int(round(float(q.base.iloc[0])))


def k_of(gp, item, cohort, opts=None):
    """Reconstructed count and base for one group: round(share × base), where share is the summed share of the options in opts
    (one-answer or grid item) or the share selecting (several-answer option, opts None). Returns (k, n)."""
    n = base_n(gp, item, cohort)
    s = sel_share(gp, item, cohort) if opts is None else top_share(gp, item, cohort, opts)
    return int(round(s * n)), n


def k_pooled(gp, item, cohorts_, opts=None):
    """Counts of several non-overlapping groups summed within ONE item only (R01): (k, n)."""
    ks = [k_of(gp, item, c, opts) for c in cohorts_]
    return sum(k for k, _ in ks), sum(n for _, n in ks)


def bf01_two_prop(k1, n1, k2, n2, a=1.0, b=1.0):
    """Bayes factor for equality of two independent binomial shares (H0: one common share) against H1 (two independent shares),
    with Beta(a, b) priors on every share (Kass & Raftery 1995, JASA 90(430), 773–795; the independent-binomial case of Gunel &
    Dickey 1974, Biometrika 61(3), 545–557; Jamil et al. 2017, Behav. Res. Methods 49, 638–652). Binomial coefficients cancel:
    BF01 = B(a + k1 + k2, b + n1 + n2 − k1 − k2) · B(a, b) / [B(a + k1, b + n1 − k1) · B(a + k2, b + n2 − k2)].
    Returns BF01 (> 1 favours one common share)."""
    from scipy.special import betaln
    l0 = betaln(a + k1 + k2, b + n1 + n2 - k1 - k2) - betaln(a, b)
    l1 = betaln(a + k1, b + n1 - k1) - betaln(a, b) + betaln(a + k2, b + n2 - k2) - betaln(a, b)
    return float(math.exp(l0 - l1))


# ---------------------------------------------------------------- added 2026-12-27
def lexicon_items():
    """Items (not stems) each vendor-vocabulary entry cites in 01_instrument_reconstruction/asymmetry_lexicon.csv (decision_maker_cites).
    Returns {item_id: [entry ids]}; one-answer options are returned as 'Q14:opt4'. A cited item is one whose concept the vendor has a word
    for (vendor_term); citations were authored in P1.S10a and are INFERRED."""
    import re
    out = {}
    for eid, r in lexicon().iterrows():
        for it in re.findall(r"\b([QS]\d+(?:_\d+|:opt\d+|:stem)?)", r.decision_maker_cites):
            if it.endswith(":stem") or "_" not in it and ":opt" not in it:
                continue
            out.setdefault(it, []).append(eid)
    return out


def po_fit(T, x):
    """Proportional-odds (cumulative logit) model for grouped ordinal counts (McCullagh 1980, JRSS B 42(2), 109–142):
    logit P(Y <= j | group g) = theta_j - beta * x_g, j = 1..J-1, by maximum likelihood on the groups × categories count table T (categories
    ordered low -> high; x = the group's score on an ordered line). beta > 0 = higher categories more likely further along the line.
    Returns dict: beta, se (observed information), z, p (Wald), lr (vs beta = 0), p_lr, dev (deviance against the saturated table, the
    goodness-of-fit that tests linearity and proportional odds together), df_dev, p_dev, theta, fitted (groups × categories)."""
    from scipy.optimize import minimize
    from scipy.stats import chi2 as _chi2, norm
    from scipy.special import expit
    T = np.asarray(T, float)
    x = np.asarray(x, float)
    keep = T.sum(0) > 0
    T = T[:, keep]
    G, J = T.shape

    def probs(par):
        th = np.cumsum(np.concatenate([[par[0]], np.exp(par[1:J - 1])]))
        b = par[J - 1]
        cum = expit(th[None, :] - b * x[:, None])
        cum = np.hstack([np.zeros((G, 1)), cum, np.ones((G, 1))])
        return np.clip(np.diff(cum, axis=1), 1e-12, 1), th, b

    def nll(par, fix0=False):
        if fix0:
            par = np.concatenate([par, [0.0]])
        P, _, _ = probs(par)
        return -float((T * np.log(P)).sum())
    c = np.cumsum(T.sum(0))[:-1] / T.sum()
    th0 = np.log(c / (1 - c))
    p0 = np.concatenate([[th0[0]], np.log(np.maximum(np.diff(th0), 1e-3)), [0.0]])
    r1 = minimize(nll, p0, method="BFGS")
    r0 = minimize(lambda q: nll(q, True), p0[:-1], method="BFGS")
    P, th, b = probs(r1.x)
    h = 1e-4
    f = lambda bb: nll(np.concatenate([r1.x[:-1], [bb]]))
    # profile curvature in beta at the optimum, other parameters re-optimised (profile likelihood information)
    def prof(bb):
        return minimize(lambda q: nll(np.concatenate([q, [bb]])), r1.x[:-1], method="BFGS").fun
    curv = (prof(b + h) - 2 * r1.fun + prof(b - h)) / (h * h)
    se = 1 / np.sqrt(curv) if curv > 0 else float("nan")
    with np.errstate(divide="ignore", invalid="ignore"):
        sat = float(np.where(T > 0, T * np.log(T / T.sum(1, keepdims=True)), 0).sum())
    dev = 2 * (r1.fun + sat)
    df_dev = G * (J - 1) - (J - 1) - 1
    lr = 2 * (r0.fun - r1.fun)
    return {"beta": float(b), "se": float(se), "z": float(b / se), "p": float(2 * norm.sf(abs(b / se))), "lr": float(lr), "p_lr": float(_chi2.sf(lr, 1)),
            "dev": float(dev), "df_dev": int(df_dev), "p_dev": float(_chi2.sf(dev, df_dev)) if df_dev > 0 else float("nan"), "theta": th, "fitted": P * T.sum(1, keepdims=True)}


def chao2(Q, m):
    """Incidence-based richness estimator Chao2 (Chao 1987, Biometrics 43(4), 783–791; bias-corrected form, Chao 2005; Colwell & Coddington
    1994, Phil. Trans. R. Soc. B 345, 101–118): S_obs + ((m-1)/m) Q1^2 / (2 Q2), or ((m-1)/m) Q1 (Q1-1) / 2 when Q2 = 0 (bias-corrected,
    used throughout). Q = incidence frequency of each species (number of sampling units it occurs in), m = sampling units.
    Returns (S_obs, Q1, Q2, estimate, 95% log-normal interval (Chao 1987))."""
    Q = np.asarray(Q, int)
    Q = Q[Q > 0]
    s, q1, q2 = len(Q), int((Q == 1).sum()), int((Q == 2).sum())
    k = (m - 1) / m
    f0 = k * q1 * (q1 - 1) / (2 * (q2 + 1))
    est = s + f0
    # variance (Chao 2005, bias-corrected incidence form), log-normal interval
    if q1 > 0:
        var = (k * q1 * (q1 - 1) / (2 * (q2 + 1)) + k * k * q1 * (2 * q1 - 1) ** 2 / (4 * (q2 + 1) ** 2)
               + k * k * q1 * q1 * q2 * (q1 - 1) ** 2 / (4 * (q2 + 1) ** 4))
    else:
        var = 0.0
    if f0 > 0 and var > 0:
        C = math.exp(1.96 * math.sqrt(math.log(1 + var / f0 ** 2)))
        lo, hi = s + f0 / C, s + f0 * C
    else:
        lo = hi = est
    return s, q1, q2, est, (lo, hi)


# ---------------------------------------------------------------- added 2026-12-29
def cfa_first_order(X, labels=None):
    """First-order configural frequency analysis (Lienert 1969; von Eye 1990, Introduction to Configural Frequency Analysis, Cambridge UP;
    von Eye 2002, Configural Frequency Analysis: Methods, Models, and Applications, Erlbaum). X = respondents × k binary attributes. Expected
    frequency of each of the 2^k configurations under total independence of the attributes (product of the marginal shares × N); exact
    binomial test per cell, one-sided in the observed direction (type = more often than expected; antitype = less often). Returns a list of
    dicts: config (string of 0/1), observed, expected, ratio, p_type, p_antitype, p (two-sided as 2 × min, capped at 1)."""
    from itertools import product
    from scipy.stats import binom
    X = np.asarray(X, bool)
    N, k = X.shape
    m = X.mean(0)
    out = []
    for cfg in product([1, 0], repeat=k):
        cfg = np.array(cfg, bool)
        obs = int((X == cfg).all(axis=1).sum())
        pe = float(np.prod(np.where(cfg, m, 1 - m)))
        e = pe * N
        p_hi = float(binom.sf(obs - 1, N, pe))
        p_lo = float(binom.cdf(obs, N, pe))
        out.append({"config": "".join("1" if c else "0" for c in cfg), "observed": obs, "expected": e, "ratio": obs / e if e > 0 else float("nan"),
                    "p_type": p_hi, "p_antitype": p_lo, "p": min(1.0, 2 * min(p_hi, p_lo))})
    return out


def rank_sets(shares, n, alpha=0.05, method="holm"):
    """Joint confidence sets for the ranks of K items answered by the same n people (Klein, Wright & Wieczorek 2020, JRSS C 69(3), 589–606;
    Mogstad, Romano, Shaikh & Wilhelm 2024, Review of Economic Studies 91(1), 476–518): every pairwise difference is tested with the worst-case
    standard error for two shares from the same people (sd_a + sd_b) / sqrt(n) (Cauchy–Schwarz; valid whatever the within-person correlation,
    R04), two-sided z, Holm (or Bonferroni) across the K(K−1)/2 pairs so that all statements hold together at level alpha. Item j's rank set
    is [1 + #items surely above it, K − #items surely below it]. Returns (lo, hi, above, below) arrays and the pairwise decision matrix
    S[i, j] = True when i is surely above j."""
    from scipy.stats import norm
    s = np.asarray(shares, float)
    K = len(s)
    pairs, pv = [], []
    for i in range(K):
        for j in range(i + 1, K):
            sd = math.sqrt(s[i] * (1 - s[i])) + math.sqrt(s[j] * (1 - s[j]))
            se = sd / math.sqrt(n) if sd > 0 else 1e-9
            z = (s[i] - s[j]) / se
            pairs.append((i, j, z))
            pv.append(float(2 * norm.sf(abs(z))))
    pv = np.asarray(pv)
    m = len(pv)
    rej = np.zeros(m, bool)
    if method == "bonferroni":
        rej = pv < alpha / m
    else:
        o = np.argsort(pv)
        for r, idx in enumerate(o):
            if pv[idx] < alpha / (m - r):
                rej[idx] = True
            else:
                break
    S = np.zeros((K, K), bool)
    for (i, j, z), r in zip(pairs, rej):
        if r:
            if z > 0:
                S[i, j] = True
            else:
                S[j, i] = True
    above = S.sum(0)
    below = S.sum(1)
    return 1 + above, K - below, above, below, S


# ---------------------------------------------------------------- added 2026-12-30
def vdeijk_A(f):
    """Van der Eijk's agreement A for an ordered frequency (or share) vector (van der Eijk, C. 2001. Measuring agreement in ordered rating
    scales. Quality & Quantity 35(3), 325–341). The distribution is decomposed into layers: repeatedly take the smallest non-zero frequency m,
    record the binary pattern of non-empty categories with weight m, subtract m from every non-empty category. For each pattern with K
    categories and S non-empty: U = ((K−2)·TU − (K−1)·TDU) / ((K−2)·(TU + TDU)) over all triples of positions i < j < k, TU = triples patterned
    110 or 011, TDU = triples patterned 101 (U = 1 when TU + TDU = 0); A_layer = U · (1 − (S−1)/(K−1)). A = weighted mean of the layers.
    +1 = everyone in one category; 0 = uniform; −1 = split equally between the two extremes. Returns (A, layers as list of (weight, pattern, A))."""
    from itertools import combinations
    x = np.asarray(f, float).copy()
    K = len(x)
    if x.sum() <= 0 or K < 3:
        return float("nan"), []
    layers = []
    while (x > 1e-12).any():
        nz = x > 1e-12
        m = float(x[nz].min())
        pat = nz.astype(int)
        S = int(pat.sum())
        tu = tdu = 0
        for i, j, k in combinations(range(K), 3):
            t = (pat[i], pat[j], pat[k])
            if t in ((1, 1, 0), (0, 1, 1)):
                tu += 1
            elif t == (1, 0, 1):
                tdu += 1
        U = 1.0 if tu + tdu == 0 else ((K - 2) * tu - (K - 1) * tdu) / ((K - 2) * (tu + tdu))
        layers.append((m, "".join(map(str, pat)), U * (1 - (S - 1) / (K - 1))))
        x[nz] -= m
    w = sum(l[0] for l in layers)
    return float(sum(l[0] * l[2] for l in layers) / w), layers


def restricted_perm(groups, coh, rng):
    """A permutation of group positions that only swaps groups within the same dimension (restricted null for statistics computed across
    groups that overlap between dimensions but not within one; as in L20261223-08 and L20261227-09)."""
    idx = np.arange(len(groups))
    out = idx.copy()
    dims = [coh.loc[g, "dimension_id"] for g in groups]
    for d in sorted(set(dims)):
        pos = np.array([i for i, dd in enumerate(dims) if dd == d])
        out[pos] = rng.permutation(pos)
    return out


# ---------------------------------------------------------------- added 2026-12-31
def exact_trend(x, n, scores=None):
    """Exact conditional Cochran–Armitage trend test for 2 × k tables with small expected counts (conditional on both margins, the
    successes follow a multivariate hypergeometric distribution; Agresti, A. 2013. Categorical Data Analysis, 3rd ed., Wiley, §5.8 and
    §3.5.2 on exact trend tests; Mehta, C. R., Patel, N. R., & Senchaudhuri, P. 1992. Exact stratified linear rank tests for ordered
    categorical and binary data. Journal of Computational and Graphical Statistics 1(1), 21–40). Statistic T = sum score_i · x_i;
    two-sided p = P(|T − E T| >= |t_obs − E T|). Full enumeration (k <= 4 groups). Returns two-sided p."""
    from itertools import product
    from scipy.stats import hypergeom
    x = [int(v) for v in x]
    n = [int(v) for v in n]
    k = len(x)
    t = list(range(1, k + 1)) if scores is None else list(scores)
    K, N = sum(x), sum(n)

    def logp(xs):
        from scipy.special import gammaln
        lc_ = lambda a, b: gammaln(a + 1) - gammaln(b + 1) - gammaln(a - b + 1)  # noqa: E731
        return sum(lc_(ni, xi) for ni, xi in zip(n, xs)) - lc_(N, K)
    ranges = [range(0, min(ni, K) + 1) for ni in n[:-1]]
    probs, stats = [], []
    for head in product(*ranges):
        last = K - sum(head)
        if last < 0 or last > n[-1]:
            continue
        xs = list(head) + [last]
        probs.append(math.exp(logp(xs)))
        stats.append(sum(a * b for a, b in zip(t, xs)))
    probs, stats = np.array(probs), np.array(stats, float)
    probs = probs / probs.sum()
    e = float((probs * stats).sum())
    tobs = sum(a * b for a, b in zip(t, x))
    return float(probs[np.abs(stats - e) >= abs(tobs - e) - 1e-9].sum())


# ---------------------------------------------------------------- added 2027-01-01
def jonckheere(T):
    """Jonckheere–Terpstra test for an ordered alternative across k ordered independent groups on an ordinal answer (Terpstra, T. J. 1952.
    Indagationes Mathematicae 14, 327–333; Jonckheere, A. R. 1954. Biometrika 41(1/2), 133–145), with ties handled by mid-ranks and the
    tie-corrected null variance (Lehmann, E. L. 1975. Nonparametrics: Statistical Methods Based on Ranks. Holden-Day, §5.3; Hollander, Wolfe &
    Chicken 2014, §6.2). T = groups (in line order, low -> high) × ordered categories (low -> high) table of counts.
    J = sum over pairs of groups g < h of [#(Y_h > Y_g) + 0.5 #(Y_h = Y_g)]. Returns dict: J, E, var, z (> 0 = higher categories further
    along the line), p (two-sided, normal approximation), tau (J rescaled to −1..+1: (J − E) / (total pairs / 2))."""
    from scipy.stats import norm
    T = np.asarray(T, float)
    T = T[:, T.sum(0) > 0]
    n = T.sum(1)
    N = n.sum()
    J = 0.0
    pairs = 0.0
    for g in range(len(n)):
        for h in range(g + 1, len(n)):
            below_g = np.concatenate([[0.0], np.cumsum(T[g])[:-1]])
            J += float((T[h] * below_g).sum() + 0.5 * (T[h] * T[g]).sum())
            pairs += n[g] * n[h]
    E = pairs / 2
    t = T.sum(0)
    # tie-corrected variance (Lehmann 1975, eq. 5.20)
    v1 = (N * (N - 1) * (2 * N + 5) - (n * (n - 1) * (2 * n + 5)).sum() - (t * (t - 1) * (2 * t + 5)).sum()) / 72
    v2 = ((n * (n - 1) * (n - 2)).sum() * (t * (t - 1) * (t - 2)).sum()) / (36 * N * (N - 1) * (N - 2))
    v3 = ((n * (n - 1)).sum() * (t * (t - 1)).sum()) / (8 * N * (N - 1))
    var = v1 + v2 + v3
    z = (J - E) / math.sqrt(var) if var > 0 else float("nan")
    return {"J": J, "E": E, "var": var, "z": z, "p": float(2 * norm.sf(abs(z))), "tau": (J - E) / E if E else float("nan")}
