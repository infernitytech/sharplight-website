---
title: Install the packages
lead: Add Sharplight to a project and list the devices it finds.
description: Install the Sharplight NuGet packages and discover the available devices.
permalink: /docs/getting-started/
---

## Requirements

- .NET 11 SDK
- Windows or Linux (x64, ARM64), or macOS on Apple silicon
- For GPU use: your GPU vendor's Vulkan driver; on NVIDIA GPUs, alternatively the NVIDIA driver alone (R580 or later)
  for the CUDA provider. Without a GPU driver, models run on the CPU. See [hardware]({{ '/docs/hardware/' | relative_url }}).
- A model: a GGUF file, a Hugging Face checkpoint folder, an ONNX model or a `.slm` package
  ([verified models]({{ '/models/' | relative_url }}))

## Install

```sh
dotnet add package Sharplight --prerelease
```

Version 0.6 (alpha); the API may still change before 1.0.

## Register and discover devices

```csharp
using Microsoft.Extensions.DependencyInjection;

await using var provider = new ServiceCollection()
    .AddSharplight()
    .BuildServiceProvider();

var catalog = provider.GetRequiredService<ExecutionProviderCatalog>();
foreach (var discovered in catalog.Discover())
{
    Console.WriteLine($"{discovered.Provider.Name}: available = {discovered.Availability.IsAvailable} ({discovered.Availability.Reason})");
}
```

`Discover()` lists providers in order of preference, GPUs first. Open a device to load models on:

```csharp
var gpu = catalog.Discover().First(d => d.Availability.IsAvailable).Provider;
var slot = new DeviceSlot { Device = gpu.OpenDevice(gpu.GetDevices()[0]) };
```

The other guides use `slot` for this device.

## Individual registrations

`AddSharplight()` calls all of the registrations below. To take only some, for example GGUF models on the CPU:

```csharp
var services = new ServiceCollection()
    .AddGgufImporter()
    .AddSharplightArchitectures()
    .AddCpuProvider();
```

| Package | Registration | Adds |
|---|---|---|
| `Sharplight` | `AddSharplight()` | everything below |
| `Sharplight.Core` | `AddSharplightTasks()`, `AddSharplightArchitectures()`, `AddPackageImporter()` | task clients, model architectures, `.slm` packages |
| `Sharplight.Import.Gguf` / `.HuggingFace` / `.Onnx` | `AddGgufImporter()`, `AddHuggingFaceImporter()`, `AddOnnxImporter()` | one source format each |
| `Sharplight.Cpu`, `Sharplight.Vulkan`, `Sharplight.Metal` | `AddCpuProvider()`, `AddVulkanProvider()`, `AddMetalProvider()` | execution providers (register GPUs first) |
| `Sharplight.Cuda` (not in `Sharplight`) | `AddCudaProvider()` | the CUDA provider for NVIDIA GPUs (preview) |
| `Sharplight.WebGpu` + `Sharplight.WebGpu.Runtime` (not in `Sharplight`) | `AddWebGpuProvider()` | the WebGPU provider (experimental) |
| `Sharplight.AspNetCore` | `AddSharplightServer(...)` | HTTP endpoints |
| `Sharplight.Extensions.AI` | `AddSharplightChatClient(...)` and others | `Microsoft.Extensions.AI` adapters |

Registrations are idempotent. Options are `Microsoft.Extensions.Options` classes and bind from configuration.

## Without a host

For scripts and tests:

```csharp
using var services = SharplightDefaults.CreateServiceProvider();
```

## Build from source

```sh
git clone https://github.com/infernitytech/sharplight
cd sharplight
dotnet build Sharplight.slnx -c Release
```

Next: [First text generation]({{ '/docs/text-generation/' | relative_url }})
