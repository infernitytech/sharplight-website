---
title: Benchmark methodology
lead: How the numbers on the benchmark pages are measured, what they do not show, and how to re-run them.
description: Method, hardware, versions and limits of the Sharplight benchmarks against llama.cpp and vLLM.
permalink: /docs/benchmark-methodology/
---
{%- assign gh = "https://github.com/infernitytech/sharplight/blob/main" %}
{%- assign r = site.data.bench.llm %}

The [benchmark pages]({{ '/benchmarks/' | relative_url }}) show the engine's current benchmark report
([#{{ r.source.issue }}]({{ r.source.url }}), {{ r.date }}): its charts and numbers, copied unchanged from the engine
repository by a script. Before / after numbers, profiles, dropped experiments and open gaps are in the engine's
[benchmark log]({{ gh }}/docs/benchmarks.md) and its [reports]({{ gh }}/docs/benchmarks/). The
[technical page]({{ '/benchmarks/technical/' | relative_url }}) has every number and the full protocol.

## Principles

1. **Same file.** Every comparison runs the same model file on both engines: Sharplight and llama.cpp on the same GGUF,
   Sharplight and vLLM on the same Hugging Face checkpoint. Where an engine can't read the file (vLLM on a Mac reads
   only MLX), it runs its own file of the same bit width, and the chart says so.
2. **Same procedure and settings.** All layers on the GPU, flash attention, one request at a time, no speculative
   decoding, no prompt cache, the same context sizes and the same number of runs on every engine.
3. **Official builds.** llama.cpp official release builds; vLLM with its default kernels and CUDA graphs.
4. **Same GPU, one engine at a time.** Backends ran on different machines, so compare engines within one backend.
5. **Every point is published.** The tables include every model, bit width, backend and context size measured,
   including the points where another engine is faster.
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

## What the numbers do not show

- **Many requests at once.** These charts are one request at a time, the open-source engine's mode. Serving many
  people on one GPU uses Sharplight Server's continuous batching and is a separate benchmark, labelled Sharplight
  Server on the benchmark pages.
- **Other hardware.** One NVIDIA GPU and one Apple Mac. AMD and Intel GPUs pass our tests through Vulkan but are not
  benchmarked yet.
- **Variance.** Differences under about 3-5 % are within normal run-to-run variation; read them as a tie.
- **Independence.** These are the vendor's own measurements. The scripts are public so that anyone can repeat them.

## Reproduce

The scripts are in [`bench/s1292/`]({{ gh }}/bench/s1292/README.md) of the engine repository, raw results in
`bench/results/s1292/`; the commands are on the [technical page]({{ '/benchmarks/technical/#reproduce' | relative_url }}).

If your results differ, or a setting is unfair to another engine, please
[open an issue](https://github.com/infernitytech/sharplight/issues); the site will be corrected.
