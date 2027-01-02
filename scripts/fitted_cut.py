# Copyright 2026 Simone Coniglio
# This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
# International License, http://creativecommons.org/licenses/by-sa/4.0/
"""Draw the coefficients of a fitted cut and of a sensitivity cut: an illustration, not a result.

Usage: ``python scripts/fitted_cut.py <integrated> <package>``, with ``<integrated>`` as for
``families.py`` and ``<package>`` the directory ``src`` of the branch ``release/2.0.0``.
The splines are those of the package. The ten boxes of the initial cover are solved by at most
six points of SLSQP for a separable function of two variables, the one named ``sines``.
"""

from __future__ import annotations

import sys
import types
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).parent))
import style  # noqa: E402
from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

source, package = map(Path, sys.argv[1:3])
M, N, POINTS = 10, 2, 6


class _Stub(types.ModuleType):
    __path__: list = []

    def __getattr__(self, name: str) -> type:
        return type(name, (), {})


for name in (
    "benchmarks",
    "benchmarks.problems",
    "gemseo_bilevel_outer_approximation",
    "gemseo_bilevel_outer_approximation.algos",
    "gemseo_bilevel_outer_approximation.algos.opt",
    "gemseo_bilevel_outer_approximation.algos.opt.core",
    "gemseo_bilevel_outer_approximation.algos.opt.core.outer_approximation_optimizer",
    "gemseo_box_subdivision._highs_limit",
):
    sys.modules[name] = _Stub(name)
parent = types.ModuleType("gemseo_box_subdivision")
parent.__path__ = [str(package / "gemseo_box_subdivision")]
sys.modules["gemseo_box_subdivision"] = parent
sys.path.insert(0, str(source))
from families import Sum  # noqa: E402
from gemseo_box_subdivision._fitted_master import Splines  # noqa: E402
from gemseo_box_subdivision._surrogate_master import create_covering_boxes  # noqa: E402

problem = Sum("sines", N, "separable")
low, width = problem.low, problem.high - problem.low


class Memory:
    sizes = np.array([M] * N)

    def __init__(self) -> None:
        self.positions, self.values, self.gradient_positions, self.gradients = [], [], [], []


class Enough(Exception):
    pass


memory, boxes = Memory(), []
for z in create_covering_boxes(np.array([4, 2]), memory.sizes, 1):
    found = [np.inf, None, None]
    count = [0]

    def value(t: np.ndarray, z=z, found=found, count=count) -> float:
        if count[0] == POINTS:
            raise Enough
        count[0] += 1
        u = (z + t) / M
        y = problem(low + width * u)[0]
        memory.positions.append(u)
        memory.values.append(y)
        if y < found[0]:
            found[:] = y, u, width * problem(low + width * u)[1]
        return y

    def slope(t: np.ndarray, z=z) -> np.ndarray:
        u = (z + t) / M
        g = width * problem(low + width * u)[1]
        memory.gradient_positions.append(u)
        memory.gradients.append(g)
        return g / M

    try:
        minimize(value, np.full(N, 0.5), jac=slope, method="SLSQP", bounds=[(0, 1)] * N)
    except Enough:
        pass
    boxes.append((z, *found))

splines = Splines(memory)
splines.update()
w = splines.fit(None, np.inf, 0.1)
minima, where = (x.reshape(N, M) for x in splines.tabulate(w))
z, v, u, g = min(boxes, key=lambda b: b[1])
solved = {tuple(b[0]) for b in boxes}
chosen = min(
    ((i, j) for i in range(M) for j in range(M) if (i, j) not in solved),
    key=lambda c: minima[0, c[0]] + minima[1, c[1]],
)
optimum = (problem.place - low) / width
print("best box solved", z, "chosen", chosen, "box of the optimum", (optimum * M).astype(int))

grid = np.linspace(0, 1, 801)
parts = splines._Splines__evaluate(np.array([grid, grid]).T, 0)
blocks = splines._Splines__blocks
figure, axes = plt.subplots(
    1, 3, figsize=(style.WIDTH, 2.75), gridspec_kw={"width_ratios": [1, 1, 1.0]}
)
for j, axis in enumerate(axes[:2]):
    at = lambda s: splines._Splines__evaluate([np.full(N, s)], 0)[0, blocks[j]] @ w[blocks[j]]  # noqa: E731, B023
    zero = at(u[j])
    x = np.tile(u, (len(grid), 1))
    x[:, j] = grid
    true = np.array([problem(low + width * p)[0] for p in x]) - v
    axis.plot(grid, true, color="0.78", lw=4, label="objective")
    axis.plot(grid, parts[:, blocks[j]] @ w[blocks[j]] - zero, color=style.BLUE, lw=1.2, label="spline")
    for k in range(M):
        axis.plot(
            [k / M, (k + 1) / M],
            [minima[j, k] - zero] * 2,
            color=style.RED,
            lw=2.2,
            solid_capstyle="butt",
            label="fitted coefficients" if not k else None,
        )
    # The slope with respect to an interval k moves the box, the position in it being kept.
    inside = u[j] * M - z[j]
    axis.plot(
        (np.arange(M) + 0.5) / M,
        g[j] * ((np.arange(M) + inside) / M - u[j]),
        color=style.RED,
        ls="",
        marker="o",
        ms=3.5,
        mfc="white",
        label="sensitivity coefficients",
    )
    bottom = min(true.min(), (minima[j] - zero).min()) - 0.9
    points = np.array(memory.positions)[:, j]
    axis.plot(points, np.full(len(points), bottom + 0.15), "|", color=style.BLACK, ms=4, mew=0.6, label="points computed")
    axis.axvspan(z[j] / M, (z[j] + 1) / M, color="0.93", lw=0, zorder=0)
    axis.set_ylim(bottom, 4.6)
    axis.set_xlim(0, 1)
    axis.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
    axis.set_xlabel(f"variable {j + 1}")
axes[0].set_ylabel("change of the objective")
axes[1].set_yticklabels([])
X, Y = np.meshgrid(grid[::4], grid[::4])
Z = np.array([[problem(low + width * np.array([a, b]))[0] for a, b in zip(p, q, strict=True)] for p, q in zip(X, Y, strict=True)])
axis = axes[2]
axis.contourf(X, Y, Z, 12, cmap="Greys_r", alpha=0.55)
for k in range(1, M):
    axis.axhline(k / M, color="white", lw=0.4, zorder=1.5)
    axis.axvline(k / M, color="white", lw=0.4, zorder=1.5)
for b in boxes:
    axis.add_patch(Rectangle(b[0] / M, 1 / M, 1 / M, fill=False, ec=style.BLACK, lw=0.9, zorder=3))
axis.add_patch(Rectangle(z / M, 1 / M, 1 / M, color=style.BLACK, alpha=0.6, lw=0))
axis.add_patch(Rectangle(np.array(chosen) / M, 1 / M, 1 / M, fill=False, ec=style.RED, lw=2, zorder=4))
axis.plot(*optimum, "*", color=style.YELLOW, ms=8, mec=style.BLACK, mew=0.4, zorder=5)
axis.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
axis.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
axis.set_xlabel("variable 1")
axis.set_ylabel("variable 2")
axis.set_aspect("equal")
handles, labels = axes[0].get_legend_handles_labels()
figure.legend(handles, labels, ncols=5, loc="lower center", handlelength=1.6, columnspacing=1.2)
figure.tight_layout(rect=(0, 0.08, 1, 1))
figure.savefig(Path(__file__).parent.parent / "figures" / "fitted_cut.pdf")
