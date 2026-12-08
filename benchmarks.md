---
title: Benchmarks
lead: >-
  Where Sharplight is level with or ahead of llama.cpp, vLLM, ONNX Runtime and TensorRT: the same model files, the same
  hardware, the same settings, one engine at a time. Every number comes from the engine's published benchmark reports.
description: >-
  The measurements in which Sharplight is as fast as or faster than llama.cpp, vLLM, ONNX Runtime and TensorRT on the
  same model files: language models on NVIDIA (CUDA, Vulkan) and Apple silicon (Metal), many requests at once, and ONNX
  models.
permalink: /benchmarks/
---
<link rel="stylesheet" href="{{ '/assets/benchmarks/benchmarks.css' | relative_url }}">
{%- assign b = site.data.bench %}
{%- assign gh = "https://github.com/infernitytech/sharplight/blob/main" %}

{% include benchmark-claim.html link="#charts" %}

## What this page shows

This page lists the comparisons in which Sharplight is **ahead of or level with the fastest other engine**. One
comparison is one model file, backend and workload, for example Gemma 4 E4B at 4 bits on CUDA, writing an answer with
16,000 tokens of context. Sharplight's number is set against the best number any other engine reached there. Ahead means
at least 5 % better, level means within 5 %, which is the run-to-run variation of these measurements.

Comparisons where another engine is more than 5 % ahead are not on this page. The table says how many of the measured
comparisons each section shows, and every section links the engine's report with all of its numbers.

<div class="table-scroll" tabindex="0" role="region" aria-label="Sections of this page">
<table class="table bench-summary">
<thead><tr><th scope="col">Section</th><th scope="col">Compared with</th><th scope="col">Shown</th><th scope="col">Ahead</th><th scope="col">Level</th></tr></thead>
<tbody>
{%- if b.llm_bars.cells %}
<tr><th scope="row"><a href="#charts">Language models, one request at a time</a></th><td>llama.cpp, vLLM</td><td class="num">{{ b.llm_bars.cells.shown }} of {{ b.llm_bars.cells.total }}</td><td class="num">{{ b.llm_bars.cells.ahead }}</td><td class="num">{{ b.llm_bars.cells.level }}</td></tr>
{%- endif %}
{%- if b.serving.cells %}
<tr><th scope="row"><a href="#many-requests">Many requests at once (Sharplight Server)</a></th><td>vLLM, llama-server</td><td class="num">{{ b.serving.cells.shown }} of {{ b.serving.cells.total }}</td><td class="num">{{ b.serving.cells.ahead }}</td><td class="num">{{ b.serving.cells.level }}</td></tr>
{%- endif %}
{%- if b.vit.cells %}
<tr><th scope="row"><a href="#vision-transformers">ONNX vision transformers</a></th><td>ONNX Runtime, TensorRT</td><td class="num">{{ b.vit.cells.shown }} of {{ b.vit.cells.total }}</td><td class="num">{{ b.vit.cells.ahead }}</td><td class="num">{{ b.vit.cells.level }}</td></tr>
{%- endif %}
{%- if b.onnx.cells %}
<tr><th scope="row"><a href="#onnx-models">More ONNX models</a></th><td>ONNX Runtime, TensorRT</td><td class="num">{{ b.onnx.cells.shown }} of {{ b.onnx.cells.total }}</td><td class="num">{{ b.onnx.cells.ahead }}</td><td class="num">{{ b.onnx.cells.level }}</td></tr>
{%- endif %}
</tbody>
</table>
</div>

**Reading the tables.** A cell reads <strong>285</strong> <span class="x">1.22×</span> <span class="vs">vs 234 llama.cpp</span>:
Sharplight's number, Sharplight's advantage, and the fastest other engine's number and name. The advantage is above 1
when Sharplight is better, for speeds and for times alike. An empty cell is a comparison this page does not show, or a
value that is not compared.

{% if b.llm_bars %}
<h2 id="charts">Language models, one request at a time</h2>

The open-source engine against llama.cpp and vLLM. **Writing the answer** (decode) is the speed you see while text
appears; **reading the prompt** (prefill) is how quickly a long document, chat history or code base is taken in before
the first word. Both are measured from short prompts to 32,000 tokens of context.

Each chart shows tokens per second (longer bar = faster), one group of bars per context size: Sharplight, llama.cpp and
vLLM on every backend, each engine at its fastest file of the bit width (GGUF for llama.cpp, safetensors for vLLM,
either for Sharplight). Compare engines within one backend; backends ran on different hardware. vLLM has no Vulkan
backend.

{% include benchmark-report.html report=b.llm_bars collapse=true notes=true h=3 %}
{% endif %}

{% if b.serving %}
<h2 id="many-requests">Many requests at once: Sharplight Server</h2>

<p class="bench-note">These numbers are measured with <a href="{{ '/enterprise/' | relative_url }}">Sharplight Server</a>,
whose continuous batching runs many requests in every step on the GPU. The open-source engine serves one request at a
time per model; the charts above are its numbers. <a href="{{ '/open-source/#open-source-and-sharplight-server' | relative_url }}">Open source and Server</a></p>

Sharplight Server against vLLM on the same safetensors files and against llama.cpp's llama-server on the same GGUF, with
1, 4, 16 and 64 requests in flight. Three things are compared: the answer tokens per second of all requests together,
the time to the first token of an answer, and the longest pause between two tokens of one answer (the 99th percentile).

- **Closed loop:** every stream sends its next request as soon as its answer is complete.
- **Random arrivals:** requests arrive at random times (Poisson) at 70 % of what the same engine managed in its closed
  loop. The time to the first token includes waiting in the queue. Throughput follows the offered rate there, so it is
  not compared.
- **8K-token prompts:** 16 streams with prompts of about 8,000 tokens instead of about 1,000.

{% include benchmark-report.html report=b.serving h=3 prefix="serving-" server=true %}
{% endif %}

{% if b.vit or b.onnx %}
<h2 id="onnx">ONNX models: ONNX Runtime and TensorRT</h2>

Sharplight reads ONNX files directly. Every engine in this section runs the same ONNX file: Sharplight, ONNX Runtime
with its CUDA, TensorRT, CoreML and CPU execution providers (EP), and TensorRT itself. TensorRT builds one engine per
model, precision and batch size before it can run; Sharplight and ONNX Runtime load the file as it is. TensorRT cannot
build some of these files (dynamically quantized int8 files, quantized language models, the R-CNN detectors); the
comparison is with ONNX Runtime there.

{% if b.vit %}
<h3 id="vision-transformers">Vision transformers</h3>

ViT-B/16 (an image classifier) and DINOv2 ViT-L/14 (a feature extractor) as fp32, fp16 and int8 files at batch sizes 1,
8 and 32, in images per second. Each Sharplight backend is compared with the fastest other engine on the same device: on
the NVIDIA GPU with ONNX Runtime's CUDA EP, its TensorRT EP and TensorRT, on the Mac's GPU with ONNX Runtime's CoreML
EP, on the CPUs with ONNX Runtime's CPU EP.

{% include benchmark-report.html report=b.vit h=4 prefix="vit-" %}
{% endif %}

{% if b.onnx %}
<h3 id="onnx-models">More ONNX models</h3>

Convolutional networks, detectors, encoders and small language models as fp32 ONNX files on Sharplight's CUDA backend,
against ONNX Runtime's CUDA EP and its TensorRT EP, in milliseconds per inference (the TensorRT engine build is not
counted). These were measured before the vision transformers above, on a different GPU and with an earlier build.

{% include benchmark-report.html report=b.onnx h=4 prefix="onnx-" %}
{% endif %}
{% endif %}

## How we measure

Every comparison runs the engines one at a time on the same hardware with the same model file. Other engines run their
official builds with their default kernels. Language models run with all layers on the GPU, flash attention and no
prompt cache; a quality check (perplexity and a greedy answer) has to pass before a speed counts. ONNX outputs are
checked against ONNX Runtime's fp32 CPU result for every measured cell. Each report names the Sharplight commit it was
measured at. These are our own measurements; the scripts to re-run them on your hardware are in the engine repository.

<div class="next-link">
  <p><strong>Method, hardware, versions and reproduction commands</strong><br><span class="muted">for engineers and evaluators</span></p>
  <a class="btn" href="{{ '/docs/benchmark-methodology/' | relative_url }}">Benchmark methodology →</a>
</div>
