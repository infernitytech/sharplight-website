# sharplight-website: notes for agents

Jekyll 4 site, published with GitHub Pages; the repository is public, so only public content.

## Build and check

- Fedora's system Ruby can't build the native gems (no ruby-devel), so build in a container:
  `podman run --rm -v "$PWD":/site:Z -w /site docker.io/library/ruby:3.3 bash -c 'bundle config set --local path /site/.vendor-podman && bundle install && bundle exec jekyll build'`
  (`.vendor-podman/` is git-ignored).
- Internal links: `python3 scripts/check-links.py _site /sharplight-website`.
- Benchmarks: `python3 scripts/sync-benchmarks.py` (engine checkout at `../sharplight`) copies the engine's benchmark
  reports (numbers + source commit, charts) into `_data/bench/<key>.json` and `assets/benchmarks/<key>/`; the pages
  (`benchmarks.md`, `_includes/benchmark-*.html`) render only that data. Keys and refresh steps: README.md.
- The benchmark page (owner decisions on #2458): only comparisons where Sharplight is ahead of or level with (±5 %) the
  fastest other engine; comparisons as bar charts only (no numbers tables, no line charts); no counts of shown / measured
  comparisons and no links to the engine reports. The script filters and draws: the engine's #1444 bar charts where all their
  comparisons are shown, its own pair-bar charts (`grid_chart`) everywhere else; nothing that is behind in `_data/bench`.
  The page keeps its one-paragraph statement of what it shows. One page: `/benchmarks/technical/` only redirects.
- Benchmark metrics (owner request #2612, for non-technical readers): every chart and caption shows only **tokens per
  second** or **latency in ms**. No decode / prefill (say "writing the answer" / "reading the prompt"), no TTFT / ITL /
  p99 / percentiles, no images/s, no streams / closed loop / Poisson (say "N users at once", "arriving at random", "long
  prompts"). `sync-benchmarks.py` does it: serving compares tokens/s and TTFT p50 only (`SERVING_COLS`), vision
  transformers show the median latency of one request of 1 / 8 / 32 images (`batches_grid`), ONNX "Latency (ms)".
  The jargon may stay in `docs/benchmark-methodology.md` (for engineers).
- Benchmark tabs (#2463): the sections are category tabs (Language models, Many requests (Server), ONNX vision transformers,
  More ONNX models), each with sub-tabs per model / chart group (`benchmark-report.html tabs=true`; the tab shows a short
  label, the panel heading the full name). Generic `assets/js/tabs.js` (page front matter `scripts: [tabs.js]`): every
  `[data-tabs]` gets a tab list from its direct `[data-tab-panel data-tab-label]` children, a `#hash` inside a panel opens
  it, a chosen tab writes its panel id to the URL; without JS all panels show one after another. Styles: `.tablist` in site.css.
- Data: `scripts/sync-data.py` (catalog, Studio releases), `scripts/sync-icons.py` (icon set from the engine's
  `design/icons.json` into `_data/icons.json`; draw with `{% include icon.html name="bolt" %}`).
- Design tokens: `scripts/sync-tokens.py` copies the engine's generated `src/Sharplight.DesignTokens/wwwroot/sharplight-tokens.css`
  to `assets/css/tokens.css` (never edit it by hand; change `design/tokens.json` in the engine and re-sync).
- Mac mini: Homebrew's Ruby, `PATH=/opt/homebrew/opt/ruby@3.3/bin:$PATH bundle install && bundle exec jekyll build`
  (set `bundle config set --local path <dir outside the repo>` first; the system Ruby 2.6 is too old).
- No Ruby/podman on a machine: `micromamba create -p <dir> -c conda-forge ruby=3.3 compilers make` works without root.

## Layout and components

- Navigation: `_data/nav.yml` (Product / Studio / Server / Benchmarks / Docs). The Download button
  and theme toggle are in `_includes/header.html`.
- Layouts: `home` (index.md: hero, proof, pillars, products, prose, CTA band, all driven by front matter), `server`
  (server.md: hero with `headline`, `hero_points`, `closing`; the body is HTML sections), `page`, `doc`.
- Look (#1967 design audit, replaces #1544's "instrument" look): whitespace and type contrast structure the pages.
  Borders, colour and motion only where they show state or hierarchy (focus, hover, selected tab, warnings, table rows);
  no measuring grids, glows, gradient beams, crop marks or decorative animation. No eyebrow labels above headings and no
  auto-numbered sections / cells / nav items; mono type only for code, commands, identifiers and numbers in tables.
  Badges only for non-default states (Early access, planned, gated, a weaker catalog level, the detected download).
  No decorative icons on headings or benefit items; no card grids (benefits are a plain text grid). Copy: plain nouns
  and verbs about the reader's task; no slogans, buzzwords or emoji.
- Colours (except the page / ink pair above), fonts, radii, spacing and shadows come only from `assets/css/tokens.css` (`--sl-*`); `site.css` maps them to
  short aliases (`--bg`, `--text`, `--accent`, `--hair`, ...) and never repeats a token value. Readable accent / semantic
  text is the token colour mixed towards `--text` (`--accent-text`, `--ok`, `--warn`), so one rule works in both themes.
  Literals allowed only for `--page` / `--ink`, the fixed benchmark engine colours (`--e-*`) and the display heading sizes. Weights: the token
  weights (max 600).
- Paper and ink (#2526, owner reference: a light "paper" blog page with serif headings): the page / text colour pair is
  the site's own (`--page` / `--ink` in `site.css`: light `#F3F3F3` / `#15181D`, dark `#000000` / `#F3F3F3`), not Studio's
  app tokens; `--text2`, `--muted`, surfaces, borders and hairlines are the ink mixed into the page at fixed strengths, so
  contrast is the same in both themes. **Light is the default** (owner decision Q109): `data-theme="light"` on `<html>` in
  `_layouts/default.html`, the toggle's saved choice (`sl-theme`) overrides it. h1 / h2, `.pr-title` and `.display` use the
  serif display face (`--display`: Faustina, regular weight, -.02em); h3 and everything else stay Inter. Buttons are pills.
- Faustina (#2526) is self-hosted like Inter: `assets/fonts/faustina-latin-wght.woff2` (Faustina variable from google/fonts
  `ofl/faustina`, wght 400-500, same Latin subset and commands as Inter below, ~25 KB), SIL OFL 1.1 in
  `assets/fonts/Faustina-LICENSE.txt`, preloaded in `head.html`.
- Font (#1557): Inter is self-hosted (`assets/fonts/inter-latin-wght.woff2`, Inter 4.1 variable, wght 400-600 + opsz,
  Latin subset, SIL OFL 1.1 in `assets/fonts/Inter-LICENSE.txt`); `@font-face` in `site.css` (family `Inter`, so the
  token stack `--sl-font-sans` picks it up), preloaded in `head.html`. Regenerate from the release's `InterVariable.ttf`
  with fonttools: `fonttools varLib.instancer InterVariable.ttf wght=400:600 -o lim.ttf`, then `pyftsubset lim.ttf
  --unicodes=<the unicode-range in site.css> --layout-features='*' --flavor=woff2` (needs `brotli`). Characters outside
  the range fall back to system fonts; widen both together if copy needs more. The mono stack stays system fonts.
- Themes and accent: light is the default (#2526; the tokens' own default is dark), `data-theme` on `<html>` (saved in localStorage `sl-theme`, applied
  in `head.html` before paint). The accent is fixed to orange, Studio's Amber palette: `data-accent="amber"` on `<html>`
  in `_layouts/default.html` (#1925; no accent selector, `head.html` deletes the old `sl-accent` key). Everything
  accent-coloured must use `--accent*` / `--sl-color-accent*`, never the hex values.
- Section components in `assets/css/site.css`: `.section` (one column: h2, lead, content), `.benefits` + `.benefit`
  (plain text grid; `.benefits.three`), `.grid` + `.card`, `.product-rows`, `.spec` (key/value strip), `.hero-points`,
  `.fig` (screenshot figure), `.cta-band`, `.faq`, `.steps`, `.diagram` (`.dia-wide` desktop SVG, `.dia-tall` under 700 px).
- Models page (`models.md`): `_includes/models-browser.html` renders every catalog entry as a table row at build time;
  `assets/js/models.js` adds the per-task tabs (one per `_data/kinds.yml` kind with entries; the hidden task `<select>`
  stays the no-JS fallback and the state), the word-AND search over each row's `data-q`, and keeps `?kind=&q=…` in the URL.
- Benchmark numbers are never typed into pages. `_includes/benchmark-proof.html` (home, server.md) shows the teaser
  (`benchmark-teaser.html`: claim, the first #1444 chart, link to /benchmarks/).
- Claim (owner wording, #2458 / #2463): "Ultra fast inference" (`benchmark-claim.html`, the home hero headline, `site.tagline`), without counts
  such as "fastest in N of M tests"; never "the fastest" or "one of the fastest". The home page and tagline also name the
  bindings (Python, Node.js, Rust, C/C++); wherever the home page names them (lead, pillar, "Other languages"
  line) it also says they use the native library Sharplight.Native and need no .NET runtime (#2537). Sharplight Server copy only promises what sharplight-server's README and
  docs/ describe; no customer names, internal hostnames or dates, and no prices except the approved list in `_data/licensing.yml`.
- Server licensing and prices (#1727, #1701): `_includes/licensing.html` (four sections on server.md: meters + the
  per-device table with CU and € per GPU per month, editions with the price row, `#prices` with the price table and the
  calculator `#sizing`, license types) renders from `_data/licensing.yml`; `assets/js/licensing.js` turns hardware rows +
  users into capacity units, the fitting edition, the yearly list price of Standard and Enterprise (CU price, graduated
  user bands, minimum) and a prefilled quote mail (no-JS: the form stays hidden, a `<noscript>` line explains the rule).
  `/pricing/` redirects to `/server/#prices`. Amounts are only typed into `licensing.yml` `prices:` and rendered with
  `{% include eur.html n=... %}` (`count.html` for thousands commas), also in server.md's FAQ. **Published list**
  (owner decision Q79, 2026-12-06): the revised list of sharplight-server `docs/marketing/pricing-revision-2026-12.md`
  (#1725), valid from general availability. Discounts, partner margins, perpetual factors, service-provider and add-on
  prices stay off the site. The model (16 GB capacity units, cap 8, unified memory half, CPU worker 1; named users;
  editions; user bands) comes from sharplight-server `docs/marketing/pricing-licensing-2026-12.md`; change both together.
  Owner decisions P13 / P14 (#2028): Community is 2 GPUs **and** `community.cu` (4) capacity units (the calculator's Community fit
  checks both); the "Users" card says people using a chat assistant of their own on the server count like users of ours.
- Sharplight Server page (#2608, owner request): the product page is `server.md` at `/server/`, called "Sharplight Server"
  everywhere (nav entry "Server"); it is not called the "Enterprise page" any more, because Community is a free edition —
  "Enterprise" names only the edition. `/enterprise/` and `/enterprise/gdpr/` are redirect stubs (`enterprise.html`,
  `enterprise-gdpr.html`). The editions table (`#editions` in `licensing.html`) has one row per limit the server counts:
  nodes, GPU memory, users, knowledge documents (`licensing.yml` `documents:` — Community 10,000,
  Standard 1,000,000, Enterprise unlimited; the only hard limit: at it the server adds no new documents, owner decision
  Q115, every other limit only warns; the server's `documents` license limit, sharplight-server docs/licensing.md
  §4 / §6; change both together). Knowledge (retrieval over documents) is in every edition, fenced by that count.
  There is no evaluation edition or evaluation license (owner decision Q117): never mention one; Community is the way to try it.
- Open core (#1949, engine #1946-#1948): the open engine serves one request at a time per model (FIFO queue, optional
  side-by-side sessions, multi-turn context reuse); continuous batching, the cross-request prefix cache, speculative
  decoding (engine #1947, since 2026-12-06), priorities / tenant fair share and multi-node (distributed) inference are
  Sharplight Server features.
  Never claim them for the open packages. The comparison table is `_includes/editions-compare.html` (server.md
  `#compare`, open-source.md); serving benchmark charts are labelled Sharplight Server (`server=true` of
  `benchmark-report.html`), single-stream charts are the open engine's. Keep in step with the engine README / docs.
- Python guide (#2048): `docs/python.md` (`/docs/python/`, sidebar group "Other languages"). Sources: the engine's
  `bindings/python/README.md` and `bindings/python/sharplight` (check names / keyword arguments against the code), `slots`
  wording per docs/c-api.md (one session by default, the rest queue; open-core rule above). Install says "not on PyPI yet"
  (GitHub release wheels or `SHARPLIGHT_LIBRARY`); switch it to `pip install sharplight` once engine #2047 publishes to PyPI.
- Other language guides (#2457): `docs/nodejs.md` (Node.js / Bun / Deno), `docs/rust.md`, `docs/cpp.md` (C++ and plain C), same
  shape as python.md, sidebar group "Other languages". Sources: the engine's `bindings/<lang>/README.md` and sources, `docs/c-api.md`.
  npm / crates.io publish only from engine release branches: say "not on npm / crates.io yet" until a 0.6 release is out.
  The bindings' READMEs / `sharplight.h` still say requests are "batched over the slots"; on the site write "runs them on its `slots`
  sessions and queues the rest" (open-core rule).
- Hardware page (`docs/hardware.md`): providers Vulkan, CUDA, Metal, CPU; WebGPU experimental (desktop over wgpu-native, Studio
  opt-in, browser preview); AMD runs on Vulkan, the HIP provider is in development (engine docs/hip.md) — don't call it usable
  until that doc says it runs models.
- Providers across the site (#2523): CUDA, Vulkan, Metal, CPU everywhere; WebGPU named as experimental (home meta, spec strip,
  `_config.yml` description, pillars, platform table); HIP only as "in development" (home lead / pillar / platform note,
  developers, concepts, server.md, editions-compare, hardware table) until engine docs/hip.md says it runs models; then
  update all of these together (`grep -rn HIP`).
- GDPR page (#1733): `server-gdpr.md` (`/server/gdpr/`, layout `page`; `/enterprise/gdpr/` redirects), linked from server.md's "Your data
  stays with you" benefit and the FAQ. Its only source is sharplight-server `docs/gdpr.md`; it lists only what that doc
  says is built (not the gaps of its §9). When a gap closes there (per-user export, MFA requirement, cluster chat
  retention, API key purge, TLS minimum), add it here too.
- Imprint (#2604): `imprint.md` (`/imprint/`, German then English). The legal entity is **Aitive Technologies GmbH** (FN 439752 w,
  Handelsgericht Wien, owner data on #2604 / Q114); wherever the site names the company as a legal entity (imprint, privacy
  controller, footer ©, enterprise / open-source pages) it is that name. "Infernity" is only brand wording.
- Privacy (#1736): `privacy.md` (`/privacy/`, German then English, both kept in step) states every data flow of the site
  and of Studio's network use. Apart from Google Analytics after consent (below) the site sets no cookies and makes no
  third-party requests (no pixels, social plugins, embeds, CDN fonts, forms posting elsewhere); preferences live only in localStorage. Anything that adds a data
  flow (a form, a script or embed from another host, analytics, a new download host, a newsletter) needs the owner's OK
  and updates `privacy.md` in both languages in the same change. Rules for marketing (email, leads, events, references,
  social media) and the processing record: sharplight-server `docs/marketing/gdpr-marketing.md`.
- Google Analytics (#2602, owner request): GA4, off while `_config.yml` `analytics.ga_id` is empty (then no banner, no
  script, and privacy.md shows "no cookies, no tracking"). With an id, `_includes/analytics.html` (from `default.html`)
  renders the consent banner (`.consent`, bottom bar; Decline and Accept look the same) and `assets/js/analytics.js`;
  gtag.js is requested only after "Accept" (consent in localStorage `sl-consent` `{v, analytics, t}`, asked again after
  12 months; a Global Privacy Control signal counts as Decline; "Cookie settings" in the footer reopens it, Decline
  deletes the `_ga*` cookies). Google signals / ad personalization off. Events: `sharplight_download` on every click of a
  download link (`download_type` studio / github_release / nuget / pypi / npm / crates / model / file, `file_name`,
  `file_extension`, `platform` rid, `channel`, `package_kind` installer / portable, `placement`, `link_url`, `link_text`;
  rules in `classify()`), `sharplight_install_copy` (`command`) when a copy button copies an install command. A new
  download host or link kind goes into `classify()`. privacy.md's analytics sections are conditional on `ga_id` and state
  `analytics.retention_months`, which must match the GA property. GA property setup steps: README.md.
