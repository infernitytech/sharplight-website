# Sharplight website

Source of the Sharplight website (Jekyll), published with GitHub Pages.

## Go-live checklist (sharplight.dev)

Do this only when the site is completely finished.

1. In `_config.yml` set `url: https://sharplight.dev` and `baseurl: ""` (currently `https://infernitytech.github.io` and `/sharplight-website`).
2. Add a `CNAME` file containing `sharplight.dev` at the repository root (and set the custom domain in the repository's Pages settings).
3. Configure DNS (apex A/AAAA records to GitHub Pages, or ALIAS) and enable "Enforce HTTPS".

## Benchmarks (refresh after the engine publishes a report)

The benchmark pages (`benchmarks.md`, `benchmarks-technical.md`, `docs/benchmark-methodology.md`) and the home / enterprise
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
| `llm` | #1392 same-file report (Gemma 4 E4B, Qwen3.8-27B; CUDA / Vulkan / Metal); its line charts are not shown | claim, tiles, same-file summary and the per-file tables on /benchmarks/technical/ |
| `llm_bars` | #1444, the same numbers as bar charts | every chart: /benchmarks/, /benchmarks/technical/ (with its numbers tables), the teaser |
| `serving` | #1945 many requests at once (the #1452 matrix re-run after #1918 / #1942; #1452 itself was never published: its prefix-cache caveat) (cells re-run in #2288 merged in; their rows say "(#2288)") | section "Many requests at once" |
| `vit` | #1491 vision transformers / ONNX (not published yet) | section "Vision models (ONNX)", once the file exists |

A newer report of the same kind gets a new issue number: sync it with e.g. `--report llm=1520` and change the default in
`DEFAULT_REPORTS` of the script. Reports that don't exist yet are skipped and their sections stay hidden. `--only KEY` (repeatable) syncs
some keys only, e.g. to refresh `llm` / `llm_bars` / `serving` without publishing a report nobody has reviewed for the site yet.

Local build: `bundle exec jekyll build` (Ruby ≥ 3). The claim sentence ("one of the fastest ...") lives in
`_includes/benchmark-claim.html`; it must always name the engines, models and hardware and link the charts, and never say
"the fastest" without a qualifier.
