---
title: API reference
lead: Where to find the reference for Sharplight's public API.
description: Pointers to the Sharplight API reference, the XML documentation, the API overview and the samples.
permalink: /docs/api-reference/
---

A generated API reference is not published yet. Until then:

- **XML documentation** on every public type and member, shipped with the packages.
- **[api-overview.md](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md)**: the long-form tour of the public API.

Types and members can still be renamed or moved between versions; the README's Packages section records package renames and [migration.md](https://github.com/infernitytech/sharplight/blob/main/docs/migration.md) lists every API break, old to new.

## Entry points

| Area | Package | Main types |
|---|---|---|
| Registration | `Sharplight` | `services.AddSharplight()`, `SharplightDefaults.CreateServiceProvider()` |
| Loading | `Sharplight.Core` | `ModelLoader`, `TaskModel`, `TaskLoadOptions`, `LlmModel`, `LlmLoadOptions` |
| Devices | `Sharplight.Core`, `.Cpu`, `.Vulkan`, `.Cuda`, `.Metal`, `.WebGpu` | `ExecutionProviderCatalog`, `DeviceSlot`, `CpuProvider`, `VulkanProvider`, `CudaProvider`, `WebGpuProvider` |
| Text generation | `Sharplight.Core` | `ITextGenerator`, `TextGenerationOptions`, `TextGenerationResult`, `SamplingOptions` |
| Serving | `Sharplight.Core` | `IGenerationEngine`, `GenerationRequest`, `ModelService`, `ChatRequest`, `ModelHost`, `OutputFormat`, `GrammarConstraint` |
| Retrieval | `Sharplight.Core` | `ITextEmbedder`, `ITextReranker` |
| Speech | `Sharplight.Core` | `ISpeechRecognizer`, `SpeechRecognitionOptions`, `ISpeechSynthesizer`, `SpeechSynthesisOptions`, `VoiceProfile`, `AudioBuffer`, `IAudioFileDecoder`, `IAudioFileEncoder` |
| Images and video | `Sharplight.Core`, `Sharplight.Video` | `IImageGenerator`, `ImageGenerationRequest`, `ImageGenerationOptions`, `IVideoGenerator`, `VideoEncoderCatalog`, `PngCodec` |
| Vision | `Sharplight.Core` | `IImageClassifier`, `IImageEmbedder`, `IObjectDetector`, `IPromptableSegmenter`, `ISemanticSegmenter`, `IDepthEstimator`, `ITextRecognizer`, `IImageUpscaler`, `RgbImage` |
| Packages | `Sharplight.Core` (`Sharplight.Package`) | `PackageTools`, `ModelPackage` |
| Model hub | `Sharplight.Hub` | `HubClient`, `ModelPuller`, `ModelStore` |
| HTTP | `Sharplight.AspNetCore` | `AddSharplightServer`, `UseSharplightServer`, `MapSharplightServer`, `SharplightServerOptions` |
| Microsoft.Extensions.AI | `Sharplight.Extensions.AI` | `SharplightChatClient`, `SharplightEmbeddingGenerator`, `SharplightSpeechToTextClient`, `SharplightTextToSpeechClient`, `SharplightImageGenerator` |

## Reference documents

The repository's [docs folder](https://github.com/infernitytech/sharplight/tree/main/docs) has one document per area:
`extensions-ai.md`, `model-format.md`, `model-hub.md`, `model-support.md`, `onnx-support.md`, `compatible-models.md`,
`verified-catalog.md`, `kv-cache.md`, `storage.md`, `studio.md`, `benchmarks.md`, `roadmap.md`.

## Samples

`samples/`: `Sharplight.Cli` (`sharplight`: generate, chat, benchmark, serve), `Sharplight.Convert`, `Sharplight.OnnxRun`, `Sharplight.Transcribe`,
`Sharplight.Speak`, `Sharplight.Vision`, `Sharplight.GenerateImage`, `Sharplight.GenerateVideo`, `Sharplight.EnhanceVideo`.
