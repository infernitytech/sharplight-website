# Sharplight website

Source of the Sharplight website (Jekyll), published with GitHub Pages.

## Go-live checklist (sharplight.dev)

Do this only when the site is completely finished.

1. In `_config.yml` set `url: https://sharplight.dev` and `baseurl: ""` (currently `https://infernitytech.github.io` and `/sharplight-website`).
2. Add a `CNAME` file containing `sharplight.dev` at the repository root (and set the custom domain in the repository's Pages settings).
3. Configure DNS (apex A/AAAA records to GitHub Pages, or ALIAS) and enable "Enforce HTTPS".

## Benchmarks (refresh after the engine publishes a report)

The benchmark pages (`benchmarks.md`, `docs/benchmark-methodology.md`) and the home / enterprise
teaser (`_includes/benchmark-teaser.html`) render only synced data — never type numbers into them by hand.

```bash
# with the engine repository checked out next to this one (../sharplight, on an up-to-date main)
python3 scripts/sync-benchmarks.py            # or --engine <path>; --report KEY=ISSUE to add / replace a report
git diff --stat _data/bench assets/benchmarks  # review, build, commit
```

`scripts/sync-benchmarks.py` (standard library only) reads `docs/benchmarks/<issue>.md` and its `<issue>/*.svg` charts in the
engine repository, copies the charts to `assets/benchmarks/<key>/` and writes `_data/bench/<key>.json` (structure, numbers
tables, tallies computed from the tables, and the engine commit / URL of the report). It refuses reports with uncommitted
changes. Report keys:

| key | engine report | shown |
|---|---|---|
| `llm` | #1392 same-file report (Gemma 4 E4B, Qwen3.8-27B; CUDA / Vulkan / Metal); its line charts are not shown | the claim sentence and the teaser's tiles |
| `llm_bars` | #1444, the same numbers as bar charts | section "Language models, one request at a time", the teaser's chart |
| `serving` | #1945 many requests at once (with the cells re-run in #2288) | section "Many requests at once" |
| `vit` | #1493 ONNX vision transformers against ONNX Runtime / TensorRT (#1491's matrix plus the Mac mini) | section "ONNX models", "Vision transformers" |
| `onnx` | #2439 summary: its table of the broad ONNX set (§99.5) against ONNX Runtime's CUDA / TensorRT EPs | section "ONNX models", "More ONNX models" |

**Only level-or-ahead comparisons are shown (#2458).** For every chart the script builds a `grid`: one cell per comparison
(Sharplight against the fastest other engine of the same file / bit width and backend or device), classed with the engine
reports' ±5 % band (`BAND`; ahead / level / behind, same rule as sharplight-server `bench/s1945/tally.py`). Cells that are
behind are not written to `_data/bench`. A chart is copied and drawn only when all of its cells are shown (`complete`);
otherwise the page renders the shown cells as a table (`_includes/benchmark-grid.html`). The reports' full numbers tables
are not copied; every section prints "Shown: N of M comparisons" and links the engine report. `/benchmarks/technical/`
redirects to `/benchmarks/` (`benchmarks-technical.html`). A new report layout needs its own grid function (`GRIDS`).

A newer report of the same kind gets a new issue number: sync it with e.g. `--report llm=1520` and change the default in
`DEFAULT_REPORTS` of the script. Reports that don't exist yet are skipped and their sections stay hidden. `--only KEY` (repeatable) syncs
some keys only, e.g. to refresh `llm` / `llm_bars` / `serving` without publishing a report nobody has reviewed for the site yet.

Local build: `bundle exec jekyll build` (Ruby ≥ 3). The claim sentence ("one of the fastest ...") lives in
`_includes/benchmark-claim.html`; it must always name the engines, models and hardware and link the charts, and never say
"the fastest" without a qualifier.
