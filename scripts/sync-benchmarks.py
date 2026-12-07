#!/usr/bin/env python3
"""Copy the benchmark charts and their numbers from the engine repository into the site (standard library only).

    python3 scripts/sync-benchmarks.py [--engine ../sharplight] [--report llm=1392] [--report serving=1945] [--only serving] ...

For every report key (default: llm=1392, llm_bars=1444, serving=1945, vit=1491) it reads <engine>/docs/benchmarks/<issue>.md, the
report written by the engine's bench scripts (bench/s1292/simple_report.py for the LLM matrix), and its chart folder
<engine>/docs/benchmarks/<issue>/*.svg. It writes, relative to the website root:

- assets/benchmarks/<key>/*.svg: the charts, byte for byte.
- _data/bench/<key>.json: the report's structure (models, chart groups, charts, numbers tables as Markdown), the tallies
  computed from the tables (Sharplight against each reference engine, same file, same backend; scenarios where
  Sharplight is the fastest engine) and the source: engine commit, date and URL of the report.

Reports that do not exist in the engine repository yet are skipped, and their data file stays as it is (or absent), so the
pages show those sections only once the engine has the report. The site never contains typed-in numbers: re-run this
script after the engine publishes a new report, review `git diff`, commit.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GITHUB = "https://github.com/infernitytech/sharplight"
# llm: same-file line charts (the claim, tiles and same-file tallies + per-file tables);
# llm_bars: the same numbers as bar charts (every chart on the site: benchmarks pages and the home page teaser).
DEFAULT_REPORTS = {"llm": "1392", "llm_bars": "1444", "serving": "1945", "vit": "1491"}
PHASES = {"tg": "decode", "pp": "prefill"}


def git(engine, *args):
    return subprocess.run(["git", "-C", str(engine), *args], capture_output=True, text=True, check=True).stdout.strip()


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace(".", "")).strip("-")


def number(cell):
    """'29,492' -> 29492.0; '*out of memory*' / '' -> None."""
    c = cell.strip().replace(",", "")
    try:
        return float(c)
    except ValueError:
        return None


def rewrite_links(md, report_dir_url):
    """Relative links of the report point into the engine repository on GitHub."""
    def fix(m):
        text, target = m.group(1), m.group(2)
        if re.match(r"^[a-z]+:|^#", target):
            return m.group(0)
        return f"[{text}]({report_dir_url}/{target})"
    return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", fix, md)


def parse_table(lines):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines if l.strip().startswith("|")]
    if len(rows) < 2:
        return None, []
    return rows[0], [r for r in rows[2:]]


def engine_name(label):
    """'Sharplight (GGUF Q4_K_M)' -> ('Sharplight', 'GGUF Q4_K_M')."""
    m = re.match(r"^(.*?)\s*\((.*)\)\s*$", label)
    return (m.group(1), m.group(2)) if m else (label, "")


def analyse_table(header, rows):
    """Pairs every Sharplight row with the reference rows of the same backend and files (same-file comparison)."""
    h = [c.lower() for c in header]
    if not {"backend", "engine"} <= set(h):
        return None
    ib, ie = h.index("backend"), h.index("engine")
    i_f = h.index("files") if "files" in h else None
    cols = [i for i, c in enumerate(header) if re.match(r"^\d+(\.\d+)?[KkMm]?$", c)]
    if not cols:
        return None
    groups = {}
    for r in rows:
        if len(r) <= max(ie, ib):
            continue
        name, files = engine_name(r[ie])
        if not name:
            continue
        key = (r[ib], r[i_f] if i_f is not None else "")
        groups.setdefault(key, []).append((name, files, {header[i]: number(r[i]) if i < len(r) else None for i in cols}))
    pairs = []
    for (backend, filecol), entries in groups.items():
        ours = [e for e in entries if e[0].lower().startswith("sharplight")]
        for name, files, values in entries:
            if name.lower().startswith("sharplight") or not any(v is not None for v in values.values()):
                continue
            for _, ofiles, ovalues in ours:
                points = []
                for col in values:
                    a, b = ovalues.get(col), values.get(col)
                    if a is not None and b is not None and b > 0:
                        points.append({"context": col, "sharplight": a, "other": b, "ratio": round(a / b, 3)})
                if points:
                    against = name if not (backend.lower() == "metal" and name.lower() == "vllm") else "vLLM on Metal"
                    pairs.append({"backend": backend, "files": filecol, "against": against, "engine": name,
                                  "sharplight_file": ofiles, "other_file": files, "points": points})
    # Scenario = backend x context: is Sharplight's fastest file faster than every other engine's fastest file?
    best = {}
    for (backend, _), entries in groups.items():
        for name, _, values in entries:
            side = "sharplight" if name.lower().startswith("sharplight") else "others"
            for col, v in values.items():
                if v is not None:
                    k = (backend, col, side)
                    best[k] = max(best.get(k, 0.0), v)
    scenarios = []
    for (backend, col, side), v in best.items():
        if side == "sharplight" and (backend, col, "others") in best:
            scenarios.append({"backend": backend, "context": col, "fastest": v > best[(backend, col, "others")]})
    return {"pairs": pairs, "scenarios": scenarios}


def summarise(pairs):
    ratios = [p["ratio"] for x in pairs for p in x["points"]]
    if not ratios:
        return None
    lo, hi = min(ratios), max(ratios)
    # Preformatted for the pages (Liquid can't pad decimals): "0.94-1.08x" and how far behind at worst, in percent.
    return {"wins": sum(r > 1.0 for r in ratios), "total": len(ratios), "min": lo, "max": hi,
            "range": f"{lo:.2f}\u2013{hi:.2f}\u00d7", "max_x": f"{hi:.2f}\u00d7",
            "behind_pct": max(0, round((1 - lo) * 100))}


def short_hardware(text):
    """'CUDA, Vulkan: NVIDIA RTX PRO 6000 Blackwell Max-Q (96 GB); Metal: Apple M6 Mac mini (16 GB).'
    -> 'NVIDIA RTX PRO 6000 Blackwell Max-Q (CUDA, Vulkan) and Apple M6 Mac mini (Metal)'."""
    parts = []
    for seg in (text or "").rstrip(".").split(";"):
        backends, _, device = seg.partition(":")
        if device:
            name = re.sub(r"\s*\([^)]*\)", "", device).strip()
            parts.append(f"{name} ({backends.strip()})")
    return " and ".join(parts) or None


def tallies(pairs):
    out = []
    for against in dict.fromkeys(p["against"] for p in pairs):
        s = summarise([p for p in pairs if p["against"] == against])
        backends = list(dict.fromkeys(p["backend"] for p in pairs if p["against"] == against))
        out.append({"against": against, "backends": backends, **s})
    return out


def scenario_tally(scen):
    return {"fastest": sum(s["fastest"] for s in scen), "total": len(scen)} if scen else None


def parse_report(md_path, report_url, report_dir_url, assets_url):
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    m = re.match(r"^#\s+#?(\d+)?:?\s*(.*?)\s*\((\d{4}-\d{2}-\d{2})\)\s*$", lines[0]) if lines else None
    report = {"title": (m.group(2) if m else lines[0].lstrip("# ")) if lines else "", "date": m.group(3) if m else None,
              "intro": [], "models": [], "footer": []}
    model = group = None
    para, i = [], 1

    def flush():
        nonlocal para
        if para:
            md = rewrite_links(" ".join(l.strip() for l in para), report_dir_url)
            target = group["notes"] if group else model["notes"] if model else report["intro"]
            target.append(md)
            para = []

    while i < len(lines):
        l = lines[i]
        if l.startswith("## "):
            flush()
            name = l[3:].strip()
            model = {"name": name, "id": slug(name), "notes": [], "hardware": None, "groups": []}
            report["models"].append(model)
            group = None
        elif l.startswith("### ") and model is not None:
            flush()
            name = l[4:].strip()
            group = {"name": name, "id": model["id"] + "-" + slug(name), "notes": [], "charts": []}
            model["groups"].append(group)
        elif re.match(r"^!\[[^\]]*\]\([^)]+\)\s*$", l):
            flush()
            alt, src = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", l).groups()
            if group is None:
                if model is None:
                    model = {"name": report["title"], "id": "report", "notes": [], "hardware": None, "groups": []}
                    report["models"].append(model)
                group = {"name": "", "id": model["id"] + "-charts", "notes": [], "charts": []}
                model["groups"].append(group)
            file = pathlib.PurePosixPath(src).name
            stem = pathlib.PurePosixPath(file).stem
            phase = next((v for k, v in PHASES.items() if stem.endswith("-" + k)), None)
            label = alt.split(": ", 1)[1] if ": " in alt else alt
            group["charts"].append({"title": alt, "label": label, "file": file, "src": f"{assets_url}/{file}",
                                    "id": slug(stem), "phase": phase, "summary": None, "table": None})
        elif l.strip().startswith("<details>") and group and group["charts"]:
            flush()
            sm = re.search(r"<summary>(.*?)</summary>", l)
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("</details>"):
                body.append(lines[i])
                i += 1
            chart = group["charts"][-1]
            chart["summary"] = sm.group(1) if sm else "Numbers"
            chart["table"] = "\n".join(b for b in body if b.strip()).strip()
            header, rows = parse_table(body)
            if header:
                chart["analysis"] = analyse_table(header, rows)
        elif l.startswith("> ") or l.startswith("# "):
            flush()
        elif not l.strip():
            flush()
        else:
            para.append(l)
        i += 1
    flush()

    # Benchmark documents whose generated charts sit between hand-written numbered sections (#1945: "## #1945.2 Setup", tally tables,
    # lists of follow-ups) show only their chart sections on the site: sections without a chart, chart-less groups (their content is
    # tables) and paragraphs that are tables, code or HTML comments do not render as notes. "#1945.3 " numbering leaves the names.
    if any(g["charts"] for m in report["models"] for g in m["groups"]):
        report["models"] = [m for m in report["models"] if any(g["charts"] for g in m["groups"])]
        for mdl in report["models"]:
            name = re.sub(r"^#\d+(\.\d+)*\s+", "", mdl["name"])
            if name != mdl["name"]:
                mdl["name"], mdl["id"] = name, slug(name)
                for g in mdl["groups"]:
                    g["id"] = mdl["id"] + "-" + slug(g["name"])
            mdl["groups"] = [g for g in mdl["groups"] if g["charts"]]
    for notes in [report["intro"]] + [m["notes"] for m in report["models"]] + [g["notes"] for m in report["models"] for g in m["groups"]]:
        notes[:] = [n for n in (re.sub(r"<!--.*?-->", "", n).strip() for n in notes) if n and not n.startswith(("|", "```"))]

    # The last group's paragraphs after its last chart belong to the whole report (the report's closing notes).
    if report["models"] and report["models"][-1]["groups"]:
        last = report["models"][-1]["groups"][-1]
        report["footer"], last["notes"] = last["notes"], []

    all_pairs, all_scen = [], []
    for mdl in report["models"]:
        rest = []
        for n in mdl["notes"]:
            if n.startswith("Hardware:"):
                mdl["hardware"] = n[len("Hardware:"):].strip()
            else:
                rest.append(n)
        mdl["notes"] = rest
        m_pairs, m_scen = [], []
        for g in mdl["groups"]:
            for c in g["charts"]:
                a = c.pop("analysis", None)
                if not a:
                    continue
                m_pairs += a["pairs"]
                m_scen += [dict(s, group=g["name"], phase=c["phase"]) for s in a["scenarios"]]
                c["tally"] = tallies(a["pairs"])
                same = {}
                for p in a["pairs"]:
                    k = (p["sharplight_file"], p["engine"], p["other_file"])
                    same.setdefault(k, []).append(p["backend"])
                # Reports without a file column (the #1444 bars: each engine at its fastest file) have no same-file pairs.
                c["same_file"] = [{"sharplight": s, "engine": e, "other": o, "same": s == o, "backends": b}
                                  for (s, e, o), b in same.items() if s or o]
                c["scenarios"] = scenario_tally(a["scenarios"])
        mdl["tally"] = tallies(m_pairs)
        mdl["scenarios"] = scenario_tally(m_scen)
        mdl["backends"] = list(dict.fromkeys(p["backend"] for p in m_pairs))
        mdl["engines"] = list(dict.fromkeys(p["engine"] for p in m_pairs))
        mdl["hardware_short"] = short_hardware(mdl["hardware"])
        all_pairs += m_pairs
        all_scen += m_scen
    report["tally"] = tallies(all_pairs)
    report["scenarios"] = scenario_tally(all_scen)
    report["engines"] = list(dict.fromkeys(p["engine"] for p in all_pairs))
    widest = max(report["models"], key=lambda m: len(m["backends"]), default=None)
    report["hardware_short"] = widest["hardware_short"] if widest else None
    return report


def check_against_report(report):
    """The report states its own tallies ('71 of 72 against llama.cpp'); warn when ours disagree."""
    for mdl in report["models"]:
        for note in mdl["notes"]:
            for n, of, against in re.findall(r"(\d+) of (\d+) against ([\w.\-]+)", note):
                key = {"vllm-metal": "vLLM on Metal"}.get(against, against)
                ours = next((t for t in mdl["tally"] if t["against"].lower() == key.lower()), None)
                if ours and (ours["wins"], ours["total"]) != (int(n), int(of)):
                    print(f"warning: {mdl['name']}: report says {n} of {of} against {against}, "
                          f"tables give {ours['wins']} of {ours['total']}", file=sys.stderr)


def sync(engine, key, issue):
    md = engine / "docs" / "benchmarks" / f"{issue}.md"
    if not md.exists():
        print(f"{key}: {md.relative_to(engine)} not in the engine repository yet, skipped")
        return False
    svg_dir = engine / "docs" / "benchmarks" / issue
    commit = git(engine, "log", "-1", "--format=%H", "--", str(md.relative_to(engine)), str(svg_dir.relative_to(engine)))
    committed = git(engine, "log", "-1", "--format=%cs", commit) if commit else None
    dirty = bool(git(engine, "status", "--porcelain", "--", str(md.relative_to(engine)), str(svg_dir.relative_to(engine))))
    if not commit or dirty:
        sys.exit(f"{key}: {md.relative_to(engine)} has uncommitted changes in the engine repository; sync committed reports only")
    ref = commit[:9]
    report_url = f"{GITHUB}/blob/{commit}/docs/benchmarks/{issue}.md"
    report_dir_url = f"{GITHUB}/blob/{commit}/docs/benchmarks"
    report = parse_report(md, report_url, report_dir_url, f"/assets/benchmarks/{key}")
    check_against_report(report)

    out = ROOT / "assets" / "benchmarks" / key
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    used = {c["file"] for m in report["models"] for g in m["groups"] for c in g["charts"]}
    for f in sorted(used):
        src = svg_dir / f
        if not src.exists():
            sys.exit(f"{key}: chart {f} is linked from the report but missing in {svg_dir.relative_to(engine)}")
        shutil.copyfile(src, out / f)
    for c in (c for m in report["models"] for g in m["groups"] for c in g["charts"]):
        head = (out / c["file"]).read_text(encoding="utf-8", errors="replace")[:2000]
        wh = re.search(r'<svg\b[^>]*?\bwidth="(\d+)"[^>]*?\bheight="(\d+)"', head)
        c["width"], c["height"] = (int(wh.group(1)), int(wh.group(2))) if wh else (None, None)
    report["key"] = key
    report["source"] = {"issue": issue, "commit": commit, "short": ref, "committed": committed, "url": report_url,
                        "path": f"docs/benchmarks/{issue}.md"}
    data = ROOT / "_data" / "bench"
    data.mkdir(parents=True, exist_ok=True)
    (data / f"{key}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{key}: #{issue} at {ref} ({committed}): {len(used)} charts, {len(report['models'])} models, "
          f"source {report_url}")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--engine", default=str(ROOT.parent / "sharplight"), help="engine repository checkout (default ../sharplight)")
    ap.add_argument("--report", action="append", default=[], metavar="KEY=ISSUE",
                    help="report to sync (repeatable; default " + ", ".join(f"{k}={v}" for k, v in DEFAULT_REPORTS.items()) + ")")
    ap.add_argument("--only", action="append", default=[], metavar="KEY",
                    help="sync only these report keys (repeatable; default every key), e.g. to leave an unreviewed report unpublished")
    args = ap.parse_args()
    engine = pathlib.Path(args.engine).resolve()
    if not (engine / "docs" / "benchmarks").is_dir():
        sys.exit(f"{engine} is not a Sharplight engine checkout (no docs/benchmarks)")
    reports = dict(DEFAULT_REPORTS)
    for r in args.report:
        k, _, v = r.partition("=")
        if not v:
            sys.exit(f"--report {r}: expected KEY=ISSUE")
        reports[k] = v
    for key, issue in reports.items():
        if args.only and key not in args.only:
            continue
        sync(engine, key, issue)


if __name__ == "__main__":
    main()
