---
title: Serve an OpenAI-compatible endpoint
lead: Serve a model over the OpenAI and Anthropic HTTP APIs, from the command line or from ASP.NET Core.
description: Serve local models over OpenAI- and Anthropic-compatible HTTP endpoints with Sharplight.
permalink: /docs/serving/
---

Three ways: the Server page in [Studio]({{ '/docs/studio/' | relative_url }}), the `sharplight serve` command, or
`Sharplight.AspNetCore` in your application.

## From the command line

```sh
sharplight serve Qwen/Qwen3-0.6B-GGUF:Q8_0 --listen http://127.0.0.1:8080
```

This pulls the model from Hugging Face, converts it to a `.slm` package, precompiles it and serves it.

```sh
curl http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen3-0.6b:q8_0", "messages": [{"role": "user", "content": "Say hi"}]}'
```

Model names are `owner/repo[:tag]`; the tag picks a GGUF quantization (default: Q4_K_M, then Q8_0). `--api-key` sets a
key. Other commands: `search`, `pull`, `list`, `show`, `run` (interactive chat), `rm`.

## In your application

```csharp
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSharplight();

// ... create a ModelHost (below); a single ModelService goes in with host.Adopt(name, service) ...

builder.Services.AddSharplightServer(host, o =>
{
    o.ApiKeys.Add("secret");
    o.DefaultSampling = new SamplingOptions { Temperature = 0.7f, TopP = 0.95f };
});

var app = builder.Build();
app.UseSharplightServer();      // CORS, API keys, error mapping; call before the Map* methods
app.MapSharplightServer();      // everything the options enable
app.Run();
```

`SharplightServerOptions` switches APIs on and off and sets keys, CORS origins, request limits, timeouts and whether an
unknown `model` falls back to the default.

### Several models, loaded on demand

`ModelHost` loads registered models on first use within the device memory budget, evicts the least recently used idle
model when memory is short, and unloads idle models after a timeout.

```csharp
using var host = new ModelHost(new ModelHostOptions { ReserveBytes = 2L << 30, IdleTimeout = TimeSpan.FromMinutes(10) });
host.Register(new ModelRegistration
{
    Name = "qwen3-4b",
    Loader = new LlmChatModelLoader(loader, "qwen3-4b", "qwen3-4b-q4_k_m.gguf", load, new ChatModelOptions { MaxConcurrentRequests = 1 }),
});
```

`loader` is the container's `ModelLoader`, `load` an `LlmLoadOptions` with the devices, `MaxConcurrentRequests` the
number of requests that run at the same time (default 1; each extra one is a separate session with its own KV cache).

## Endpoints

| API | Endpoints |
|---|---|
| OpenAI-compatible | `/v1/chat/completions`, `/v1/responses`, `/v1/completions`, `/v1/models` |
| Anthropic-compatible | `/v1/messages`, `/v1/messages/count_tokens` |
| Retrieval, for registered models | `/v1/embeddings`, `/v1/multi-vector`, `/v1/rerank` |
| Speech | `/v1/audio/transcriptions` (also live over WebSocket), `/v1/audio/translations`, `/v1/realtime`, `/v1/audio/speech`, `/v1/audio/voices`, `/v1/audio/conversation` |
| Images | `/v1/images/generations`, `/v1/images/edits` |
| Classification | `/v1/classify`, `/v1/classify/zero-shot`, `/v1/classify/tokens`, `/v1/classify/entities`, `/v1/score/spans` |
| Time series | `/v1/timeseries/forecast` |
| Protein and DNA | `/v1/bio/embeddings`, `/v1/bio/predict`, `/v1/bio/variants`, `/v1/bio/contacts`, `/v1/bio/likelihood`, `/v1/bio/structure` ([details]({{ '/docs/biology/#http' | relative_url }})) |
| Operations | `/health`, `/health/live`, `/health/ready`, `/metrics` (Prometheus), `/admin/models`, `/admin/status` |

Additional request fields: `min_tokens`, `ignore_eos`, `user`,
`response_format` (`json_object`, `json_schema`), strict tools, and the vLLM guided-decoding fields (`guided_json`,
`guided_regex`, `guided_grammar`, `guided_choice`).

## Scheduling

Each session of a chat model serves one request at a time:

- A request runs alone on a session of the model, with its own sampling. Further requests wait in a first-in, first-out
  queue (`--max-queue`, `ChatModelOptions.MaxQueue`).
- `slots` (`--slots`, default 4 in the command; `ChatModelOptions.MaxConcurrentRequests`, default 1) above 1 runs that many independent sessions side by side, each with its
  own KV cache; they are not merged into one forward pass.
- A session keeps its context, so the next turn of a conversation reads only the new part of the prompt.
- Speculative decoding (draft heads, n-gram drafts) and structured output work per request.
- A full queue answers 429 with `Retry-After`. `/health/ready` answers 503 while a model loads or the server drains.

`/metrics` exposes queue depth, running requests, time-to-first-token and inter-token histograms and speculation
acceptance.

Continuous batching (many requests in every forward pass), a prefix cache shared across requests, priorities and fair
sharing between tenants are [Sharplight Server]({{ '/enterprise/' | relative_url }}) features; the many-requests
[benchmarks]({{ '/benchmarks/' | relative_url }}) are measured with it.

## Limits

One process on one machine, with API keys, one request at a time per model. Continuous batching, several machines,
models split across nodes, separate tenants and directory sign-in are the scope of Sharplight Server (in development):
see [Open source and Server]({{ '/open-source/#open-source-and-sharplight-server' | relative_url }}) and
[Enterprise]({{ '/enterprise/' | relative_url }}).

Source: [api-overview.md, sections 3 and 4](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md),
[model-hub.md](https://github.com/infernitytech/sharplight/blob/main/docs/model-hub.md).
