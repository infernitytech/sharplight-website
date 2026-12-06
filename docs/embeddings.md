---
title: Embeddings and reranking
lead: Embed text and score documents against a query.
description: Text embeddings and reranking with local models in Sharplight.
permalink: /docs/embeddings/
---

## Embeddings

`ITextEmbedder` runs encoder embedders (bge, e5, MiniLM, nomic) and decoder embedders (Qwen3-Embedding). Batching,
truncation, pooling and normalization follow the model's metadata.

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddTextEmbedder(o => { o.ModelPath = "bge-small-en-v1.5"; o.Devices = [slot]; })
    .AddTextReranker(o => { o.ModelPath = "bge-reranker-v2-m3"; o.Devices = [slot]; });   // used below
await using var provider = services.BuildServiceProvider();
var embedder = provider.GetRequiredService<ITextEmbedder>();

using TextEmbeddingResult result = await embedder.EmbedAsync(["first text", "second text"]);   // owns pooled memory: dispose it
ReadOnlyMemory<float> vector = result.Embeddings[0];      // embedder.Dimensions long, L2-normalized when the model says so; valid until Dispose
using var query = await embedder.EmbedAsync(["what is a vector?"], new TextEmbeddingOptions { InputType = EmbeddingInputType.Query });   // the model's query prompt
using var small = await embedder.EmbedAsync(["text"], new TextEmbeddingOptions { Dimensions = 256 });                                  // Matryoshka cut
```

`EmbedIntoAsync(texts, destination)` writes the vectors into your own buffer, with nothing to dispose.
The path is a Hugging Face checkpoint folder.

| `TextEmbeddingOptions` | Effect |
|---|---|
| `InputType` | `Query` or `Document`: selects the model's query or document prompt |
| `Prompt` | names any other prompt the model defines; takes precedence over `InputType` |
| `Dimensions` | cuts a Matryoshka-trained embedding to a shorter length |

## Reranking

`ITextReranker` runs cross-encoders and yes/no decoder rerankers:

```csharp
var reranker = provider.GetRequiredService<ITextReranker>();
TextRerankingResult scores = await reranker.RerankAsync("what is a vector?", ["a quantity with direction", "a kind of animal"]);
// scores.Scores in [0, 1] per document, in input order
```

## Integration

`ITextEmbedder` and `ITextReranker` are task clients: they serialize concurrent requests.

- **Microsoft.Extensions.AI**: `services.AddSharplightEmbeddingGenerator(o => { o.ModelPath = "bge-small-en-v1.5"; o.Devices = [slot]; })`
  registers an `IEmbeddingGenerator<string, Embedding<float>>`.
- **HTTP**: `services.AddSharplightTextEmbedder(...)` and `AddSharplightTextReranker(...)` serve `/v1/embeddings` and
  `/v1/rerank`. See [serving]({{ '/docs/serving/' | relative_url }}).
- **Images and text in one space** (CLIP, SigLIP): `IImageEmbedder`, see [vision]({{ '/docs/vision/' | relative_url }}).

Verified models, compared with sentence-transformers: [model list]({{ '/models/?kind=embeddings' | relative_url }}).

Source: [api-overview.md, section 5](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md).
