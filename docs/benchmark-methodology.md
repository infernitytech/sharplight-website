---
title: Benchmark methodology
lead: How the numbers on the benchmark pages are measured, what they do not show, and how to re-run them.
description: Method, hardware, versions and limits of the Sharplight benchmarks against llama.cpp, vLLM, ONNX Runtime and TensorRT.
permalink: /docs/benchmark-methodology/
---
{%- assign gh = "https://github.com/infernitytech/sharplight/blob/main" %}
{%- assign r = site.data.bench.llm %}

The [benchmark page]({{ '/benchmarks/' | relative_url }}) shows numbers from the engine's benchmark reports, copied
from the engine repository by a script: the language-model report ([#{{ r.source.issue }}]({{ r.source.url }}),
{{ r.date }}), the serving report and the ONNX reports, each linked from its section. Before / after numbers,
profiles, dropped experiments and open gaps are in the engine's [benchmark log]({{ gh }}/docs/benchmarks.md) and its
[reports]({{ gh }}/docs/benchmarks/).

## What the page shows

The page shows the comparisons in which Sharplight is ahead of or level with the fastest other engine, and leaves out
those where another engine is more than 5 % ahead.

- A **comparison** is one model file (or bit width), backend or device, and workload: Sharplight's number against the
  best number of any other engine measured there.
- **Ahead** is at least 5 % better, **level** is within 5 % either way, the band the engine reports use for run-to-run
  variation. For speeds (tokens or images per second) the ratio is Sharplight's number divided by the other engine's;
  for times (time to first token, pauses between tokens, milliseconds per inference) it is the other way round.
- A chart is shown only when every comparison in it is shown. Otherwise the shown comparisons appear as a table.
- Each section states how many of the measured comparisons it shows and links the engine report, which has every
  number, including those where another engine is faster.

## Principles

1. **Same file.** Every comparison runs the same model file on both engines: Sharplight and llama.cpp on the same GGUF,
   Sharplight and vLLM on the same Hugging Face checkpoint. Where an engine can't read the file (vLLM on a Mac reads
   only MLX), it runs its own file of the same bit width, and the chart says so.
2. **Same procedure and settings.** All layers on the GPU, flash attention, one request at a time, no speculative
   decoding, no prompt cache, the same context sizes and the same number of runs on every engine.
3. **Official builds.** llama.cpp official release builds; vLLM with its default kernels and CUDA graphs.
4. **Same GPU, one engine at a time.** Backends ran on different machines, so compare engines within one backend.
5. **Every point is published.** The engine's reports include every model, bit width, backend and context size
   measured, including the points where another engine is faster. The benchmark page shows the level-or-ahead part
   of them (above) and links the reports.
6. **Output is checked.** A number counts only when the quality gate passes: perplexity on wikitext-2 against
   llama.cpp's on the same GGUF, and a greedy chat answer for every Sharplight row.
7. **Traceable.** Every Sharplight row names the engine commit it was measured at; the site records the commit of the
   report it shows.

## Hardware and versions

| | |
|---|---|
| CUDA and Vulkan | NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition (96 GB, 300 W), driver 610.57.04 |
| Metal | Apple M6 Mac mini (16 GB); Qwen3.8-27B does not fit and is not measured there |
| Sharplight | Release build at the commit named in each table row; CUDA, Vulkan or Metal provider as named |
| llama.cpp | b12948 official CUDA and Vulkan release builds; b12774 Metal build |
| vLLM | 0.33.0 on CUDA (default kernels); the vllm-metal plugin on the Mac. vLLM has no Vulkan backend |
| ONNX Runtime | 1.32 with the CUDA, TensorRT, CoreML and CPU execution providers |
| TensorRT | 10.16 through its Python API, one engine per model, precision and batch size; build time not counted |

## Language models, one request at a time

The protocol of the engine's [`bench/s1292`]({{ gh }}/bench/s1292/README.md) benchmark matrix:

<dl class="setup">
  <dt>Models</dt><dd>Gemma 4 E4B-it and Qwen3.8-27B (dense), each at three bit widths: 4-bit (GGUF Q4_K_M; safetensors W4A16), 8-bit (GGUF Q8_0; safetensors FP8, since llama.cpp has no FP8 type) and NVFP4 (GGUF and safetensors).</dd>
  <dt>Reading the prompt</dt><dd>Prefill of N random tokens from an empty cache, 2,048 rows per pass, N = 512, 4K, 16K and 32K.</dd>
  <dt>Writing the answer</dt><dd>64 decode steps with N tokens already in the context.</dd>
  <dt>Settings</dt><dd>The same for every engine: all layers on the GPU, flash attention, f16 KV cache for GGUFs, one sequence, no speculative decoding, no prefix cache.</dd>
  <dt>Passes</dt><dd>Every Sharplight row is measured in at least two passes; <code>bench/s1292/best_pass.py</code> keeps the faster pass per row, so a pass on a hot or busy card doesn't count against it.</dd>
  <dt>Statistic</dt><dd>Tokens per second from repeated runs on every engine: Sharplight 5 prefills and 3 decode runs per context size, llama-bench <code>-r 3</code>, vLLM the median of 3.</dd>
  <dt>Comparison</dt><dd>Per backend, context size and phase: Sharplight at its fastest file of the bit width against llama.cpp and vLLM at theirs.</dd>
</dl>

## Many requests at once

Measured with Sharplight Server (continuous batching) against vLLM and llama.cpp's llama-server on the same files:
streaming completions with prompts of about 1,000 tokens (about 8,000 in the 8K rows) and 256 answer tokens, greedy,
1 to 64 streams, every prompt unique so that no engine answers from a prefix cache. Closed loop: every stream sends
its next request when its answer is complete. Random arrivals: Poisson arrivals at 70 % of the engine's own
closed-loop capacity. Compared per file and backend: answer tokens per second (closed loop and 8K prompts), the median
time to first token and the 99th-percentile pause between tokens.

## ONNX models

Every engine reads the same ONNX file; the input is on the device and the output is copied back inside the timed
region. Sharplight's GPU backends run at fast matrix precision, the TF32 class ONNX Runtime's CUDA EP and TensorRT use
for fp32 products by default. Vision transformers: the median of up to 200 timed runs after a warm-up, two passes,
the better kept; each Sharplight backend against the fastest other engine on the same device. Every cell's output is
checked against ONNX Runtime's fp32 CPU result (cosine similarity and, for the classifier, the same top class). The
wider ONNX set was measured earlier on an NVIDIA RTX PRO 4500 Blackwell against ONNX Runtime's CUDA and TensorRT
execution providers.

## What the numbers do not show

- **Many requests at once in the open-source engine.** Its charts are one request at a time. Serving many people on
  one GPU uses Sharplight Server's continuous batching and is a separate section, labelled Sharplight Server.
- **Where another engine is faster.** Those comparisons are in the engine reports, not on the benchmark page.
- **Other hardware.** One NVIDIA GPU and one Apple Mac. AMD and Intel GPUs pass our tests through Vulkan but are not
  benchmarked yet.
- **Variance.** Differences under about 3-5 % are within normal run-to-run variation; read them as a tie.
- **Independence.** These are the vendor's own measurements. The scripts are public so that anyone can repeat them.

## Reproduce

Language models: the scripts are in [`bench/s1292/`]({{ gh }}/bench/s1292/README.md) of the engine repository, raw
results in `bench/results/s1292/`.

```bash
dotnet build samples/Sharplight.Cli -c Release
# CUDA + Vulkan host: llama.cpp release builds in LLAMA_DIR, vLLM in a venv
SHARPLIGHT_VK_DEVICES=<gpu> LLAMA_DIR=<dir> LLAMA_BUILD=<build> VLLM_VENV=<venv> bench/s1292/run.sh cuda vulkan
# Apple silicon (Gemma 4 E4B only): llama.cpp Metal build, vllm-metal venv
MODELS=e4b LLAMA_DIR=<llama.cpp>/build/bin VLLM_METAL_VENV=<venv> bench/s1292/run.sh metal
# quality gate, tables and charts
LLAMA_DIR=<dir> bench/s1292/quality.sh cuda vulkan
python3 bench/s1292/table.py bench/results/s1292 --summary --md matrix.md
python3 bench/s1292/simple_report.py --model e4b,qwen27b --md docs/benchmarks/<issue>.md --svg-dir docs/benchmarks/<issue>
```

ONNX vision transformers: [`bench/s1491/`]({{ gh }}/bench/s1491/README.md) (`run.sh` for the matrix, `report.py` for
the report), raw results in `bench/results/s1491/`.

If your results differ, or a setting is unfair to another engine, please
[open an issue](https://github.com/infernitytech/sharplight/issues); the site will be corrected.
