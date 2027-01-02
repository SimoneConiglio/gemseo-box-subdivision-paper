# Copyright 2026 Simone Coniglio
# This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
# International License, http://creativecommons.org/licenses/by-sa/4.0/
"""Make the tables and the data profiles of the comparison by families of problems.

Usage: ``python scripts/families.py <code>/benchmarks/integrated``, where ``<code>`` is a
clone of the code repository at the branch ``feat/integrated-cuts`` (commit ``706dfab``).

Read: ``families_main.jsonl.gz``, ``families_pilots.jsonl.gz`` (the runs) and ``families.py``
(the problems, for their optimal values); then ``families_origin.jsonl.gz``,
``intervals_coarse.jsonl.gz``, ``intervals_fine.jsonl.gz`` and ``iterations.jsonl.gz``, the runs of
``PROTOCOL4.md``, which do not change the reference values of the problems. No run is left out; a run missing from the files is one
that failed, and counts as not solved with an area of 0. The measures, the version of SLSQP
retained and the bootstrap are those of ``analyse_families.py`` of the same directory,
written before the runs.

Written: ``tables/families*.tex``, ``tables/pilots*.tex``, ``tables/origin*.tex``,
``tables/intervals.tex``, ``tables/dimension.tex``, ``figures/profiles_*.pdf`` and
``data/families.json``, which holds every number with more digits.
"""

from __future__ import annotations

import collections
import gzip
import importlib.util
import itertools
import json
import sys
import types
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import style  # noqa: E402
from matplotlib import pyplot as plt  # noqa: E402

ROOT = Path(__file__).parent.parent
BUDGET = 2500
TITLES = {
    "separable": "separable",
    "slight": "slight coupling",
    "rotated": "rotated",
    "other": "other",
}
METHODS = {
    "oa": ("OA, fitted cuts", style.RED, "-"),
    "coordinate": ("one variable at a time", style.BLACK, (0, (4, 1.5))),
    "gp": ("surrogate", style.BLUE, "-"),
    "dirmin_paired": ("DIRMIN", style.PURPLE, (0, (6, 1.5, 1, 1.5))),
    "multistart": ("multistart", style.GREEN, "-"),
    "ipop_cmaes": ("IPOP-CMA-ES", style.YELLOW, "-"),
}
PILOTS = {
    "fitted": ("OA, fitted cuts", style.RED, "-"),
    "gpseq": ("surrogate", style.BLUE, "-"),
    "near": ("random box near the best", style.BLACK, (0, (4, 1.5))),
    "rbfopt": ("RBFOpt", style.PURPLE, "-"),
    "classic": ("OA, sensitivity cuts", style.RED, (0, (1, 1))),
    "uniform": ("random box", style.GRAY, "-"),
    "smac": ("SMAC", style.GREEN, "-"),
    "cmawm": ("CMA-ES with margin", style.YELLOW, "-"),
    "nomad": ("NOMAD", style.PURPLE, (0, (1, 1))),
}
ORIGIN = {
    "fitted": "fitted cuts",
    "fitted-centre": "start at the centre",
    "fitted-values": "values only, no gradient",
    "fitted-boxes": "one value per box",
    "classic": "sensitivity cuts",
    "gpseq": "surrogate",
    "gpseq-start": "surrogate, predicted start",
    "uniform": "random box",
    "uniform-start": "random box, predicted start",
}
COMPARISONS = (
    ("fitted-boxes", "classic"),
    ("fitted", "fitted-boxes"),
    ("fitted", "fitted-values"),
    ("fitted", "fitted-centre"),
    ("fitted", "gpseq-start"),
    ("fitted", "uniform-start"),
)
INTERVALS = {"5": "fitted-m5", "7": "fitted-m7", "10": "fitted", "14": "fitted-m14", "20": "fitted-m20"}
NAMES = {
    "sines": "two sines",
    "chirped": "sine of growing amplitude",
    "slow": "two slow sines",
    "growing": "$-t\\sin t$",
    "damped": "damped sine",
    "mixed": "sine and cosine, growing",
    "bowl": "parabola and cosine",
    "wells": "six random wells",
    "morse": "Morse cluster",
    "sensors": "positions of sensors",
    "rotors": "coupled rotors",
    "frequencies": "sum of sines, fit",
    "network": "small network, fit",
    "antenna": "antenna array",
    "beam_simple_3.6": "beam, simply supported",
    "beam_clamped_3.6": "beam, clamped",
}


def load_problems(source: Path) -> types.ModuleType:
    """Import the problems without the packages that only the runs need."""
    package = types.ModuleType("benchmarks")
    problems = types.ModuleType("benchmarks.problems")
    problems.PROBLEMS, problems.Problem = {}, object
    sys.modules |= {"benchmarks": package, "benchmarks.problems": problems}
    spec = importlib.util.spec_from_file_location("families", source / "families.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["families"] = module
    spec.loader.exec_module(module)
    return module


source = Path(sys.argv[1])
problems = load_problems(source)
FAMILIES = problems.FAMILIES
KEYS = collections.defaultdict(list)
for run in problems.RUNS:
    KEYS[run[0]].append(run)

rows = []
for name in ("families_main", "families_pilots"):
    with gzip.open(source / f"{name}.jsonl.gz", "rt") as file:
        rows += [json.loads(line) for line in file]

later = []
for name in ("families_origin", "intervals_coarse", "intervals_fine", "iterations"):
    with gzip.open(source / f"{name}.jsonl.gz", "rt") as file:
        later += [json.loads(line) for line in file]

# The known optimal value, or else the best value of all the runs.
best = collections.defaultdict(lambda: np.inf)
for r in rows:
    best[r["p"], r["n"]] = min(best[r["p"], r["n"]], r["best"])
for name, n in best:
    if not name.startswith("beam"):
        optimum = problems.build(name, n).optimum
        if not np.isnan(optimum):
            assert best[name, n] >= optimum - 1e-6 * max(1, abs(optimum))
            best[name, n] = optimum

calls: dict[str, dict] = collections.defaultdict(dict)
for r in rows + later:
    value = best[r["p"], r["n"]]
    beam = r["p"].startswith("beam")
    target = value + (np.log(1.01) if beam else 1e-4 * max(1, abs(value)))
    reached = next((c for c, v in r["h"] if v <= target), np.inf)
    calls[r["v"]][r["p"], r["n"], r["s"]] = reached if reached <= BUDGET else np.inf


def score(version: str, name: str, big: bool | None = None) -> np.ndarray:
    """Return the area and the share of runs solved on a problem, in percent."""
    spent = np.array([
        calls[version].get(k, np.inf) for k in KEYS[name] if big in (None, k[1] > 10)
    ])
    return 100 * np.array([
        (1 - np.minimum(spent, BUDGET) / BUDGET).mean(),
        np.isfinite(spent).mean(),
    ])


def by_family(scores: dict) -> np.ndarray:
    """Return the means by family, and their mean."""
    means = [np.mean([scores[p] for p in names], axis=0) for names in FAMILIES.values()]
    return np.array([*means, np.mean(means, axis=0)])


SCORES = {v: {p: score(v, p) for p in KEYS} for v in calls}
MEANS = {v: by_family(s) for v, s in SCORES.items()}


def version_of(method: str) -> str:
    """Return the version of a method with the largest area, all families together."""
    first_runs = {r["v"] for r in rows}
    versions = [v for v in first_runs if v.split(":")[0].rstrip("0123456789") == method]
    return max(versions, key=lambda v: MEANS[v][-1, 0])


VERSIONS = {m: version_of(m) for m in METHODS}
VERSIONS |= {m: f"pilot-{m}:raw" for m in PILOTS}

# The bootstrap draws the functions: the three forms of one together, and the others.
rng = np.random.default_rng(0)
first, second = (rng.integers(8, size=(20000, 8)) for _ in range(2))
GROUPS = [
    [next(p for p in FAMILIES[f] if p.split("_")[0] == t) for t in problems.TERMS]
    for f in ("separable", "slight", "rotated")
]


def difference(ours: str, other: str, level: float) -> np.ndarray:
    """Return, by family, the difference, and the ends of its interval."""
    delta = {p: SCORES[ours][p] - SCORES[other][p] for p in KEYS}
    parts = [np.array([delta[p] for p in names])[first].mean(1) for names in GROUPS]
    parts.append(np.array([delta[p] for p in FAMILIES["other"]])[second].mean(1))
    parts.append(np.mean(parts, axis=0))
    ends = [np.percentile(b, [50 * level, 100 - 50 * level], axis=0) for b in parts]
    return np.concatenate([by_family(delta)[:, None], ends], axis=1)


def permutation(ours: str, other: str, names: list[str]) -> float:
    """Return the exact two-sided p-value of the difference of area, over the signs."""
    delta = np.array([SCORES[ours][p][0] - SCORES[other][p][0] for p in names])
    signs = np.array(list(itertools.product((1, -1), repeat=len(delta))))
    return float((abs(signs @ delta) >= abs(delta.sum()) - 1e-9).mean())


def whole(x: float) -> int:
    """Round to the nearest integer, halves upwards."""
    return int(np.floor(x + 0.5 + 1e-9))


def signed(x: float) -> str:
    """Return a signed number with a true minus."""
    return f"${x:+.1f}$"


def write(name: str, lines: list[str]) -> None:
    """Write the rows of a table."""
    (ROOT / "tables" / f"{name}.tex").write_text("".join(f"{x} \\\\\n" for x in lines))


data: dict = {"versions": VERSIONS, "means": {}, "differences": {}, "permutations": {}, "problems": {}}
for table, methods, level in (
    ("families", METHODS, 0.05),
    ("pilots", PILOTS, 0.05 / 8),
):
    ours = next(iter(methods))
    order = sorted(methods, key=lambda m: -MEANS[VERSIONS[m]][-1, 0])
    lines, differences = [], []
    for m in order:
        v = VERSIONS[m]
        cells = [f"{a:.1f} & {whole(s)}" for a, s in MEANS[v]]
        lines.append(" & ".join([methods[m][0], *cells]))
        data["means"][f"{table}:{m}"] = {
            "all": MEANS[v].round(3).tolist(),
            "small": by_family({p: score(v, p, False) for p in KEYS}).round(3).tolist(),
            "large": by_family({p: score(v, p, True) for p in KEYS}).round(3).tolist(),
            "runs": len(calls[v]),
            # The median duration of a run, in seconds, in each dimension.
            "seconds": [
                round(float(np.median([r["t"] for r in rows if r["v"] == v and (r["n"] > 10) == big and r["t"] is not None])), 1)
                for big in (False, True)
            ],
        }
        if m != ours:
            d = difference(VERSIONS[ours], v, level)
            data["differences"][f"{table}:{m}"] = d.round(3).tolist()
            data["permutations"][f"{table}:{m}"] = {
                family: round(permutation(VERSIONS[ours], v, names), 4)
                for family, names in FAMILIES.items()
            }
            # The two lines of a method: the difference, then its interval.
            bold = lambda c: rf"\textbf{{{c[0, 0]:+.1f}}}" if c[1, 0] > 0 else f"{c[0, 0]:+.1f}"  # noqa: E731
            differences.append(
                " & ".join([methods[m][0], *(bold(c).replace("-", "$-$").replace("+", "$+$") for c in d)])
            )
            differences.append(
                " & ".join(["", *(f"[{signed(c[1, 0])}, {signed(c[2, 0])}]" for c in d)])
                + r"\addlinespace[2pt]%"
            )
    write(table, lines)
    (ROOT / "tables" / f"{table}-differences.tex").write_text(
        "".join(
            x.replace(r"\addlinespace[2pt]%", r" \\\addlinespace[2pt]") + "\n"
            if x.endswith("%")
            else f"{x} \\\\\n"
            for x in differences
        )
    )



def cell(c: np.ndarray) -> str:
    """Return a difference, in bold where its interval is above zero."""
    text = f"{c[0, 0]:+.1f}".replace("-", "$-$").replace("+", "$+$")
    return rf"\textbf{{{text}}}" if c[1, 0] > 0 else text


# The origin of the gain and the number of intervals, in the common frame.
lines = []
for m, title in ORIGIN.items():
    v = f"pilot-{m}:raw"
    lines.append(" & ".join([title, *(f"{a:.1f} & {whole(s)}" for a, s in MEANS[v])]))
    data["means"][f"origin:{m}"] = {"all": MEANS[v].round(3).tolist(), "runs": len(calls[v])}
write("origin", lines)
text = ""
for ours, other in COMPARISONS:
    d = difference(f"pilot-{ours}:raw", f"pilot-{other}:raw", 0.05)
    data["differences"][f"origin:{ours}-{other}"] = d.round(3).tolist()
    text += " & ".join([f"{ORIGIN[ours]} $-$ {ORIGIN[other]}", *map(cell, d)]) + " \\\\\n"
    text += " & ".join(["", *(f"[{signed(c[1, 0])}, {signed(c[2, 0])}]" for c in d)])
    text += " \\\\\\addlinespace[2pt]\n"
(ROOT / "tables" / "origin-differences.tex").write_text(text)
lines = []
for count, m in INTERVALS.items():
    v = f"pilot-{m}:raw"
    cells = [f"{a:.1f} & {whole(s)}" for a, s in MEANS[v]]
    if m == "fitted":
        cells.append("")
    else:
        d = difference(v, "pilot-fitted:raw", 0.05 / 4)
        data["differences"][f"intervals:{count}"] = d.round(3).tolist()
        cells.append(f"{cell(d[-1])} [{signed(d[-1, 1, 0])}, {signed(d[-1, 2, 0])}]")
    data["means"][f"intervals:{count}"] = {"all": MEANS[v].round(3).tolist(), "runs": len(calls[v])}
    lines.append(" & ".join([count, *cells]))
write("intervals", lines)
d = difference("oa:raw", "oa40:raw", 0.05)
data["differences"]["iterations:6-40"] = d.round(3).tolist()
data["means"]["iterations:40"] = {"all": MEANS["oa40:raw"].round(3).tolist(), "runs": len(calls["oa40:raw"])}

# From the small to the large dimension, in the common frame.
DROPS = {
    "fitted": "fitted cuts",
    "fitted-values": "values only, no gradient",
    "gpseq": "surrogate",
}
SIDES = {
    m: [{p: score(f"pilot-{m}:raw", p, big) for p in KEYS} for big in (False, True)]
    for m in DROPS
}
lines = []
for m, title in DROPS.items():
    small, large = map(by_family, SIDES[m])
    lines.append(
        " & ".join([title, *(f"{a[0]:.1f} & {b[0]:.1f}" for a, b in zip(small, large, strict=True))])
    )
    SCORES[f"loss:{m}"] = {p: SIDES[m][0][p] - SIDES[m][1][p] for p in KEYS}
    data["means"][f"dimension:{m}"] = {
        "all": small.round(3).tolist(), "large": large.round(3).tolist(), "runs": 320
    }  # fmt: skip
write("dimension", lines)
for m in ("fitted-values", "gpseq"):
    d = difference(f"loss:{m}", "loss:fitted", 0.05)
    data["differences"][f"dimension:{m}"] = d.round(3).tolist()
    print("loss of", m, "minus that of the fitted cuts", d[:, :, 0].round(1).tolist())

# The runs solved on each problem, for each dimension, of five.
lines = []
for family, names in FAMILIES.items():
    lines.append(rf"\multicolumn{{13}}{{l}}{{\emph{{{TITLES[family]}}}}}")
    for p in names:
        name = NAMES[p if p.startswith("beam") else p.split("_")[0]]
        if family == "slight":
            name += ", turned" if p.endswith("tilted") else ", coupled"
        counts = [
            [round(score(VERSIONS[m], p, big)[1] / 20) for big in (False, True)]
            for m in METHODS
        ]
        data["problems"][p] = dict(zip(METHODS, counts, strict=True))
        lines.append(" & ".join([rf"\quad {name}", *(str(c) for pair in counts for c in pair)]))
write("families-problems", lines)
(ROOT / "data" / "families.json").write_text(json.dumps(data, indent=1) + "\n")


def draw(name: str, methods: dict) -> None:
    """Draw the share of the runs solved against the evaluations, by family."""
    figure, axes = plt.subplots(
        2, 2, figsize=(style.WIDTH, 4.7), sharex=True, sharey=True
    )
    grid = np.arange(0, BUDGET + 1, 5)
    for axis, (family, names) in zip(axes.flat, FAMILIES.items(), strict=True):
        keys = [k for p in names for k in KEYS[p]]
        for m, (label, color, line) in reversed(methods.items()):
            spent = np.array([calls[VERSIONS[m]].get(k, np.inf) for k in keys])
            share = [(spent <= x).mean() for x in grid]
            width = 2.0 if m == next(iter(methods)) else 1.2
            axis.plot(grid, share, color=color, ls=line, lw=width, label=label)
        axis.set_title(TITLES[family])
        axis.grid(color="0.9", lw=0.5)
        axis.set_axisbelow(True)
        axis.set_xlim(0, BUDGET)
        axis.set_ylim(0, 1.02)
    figure.supylabel("fraction of the runs solved", fontsize=9)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(
        handles[::-1], labels[::-1], ncols=3, loc="lower center", handlelength=2.6
    )
    bottom = 0.16 + 0.04 * ((len(methods) + 2) // 3 - 2)
    figure.text(0.54, bottom - 0.035, "evaluations", ha="center", fontsize=9)
    figure.tight_layout(rect=(0, bottom - 0.01, 1, 1))
    figure.savefig(ROOT / "figures" / f"{name}.pdf")


draw("profiles_methods", METHODS)
draw("profiles_boxes", PILOTS)
for key, value in data["means"].items():
    print(key, value["runs"], [f"{a:.1f}/{whole(s)}" for a, s in value["all"]])
