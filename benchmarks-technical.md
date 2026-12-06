---
title: Technical benchmarks
lead: >-
  Sharplight next to llama.cpp and vLLM on the same model files: every number, the hardware, the protocol and the quality
  gate, copied from the engine repository's benchmark reports.
description: >-
  Reproducible Sharplight benchmarks against llama.cpp and vLLM (Gemma 4 E4B, Qwen3.8-27B; CUDA, Vulkan, Metal), with
  full numbers, method, hardware, versions and the engine commit of every row.
permalink: /benchmarks/technical/
---
<link rel="stylesheet" href="{{ '/assets/benchmarks/benchmarks.css' | relative_url }}">
{%- assign r = site.data.bench.llm %}
{%- assign bars = site.data.bench.llm_bars | default: r %}
{%- assign gh = "https://github.com/infernitytech/sharplight/blob/main" %}

[← Overview]({{ '/benchmarks/' | relative_url }})

<ul class="toc-inline" aria-label="Sections">
  <li><a href="#read-this-first">Read this first</a></li>
  <li><a href="#summary">Summary</a></li>
  {%- for m in r.models %}<li><a href="#{{ m.id }}">{{ m.name }}</a></li>{% endfor %}
  {%- if site.data.bench.serving %}<li><a href="#many-requests">Many requests at once</a></li>{% endif %}
  {%- if site.data.bench.vit %}<li><a href="#vision-models">Vision models</a></li>{% endif %}
  <li><a href="#method">Method</a></li>
  <li><a href="#earlier-measurements">Earlier measurements</a></li>
  <li><a href="#reproduce">Reproduce</a></li>
</ul>

## Read this first

- These are our own measurements. Each comparison runs the engines one at a time on the same GPU, with **the same model
  file**: Sharplight's GGUF numbers against llama.cpp on the identical GGUF, Sharplight's safetensors numbers against vLLM
  on the identical checkpoint. On Metal, vLLM (the vllm-metal plugin) runs MLX files only, so it runs its own MLX file of
  the same bit width.
- Charts of many requests at once are labelled Sharplight Server: they use its continuous batching. Every other
  chart is the open-source engine, one request at a time.
- Backends ran on different hardware. Compare engines within one backend, not backends with each other.
- Every Sharplight row names the engine commit it was measured at. The charts and tables on this site are copied
  unchanged from the engine reports by `scripts/sync-benchmarks.py`: the bar charts and their numbers from
  [#{{ bars.source.issue }}]({{ bars.source.url }}) (commit `{{ bars.source.short }}`, {{ bars.source.committed }}), the
  per-file numbers and the same-file summary from [#{{ r.source.issue }}]({{ r.source.url }}) (commit
  `{{ r.source.short }}`, {{ r.source.committed }}). Nothing is typed in by hand.
- Each bar is one engine on one backend at its fastest file of the bit width. Under every chart, a second table lists
  each file separately, so the same-file comparisons can be read off directly.
- If a setting is unfair to another engine, [open an issue](https://github.com/infernitytech/sharplight/issues) and we
  re-measure.

## Summary

Report of {{ r.date }}. A point is one backend, context size and phase (reading the prompt or writing the answer);
the ratio is Sharplight's tokens per second divided by the other engine's on the same file (above 1 = Sharplight faster).

<div class="table-scroll" tabindex="0" role="region" aria-label="Summary">
<table class="table bench-summary">
<thead><tr><th scope="col">Model</th><th scope="col">Against</th><th scope="col">Backends</th><th scope="col">Sharplight faster</th><th scope="col">Ratio range</th></tr></thead>
<tbody>
{%- for m in r.models %}{% for t in m.tally %}
<tr><th scope="row">{{ m.name }}</th><td>{{ t.against }} (same file)</td><td>{{ t.backends | join: ", " }}</td><td class="num">{{ t.wins }} of {{ t.total }}</td><td class="num">{{ t.range }}</td></tr>
{%- endfor %}
<tr><th scope="row">{{ m.name }}</th><td>fastest of all engines (each engine's fastest file)</td><td>{{ m.backends | join: ", " }}</td><td class="num">{{ m.scenarios.fastest }} of {{ m.scenarios.total }}</td><td></td></tr>
{%- endfor %}
</tbody>
</table>
</div>

{% include benchmark-report.html report=bars table=true files=r %}

{% if site.data.bench.serving %}
<h2 id="many-requests">Many requests at once: Sharplight Server</h2>
<p class="bench-note">These charts are measured with <a href="{{ '/enterprise/' | relative_url }}">Sharplight Server</a>,
whose continuous batching runs many requests in every step on the GPU. The open-source engine serves one request at a
time per model; the charts above are its numbers. <a href="{{ '/open-source/#open-source-and-sharplight-server' | relative_url }}">Open source and Server</a></p>
{% include benchmark-report.html report=site.data.bench.serving table=true h=3 prefix="serving-" server=true %}
{% endif %}
{% if site.data.bench.vit %}
<h2 id="vision-models">Vision models (ONNX)</h2>
{% include benchmark-report.html report=site.data.bench.vit table=true h=3 prefix="vit-" %}
{% endif %}

## Method

The protocol of the engine's [`bench/s1292`]({{ gh }}/bench/s1292/README.md) benchmark matrix:

<dl class="setup">
  <dt>Models</dt><dd>Gemma 4 E4B-it and Qwen3.8-27B (dense), each at three bit widths: 4-bit (GGUF Q4_K_M; safetensors W4A16), 8-bit (GGUF Q8_0; safetensors FP8, since llama.cpp has no FP8 type) and NVFP4 (GGUF and safetensors). The checkpoints are listed in <a href="{{ gh }}/bench/s1292/README.md#checkpoints-searched-on-huggingfaceco-2026-12-03">bench/s1292/README.md</a>.</dd>
  <dt>Reading the prompt</dt><dd>Prefill of N random tokens from an empty cache, 2,048 rows per pass, N = 512, 4K, 16K and 32K.</dd>
  <dt>Writing the answer</dt><dd>64 decode steps with N tokens already in the context.</dd>
  <dt>Settings</dt><dd>The same for every engine: all layers on the GPU, flash attention, f16 KV cache for GGUFs, one sequence, no speculative decoding, no prefix cache.</dd>
  <dt>Engines</dt><dd>llama.cpp official release builds (b12948 for CUDA and Vulkan, b12774 on Metal); vLLM 0.33.0 with its default kernels on CUDA; the vllm-metal plugin on the Mac. vLLM has no Vulkan backend.</dd>
  <dt>Passes</dt><dd>Every Sharplight row is measured in at least two passes; <code>bench/s1292/best_pass.py</code> keeps the faster pass per row, so a pass on a hot or busy card doesn't count against it. Rows re-measured after a targeted change keep the earlier files next to the new ones.</dd>
  <dt>Quality gate</dt><dd><code>bench/s1292/quality.sh</code>: perplexity on wikitext-2 against llama-perplexity on the same GGUF, and a greedy chat answer for every Sharplight row. A speed number without a passing quality check is not a comparison.</dd>
  <dt>Statistic</dt><dd>Tokens per second from repeated runs on every engine: Sharplight 5 prefills and 3 decode runs per context size, llama-bench <code>-r 3</code>, vLLM the median of 3. The engine reports state the statistic per run.</dd>
</dl>

{% for n in r.footer %}<p class="bench-note">{{ n }}</p>{% endfor %}

Principles, hardware and versions in one place: [benchmark methodology]({{ '/docs/benchmark-methodology/' | relative_url }}).
Before / after numbers, profiles and open gaps behind each row are in the engine's reports: the matrix runs
([#1293 / §392]({{ gh }}/docs/benchmarks.md), [#1451]({{ gh }}/docs/benchmarks/1451.md) for the latest Qwen3.8-27B rows)
and the [benchmark log]({{ gh }}/docs/benchmarks.md).

## Earlier measurements

Results for other workloads were measured in November 2026 on a different GPU (NVIDIA RTX PRO 4500 Blackwell, 32 GB)
with earlier builds, before the matrix above. They are not repeated here. Read them in the engine's
[benchmark log]({{ gh }}/docs/benchmarks.md), with the build each one was measured at:
serving against vLLM (sections 104-106 and 113-114, with the continuous-batching engine that is now part of Sharplight
Server), batched generation and models larger than the GPU against
llama.cpp (sections 107 and 111), experts read from disk (sections 85 and 87), ONNX models against onnxruntime and
TensorRT (section 99) and SeedVR2 video restoration against the official implementation (sections 108 and 110).
Serving and ONNX are being re-measured; the results will appear on this page.

## Reproduce

Scripts are in the engine repository under [`bench/s1292/`]({{ gh }}/bench/s1292/README.md), raw results in
`bench/results/s1292/`.

```bash
dotnet build samples/Sharplight.Cli -c Release
# CUDA + Vulkan host: llama.cpp release builds in LLAMA_DIR, vLLM in a venv
SHARPLIGHT_VK_DEVICES=<gpu> LLAMA_DIR=<dir> LLAMA_BUILD=<build> VLLM_VENV=<venv> bench/s1292/run.sh cuda vulkan
# Apple silicon (Gemma 4 E4B only): llama.cpp Metal build, vllm-metal venv
MODELS=e4b LLAMA_DIR=<llama.cpp>/build/bin VLLM_METAL_VENV=<venv> bench/s1292/run.sh metal
# quality gate, tables and the charts on this page
LLAMA_DIR=<dir> bench/s1292/quality.sh cuda vulkan
python3 bench/s1292/table.py bench/results/s1292 --summary --md matrix.md
python3 bench/s1292/simple_report.py --model e4b,qwen27b --md docs/benchmarks/<issue>.md --svg-dir docs/benchmarks/<issue>
```

If your results differ, or a setting is unfair to another engine, please
[open an issue](https://github.com/infernitytech/sharplight/issues); the site will be corrected.
