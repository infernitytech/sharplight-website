---
title: Hardware and providers
lead: Execution providers, tested devices and device selection.
description: Sharplight execution providers, covering Vulkan, CUDA, Metal, WebGPU and HIP, AMD GPUs, the CPU, the browser, device features and fallbacks.
permalink: /docs/hardware/
---

## Platforms

| | Windows | Linux | macOS (Apple silicon) |
|---|---|---|---|
| Architectures | x64, ARM64 | x64, ARM64 | ARM64 |
| GPU | Vulkan; CUDA on NVIDIA (x64) | Vulkan; CUDA on NVIDIA | Metal (new); Vulkan through MoltenVK, opt-in |
| CPU | yes | yes | yes |
| Experimental | WebGPU (x64) | WebGPU (x64, ARM64) | WebGPU |
| In development | HIP on AMD GPUs (HIP SDK) | HIP on AMD GPUs (ROCm 6 / 7) | |

Intel Macs are not supported. On NVIDIA GPUs both GPU providers are available: Vulkan is the default, CUDA is chosen
per GPU (see [choosing between CUDA and Vulkan](#choosing-between-cuda-and-vulkan)). Windows on ARM64 has no NVIDIA
driver and uses Vulkan. AMD and Intel GPUs run on Vulkan.

## The Vulkan provider

Works with NVIDIA, AMD and Intel GPUs: it needs the GPU vendor's Vulkan driver and nothing else. Kernels are written in Slang and compiled to SPIR-V.

- **Features and fallbacks.** Each device's features are detected. Matrix products run on cooperative matrices where
  the device has them and on fallback kernels where it does not. Every feature has a fallback, and a feature can be
  switched off per device when a driver misbehaves.
- **Tested on.** An NVIDIA GPU with cooperative matrices, an AMD integrated GPU with the RADV driver (fallback paths)
  and llvmpipe, a software Vulkan driver. Published benchmarks are from NVIDIA RTX PRO cards. Intel GPUs are supported
  through the same Vulkan path but have not been tested by us yet; reports are welcome.
- **Several GPUs.** A model can be split over devices by layers, with a CPU fallback for what does not fit.
- **Precision.** Defaults keep near-f32 accuracy. `--matrix-precision reduced` in the tools (`TaskLoadOptions.MatrixPrecision`; the *Reduced* matrix
  precision in Studio) opts in to half-precision kernel paths where they exist. `MatrixPrecision.Fast` (`--matrix-precision fast`) is an
  opt-in mode in the same accuracy class as TF32.

## The CUDA provider

`Sharplight.Cuda` runs models on NVIDIA GPUs through the CUDA driver. It runs every model the Vulkan provider runs,
with the same kernel library, plus kernels written in CUDA C++ that use what Vulkan does not expose on NVIDIA GPUs
(more shared memory per workgroup, asynchronous copies, FP8 and FP4 tensor-core products). It is in preview.

- **Requirements.** Only the NVIDIA driver, of the CUDA 13 branch: R580 or later. No CUDA toolkit, nothing on the
  library path: the CUDA compiler (NVRTC) it needs ships with Sharplight. An older driver fails at kernel load with a
  message to update the driver.
- **GPUs.** Compute capability 7.5 or later: Turing (RTX 20 series, T4) and newer, through Ampere, Ada, Hopper and
  Blackwell. Older NVIDIA GPUs are not listed by the CUDA provider and keep the Vulkan provider. Tensor cores are used
  from compute capability 8.0, FP8 from 8.9 (Ada, Hopper, Blackwell).
- **Platforms.** Windows x64, Linux x64 and Linux ARM64 (Grace, DGX Spark, Jetson Thor). Not macOS.
- **Packages.** `Sharplight.Cuda` (the provider) brings `Sharplight.Cuda.Runtime` (NVRTC and its headers, with
  NVIDIA's license). `AddSharplight()` does not include it: reference `Sharplight.Cuda` and call
  `AddCudaProvider()`. cuBLASLt is an optional extra (`Sharplight.Cuda.Blas.<rid>`) and not needed for full speed.
  Studio ships with the CUDA provider on Windows x64 and Linux.
- **Precompiled code.** A `.slm` package can carry the kernels as PTX and as machine code (cubins) per compute
  capability, so a load needs neither NVRTC nor the driver's compiler.

### Choosing between CUDA and Vulkan

Both providers list the same NVIDIA GPU, with the same device UUID. Vulkan stays the default: providers are discovered
in registration order, CUDA registers after Vulkan, and the first available GPU provider is taken.

- **Command-line tools:** `--provider cuda` (or `vulkan`, `metal`; `--cpu` for the CPU).
- **Code:** `ExecutionProviderCatalog.TryFind("cuda", ...)`, then open a device of that provider.
- **Studio:** Settings > Engine > Compute devices has a provider per GPU (*Automatic*, *Vulkan*, *CUDA*). When CUDA
  cannot be used (driver older than CUDA 13.0, no supported GPU, a failed load), Studio falls back to Vulkan and says so.
- Without a Vulkan loader (for example a container with only the NVIDIA driver libraries mounted) CUDA is the GPU
  provider.
- `CUDA_VISIBLE_DEVICES` selects or hides GPUs for the CUDA provider, as `SHARPLIGHT_VK_DEVICES` does for Vulkan.

The [benchmarks]({{ '/benchmarks/' | relative_url }}) name the provider of every Sharplight row.

## AMD GPUs and the HIP provider

AMD GPUs run models on the Vulkan provider. A native provider over AMD's HIP runtime (`Sharplight.Hip`) is in
development: it lists the AMD GPUs ROCm sees and compiles kernels for RDNA (Radeon RX 6000 / 7000 / 9000) and Instinct
GPUs (MI200, MI300, MI350), but it does not run models yet and is not published as a package.

## The WebGPU provider (experimental)

`Sharplight.WebGpu` runs the Vulkan provider's kernels through the WebGPU API: on the desktop over wgpu-native, which the
`Sharplight.WebGpu.Runtime` package carries for Linux x64 / ARM64, Windows x64 and macOS. It is not part of
`AddSharplight()` and runs at roughly half of Vulkan's speed, so it is meant for testing, not as the default.

- **Studio:** Settings > Engine > *Experimental: WebGPU provider* (off by default, from the next start) adds a *WebGPU*
  entry to each GPU's provider picker. *Automatic* stays on Vulkan.
- **Command-line tool:** `--provider webgpu`.
- **C API and language bindings:** name `webgpu` in the engine's providers and put the wgpu-native library next to the
  Sharplight library (or set `SHARPLIGHT_WEBGPU_LIBRARY`).

## In the browser

The engine also runs inside a web page, compiled to WebAssembly: a chat model on the CPU provider in a web worker,
downloaded once and kept in the browser's storage, nothing sent anywhere after the download. The
[browser sample](https://github.com/infernitytech/sharplight/blob/main/docs/web.md) shows how to build and serve it. The
WebGPU provider runs in Chrome and Edge 137 or later as well, with kernels precompiled for the browser's GPU; this is a
technology preview, not a package yet.

## The CPU provider

Vectorized kernels for x64 (AVX2, AVX-512 where present) and ARM64 (NEON). It runs every model the GPU provider runs
and is the reference the GPU kernels are tested against. Kernels are compiled
fully optimized on first use, independent of the application's JIT settings.

- **Apple M4 and later:** int8 products of quantized ONNX models use the SME matrix unit, and batched products and
  convolutions call Accelerate, which runs them on SME too.
- **Intel Xeon 4th generation and later (Linux):** int8 products of quantized ONNX models use the AMX tile unit.

## macOS

Discovery order is Metal, Vulkan (when MoltenVK is added), CPU. The command-line tool's `--provider metal|vulkan` picks one.

- **Metal**. The same kernel library as the Vulkan provider, compiled for Metal, plus Metal 4 tensor operations for
  matrix products on M5 / M6 GPUs. In preview builds; tested and measured on an Apple M6 Mac mini.
- **Vulkan through MoltenVK**, an opt-in: add the `Sharplight.Vulkan.MoltenVK` package. The command-line tool and Studio
  ship Metal and CPU only. MoltenVK does not expose cooperative matrices, so the fallback kernels run.
- **CPU**.

## Choosing a device

```csharp
var catalog = provider.GetRequiredService<ExecutionProviderCatalog>();
foreach (var discovered in catalog.Discover().Where(d => d.Availability.IsAvailable))
{
    foreach (var info in discovered.Provider.GetDevices())
    {
        Console.WriteLine($"{discovered.Provider.Name}: {info}");
    }
}

var gpu = catalog.Discover().First(d => d.Availability.IsAvailable).Provider;
var slot = new DeviceSlot { Device = gpu.OpenDevice(gpu.GetDevices()[0]) };
```

Providers are listed GPUs first. `VulkanProviderOptions.VisibleDevices` (or `SHARPLIGHT_VK_DEVICES`) selects which Vulkan devices are used, for example
`SHARPLIGHT_VK_DEVICES=1`; `CUDA_VISIBLE_DEVICES` does the same for CUDA. To use CUDA, register it with
`services.AddCudaProvider()` and pick it by name:

```csharp
if (catalog.TryFind("cuda", out var cuda) && cuda.CheckAvailability().IsAvailable)
{
    var slot = new DeviceSlot { Device = cuda.OpenDevice(cuda.GetDevices()[0]) };
}
```

## First-load time

Kernels are compiled the first time a model runs on a device and cached per user. A `.slm` package can carry
precompiled code that skips this: see [model formats]({{ '/docs/model-formats/' | relative_url }}).

## Memory

The weights, plus the context (KV cache) for language models, have to fit the device memory. The
[model list]({{ '/models/' | relative_url }}) gives an approximate figure per variant, and Studio shows a fit estimate
before loading.

## Troubleshooting

| Problem | Fix |
|---|---|
| No GPU found | Install or update the vendor's Vulkan driver. On Linux, check that `vulkaninfo` lists the GPU. |
| CUDA not available on an NVIDIA GPU | Update the NVIDIA driver to R580 or later (CUDA 13); `nvidia-smi` shows the CUDA version the driver supports. GPUs older than compute capability 7.5 use Vulkan. |
| Wrong GPU chosen | Set `SHARPLIGHT_VK_DEVICES`, or pick the device in Studio's load panel. |
| Crash or wrong output on one GPU | Disable the device feature involved, and open an issue with GPU model and driver version. |

Source: [README](https://github.com/infernitytech/sharplight/blob/main/README.md),
[cuda.md](https://github.com/infernitytech/sharplight/blob/main/docs/cuda.md),
[hardware.md](https://github.com/infernitytech/sharplight/blob/main/docs/hardware.md),
[macos.md](https://github.com/infernitytech/sharplight/blob/main/docs/macos.md),
[hip.md](https://github.com/infernitytech/sharplight/blob/main/docs/hip.md),
[web.md](https://github.com/infernitytech/sharplight/blob/main/docs/web.md),
[benchmarks.md](https://github.com/infernitytech/sharplight/blob/main/docs/benchmarks.md).
