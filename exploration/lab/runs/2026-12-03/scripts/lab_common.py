"""lab_common.py — shared readers and drawing defaults for the analysis lab run of 2026-12-03.

Reads only committed data. Group-level results come from the Phase 4 gate profile (one row per item × option × group);
groups and dimensions from the Phase 1 cohort model; written-answer codes from Phase 5. Every script in this folder
imports this module after putting its own folder on sys.path (they run with `python3 -I`).

Rules carried here (06_visualization/inventory/rules.csv):
    R05  groups below n = 25 are shown but never compared        -> usable()
    R06  tests and comparisons use groups that do not overlap      -> EXCLUSIVE dimensions only
    R07  links across groups describe groups, not people          -> stated on every visual
No respondent is given a role level or stakeholder type anywhere in this run.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RUN = "2026-12-03"
ROOT = Path(__file__).resolve().parents[5]
RUNDIR = Path(__file__).resolve().parents[1]
OUT = RUNDIR / "outputs"
ALL = "C-L-ALL-RESPONDENTS"
MIN_N = 25

# Okabe–Ito palette (colour-blind safe); every visual also uses labels, hatching or markers, never colour alone.
INK = "#1a1a1a"
MUTED = "#6b6b6b"
GRID = "#d9d9d9"
C1, C2, C3, C4, C5 = "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"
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


def label(cid, coh=None, dims=None):
    coh = cohorts() if coh is None else coh
    dims = dimensions() if dims is None else dims
    if cid == ALL:
        return "All respondents"
    d = coh.loc[cid, "dimension_id"]
    return f"{coh.loc[cid, 'label']} ({dims.loc[d, 'name']})"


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
    })


def save(fig, name):
    """SVG with a white background baked in (legible on light and dark pages), no timestamp: byte-identical re-runs."""
    path = OUT / name
    fig.savefig(path, format="svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    return path


def footer(fig, text, y=-0.02):
    fig.text(0.01, y, text, ha="left", va="top", fontsize=8, color=MUTED, wrap=True)


def write_csv(df, name):
    path = OUT / name
    df.to_csv(path, index=False, lineterminator="\n")
    return path
