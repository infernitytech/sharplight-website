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
scripts: [tabs.js]
---
<link rel="stylesheet" href="{{ '/assets/benchmarks/benchmarks.css' | relative_url }}">
{%- assign b = site.data.bench %}
{%- assign gh = "https://github.com/infernitytech/sharplight/blob/main" %}

## What this page shows

This page shows the comparisons in which Sharplight is **ahead of or level with the fastest other engine**. One
comparison is one model file, backend and workload, for example Gemma 4 E4B at 4 bits on CUDA, writing an answer with
16,000 tokens of context. Sharplight's number is set against the best number any other engine reached there. Ahead means
at least 5 % better, level means within 5 %, which is the run-to-run variation of these measurements.

Every chart shows one of two things: **tokens per second**, how much text an engine reads or writes in a second (higher
is faster), or **latency**, how many milliseconds you wait for a result (lower is faster).

**Reading the charts.** Every comparison is a pair of bars with the numbers written next to them. In the charts with one
pair per comparison, the pair is Sharplight and the fastest other engine, the bars are scaled within the pair, and the
factor after Sharplight's number says how many times faster Sharplight is, for tokens per second and latency alike.

<div class="tabs bench-categories" data-tabs data-tabs-label="Benchmark categories" markdown="1">
{% if b.llm_bars %}
<section id="charts" data-tab-panel data-tab-label="Language models" markdown="1">
<h2 class="tab-h">Language models, one request at a time</h2>

The open-source engine against llama.cpp and vLLM, in tokens per second. **Writing the answer** is the speed you see
while text appears; **reading the prompt** is how quickly a long document, chat history or code base is taken in before
the first word. Both are measured from short prompts to 32,000 tokens of context.

Each chart shows tokens per second (longer bar = faster), one group of bars per context size: Sharplight, llama.cpp and
vLLM on every backend, each engine at its fastest file of the bit width (GGUF for llama.cpp, safetensors for vLLM,
either for Sharplight). Compare engines within one backend; backends ran on different hardware. vLLM has no Vulkan
backend.

{% include benchmark-report.html report=b.llm_bars tabs=true h=3 %}
</section>
{% endif %}
{% if b.serving %}
<section id="many-requests" data-tab-panel data-tab-label="Many requests (Server)" markdown="1">
<h2 class="tab-h">Many requests at once: Sharplight Server</h2>

<p class="bench-note">These charts are measured with <a href="{{ '/enterprise/' | relative_url }}">Sharplight Server</a>,
whose continuous batching runs many requests in every step on the GPU. The open-source engine serves one request at a
time per model; the language model charts are its numbers. <a href="{{ '/open-source/#open-source-and-sharplight-server' | relative_url }}">Open source and Server</a></p>

Sharplight Server against vLLM on the same safetensors files and against llama.cpp's llama-server on the same GGUF, with
1, 4, 16 and 64 users at once. Two things are compared: **tokens per second**, the answer text written for all users
together, and **latency**, how long a user waits until the answer starts.

- **Users at once:** every user asks the next question as soon as the answer is complete.
- **Arriving at random:** questions come in at random times, a bit below what the engine can handle. Here only the
  latency is compared, since the tokens per second just follow how many questions come in.
- **Long prompts:** 16 users with prompts of about 8,000 tokens instead of about 1,000.

{% include benchmark-report.html report=b.serving tabs=true h=3 prefix="serving-" server=true %}
</section>
{% endif %}
{% if b.vit %}
<section id="vision-transformers" data-tab-panel data-tab-label="ONNX vision transformers" markdown="1">
<h2 class="tab-h">ONNX vision transformers</h2>

<span id="onnx"></span>Sharplight reads ONNX files directly. Every engine in the ONNX categories runs the same ONNX file: Sharplight, ONNX Runtime
with its CUDA, TensorRT, CoreML and CPU execution providers (EP), and TensorRT itself. TensorRT builds one engine per
model, precision and batch size before it can run; Sharplight and ONNX Runtime load the file as it is. TensorRT cannot
build some of these files (dynamically quantized int8 files, quantized language models, the R-CNN detectors); the
comparison is with ONNX Runtime (ORT in the charts) there.

ViT-B/16 (an image classifier) and DINOv2 ViT-L/14 (a feature extractor) as fp32, fp16 and int8 files at batch sizes 1,
8 and 32 images at once, as latency: the milliseconds until the result for all images is there. Each Sharplight backend is compared with the fastest other engine on the same device: on
the NVIDIA GPU with ONNX Runtime's CUDA EP, its TensorRT EP and TensorRT, on the Mac's GPU with ONNX Runtime's CoreML
EP, on the CPUs with ONNX Runtime's CPU EP.

{% include benchmark-report.html report=b.vit tabs=true h=3 prefix="vit-" %}
</section>
{% endif %}
{% if b.onnx %}
<section id="onnx-models" data-tab-panel data-tab-label="More ONNX models" markdown="1">
<h2 class="tab-h">More ONNX models</h2>

Convolutional networks, detectors, encoders and small language models as fp32 ONNX files on Sharplight's CUDA backend,
against ONNX Runtime's CUDA EP and its TensorRT EP, as latency: milliseconds per run (the TensorRT engine build is not
counted). Every engine runs the same ONNX file. These were measured before the vision transformers, on a different GPU
and with an earlier build. Each model is its own pair of bars; a row without a batch size is batch 1.

{% include benchmark-report.html report=b.onnx h=3 prefix="onnx-" %}
</section>
{% endif %}
</div>

## How we measure

Every comparison runs the engines one at a time on the same hardware with the same model file. Other engines run their
official builds with their default kernels. Language models run with all layers on the GPU, flash attention and no
prompt cache; a quality check (perplexity and a greedy answer) has to pass before a speed counts. ONNX outputs are
checked against ONNX Runtime's fp32 CPU result for every measured cell. These are our own measurements; the scripts to re-run them on your hardware are in the engine repository.

<div class="next-link">
  <p><strong>Method, hardware, versions and reproduction commands</strong><br><span class="muted">for engineers and evaluators</span></p>
  <a class="btn" href="{{ '/docs/benchmark-methodology/' | relative_url }}">Benchmark methodology →</a>
</div>
