---
title: Hardware and providers
lead: Execution providers, tested devices and device selection.
description: Sharplight execution providers, covering Vulkan and CUDA GPUs, CPU, macOS, device features and fallbacks.
permalink: /docs/hardware/
---

## Platforms

| | Windows | Linux | macOS (Apple silicon) |
|---|---|---|---|
| Architectures | x64, ARM64 | x64, ARM64 | ARM64 |
| GPU | Vulkan; CUDA on NVIDIA (x64) | Vulkan; CUDA on NVIDIA | Metal (new); Vulkan through MoltenVK, opt-in |
| CPU | yes | yes | yes |

Intel Macs are not supported. On NVIDIA GPUs both GPU providers are available: Vulkan is the default, CUDA is chosen
per GPU (see [choosing between CUDA and Vulkan](#choosing-between-cuda-and-vulkan)). Windows on ARM64 has no NVIDIA
driver and uses Vulkan.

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

## The CPU provider

Vectorized kernels for x64 (AVX2, AVX-512 where present) and ARM64 (NEON). It runs every model the GPU provider runs
and is the reference the GPU kernels are tested against. Kernels are compiled
fully optimized on first use, independent of the application's JIT settings.

## macOS

Discovery order is Metal, Vulkan (when MoltenVK is added), CPU. The command-line tool's `--provider metal|vulkan` picks one.

- **Metal** (new, November 2026). The same kernel library as the Vulkan provider, compiled for Metal. In preview
  builds only, and so far tested and measured on a virtualized machine only.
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
[benchmarks.md](https://github.com/infernitytech/sharplight/blob/main/docs/benchmarks.md).
