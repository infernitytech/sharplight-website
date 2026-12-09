#!/usr/bin/env python3
"""Copy the benchmark charts and their numbers from the engine repository into the site (standard library only).

    python3 scripts/sync-benchmarks.py [--engine ../sharplight] [--report llm_bars=1444] [--report serving=1945] [--only serving] ...

For every report key (default: llm_bars=1444, serving=1945, vit=1493, onnx=2439) it reads <engine>/docs/benchmarks/<issue>.md, the
report written by the engine's bench scripts (bench/s1292/simple_report.py for the LLM matrix), and its chart folder
<engine>/docs/benchmarks/<issue>/*.svg. It writes, relative to the website root:

- assets/benchmarks/<key>/*.svg: the charts, byte for byte.
- _data/bench/<key>.json: the report's structure (models, chart groups, charts, numbers tables as Markdown), the tallies
  computed from the tables (Sharplight against each reference engine, same file, same backend; scenarios where
  Sharplight is the fastest engine) and the source: engine commit, date and URL of the report.
  Per chart also a `grid` (#2458): every comparison of the chart as one cell, Sharplight against the fastest other engine
  of the same file / bit width and backend or device, classed with the engine reports' +-5 % band (ahead / level / behind).
  The site shows the cells that are ahead or level, so the grid holds only those (`shown` of `total`); a chart whose cells
  are all shown is `complete`, and only complete charts are copied and drawn. The reports' full numbers tables are not
  copied: they stay in the engine repository, which every section links.

Reports that do not exist in the engine repository yet are skipped, and their data file stays as it is (or absent), so the
pages show those sections only once the engine has the report. The site never contains typed-in numbers: re-run this
script after the engine publishes a new report, review `git diff`, commit.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GITHUB = "https://github.com/infernitytech/sharplight"
# llm_bars: the engine's bar charts of the LLM matrix (benchmarks page and the home page teaser).
DEFAULT_REPORTS = {"llm_bars": "1444", "serving": "1945", "vit": "1493", "onnx": "2439"}
# How a report's comparisons become grid cells (see the grid functions below).
GRIDS = {"llm_bars": "contexts", "serving": "serving", "vit": "batches", "onnx": "onnx"}
BAND = 0.05  # the engine reports' band (bench/s1945/tally.py, "Below 0.95x of the fastest engine"): behind = 5 % or more worse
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


# ---- Grids (#2458): one cell per comparison, Sharplight against the fastest other engine; only ahead / level cells are kept ----

def compare(ours, other, better):
    """(class, Sharplight's advantage) of one cell; advantage > 1 = Sharplight better, whatever the metric's direction.
    The classes are bench/s1945/tally.py's: throughput is behind at ratio <= 1 - band, a latency at ratio >= 1 + band."""
    raw = ours / other
    if better == "higher":
        cls = "behind" if raw <= 1 - BAND else "ahead" if raw >= 1 + BAND else "level"
        return cls, raw
    cls = "behind" if raw >= 1 + BAND else "ahead" if raw <= 1 - BAND else "level"
    return cls, 1 / raw


def best_of(entries, better):
    """entries: [(label, text, value)]; the best one with a value."""
    have = [e for e in entries if e[2] is not None and e[2] > 0]
    if not have:
        return None
    return (max if better == "higher" else min)(have, key=lambda e: e[2])


def make_grid(cols, rows):
    """cols: [{label, better}]; rows: [(label, [per column: None (not compared) or (ours_text, ours_value, [(other label, text,
    value)])])]. Keeps the cells where Sharplight is ahead or level; rows without one are left out."""
    out, total, ahead, level = [], 0, 0, 0
    for label, cells in rows:
        kept = []
        for col, cell in zip(cols, cells):
            best = best_of(cell[2], col["better"]) if cell and cell[1] else None
            if not best:
                kept.append(None)
                continue
            total += 1
            cls, adv = compare(cell[1], best[2], col["better"])
            if cls == "behind":
                kept.append(None)
                continue
            ahead += cls == "ahead"
            level += cls == "level"
            kept.append({"ours": cell[0], "other": best[1], "by": best[0], "x": f"{adv:.2f}×", "cls": cls})
        if any(kept):
            out.append({"label": label, "cells": kept})
    return {"cols": cols, "rows": out, "shown": ahead + level, "ahead": ahead, "level": level, "total": total}


def raw_tables(text):
    """Every Markdown table of a report with the headings and <details> summary above it."""
    h2 = h3 = summary = None
    lines, i, out = text.splitlines(), 0, []
    while i < len(lines):
        l = lines[i]
        if l.startswith("## "):
            h2, h3, summary = l[3:].strip(), None, None
        elif l.startswith("### "):
            h3, summary = l[4:].strip(), None
        elif "<summary>" in l:
            summary = re.search(r"<summary>(.*?)</summary>", l).group(1)
        elif l.strip().startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            header, rows = parse_table(block)
            if header:
                out.append({"h2": h2, "h3": h3, "summary": summary, "header": header, "rows": rows})
            continue
        i += 1
    return out


def contexts_grid(chart):
    """#1444 bars: rows = backend, columns = context size; Sharplight against the other engines' bars of that backend."""
    header, rows = parse_table((chart.get("table") or "").splitlines())
    if not header:
        return None
    h = [c.lower() for c in header]
    ib, ie = h.index("backend"), h.index("engine")
    ctx = [i for i, c in enumerate(header) if re.match(r"^\d+(\.\d+)?[KkMm]?$", c)]
    better = "higher"
    backends = {}
    for r in rows:
        backends.setdefault(r[ib], []).append(r)
    out = []
    for backend, rs in backends.items():
        ours = [r for r in rs if r[ie].lower().startswith("sharplight")]
        others = [r for r in rs if not r[ie].lower().startswith("sharplight")]
        for o in ours:
            cells = []
            for i in ctx:
                v = number(o[i]) if i < len(o) else None
                cells.append((o[i], v, [(engine_name(r[ie])[0], r[i], number(r[i])) for r in others if i < len(r)]) if v else None)
            out.append((backend, cells))
    unit = "tokens per second"
    return dict(make_grid([{"label": f"{header[i]} tokens of context", "better": better} for i in ctx], out), unit=unit)


VIT_DEVICES = [  # (Sharplight row, row label, the other engines on that device)
    ("Sharplight CUDA", "CUDA (RTX PRO 6000)", ["ORT CUDA EP", "ORT TensorRT EP", "TensorRT"]),
    ("Sharplight Vulkan", "Vulkan (RTX PRO 6000)", ["ORT CUDA EP", "ORT TensorRT EP", "TensorRT"]),
    ("Sharplight CPU", "CPU (Ryzen 9 9950X)", ["ORT CPU EP"]),
    ("Sharplight Metal", "Metal (Apple M6)", ["ORT CoreML EP"]),
    ("Sharplight CPU (M6)", "CPU (Apple M6)", ["ORT CPU EP (M6)"]),
]

def ms_text(ms):
    """A latency in milliseconds as the charts write it: 3 significant digits, thousands commas."""
    return f"{ms:,.0f}" if ms >= 100 else f"{ms:.1f}" if ms >= 10 else f"{ms:.2f}"


def batches_grid(chart):
    """#1491 / #1493 ONNX vision transformers: rows = Sharplight backend, columns = batch size; every Sharplight backend
    against the fastest of ONNX Runtime's execution providers and TensorRT on the same device. The site shows only
    tokens per second or latency (#2612), so a cell is the median latency of one request of that many images (the
    table's "median / p90 ms" under the images/s; batch / images/s when a cell has no latency)."""
    header, rows = parse_table((chart.get("table") or "").splitlines())
    if not header:
        return None
    cols = [i for i, c in enumerate(header) if c.lower().startswith("batch")]
    by = {r[0]: r for r in rows}

    def val(r, i):
        m = re.search(r"\*\*([\d,.]+)\*\*", r[i]) if i < len(r) else None
        ips = number(m.group(1)) if m else None
        if not ips:
            return None, None
        lat = re.search(r"([\d,.]+)\s*/\s*[\d,.]+\s*ms", r[i])
        ms = number(lat.group(1)) if lat else None
        if not ms:
            ms = 1000 * int(re.sub(r"\D", "", header[i]) or 1) / ips
        return ms_text(ms), ms

    out = []
    for ours, label, others in VIT_DEVICES:
        if ours not in by:
            continue
        cells = []
        for i in cols:
            t, v = val(by[ours], i)
            cells.append((t, v, [(o,) + val(by[o], i) for o in others if o in by]) if v else None)
        out.append((label, cells))
    def images(c):
        n = int(re.sub(r"\D", "", c) or 1)
        return "1 image" if n == 1 else f"{n} images at once"
    return dict(make_grid([{"label": f"Latency, {images(header[i])} (ms)", "better": "lower"} for i in cols], out),
                unit="latency in milliseconds")


# The site shows only tokens per second and latency (#2612): answer tokens per second of all requests together and the
# median time until an answer starts (TTFT p50). The reports' pauses between tokens (ITL p99) stay in the engine report.
SERVING_COLS = [("Output tok/s", "Tokens per second", "higher", 0), ("TTFT p50 / p95 ms", "Latency until the answer starts (ms)", "lower", 0)]


def users(n, how=""):
    return (f"{n} user" if n == 1 else f"{n} users at once") + how


def serving_grids(text):
    """#1945 serving matrix: per file (chart id) a grid with rows = backend x traffic x streams and columns = throughput
    and TTFT p50, Sharplight against the best other engine of the same file and backend. Poisson throughput follows
    the offered rate and is not compared (bench/s1945/tally.py)."""
    files = {}  # chart id -> backend -> [(traffic label, compare throughput, engine label, row dict)]

    def add(file_id, traffic, order, judge_tps, engine, values):
        m = re.match(r"^(Sharplight|vLLM|llama-server) (\w+)(.*)$", engine)
        if m:
            files.setdefault(file_id, {}).setdefault(m.group(2), []).append(
                {"traffic": traffic, "order": order, "tps": judge_tps, "ours": m.group(1) == "Sharplight",
                 "name": m.group(1) + m.group(3), "v": values})

    for t in raw_tables(text):
        h = t["header"]
        if h[:2] == ["Engine", "Streams"] and t["summary"]:
            closed = "Closed loop" in t["summary"]
            for r in t["rows"]:
                n = int(r[1])
                add(t["h3"], users(n) if closed else users(n, ", arriving at random"),
                    (0 if closed else 1, n), closed, r[0], dict(zip(h, r)))
        elif h[:2] == ["File", "Engine"]:
            for r in t["rows"]:
                add("id:" + slug(r[0]), users(16, ", long prompts"), (2, 16), True, r[1], dict(zip(h, r)))
    grids = {}
    for key, backends in files.items():
        rows = []
        for backend, entries in backends.items():
            for e in sorted((e for e in entries if e["ours"]), key=lambda e: e["order"]):
                rivals = [o for o in entries if not o["ours"] and o["order"] == e["order"]]
                cells = []
                for col, _, better, part in SERVING_COLS:
                    def pick(x):
                        text = x["v"].get(col, "").split("/")[part].strip() if col in x["v"] else ""
                        return text, number(text)
                    t, v = pick(e)
                    if not v or (better == "higher" and not e["tps"]):
                        cells.append(None)
                    else:
                        cells.append((t, v, [(o["name"],) + pick(o) for o in rivals]))
                rows.append((f"{backend}: {e['traffic']}", cells))
        grids[key] = rows
    cols = [{"label": label, "better": better} for _, label, better, _ in SERVING_COLS]
    return grids, cols


def onnx_report(text, title, date):
    """#2439: the summary's table of the broad ONNX set (ms per inference, Sharplight against ONNX Runtime's CUDA EP and its
    TensorRT EP). The report has no charts, so this builds the one-table report the pages render as a grid."""
    for t in raw_tables(text):
        h = t["header"]
        if "Sharplight fast" not in h or not t["h3"]:
            continue
        m = re.match(r"^(\S+): (.*?), (.*?), (\d{4}-\d{2}-\d{2}) \((.*)\)$", t["h3"])
        others = [(i, re.sub(r"\s*\(.*\)$", "", c)) for i, c in enumerate(h) if c.startswith("ORT ")]
        io = h.index("Sharplight fast")
        rows = []
        for r in t["rows"]:
            v = number(r[io])
            label = re.sub(r"`", "", r[0]) + (f", batch {r[1]}" if r[1] != "1" else "")
            rows.append((label, [(r[io], v, [(n, r[i], number(r[i])) for i, n in others]) if v else None]))
        grid = dict(make_grid([{"label": "Latency (ms)", "better": "lower"}], rows), unit="latency in milliseconds")
        name = "More ONNX models"
        chart = {"title": name, "label": name, "file": None, "src": None, "id": "onnx-models", "phase": None, "summary": None,
                 "table": None, "grid": grid}
        model = {"name": name, "id": "onnx-models", "notes": [], "hardware": "NVIDIA " + m.group(3) + ", CUDA." if m else None,
                 "date": m.group(4) if m else None, "groups": [{"name": "", "id": "onnx-models-charts", "notes": [], "charts": [chart]}]}
        return {"title": title, "date": date, "intro": [], "models": [model], "footer": []}
    return None


def add_grids(report, kind, text):
    """Adds chart.grid / chart.complete and the shown / total counts of groups, models and the report."""
    serving, serving_cols = serving_grids(text) if kind == "serving" else ({}, None)
    for mdl in report["models"]:
        for g in mdl["groups"]:
            for c in g["charts"]:
                if kind == "contexts":
                    c["grid"] = contexts_grid(c)
                elif kind == "batches":
                    c["grid"] = batches_grid(c)
                elif kind == "serving":
                    rows = serving.get(g["name"], []) + serving.get("id:" + c["id"], [])
                    c["grid"] = dict(make_grid(serving_cols, rows), unit="") if rows else None
                grid = c.get("grid")
                # What a grid without its chart is called under the group's heading: "fp32" of "<group>, fp32: images/s".
                rest = c["title"][len(g["name"]):].lstrip(", ") if g["name"] and c["title"].startswith(g["name"]) else c["label"]
                c["caption"] = None if kind in ("serving", "onnx") else (rest.rsplit(": ", 1)[0] if ": " in rest else rest) or None
                c["complete"] = bool(grid and grid["total"] and grid["shown"] == grid["total"])
    def count(charts):
        grids = [c["grid"] for c in charts if c.get("grid")]
        return {k: sum(g[k] for g in grids) for k in ("shown", "ahead", "level", "total")}
    for mdl in report["models"]:
        for g in mdl["groups"]:
            g["cells"] = count(g["charts"])
        mdl["cells"] = count([c for g in mdl["groups"] for c in g["charts"]])
    report["cells"] = count([c for m in report["models"] for g in m["groups"] for c in g["charts"]])
    return report["cells"]


def strip_counts(report):
    """The site states no counts of shown / measured comparisons (owner decision, #2458): the data keeps only `shown`."""
    nodes = [report] + report["models"] + [g for m in report["models"] for g in m["groups"]]
    for n in nodes:
        n["cells"] = {"shown": n["cells"]["shown"]}
    for c in (c for m in report["models"] for g in m["groups"] for c in g["charts"]):
        c.pop("complete", None)
        if c.get("grid"):
            c["grid"] = {k: v for k, v in c["grid"].items() if k in ("cols", "rows", "unit", "shown")}


# ---- Bar charts of the grids (#2458): the site draws every comparison as a pair of bars, in the engine charts' look ----

FAMILIES = [  # (label prefix, legend name, colour): bench/s1292/simple_report.py's and bench/s1491/report.py's engine colours
    ("Sharplight", "Sharplight", "#257de0"), ("llama", "llama.cpp", "#f47230"), ("vLLM", "vLLM", "#00b894"),
    ("ORT", "ONNX Runtime (ORT)", "#ec4647"), ("TensorRT", "TensorRT", "#008a17"),
]


def family(label):
    return next((f for f in FAMILIES if label.startswith(f[0])), ("", label, "#8a8a8a"))


def esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def grid_chart(title, subtitle, grid):
    """One SVG for a grid: a panel per column, in it one pair of bars per shown cell (Sharplight above the fastest other
    engine), each bar with its engine and value, Sharplight's with its advantage. Bars are scaled within their pair: the
    pairs of one panel span 1 to 64 streams or different models, and the comparison is the pair."""
    width, pad, gap, char = 996, 16, 24, 6.4
    panels = [(col, [(row["label"], row["cells"][i]) for row in grid["rows"] if row["cells"][i]]) for i, col in enumerate(grid["cols"])]
    panels = [p for p in panels if p[1]]
    if len(panels) == 1 and len(panels[0][1]) > 6:  # one long column of pairs flows into two
        col, cells = panels[0]
        half = (len(cells) + 1) // 2
        panels = [(col, cells[:half]), (col, cells[half:])]
    gutter = max(len(n) for _, cells in panels for _, c in cells for n in ("Sharplight", c["by"])) * char + 10
    room = 104  # value and advantage right of a bar
    ncols = next(n for n in (3, 2, 1) if n <= max(len(panels), 1) and ((width - 2 * pad - gap * (n - 1)) / n - gutter - room >= 90 or n == 1))
    pw = (width - 2 * pad - gap * (ncols - 1)) / ncols
    bar_max = pw - gutter - room
    head, pair = 30, 62  # panel title; one pair = row label + two bars + space
    used = list(dict.fromkeys(family(n)[0] for _, cells in panels for _, c in cells for n in ("Sharplight", c["by"])))
    out, y_top = [], 88
    lx = pad
    for prefix, name, colour in FAMILIES:
        if prefix in used:
            out.append(f'<rect x="{lx}" y="58" width="14" height="10" rx="2" fill="{colour}"/><text x="{lx + 20}" y="67" fill="#191919">{esc(name)}</text>')
            lx += 20 + len(name) * char + 22
    out.append(f'<text x="{lx + 8}" y="67" font-size="11" fill="#666666">Each pair: Sharplight and the fastest other engine, bars scaled within the pair. '
               f'N× = how many times faster Sharplight is.</text>')
    y = y_top
    for start in range(0, len(panels), ncols):
        line = panels[start:start + ncols]
        for k, (col, cells) in enumerate(line):
            x0 = pad + k * (pw + gap)
            bx = x0 + gutter
            better = "shorter bar = faster" if col["better"] == "lower" else "longer bar = faster"
            out.append(f'<text x="{x0:.1f}" y="{y + 14}" font-size="13" font-weight="700" fill="#191919">{esc(col["label"])}'
                       f'<tspan font-size="11" font-weight="400" fill="#666666">  {better}</tspan></text>')
            for j, (label, c) in enumerate(cells):
                ry = y + head + j * pair
                ours, other = number(c["ours"]), number(c["other"])
                top = max(ours, other)
                out.append(f'<line x1="{bx:.1f}" y1="{ry + 15}" x2="{bx:.1f}" y2="{ry + 49}" stroke="#bbbbbb"/>')
                out.append(f'<text x="{x0:.1f}" y="{ry + 10}" font-size="12" font-weight="700" fill="#333333" stroke="#ffffff" stroke-width="4" paint-order="stroke">{esc(label)}</text>')
                for n, (name, text, value, bold) in enumerate((("Sharplight", c["ours"], ours, True), (c["by"], c["other"], other, False))):
                    by = ry + 17 + n * 16
                    w = max(2.0, bar_max * value / top)
                    r = min(4.0, w / 2)
                    out.append(f'<text x="{bx - 8:.1f}" y="{by + 11}" text-anchor="end" fill="#191919">{esc(name)}</text>')
                    out.append(f'<g><path d="M{bx:.1f} {by}H{bx + w - r:.1f}Q{bx + w:.1f} {by} {bx + w:.1f} {by + r}V{by + 14 - r}Q{bx + w:.1f} {by + 14} {bx + w - r:.1f} {by + 14}H{bx:.1f}Z" '
                               f'fill="{family(name)[2]}"/><title>{esc(label)}, {esc(col["label"])}: {esc(name)} {esc(text)}</title></g>')
                    adv = (f'<tspan dx="8" font-weight="{"700" if c["cls"] == "ahead" else "400"}" fill="{"#191919" if c["cls"] == "ahead" else "#666666"}">{esc(c["x"])}</tspan>'
                           if bold else "")
                    out.append(f'<text x="{bx + w + 5:.1f}" y="{by + 11}" font-size="11" font-weight="{"700" if bold else "400"}" fill="#191919">{esc(text)}{adv}</text>')
        y += head + max(len(cells) for _, cells in line) * pair + 8
    height = int(y + 4)
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'font-family="system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="12">',
        f'<title>{esc(title)}</title>',
        f'<rect width="{width}" height="{height}" rx="8" fill="#ffffff" stroke="#d8d8d8"/>',
        f'<text x="16" y="24" font-size="15" font-weight="700" fill="#191919">{esc(title)}</text>',
        f'<text x="16" y="43" fill="#666666">{esc(subtitle)}</text>'] + out + ["</svg>", ""])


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
    paths = [str(md.relative_to(engine))] + ([str(svg_dir.relative_to(engine))] if svg_dir.is_dir() else [])
    commit = git(engine, "log", "-1", "--format=%H", "--", *paths)
    committed = git(engine, "log", "-1", "--format=%cs", commit) if commit else None
    dirty = bool(git(engine, "status", "--porcelain", "--", *paths))
    if not commit or dirty:
        sys.exit(f"{key}: {md.relative_to(engine)} has uncommitted changes in the engine repository; sync committed reports only")
    ref = commit[:9]
    report_url = f"{GITHUB}/blob/{commit}/docs/benchmarks/{issue}.md"
    report_dir_url = f"{GITHUB}/blob/{commit}/docs/benchmarks"
    text = md.read_text(encoding="utf-8")
    kind = GRIDS.get(key)
    report = parse_report(md, report_url, report_dir_url, f"/assets/benchmarks/{key}")
    if kind == "onnx":
        report = onnx_report(text, report["title"], report["date"])
        if not report:
            sys.exit(f"{key}: no table with a 'Sharplight fast' column in {md.relative_to(engine)}")
    check_against_report(report)
    cells = add_grids(report, kind, text) if kind else None
    charts = [c for m in report["models"] for g in m["groups"] for c in g["charts"]]
    out = ROOT / "assets" / "benchmarks" / key
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    copied = drawn = 0
    for mdl in report["models"]:
        for g in mdl["groups"]:
            for c in g["charts"]:
                c.pop("table", None)  # the full numbers stay in the engine report
                grid = c.get("grid")
                # The engine's own chart only where it is a bar chart of comparisons that are all shown (the #1444 bars);
                # everything else is drawn here from the shown cells (the reports' line charts also draw the points behind).
                if not kind or (kind == "contexts" and c.get("complete")):
                    src = svg_dir / c["file"]
                    if not src.exists():
                        sys.exit(f"{key}: chart {c['file']} is linked from the report but missing in {svg_dir.relative_to(engine)}")
                    shutil.copyfile(src, out / c["file"])
                    c["generated"] = False
                    copied += 1
                elif grid and grid["shown"]:
                    heading = g["name"] or mdl["name"]
                    title = heading + (", " + c["caption"] if c.get("caption") else "") if kind != "contexts" else c["title"]
                    unit = (grid["unit"] or "").capitalize()
                    subtitle = (unit + ". " if unit else "") + "Comparisons where Sharplight is ahead of or level with (within 5 %) the fastest other engine."
                    c["file"] = slug(c["id"]) + ".svg"
                    (out / c["file"]).write_text(grid_chart(title, subtitle, grid), encoding="utf-8")
                    c["generated"] = True
                    c["title"] = title
                    drawn += 1
                else:
                    c["file"] = None
                c["src"] = f"/assets/benchmarks/{key}/{c['file']}" if c["file"] else None
                c["width"], c["height"] = None, None
                if c["file"]:
                    head = (out / c["file"]).read_text(encoding="utf-8", errors="replace")[:2000]
                    wh = re.search(r'<svg\b[^>]*?\bwidth="(\d+)"[^>]*?\bheight="(\d+)"', head)
                    c["width"], c["height"] = (int(wh.group(1)), int(wh.group(2))) if wh else (None, None)
    used = [c for c in charts if c["file"]]
    if not used:
        out.rmdir()
    report["key"] = key
    report["source"] = {"issue": issue, "commit": commit, "short": ref, "committed": committed, "url": report_url,
                        "path": f"docs/benchmarks/{issue}.md"}
    data = ROOT / "_data" / "bench"
    data.mkdir(parents=True, exist_ok=True)
    (data / f"{key}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if kind:
        strip_counts(report)
    print(f"{key}: #{issue} at {ref} ({committed}): {copied} charts copied, {drawn} drawn, {len(report['models'])} models, "
          + (f"{cells['shown']} of {cells['total']} comparisons ahead or level ({cells['ahead']} / {cells['level']}), " if cells else "")
          + f"source {report_url}")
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
