---
title: Open source
lead: Sharplight and Sharplight Studio are MIT licensed and developed in the open.
description: License, contributing and governance of Sharplight, and what the open-source products and the commercial Sharplight Server each include.
permalink: /open-source/
---

## License

| | License | Source |
|---|---|---|
| Sharplight (engine, NuGet packages, command-line tools) | [MIT](https://github.com/infernitytech/sharplight/blob/main/LICENSE) | [public](https://github.com/infernitytech/sharplight) |
| Sharplight Studio | MIT | public |
| Verified-model catalog | MIT | public |
| Sharplight Server (in development) | commercial ([editions and licensing]({{ '/enterprise/#licensing' | relative_url }})) | closed |

Models have their own licenses; the [model list]({{ '/models/' | relative_url }}) shows each one.

## Open source and Sharplight Server

Sharplight is developed by Infernity Technologies GmbH. Sharplight Server, hardware and consulting pay for that work.
The open-source engine is complete for running models: every backend, every model type, the .NET packages, Studio, the
command line and the C API, and OpenAI-compatible endpoints that serve one request at a time per model. Serving many
people at once is Sharplight Server's job: continuous batching, a prefix cache shared across requests, clusters and
models spread over several machines. Server is built on the engine's public packages; engine fixes and speed-ups go
into the open-source repository. [Enterprise]({{ '/enterprise/' | relative_url }})

{% include editions-compare.html %}

## Credits

- **Formats**: llama.cpp / ggml (GGUF), Hugging Face (safetensors, transformers and diffusers layouts), ONNX,
  whisper.cpp, stable-diffusion.cpp.
- **References** for verification and benchmarks: those projects, onnxruntime and vLLM.
- **Bundled native libraries**: FFmpeg (LGPL-only build), miniaudio, Opus, Ogg, Vorbis, MoltenVK on macOS. Their
  licenses ship as third-party notices.
- **Studio**: Avalonia, Velopack.

## Contributing

- **Issues and model requests**: [GitHub issues](https://github.com/infernitytech/sharplight/issues). For a model,
  include the Hugging Face repository id and the file or quantization.
- **Benchmarks**: if your numbers differ or a comparison is unfair to another engine, open an issue.
- **Changes**: branch from `develop`, pull request against `develop`. Style: `docs/code-style.md`.
- **Catalog entries**: need the pinned revision and how the model was verified. See `docs/verified-catalog.md`.

```sh
dotnet build Sharplight.slnx -c Release
dotnet run --project tests/<Project> -c Release --no-build
```

## Project

- **Maintainer**: Infernity Technologies GmbH. Decisions are made in issues and pull requests.
- **Branches**: `develop` for integration, `main` stable, releases from `release/*`. CI builds and tests every push.
- **Releases**: NuGet packages from release branches; Studio preview builds from `develop`, stable builds from releases.
- **Roadmap**: [docs/roadmap.md](https://github.com/infernitytech/sharplight/blob/main/docs/roadmap.md).
- **Security**: report privately to [contact@infernity.at](mailto:contact@infernity.at).
