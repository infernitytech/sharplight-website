---
title: Rust
lead: Run models from Rust with the sharplight crate.
description: Use the Sharplight engine from Rust. Covers install, finding the native library, devices, loading models, chat and streaming, other tasks, errors and cancellation.
permalink: /docs/rust/
---

The `sharplight` crate calls the engine's C API (the native library `Sharplight.Native`). It needs no .NET runtime. A
second crate, `sharplight-sys`, holds the raw bindings of every C API function (`sharplight::sys` re-exports it). The
crate's [README](https://github.com/infernitytech/sharplight/blob/main/bindings/rust/README.md) lists every task. This
page covers the common ones.

```rust
use sharplight::{ChatRequest, Engine, ModelOptions};

fn main() -> sharplight::Result<()> {
    let engine = Engine::new()?;
    let model = engine.load_model(&ModelOptions::new("SmolLM2-135M-Instruct-Q8_0.gguf"))?;   // the best GPU, else the CPU
    println!("{}", model.chat(&ChatRequest::user("What is the capital of France?").max_tokens(64))?.text);
    Ok(())
}
```

Models are GGUF files or `.slm` packages. To use a Hugging Face checkpoint or an ONNX model, convert it once with the
`sharplight convert` command-line tool ([model formats]({{ '/docs/model-formats/' | relative_url }})).

## Requirements

- Rust 1.80 or later, on a 64-bit target
- Linux x64 or ARM64 (glibc 2.34 or later), macOS 14 or later on Apple silicon, or Windows x64 or ARM64
- For GPU use, the same drivers as the .NET packages ([hardware]({{ '/docs/hardware/' | relative_url }})). Without a GPU
  driver, models run on the CPU.

## Install

The crates are not on crates.io yet. Until they are, depend on the engine repository, or on a local clone through a path:

```toml
[dependencies]
sharplight = { git = "https://github.com/infernitytech/sharplight" }
# or, from a clone:
# sharplight = { path = "../sharplight/bindings/rust/sharplight" }
```

The crates do not contain the native library and do not link it at build time. `sharplight-sys` loads it when the program
runs, so your program builds without it and can ship it next to its executable. The package searches for the library in
this order:

1. the path given to `sharplight::load_library(path)` (the file or its folder), called before anything else
2. `SHARPLIGHT_LIBRARY` (the file or its folder)
3. the folder of the executable
4. the system's library path (`LD_LIBRARY_PATH`, `DYLD_LIBRARY_PATH`, `PATH`)

Get the library from the `sharplight-c-<version>-<rid>` asset of a
[GitHub release](https://github.com/infernitytech/sharplight/releases) (its `lib/` folder) or from the `Sharplight.Native`
NuGet package (`runtimes/<rid>/native/`). Ship the whole folder: the files next to the library compile the GPU kernels.
When it loads the library, the crate checks that its ABI matches (`Status::AbiMismatch` otherwise).

### From a source checkout

Build the C API library from a clone of the engine repository, point `SHARPLIGHT_LIBRARY` at it and run the example:

```sh
dotnet publish src/Sharplight.Native -c Release -r linux-x64 -o out     # linux-arm64, osx-arm64, win-x64, win-arm64
export SHARPLIGHT_LIBRARY=$PWD/out                                    # the library file or its folder
cargo run --manifest-path bindings/rust/Cargo.toml --example chat -- model.gguf cpu
```

## Engine, devices and loading

```rust
use sharplight::{Engine, EngineOptions, LoadOptions, ModelOptions};

let engine = Engine::with_options(
    EngineOptions::new()
        .storage_root("/var/cache/myapp/sharplight")   // compiled kernels; default: a folder in the user's cache
        .providers(["cuda", "cpu"]),                   // default: all
)?;
for device in engine.devices()? {                      // GPUs first
    println!("{} {} {:?} {}", device.id, device.name, device.kind, device.total_memory);
}
engine.select_device("gpu")?;                          // "auto", "gpu", "cpu", "vulkan", "cuda:1", ...

let options = ModelOptions::new("model.gguf")
    .device("auto")
    .context_length(8192)
    .slots(2);                                         // independent sessions (default 1)
println!("{:?}", engine.plan_fit(&options)?.verdict);  // does it fit? loads nothing

let model = engine.create_model(&options.task("chat"))?;   // "chat" is the default; see the task names below
let mut progress = |p: &sharplight::Progress| eprintln!("{:?} {}/{}", p.phase, p.completed, p.total);
model.load_with(LoadOptions { progress: Some(&mut progress), cancellation: None })?;
println!("{:?}", model.info()?.state);
model.unload(1000)?;                                   // dropping the last clone unloads it too
```

`engine.load_model(&options)` creates and loads in one call. The engine stores compiled kernels in `storage_root`. Later
loads reuse them, and `engine.precompile(&options, Default::default())` compiles a model's kernels ahead of time without
loading its weights.

Common `task` values: `"chat"`, `"speech-recognition"`, `"speech-synthesis"`, `"text-embedding"`, `"text-reranking"`,
`"text-classification"`. The README lists the vision, generation and audio tasks.

`Engine`, `Model` and `Cancellation` are `Send + Sync` and cheap to clone, and a model keeps its engine alive. To handle
the engine's log messages, pass `.on_log(|level, category, message| ...)` to `EngineOptions`.

## Chat

```rust
use sharplight::{ChatRequest, Message};

let request = ChatRequest::new([Message::system("You are a helpful assistant."), Message::user("Hi!")])
    .max_tokens(256).temperature(0.7).top_p(0.9).seed(42).stop("\n\n");
let result = model.chat(&request)?;
println!("{} {:?} {} {}", result.text, result.finish_reason, result.prompt_tokens, result.generated_tokens);
```

`ChatRequest::user("...")` is one user message. The request also takes `json_schema(...)` to constrain the answer,
`tool(Tool::new(name, description, parameters_json))` for functions the model may call (the calls are in
`result.tool_calls`), `thinking(true)` for reasoning models (`result.reasoning`), and image, audio and video message
parts (`Message::with_parts`, `Part::image_file("cat.jpg")?`). The README shows each of them.

### Streaming

`model.chat_with(&request, |piece| print!("{piece}"))` calls back on the calling thread with the text as it is
generated. `model.stream(request)` runs the request on its own thread and returns an iterator of `Result<String>`.
After the loop, `stream.result()` holds the complete `ChatResult` (`stream.finish()` waits for it). Dropping the stream
early cancels the request.

```rust
let request = ChatRequest::new([Message::system("You are terse."), Message::user("Tell me a story.")]).max_tokens(512);
let mut stream = model.stream(request)?;
for piece in stream.by_ref() {
    print!("{}", piece?);
}
let result = stream.result().expect("finished");
println!("\n{} tokens in {:.0} ms", result.generated_tokens, result.decode_ms);
```

Any number of threads may send requests to one model at the same time. The model runs them on its `slots` sessions (one
by default, so one request at a time) and queues the rest in order (`result.queue_ms`).

## Other tasks

Each task needs a model loaded with its `task`:

```rust
use sharplight::{read_wav, ClassificationOptions, EmbeddingOptions, RerankOptions, TranscriptionOptions};

let audio = read_wav("recording.wav")?;
let transcript = recognizer.transcribe(&audio.samples, audio.sample_rate, audio.channels, &TranscriptionOptions::default())?;
println!("{}", transcript.text);

let vectors = embedder.embed(&["first text", "second text"], &EmbeddingOptions { query: true, ..Default::default() })?;
let ranking = reranker.rerank("cats", &["The cat sat.", "Stocks fell."], &RerankOptions::default())?.ranking();
let labels = classifier.classify_text(&["I love it."], None, &ClassificationOptions { top_k: 1, ..Default::default() })?;
```

Speech synthesis is `synthesize_speech(text, &SpeechOptions { .. })` and `sharplight::write_wav`. Live transcription
(`transcribe_live`) and spoken conversations (`converse`) take audio as it arrives. The README covers them, and also
multi-vector and sparse embeddings, zero-shot and token classification, entity extraction, forecasting, and the vision,
image / video / 3D generation and audio tasks.

## Errors and cancellation

Every call returns `sharplight::Result<T>`. `error.status()` gives the C API status and `error.message()` the library's
message:

| Status | When |
|---|---|
| `InvalidArgument` | an argument the engine rejects |
| `InvalidState` | for example, the model is not loaded |
| `File` | the model file is missing or unreadable |
| `ModelUnsupported` | the engine cannot run this model or task |
| `OutOfMemory` | the device or host ran out of memory |
| `DeviceLost` | the GPU was lost; `engine.restart_required()` says whether reloading the model is enough |
| `Cancelled` | a `Cancellation` stopped the call |
| `AbiMismatch`, `Library` | the native library does not match the crate, or was not found |

```rust
use sharplight::{Cancellation, Status};

let cancel = Cancellation::new()?;
let handle = cancel.clone();
std::thread::spawn(move || {
    std::thread::sleep(std::time::Duration::from_secs(5));
    handle.cancel();                                   // from any thread
});
match model.chat(&ChatRequest::user("Write a long essay.").max_tokens(4096).cancellation(&cancel)) {
    Err(error) if error.status() == Status::Cancelled => println!("stopped"),
    other => { other?; }
}
```

One `Cancellation` can be passed to any number of loads and requests. A panic in a progress, text or audio callback
stops further calls to it, and the panic continues on the caller's thread once the call returns.

## Further reading

- [Crate README](https://github.com/infernitytech/sharplight/blob/main/bindings/rust/README.md): vision, image / video
  / 3D generation, audio tasks, sessions, output buffers
- [Rust bindings, maintainer notes](https://github.com/infernitytech/sharplight/blob/main/docs/rust.md): design, tests,
  releases
- [C API](https://github.com/infernitytech/sharplight/blob/main/docs/c-api.md): the contract for threads, memory and
  devices that the crate follows
