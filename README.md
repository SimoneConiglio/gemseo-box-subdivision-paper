<!--
 Copyright 2026 Simone Coniglio

 This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
 International License. To view a copy of this license, visit
 http://creativecommons.org/licenses/by-sa/4.0/ or send a letter to Creative
 Commons, PO Box 1866, Mountain View, CA 94042, USA.
-->

# Manuscript: box subdivision for multimodal design optimization

*Box subdivision for multimodal design optimization: outer approximation with
cuts fitted to values and gradients*

The design space is divided into boxes, and a mixed-integer linear master
problem selects those in which a local optimization is run. The cuts of this
master are fitted to every value and gradient computed. On separable and nearly
separable objectives the method is far better than cuts written from the sensitivity (its first version), a
surrogate, other solvers for the boxes and global optimizers, but a simple
search one variable at a time does almost as well, and no advantage is shown on
problems without this structure.

Target journal: *Structural and Multidisciplinary Optimization* (Springer
Nature).

## Links

| material | link |
|----------|------|
| Manuscript (PDF) | [main.pdf](https://github.com/SimoneConiglio/gemseo-box-subdivision-paper/blob/main/main.pdf) |
| Slides of the talk (HTML) | [index.html](https://simoneconiglio.github.io/gemseo-box-subdivision-talk/presentation/index.html) |
| The method on one slide (PowerPoint) | [one-pager.pptx](https://github.com/SimoneConiglio/gemseo-box-subdivision-talk/raw/main/presentation/one-pager.pptx) |
| Narrated video (MP4, 27 min) | [box_subdivision.mp4](https://simoneconiglio.github.io/gemseo-box-subdivision-talk/video/box_subdivision.mp4) |
| Code, documentation and experiments | [gemseo-box-subdivision](https://github.com/SimoneConiglio/gemseo-box-subdivision) |

## Building

Build: `latexmk -pdf main.tex`. The appendices are in `main.tex`.
`main.pdf` is built from these sources; rebuild it after changing them.

- Without `sn-jnl.cls` the manuscript falls back to the `article` class for
  proofreading.
- For submission, download the Springer Nature LaTeX template from the journal's
  submission guidelines and copy `sn-jnl.cls` and `sn-basic.bst` here;
  `main.tex`
  then switches to the journal class automatically.
- The `response_to_review*.md` and `review_round3.md` files concern the former
  version of the manuscript, centred on the surrogate master.

The links to the slides and to the video lead to the former version.

## Tables and figures

The method and the experiments are in the code repository,
[gemseo-box-subdivision](https://github.com/SimoneConiglio/gemseo-box-subdivision);
the runs of the article are in `benchmarks/integrated` of its branch
`feat/integrated-cuts`. The package itself, with the fitted cuts, is on the
branch `release/2.0.0`. With these branches in `RUNS` and `PACKAGE`, and NumPy,
SciPy and Matplotlib installed:

```shell
python scripts/families.py RUNS/benchmarks/integrated
python scripts/fitted_cut.py RUNS/benchmarks/integrated PACKAGE/src
```

| file | source |
|------|--------|
| `tables/families*.tex`, `tables/pilots*.tex`, `figures/profiles_*.pdf`, `data/families.json` | `families_main.jsonl.gz` and `families_pilots.jsonl.gz`, by `scripts/families.py` |
| `tables/origin*.tex`, `tables/intervals.tex`, `tables/dimension.tex` | `families_origin.jsonl.gz`, `intervals_coarse.jsonl.gz` and `intervals_fine.jsonl.gz`, by `scripts/families.py` |
| `tables/spline-cost.tex`, `data/spline_cost.json` | durations measured by `scripts/spline_cost.py` with the package |
| `figures/fitted_cut.pdf` | illustration computed by `scripts/fitted_cut.py` with the package |
| `tables/masters.tex` (Appendix E), `figures/subdivision.pdf` | scripts of `REPLICATION.md` of the code repository; the rows of the table are renamed here |

The other numbers of the text come from files of `benchmarks/integrated`:

| section | source |
|---------|--------|
| hypotheses, results by family | `PROTOCOL3.md` |
| numbers by dimension and durations | `data/families.json` of this repository |
| earlier tests | `NOTES.md`, `PROTOCOL.md`, `PROTOCOL2.md` |
| beams, mechanisms (Appendix D) | `NOTES.md`, `PROTOCOL2.md` |
| domes | `DOMES.md` |
| cantilever | `benchmarks/shards/surrogate/cantilever/*_design_10*.json`, same branch |
