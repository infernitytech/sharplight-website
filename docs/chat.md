---
title: Chat, tools and structured output
lead: Chat templates, reasoning, tool calls and constrained output.
description: Chat with local models in Sharplight using ModelService or IChatClient, with structured output and tool calls.
permalink: /docs/chat/
---

## With Microsoft.Extensions.AI

`SharplightChatClient` implements `IChatClient`. Messages and tools are rendered with the model's chat template;
reasoning becomes `TextReasoningContent`, tool calls `FunctionCallContent`, images `DataContent`.

```csharp
var services = new ServiceCollection().AddSharplight();
services.AddSharplightChatClient(o => { o.ModelPath = "qwen3-4b-q4_k_m.gguf"; o.Devices = [slot]; }, client => client.DefaultReasoning = ChatReasoning.Off)
    .UseFunctionInvocation();

var provider = services.BuildServiceProvider();
var chat = provider.GetRequiredService<IChatClient>();
var answer = await chat.GetResponseAsync("Why is the sky blue?");
Console.WriteLine(answer.Text);
```

The default backend runs one generation at a time. For callers on several threads, use an engine (below): it queues
their requests.

## With the engine and ModelService

An engine (`IGenerationEngine`, from `model.CreateEngine`) is what the HTTP endpoints use: it takes requests from any
thread, runs one at a time on a session of the model and queues the rest. `ModelService` adds the chat template and
parses reasoning and tool calls.

```csharp
var loader = provider.GetRequiredService<ModelLoader>();
using var model = new LlmModel(TaskModel.Load(loader, new LlmLoadOptions { ModelPath = "qwen3-4b-q4_k_m.gguf", Devices = [slot], ContextLength = 8192 }));
using var engine = model.CreateEngine(new ChatModelOptions { MaxConcurrentRequests = 1 });

var service = new ModelService(engine, new ModelServiceOptions { ModelName = "qwen3" });   // the chat template comes with the engine
var result = await service.Submit(new ChatRequest
{
    Messages = [new ChatTurn("system", "Answer briefly."), new ChatTurn("user", "Name three primary colours.")],
    MaxTokens = 128,
}).CompleteAsync();
Console.WriteLine(result.Choices[0].Text);             // also .Reasoning, .ToolCalls, .Usage
```

`Submit` builds and tokenizes the prompt synchronously; call it from a worker thread.

## Structured output

The engine masks tokens that would break the format before every sample, so the output always parses.

```csharp
var schema = """{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}""";
var request = new ChatRequest
{
    Messages = [new ChatTurn("user", "Where is the Eiffel Tower?")],
    ResponseFormat = OutputFormat.JsonSchema(schema),
    MaxTokens = 200,
};
```

| `OutputFormat` | Constrains to |
|---|---|
| `JsonSchema` | a JSON schema: types, properties, required fields, enums, constants, `anyOf` / `oneOf` / `allOf`, local `$ref` including recursion, array bounds, string lengths, patterns, common formats |
| `JsonObject` | any JSON object |
| `Regex` | a regular expression |
| `Gbnf` | a grammar in the llama.cpp format |
| `Choice` | one of a set of choices |

A reasoning block before the answer stays unconstrained.

Below the chat layer, use a `GrammarConstraint` on a `GenerationRequest`:

```csharp
var constraint = new GrammarConstraint(Grammar.FromJsonSchema(schema), model.Tokenizer);   // reuse across requests
var request = new GenerationRequest { PromptTokens = prompt, MaxTokens = 200, Constraint = constraint };
```

## Tool calls

Tools in a chat request are rendered in the model's own tool syntax, and calls come back typed. A forced call
(`ToolChoice.Required` or `ToolChoice.Function("name")`) or a strict tool is constrained to the tool-call syntax and the tool's
parameter schema.

## Scheduling

- Queued requests run in arrival order, one at a time per session. `MaxConcurrentRequests` above 1 runs that many
  independent sessions side by side, each with its own KV cache.
- A session keeps its context: when the next prompt continues the conversation, only the new part is read.
- A cancelled request frees its session at the next step; a queued one leaves the queue.
- A full queue (`MaxQueue`) raises `QueueFullException`; over HTTP, status 429 with `Retry-After`.
- `engine.GetMetrics()` returns queue depth, running requests and time-to-first-token and inter-token histograms.

Continuous batching (many sequences in one forward pass), a prefix cache shared across requests, `Priority` and fair
share between tenants are features of [Sharplight Server]({{ '/enterprise/' | relative_url }}).

## Speculative decoding

The engine can draft several tokens and verify them in one pass. Greedy output stays token-identical; sampled output
keeps the same distribution.

Turn it on with `ChatModelOptions`:

| Option | Source of drafts |
|---|---|
| `NgramDraftTokens` | prompt lookup; pays off for edits, code and quoting |
| `MtpDraftTokens` | the model's multi-token-prediction head, where the checkpoint has one; takes precedence over `NgramDraftTokens` |

The value is the number of draft tokens per step.

Source: [api-overview.md, sections 3 and 6](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md).
