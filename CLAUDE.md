# sharplight-website: notes for agents

Jekyll 4 site, published with GitHub Pages; the repository is public, so only public content.

## Build and check

- Fedora's system Ruby can't build the native gems (no ruby-devel), so build in a container:
  `podman run --rm -v "$PWD":/site:Z -w /site docker.io/library/ruby:3.3 bash -c 'bundle config set --local path /site/.vendor-podman && bundle install && bundle exec jekyll build'`
  (`.vendor-podman/` is git-ignored).
- Internal links: `python3 scripts/check-links.py _site /sharplight-website`.
- Benchmarks: `python3 scripts/sync-benchmarks.py` (engine checkout at `../sharplight`) copies the engine's benchmark
  reports (charts + numbers + source commit) into `assets/benchmarks/<key>/` and `_data/bench/<key>.json`; the pages
  (`benchmarks*.md`, `_includes/benchmark-*.html`) render only that data. Keys and refresh steps: README.md.
- Charts are always the engine's bar charts (`llm_bars`, #1444 style), never the #1392 line charts; `llm` supplies only
  the same-file claim / tiles / summary and the per-file tables (`files=` of `benchmark-report.html`).
- Data: `scripts/sync-data.py` (catalog, Studio releases), `scripts/sync-icons.py` (icon set from the engine's
  `design/icons.json` into `_data/icons.json`; draw with `{% include icon.html name="bolt" %}`).

## Layout and components

- Navigation: `_data/nav.yml` (Product / Studio / Enterprise / Benchmarks / Docs). The Download button and the theme
  toggle are in `_includes/header.html`.
- Layouts: `home` (index.md: hero, proof, pillars, products, prose, CTA band, all driven by front matter), `enterprise`
  (enterprise.md: hero with `headline`, `hero_points`, `closing`; the body is HTML sections), `page`, `doc`.
- Section components in `assets/css/site.css`: `.section` / `.section-alt`, `.eyebrow`, `.benefits` + `.benefit`
  (`.benefits.three` for 3 columns), `.cta-band`, `.faq`, `.steps`, `.diagram` (`.dia-wide` desktop SVG, `.dia-tall`
  under 700 px). Colors come only from the CSS custom properties (Studio's design tokens, `sharplight/design/tokens.json`).
- Models page (`models.md`): `_includes/models-browser.html` renders every catalog entry as a table row at build time;
  `assets/js/models.js` adds the per-task tabs (one per `_data/kinds.yml` kind with entries; the hidden task `<select>`
  stays the no-JS fallback and the state), the word-AND search over each row's `data-q`, and keeps `?kind=&q=…` in the URL.
- Benchmark numbers are never typed into pages. `_includes/benchmark-proof.html` shows the teaser (`benchmark-teaser.html`,
  data synced from the engine repo) and falls back to a sentence without numbers when `_data/bench/llm.json` is missing.
- Claims: "one of the fastest inference engines we measured", always naming the comparison and linking /benchmarks/;
  never "the fastest". Enterprise copy only promises what sharplight-server's README and docs/ describe; no customer
  names, prices, internal hostnames or dates.
