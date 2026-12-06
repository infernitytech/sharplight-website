---
title: First text generation
lead: Load a language model and generate text, whole or streamed.
description: Generate text with a local language model from C# using Sharplight's ITextGenerator.
permalink: /docs/text-generation/
---

Needs the [package]({{ '/docs/getting-started/' | relative_url }}) and a model file, for example Qwen3 0.6B Q8_0 from
the [model list]({{ '/models/' | relative_url }}).

## Generate

```csharp
using Microsoft.Extensions.DependencyInjection;

var services = new ServiceCollection()
    .AddSharplight()
    .AddTextGenerator(o =>
    {
        o.ModelPath = "Qwen3-0.6B-Q8_0.gguf";
        o.ContextLength = 8192;
    });
// Settings that need other services go through the options builder of the registration.
services.AddOptions<TaskLoadOptions>(TaskLoadOptions.NameFor<ITextGenerator>())
    .Configure<ExecutionProviderCatalog>((o, catalog) =>
    {
        var gpu = catalog.Discover().First(d => d.Availability.IsAvailable).Provider;
        o.Devices = [new DeviceSlot { Device = gpu.OpenDevice(gpu.GetDevices()[0]) }];
    });
await using var provider = services.BuildServiceProvider();

var generator = provider.GetRequiredService<ITextGenerator>();
TextGenerationResult completion = await generator.GenerateAsync(
    "The capital of France is", new TextGenerationOptions { MaxTokens = 32 });
Console.WriteLine(completion.Text);
```

`ModelPath` is a GGUF file, a Hugging Face checkpoint folder or a `.slm` package. `ModelPath` and `Devices` are
required. The model loads once, on first use.

## Stream tokens

```csharp
var options = new TextGenerationOptions
{
    MaxTokens = 128,
    Sampling = new SamplingOptions { Temperature = 0.7f, TopP = 0.95f, Seed = 42 },
    StopStrings = ["\n\n"],
};
await foreach (var token in generator.GenerateStreamingAsync("Once upon a time", options))
{
    Console.Write(token.Text);
}
```

The call returns before any compute starts and tokens are produced on a background thread, so it is safe on a UI
thread. Cancellation is observed between tokens.

## Load the model yourself

To control the model object, load it and create the client from it:

```csharp
var loader = provider.GetRequiredService<ModelLoader>();
using var model = new LlmModel(TaskModel.Load(loader, new LlmLoadOptions { ModelPath = "Qwen3-0.6B-Q8_0.gguf", Devices = [slot], ContextLength = 8192 }));

using var generator = model.CreateTextGenerator();
var result = await generator.GenerateAsync("The capital of France is", options);
Console.WriteLine($"{result.Stats?.DecodeTokensPerSecond:F1} tok/s");
```

- Each call starts from an empty context. For multi-turn chat with context reuse, use an engine
  ([chat]({{ '/docs/chat/#with-the-engine-and-modelservice' | relative_url }})).
- `TaskModel.Load` reads the file and builds the graphs. Nothing is compiled or uploaded until the first request.
- `LlmLoadOptions` also controls splitting a model over several devices and the CPU fallback for what does not fit.
- A text generator is for one thread at a time.

## Images in the prompt

Images go through the engine and the chat layer: `model.CreateEngine` loads the vision encoder with the model
(`ChatModelOptions.RgbImage`, on by default), and `ModelService` takes image parts in chat messages
([chat]({{ '/docs/chat/#with-the-engine-and-modelservice' | relative_url }})).

A GGUF vision model takes its projector file in the load options: `Auxiliary = { [AuxiliaryRoles.Mmproj] = path }`.

## Next

- [Chat, tools and structured output]({{ '/docs/chat/' | relative_url }})
- [Serve an OpenAI-compatible endpoint]({{ '/docs/serving/' | relative_url }})
