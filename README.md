# Sharplight website

Source of the Sharplight website (Jekyll), published with GitHub Pages.

## Go-live checklist (sharplight.dev)

Do this only when the site is completely finished.

1. In `_config.yml` set `url: https://sharplight.dev` and `baseurl: ""` (currently `https://infernitytech.github.io` and `/sharplight-website`).
2. Add a `CNAME` file containing `sharplight.dev` at the repository root (and set the custom domain in the repository's Pages settings).
3. Configure DNS (apex A/AAAA records to GitHub Pages, or ALIAS) and enable "Enforce HTTPS".

## Google Analytics (#2602)

Off until a measurement id is set. To turn it on:

1. In the GA4 property: Admin → Data collection and modification → Data retention: event data **14 months** (or change
   `analytics.retention_months` in `_config.yml` to match — `/privacy/` states that value). Leave Google signals off.
2. Admin → Custom definitions → create event-scoped custom dimensions for the download parameters: `download_type`,
   `file_name`, `platform`, `channel`, `package_kind`, `placement` (and `command` for install-command copies).
3. Admin → Events: mark `sharplight_download` as a key event. Optional: in the web stream's enhanced measurement turn off
   "File downloads", which would count .exe / .zip / .pkg clicks a second time as `file_download`.
4. Set `analytics.ga_id: "G-XXXXXXXXXX"` in `_config.yml`, build, check the banner and `/privacy/#analytics`, commit.

Local check with an id, without committing it: put `analytics: { ga_id: "G-TEST123" }` in a file `_ga-test.yml` and run
`bundle exec jekyll build --config _config.yml,_ga-test.yml`.

## Benchmarks (refresh after the engine publishes a report)

The benchmark pages (`benchmarks.md`, `docs/benchmark-methodology.md`) and the home / Sharplight Server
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
| `llm_bars` | #1444 bar charts of the LLM matrix (Gemma 4 E4B, Qwen3.8-27B; CUDA / Vulkan / Metal) | section "Language models, one request at a time", the teaser's chart |
| `serving` | #1945 many requests at once (with the cells re-run in #2288 and #2828) | section "Many requests at once" |
| `vit` | #1493 ONNX vision transformers against ONNX Runtime / TensorRT (#1491's matrix plus the Mac mini) | section "ONNX models", "Vision transformers" |
| `onnx` | #2439 summary: its table of the broad ONNX set (§99.5) against ONNX Runtime's CUDA / TensorRT EPs | section "ONNX models", "More ONNX models" |

**Only level-or-ahead comparisons, as bar charts only (#2458, owner decisions).** For every chart the script builds a `grid`:
one cell per comparison (Sharplight against the fastest other engine of the same file / bit width and backend or device),
classed with the engine reports' ±5 % band (`BAND`; ahead / level / behind, same rule as sharplight-server
`bench/s1945/tally.py`). Cells that are behind are not written to `_data/bench`. The engine's own chart is copied only where
it is a bar chart whose comparisons are all shown (the #1444 bars); every other chart is drawn by the script from the grid
(`grid_chart`: one pair of bars per shown cell, scaled within the pair, in the engine charts' look and colours). The pages
have no numbers tables, no counts of shown / measured comparisons and no links to the engine reports; the script prints the
counts when it runs. `/benchmarks/technical/` redirects to `/benchmarks/` (`benchmarks-technical.html`). A new report layout
needs its own grid function (`GRIDS`).

A newer report of the same kind gets a new issue number: sync it with e.g. `--report llm_bars=1520` and change the default in
`DEFAULT_REPORTS` of the script. Reports that don't exist yet are skipped and their sections stay hidden. `--only KEY` (repeatable) syncs
some keys only, e.g. to refresh `llm_bars` / `serving` without publishing a report nobody has reviewed for the site yet.

Local build: `bundle exec jekyll build` (Ruby ≥ 3). The claim (`_includes/benchmark-claim.html`) is the owner's wording
"Ultra fast inference" (#2458), without counts; never "the fastest".
