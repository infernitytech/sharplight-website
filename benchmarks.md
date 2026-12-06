---
title: Performance
lead: >-
  Sharplight against llama.cpp and vLLM, the engines most teams run today: the same model files, the same GPU, the same
  settings, one engine at a time. Every number on this page comes from the engine's published benchmark reports.
description: >-
  How fast Sharplight is, in plain terms: Gemma 4 E4B and Qwen3.8-27B against llama.cpp and vLLM on the same files, on
  NVIDIA (CUDA and Vulkan) and Apple silicon (Metal).
permalink: /benchmarks/
---
<link rel="stylesheet" href="{{ '/assets/benchmarks/benchmarks.css' | relative_url }}">
{%- assign r = site.data.bench.llm %}
{%- assign bars = site.data.bench.llm_bars | default: r %}

{% include benchmark-claim.html link="#charts" %}

{% include benchmark-tiles.html report=r link="" %}

## What this means for you

<ul class="takeaways">
  <li><strong>Faster on the files you already have.</strong> Sharplight reads the GGUF files llama.cpp uses and the
  safetensors checkpoints vLLM uses, so every comparison below runs the identical file on both engines.</li>
  <li><strong>Writing the answer</strong> (decode) is the speed you see while text appears; <strong>reading the
  prompt</strong> (prefill) is how quickly a long document, chat history or code base is taken in before the first word.
  Both are measured from short prompts to 32,000 tokens of context.</li>
  <li><strong>One engine for every GPU.</strong> The same engine runs on NVIDIA through CUDA, on any Vulkan GPU (NVIDIA,
  AMD, Intel) and on Apple silicon through Metal. vLLM has no Vulkan backend.</li>
  <li><strong>No per-token fees.</strong> Sharplight runs on your own hardware and the engine is open source (MIT).</li>
</ul>

<h2 id="charts">Charts</h2>

Each chart shows tokens per second (longer bar = faster), one group of bars per context size: Sharplight, llama.cpp and
vLLM on every backend, each engine at its fastest file of the bit width. Compare engines within one backend; backends
ran on different hardware. The comparisons on the identical file are on the
[technical page]({{ '/benchmarks/technical/' | relative_url }}).

{% include benchmark-report.html report=bars collapse=true h=3 %}

{% if site.data.bench.serving %}
<h2 id="many-requests">Many requests at once: Sharplight Server</h2>
<p class="bench-note">These charts are measured with <a href="{{ '/enterprise/' | relative_url }}">Sharplight Server</a>,
whose continuous batching runs many requests in every step on the GPU. The open-source engine serves one request at a
time per model; the charts above are its numbers. <a href="{{ '/open-source/#open-source-and-sharplight-server' | relative_url }}">Open source and Server</a></p>
{% include benchmark-report.html report=site.data.bench.serving collapse=true h=3 prefix="serving-" server=true %}
{% endif %}
{% if site.data.bench.vit %}
<h2 id="vision-models">Vision models (ONNX)</h2>
{% include benchmark-report.html report=site.data.bench.vit collapse=true h=3 prefix="vit-" %}
{% endif %}
{% unless site.data.bench.serving and site.data.bench.vit %}
<p class="bench-next"><strong>Coming next:</strong>
{%- unless site.data.bench.serving %} many requests at once (1 to 64 people sharing one GPU, measured with Sharplight Server) against vLLM and llama-server{% endunless %}
{%- unless site.data.bench.serving or site.data.bench.vit %};{% endunless %}
{%- unless site.data.bench.vit %} vision transformers (ONNX) against ONNX Runtime and TensorRT{% endunless %}.
They appear here as soon as the measurements are published.</p>
{% endunless %}

## How we measure

Every comparison runs the engines one at a time on the same GPU, with the same model file, all layers on the GPU,
flash attention, one request at a time (the many-requests charts excepted), no speculative decoding and no prompt cache. Other engines run their official
builds. Each Sharplight number names the engine commit it was measured at, and a quality check (perplexity and a greedy
answer) has to pass before a number counts. These are our own measurements; the scripts to re-run them on your hardware
are in the engine repository.

<div class="next-link">
  <p><strong>All numbers, method and reproduction commands</strong><br><span class="muted">for engineers and evaluators</span></p>
  <a class="btn" href="{{ '/benchmarks/technical/' | relative_url }}">Technical benchmarks →</a>
</div>
