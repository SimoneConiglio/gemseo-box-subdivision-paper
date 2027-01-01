# Copyright 2026 Simone Coniglio
# This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
# International License, http://creativecommons.org/licenses/by-sa/4.0/
"""The style of the figures, that of ``benchmarks/figure_style.py`` in the code repository."""

import matplotlib as mpl

mpl.use("pgf")

BLUE, RED, GREEN, YELLOW = "#257de0", "#bf0000", "#1baf7a", "#eda100"
PURPLE, GRAY, BLACK = "#c04fae", "0.55", "0.15"
WIDTH = 6.3
"""The width of the text, in inches."""

mpl.rcParams.update({
    "pgf.texsystem": "pdflatex",
    "pgf.rcfonts": False,
    "pgf.preamble": r"\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{amsmath}",
    "font.family": "serif",
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "legend.frameon": False,
    "axes.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "lines.linewidth": 1.4,
})
