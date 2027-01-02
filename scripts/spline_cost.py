# Copyright 2026 Simone Coniglio
# This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
# International License, http://creativecommons.org/licenses/by-sa/4.0/
"""Time one fit of the splines against the number of variables.

Usage: ``OPENBLAS_NUM_THREADS=1 python scripts/spline_cost.py <package>``, with ``<package>`` the
directory ``src`` of the version 2.0.0 of the package, installed with its dependencies.

The splines are those of the package, with ten intervals per variable, fitted to the values and
gradients of a separable function at random points. The same system is also solved by blocks, one per
variable, the values being a correction of rank the number of points. The median of three
repetitions is written in ``data/spline_cost.json`` and ``tables/spline-cost.tex``.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.linalg import cho_factor
from scipy.linalg import cho_solve

sys.path.insert(0, sys.argv[1])
from gemseo_box_subdivision._fitted_master import Splines  # noqa: E402

ROOT = Path(__file__).parent.parent
M = 10


def fit_by_blocks(s: Splines, f: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Return the coefficients of the global fit, from one factorization per variable."""
    values, slopes = s._Splines__values, s._Splines__slopes
    middle = np.median(f)
    spread = middle - f.min()
    weights = 1 / (1 + ((f - middle).clip(0) / (3 * spread)) ** 2)
    scale = np.minimum(f, middle + 3 * spread).std()
    root, total = np.sqrt(weights), weights.sum()
    centred = (values - (weights @ values) / total) * root[:, None]
    target = root * (f - weights @ f / total) / scale
    small, start, parts = np.eye(len(f)), np.zeros(values.shape[1]), []
    for j, block in enumerate(s._Splines__blocks):
        width = block.stop - block.start
        second = np.diff(np.eye(width), 2, axis=0)
        basis = slopes[:, block]
        factor = cho_factor(basis.T @ basis + 0.1 * second.T @ second + 1e-4 * np.eye(width))
        start[block] = cho_solve(factor, basis.T @ (g[:, j] / M / scale))
        parts.append(cho_solve(factor, centred[:, block].T))
        small += centred[:, block] @ parts[-1]
    dual = cho_solve(cho_factor(small), target - centred @ start)
    return scale * (start + np.concatenate([p @ dual for p in parts]))


rows = []
for n in (10, 20, 50, 100):
    row = {"n": n, "unknowns": n * (6 * M + 3)}
    row["megabytes"] = round(8 * row["unknowns"] ** 2 / 1e6)
    for n_points in (1000, 2500):
        rng = np.random.default_rng(0)
        x, c = rng.random((n_points, n)), rng.random(n)
        f = 20 * ((x - c) ** 2).sum(axis=1) + np.cos(40 * x).sum(axis=1)
        g = 40 * (x - c) - 40 * np.sin(40 * x)
        memory = SimpleNamespace(
            sizes=np.full(n, M), positions=list(x), values=list(f),
            gradients=list(g), gradient_positions=list(x),
        )  # fmt: skip
        s = Splines(memory)
        s.update()
        times = {"full": [], "blocks": []}
        for _ in range(3):
            start = time.perf_counter()
            full = s.fit(None, np.inf, 0.1)
            times["full"].append(time.perf_counter() - start)
            start = time.perf_counter()
            blocks = fit_by_blocks(s, f, g)
            times["blocks"].append(time.perf_counter() - start)
        assert abs(full - blocks).max() < 1e-6 * abs(full).max()
        row |= {f"{k}_{n_points}": round(float(np.median(v)), 3) for k, v in times.items()}
    print(row, flush=True)
    rows.append(row)
(ROOT / "data" / "spline_cost.json").write_text(json.dumps(rows, indent=1) + "\n")
keys = ("full_1000", "full_2500", "blocks_1000", "blocks_2500")
(ROOT / "tables" / "spline-cost.tex").write_text("".join(
    " & ".join([str(r["n"]), str(r["unknowns"]), str(r["megabytes"]), *(f"{r[k]:.2f}" for k in keys)])
    + " \\\\\n"
    for r in rows
))
