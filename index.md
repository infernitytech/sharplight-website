---
layout: home
title: Ultra fast inference for .NET and other languages
lead: >-
  One open-source engine for language, speech, vision, image and video models, on NVIDIA, AMD, Intel and Apple GPUs
  (CUDA, Vulkan, Metal; WebGPU experimental, HIP for AMD in development) or the CPU. Written from scratch in C# with its own GPU kernels, not a wrapper around another
  engine. Native to .NET, with bindings for Python, Node.js, Rust and C/C++. The bindings load the engine as a native
  library, Sharplight.Native, and need no .NET runtime.
description: >-
  Sharplight is an open-source .NET inference engine for language, speech, vision, image and video models on CUDA,
  Vulkan, Metal, WebGPU and CPU: ultra fast inference for .NET, with bindings for Python, Node.js, Rust and C/C++. Free desktop
  app: Sharplight Studio.
permalink: /
hero:
  headline: Ultra fast inference
  primary: { label: Download Studio, url: /download/ }
  secondary: { label: "dotnet add package Sharplight", url: /developers/ }
  meta: "Windows, Linux and macOS · CUDA, Vulkan, Metal, WebGPU, CPU · Source on GitHub"
  image: studio-chat
  image_alt: Sharplight Studio's chat page with an answer streaming from a local model
speed:
  title: Measured against llama.cpp, vLLM, ONNX Runtime and TensorRT
  text: >-
    Same hardware, same model files and the same procedure for every engine. The benchmark page shows the comparisons
    in which Sharplight is level with or ahead of the fastest other engine, by category.
pillars_title: Why Sharplight
pillars:
  - title: Fast on the GPU you have
    text: >-
      Our own kernels for CUDA, Vulkan and Metal, and vectorized CPU code. Faster per GPU means fewer GPUs for the same
      work.
  - title: Every kind of model
    text: >-
      Chat and text, embeddings, speech to text, text to speech, vision, image and video generation: one load path, one
      client pattern.
  - title: Any GPU vendor
    text: >-
      NVIDIA through CUDA or Vulkan, AMD and Intel through Vulkan, Apple silicon through Metal, and any of them through
      the experimental WebGPU provider, also in the browser. A native HIP provider for AMD GPUs is in development. Choose
      hardware by price, not by lock-in.
  - title: Native to .NET, bindings for other languages
    text: >-
      One NuGet package, services.AddSharplight(), Microsoft.Extensions.AI adapters, and OpenAI- and Anthropic-compatible
      endpoints for ASP.NET Core. Bindings for Python, Node.js, Rust and C/C++ use the same engine as a native library
      with a C API, Sharplight.Native. They need no .NET runtime.
  - title: Checked models
    text: >-
      A catalog of open models that states how each one was checked against its reference implementation.
  - title: Open source
    text: >-
      MIT licensed and developed in the open on GitHub. Free for commercial use, no account needed.
products:
  - name: Sharplight
    kind: The engine, as NuGet packages
    text: Run models inside your .NET application, or serve them over OpenAI-compatible HTTP endpoints.
    url: /developers/
    link: Quick start
  - name: Sharplight Studio
    kind: The free desktop app
    text: Models in one click. Chat, images, video, speech and vision, and a local OpenAI-compatible server.
    url: /studio/
    link: See Studio
  - name: Sharplight Server
    kind: For organizations
    text: AI for your whole organization on your own servers, from one machine to a cluster. Free Community edition; in early access.
    url: /server/
    link: Editions and prices
cta_band:
  title: Run your first model in minutes
  text: Download Studio for a desktop app, add the NuGet package to your code, or talk to us about your organization.
---
{% include catalog-stats.html %}

## A few lines of C#

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddTextGenerator(o => { o.ModelPath = "qwen3-4b-q4_k_m.gguf"; o.Devices = [slot]; o.ContextLength = 8192; });
await using var provider = services.BuildServiceProvider();

var generator = provider.GetRequiredService<ITextGenerator>();
var completion = await generator.GenerateAsync("The capital of France is", new TextGenerationOptions { MaxTokens = 32 });
```

[Quick start]({{ '/developers/' | relative_url }}) · Other languages: [Python]({{ '/docs/python/' | relative_url }}),
[Node.js]({{ '/docs/nodejs/' | relative_url }}), [Rust]({{ '/docs/rust/' | relative_url }}),
[C/C++]({{ '/docs/cpp/' | relative_url }}) (native library, no .NET runtime) · [Docs]({{ '/docs/' | relative_url }}) · [GitHub]({{ site.github_repo }})

## What it runs

| Task | Examples | Checked models |
|---|---|---:|
| Text generation and chat | Qwen, Llama, Gemma, Mistral, Phi, gpt-oss, vision-language models | {{ n_text }} |
| Embeddings and reranking | bge, e5, MiniLM, nomic, EmbeddingGemma | {{ n_emb }} |
| Speech to text | Whisper, Moonshine, Canary, Parakeet | {{ n_stt }} |
| Text to speech, voice cloning | Kokoro, Chatterbox, XTTS v2, CosyVoice 3, F5-TTS | {{ n_tts }} |
| Image generation and editing | Stable Diffusion, FLUX.1, Qwen-Image | {{ n_img }} |
| Video generation | Wan 2.1 / 2.2, LTX-Video | {{ n_vid }} |
| Vision | Classification, detection, segmentation, depth, OCR, upscaling | {{ n_vision }} |
| Audio | Codecs, voice activity detection | {{ n_audio }} |

[All models]({{ '/models/' | relative_url }})

## Platforms

| | Windows | Linux | macOS (Apple silicon) |
|---|---|---|---|
| NVIDIA GPUs | CUDA or Vulkan | CUDA or Vulkan | |
| AMD and Intel GPUs | Vulkan | Vulkan | |
| Apple GPUs | | | Metal, or Vulkan via MoltenVK |
| CPU | x64, ARM64 | x64, ARM64 | ARM64 |
| Experimental | WebGPU | WebGPU | WebGPU |

WebGPU also runs the engine in Chrome and Edge as a technology preview. A native provider for AMD GPUs over ROCm's HIP
runtime is in development; until it is released, AMD GPUs run on Vulkan.

[Hardware and providers]({{ '/docs/hardware/' | relative_url }})
