---
title: Python
lead: Run models from Python with the sharplight package.
description: Use the Sharplight engine from Python. Covers install, devices, loading models, chat and streaming, speech, embeddings, reranking, classification, errors and cancellation.
permalink: /docs/python/
---

The `sharplight` package calls the engine's C API (the native library `Sharplight.Native`) through `ctypes`. It needs no .NET
runtime, no compiler and no other Python package. The package's
[README](https://github.com/infernitytech/sharplight/blob/main/bindings/python/README.md) lists every task. This page covers
the common ones.

```python
import sharplight

with sharplight.Engine() as engine:
    model = engine.load_model("SmolLM2-135M-Instruct-Q8_0.gguf")      # the best GPU, else the CPU
    print(model.chat("What is the capital of France?", max_tokens=64).text)
```

Models are GGUF files or `.slm` packages. To use a Hugging Face checkpoint or an ONNX model, convert it once with the
`sharplight convert` command-line tool ([model formats]({{ '/docs/model-formats/' | relative_url }})).

## Requirements

- Python 3.9 or later
- Linux x64 or ARM64 (glibc 2.34 or later), macOS 14 or later on Apple silicon, or Windows x64 or ARM64
- For GPU use, the same drivers as the .NET packages ([hardware]({{ '/docs/hardware/' | relative_url }})). Without a GPU
  driver, models run on the CPU.

## Install

Each platform wheel bundles the native library. The package is not on PyPI yet. Until it is, install the wheel for your
platform from the assets of a [GitHub release](https://github.com/infernitytech/sharplight/releases):

```sh
pip install sharplight-<version>-py3-none-<platform>.whl
```

| Platform | Wheel tag |
|---|---|
| Linux x64 / ARM64 | `manylinux_2_34_x86_64` / `manylinux_2_34_aarch64` |
| macOS (Apple silicon) | `macosx_14_0_arm64` |
| Windows x64 / ARM64 | `win_amd64` / `win_arm64` |

The Linux x64 and Windows x64 wheels include NVIDIA's runtime compiler for the CUDA provider. Optional extras:

```sh
pip install numpy     # numpy arrays for embeddings and audio (to_numpy())
pip install pillow    # Pillow images, image files other than PPM / PGM
```

### From a source checkout

Build the C API library from a clone of the engine repository, install the Python sources in editable mode, then point
`SHARPLIGHT_LIBRARY` at the library:

```sh
dotnet publish src/Sharplight.Native -c Release -r linux-x64 -o out     # osx-arm64, win-x64, ...
pip install -e bindings/python
export SHARPLIGHT_LIBRARY=$PWD/out                                    # the library file or its folder
```

The package searches for the library in this order:

1. the path given to `sharplight.load_library(path)`
2. `SHARPLIGHT_LIBRARY`
3. the copy in the wheel
4. the system's library path

## Engine, devices and loading

```python
engine = sharplight.Engine()                       # or Engine(storage_root="kernels", providers=["vulkan", "cpu"])
for device in engine.devices:                      # GPUs first; opens no device
    print(device.id, device.name, device.kind.name, device.total_memory)

engine.select_device("gpu")                        # "auto", "gpu", "cpu", "vulkan", "cuda:1", ...
fit = engine.plan_fit("model.gguf", context_length=8192)
print(fit.verdict.name, fit.required_bytes)        # FITS, NEEDS_OFFLOAD, ...; loads nothing

model = engine.load_model(
    "model.gguf",
    task="chat",                                   # the default; see the task names below
    device="auto",
    context_length=4096,
    slots=2,                                       # independent sessions (default 1)
    progress=lambda p: print(p.phase.name, p.completed, p.total),
)
print(model.info.state.name, model.info.device_id, model.info.resident_bytes)
model.close()                                      # or: with engine.load_model(...) as model:
engine.close()
```

The engine stores compiled kernels in `storage_root`, by default a folder in the user's cache directory. Later loads
reuse them. `engine.precompile(path, device=...)` compiles a model's kernels ahead of time without loading its weights.

Common `task` values: `"chat"`, `"speech-recognition"`, `"speech-synthesis"`, `"text-embedding"`, `"text-reranking"`,
`"text-classification"`. The README lists the vision, generation and audio tasks.

Engine log messages go to the `sharplight` logger of Python's `logging` module. To handle them yourself, pass
`on_log=lambda level, category, message: ...` to `Engine`.

## Chat

```python
result = model.chat(
    [{"role": "system", "content": "You are a helpful assistant."}, {"role": "user", "content": "Hi!"}],
    max_tokens=256, temperature=0.7, top_p=0.9, seed=42, stop=["\n\n"],
)
print(result.text, result.finish_reason.name, result.prompt_tokens, result.generated_tokens)
```

A plain string is one user message. Messages use OpenAI's shapes, including `tool_calls` and `tool_call_id`. A message's
`content` can also be a list of parts: `{"type": "text", "text": ...}`, `{"type": "image", "path": "cat.jpg"}` (or
`"data"` with PNG / JPEG bytes) and `{"type": "audio", "data": <WAV bytes>}` for models that take images or audio.

```python
answer = model.chat("Name a city.", json_schema={
    "type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"],
})
print(answer.text)                                 # JSON that matches the schema

answer = model.chat("What's the weather in Paris?", tools=[{
    "name": "weather",
    "parameters": {"type": "object", "properties": {"city": {"type": "string"}}},
}])
for call in answer.tool_calls:                     # finish_reason is TOOL_CALLS
    print(call.name, call.arguments)               # arguments: JSON text

print(model.chat("Think first: 17 * 23?", thinking=True).reasoning)
```

| Argument | Effect |
|---|---|
| `max_tokens` | answer length limit (default 1024) |
| `temperature`, `top_p`, `top_k`, `min_p`, `seed` | sampling (temperature 0 picks the most likely token) |
| `repetition_penalty`, `presence_penalty`, `frequency_penalty`, `logit_bias` | penalties and token biases |
| `stop` | stop strings |
| `json_schema` / `json_object` | constrain the answer to a schema (dict or JSON text) or to any JSON object |
| `tools`, `tool_choice` | functions the model may call; `"auto"`, `"none"`, `"required"` or a tool's name |
| `thinking` | let a reasoning model think first (`result.reasoning`) |
| `timeout` | seconds |
| `cancellation` | a `sharplight.Cancellation` ([below](#errors-and-cancellation)) |

### Streaming

`model.stream(...)` takes the same arguments as `chat` and yields the text as it is generated. After the loop,
`stream.result` holds the complete `ChatResult`. Leaving the loop early, with `break`, an exception or
`stream.close()`, cancels the request.

```python
stream = model.stream([{"role": "system", "content": "You are terse."}, "Tell me a story."], max_tokens=512)
for piece in stream:
    print(piece, end="", flush=True)
print()
print(stream.result.generated_tokens, "tokens in", round(stream.result.decode_ms), "ms")
```

To get the pieces in a callback, call `chat(..., on_text=lambda piece: ...)`. The callback runs on the calling thread.

Any number of threads may call `chat` on one model at the same time, because the package releases the GIL while the engine
works. The model runs the requests on its `slots` sessions (one by default, so one request at a time) and queues the rest
in order (`result.queue_ms`).

## Speech

```python
asr = engine.load_model("whisper-tiny-Q8_0.gguf", task="speech-recognition")
transcript = asr.transcribe("recording.wav", language="en")    # a WAV path, an Audio, or float samples + sample_rate
print(transcript.text)
for segment in transcript.segments:
    print(segment.start_ms, segment.end_ms, segment.text)

tts = engine.load_model("pocket-tts-english-f32.gguf", projector="mmproj-pocket-tts-english-f32.gguf",
                        task="speech-synthesis")
speech = tts.synthesize_speech("Hello there.", voice=tts.task_info.voices[0])
sharplight.write_wav("hello.wav", speech.audio)
```

`transcribe` also takes float samples from -1 to 1 (a numpy array, `array('f')` or a list) together with `sample_rate`.
`synthesize_speech(..., on_audio=lambda chunk: ...)` gets the audio in pieces while it is generated. `sharplight.read_wav`
and `write_wav` read and write PCM and float WAV files.

For live audio, `transcribe_live` returns a session you push samples into:

```python
with asr.transcribe_live(language="en", on_update=lambda u: print(u.kind.name, u.text)) as live:
    for chunk in microphone_chunks():              # your audio source: float samples at any rate
        live.push(chunk, 16000)
print(live.text)
```

A `PARTIAL` update replaces the previous unconfirmed text. A `FINAL` update is confirmed text that does not change again.
Chat models with their own voice and speech-to-speech models also hold spoken conversations through `model.converse(...)`
(see the README).

## Embeddings, reranking and classification

```python
embedder = engine.load_model("Qwen3-Embedding-0.6B-Q8_0.gguf", task="text-embedding")
docs = embedder.embed(["The cat sat on the mat.", "Stocks fell on Monday."], document=True)
query = embedder.embed("Where did the cat sit?", query=True)
print(docs.dimensions, len(docs), docs[0][:4])     # docs[i] is a list of floats
matrix = docs.to_numpy()                           # (count, dimensions) float32, no copy (needs numpy)

reranker = engine.load_model("Qwen3-Reranker-0.6B-Q8_0.gguf", task="text-reranking")
scores = reranker.rerank("cats", ["The cat sat.", "Stocks fell."])
print(scores.ranked())                             # [(document index, score), ...], most relevant first

classifier = engine.load_model("sentiment.slm", task="text-classification")
results = classifier.classify_text(["I love it", "I hate it"], top_k=2)
print(results[0].label, results[0].labels[0].score)
```

`query=True` and `document=True` apply the model's query or document prompt. `dimensions=` shortens Matryoshka
embeddings. To write the vectors into a buffer you own instead of a new array, pass
`out=numpy.empty((len(texts), embedder.task_info.dimensions), numpy.float32)`. Reranking scores range from 0 to 1 and
come in the order of the documents.

For sentence-pair classifiers, `classify_text(texts, pairs)` turns each text and `pairs[i]` into one input. The README
covers multi-vector (ColBERT) and sparse (SPLADE) embeddings, zero-shot and token classification, entity extraction and
the other tasks.

## Errors and cancellation

Failures raise subclasses of `sharplight.SharplightError`:

| Exception | When |
|---|---|
| `InvalidArgumentError` (also a `ValueError`) | an argument the engine rejects |
| `InvalidStateError` | for example, the model is not loaded |
| `FileError` (also an `OSError`) | the model file is missing or unreadable |
| `ModelUnsupportedError` | the engine cannot run this model or task |
| `OutOfMemoryError` (also a `MemoryError`) | the device or host ran out of memory |
| `DeviceLostError` | the GPU was lost; `engine.restart_required()` says whether reloading the model is enough |
| `CancelledError` | a `Cancellation` stopped the call |
| `AbiMismatchError` | the native library does not match the package version |

```python
import threading

cancel = sharplight.Cancellation()
threading.Timer(5.0, cancel.cancel).start()        # from any thread
try:
    model.chat("Write a long essay.", max_tokens=4096, cancellation=cancel)
except sharplight.CancelledError:
    print("stopped")
finally:
    cancel.close()
```

One `Cancellation` can be passed to any number of loads and requests through `cancellation=`. An exception raised in a
callback (`progress`, `on_text`, `on_audio`, `on_update`) cancels the call, and the call then raises that exception.

## Further reading

- [Package README](https://github.com/infernitytech/sharplight/blob/main/bindings/python/README.md): vision, image / video
  / 3D generation, audio tasks, retrieval, time series
- [Python bindings, maintainer notes](https://github.com/infernitytech/sharplight/blob/main/docs/python.md): design,
  wheels, tests
- [C API](https://github.com/infernitytech/sharplight/blob/main/docs/c-api.md): the contract for threads, memory and
  devices that the package follows
