---
title: C and C++
lead: Run models from C++ with the sharplight headers, or from C with the C API.
description: Use the Sharplight engine from C++ and C. Covers the C API release archive, CMake, devices, loading models, chat and streaming, other tasks, errors and cancellation.
permalink: /docs/cpp/
---

The C++ bindings are header-only C++17 over the engine's C API, the native library `Sharplight.Native`. They need no .NET
runtime. They give you RAII handles, exceptions, `std::function` callbacks and plain value types. The bindings'
[README](https://github.com/infernitytech/sharplight/blob/main/bindings/cpp/README.md) lists every task. This page covers
the common ones.

```cpp
#include <sharplight/sharplight.hpp>
#include <iostream>

int main() {
    sharplight::Engine engine;
    sharplight::Model model = engine.load_model(sharplight::ModelOptions("SmolLM2-135M-Instruct-Q8_0.gguf"));   // device "auto"

    sharplight::ChatRequest request = sharplight::ChatRequest::user("What is the capital of France?");
    request.max_tokens = 64;
    std::cout << model.chat(request).text << "\n";
}
```

Models are GGUF files or `.slm` packages. To use a Hugging Face checkpoint or an ONNX model, convert it once with the
`sharplight convert` command-line tool ([model formats]({{ '/docs/model-formats/' | relative_url }})).

## Requirements

- A C++17 compiler. CMake 3.16 or later for the CMake setup below.
- Linux x64 or ARM64 (glibc 2.34 or later), macOS on Apple silicon, or Windows 10 or later (x64 or ARM64)
- For GPU use, the same drivers as the .NET packages ([hardware]({{ '/docs/hardware/' | relative_url }})). Without a GPU
  driver, models run on the CPU.

## Get the library

The headers and the library come in the C API package. Download the
archive for your platform from the assets of a [GitHub release](https://github.com/infernitytech/sharplight/releases) and
unpack it:

| Platform | Archive |
|---|---|
| Linux x64 / ARM64 | `sharplight-c-<version>-linux-x64.tar.gz` / `sharplight-c-<version>-linux-arm64.tar.gz` |
| macOS (Apple silicon) | `sharplight-c-<version>-osx-arm64.tar.gz` |
| Windows x64 / ARM64 | `sharplight-c-<version>-win-x64.zip` / `sharplight-c-<version>-win-arm64.zip` |

An archive holds `include/sharplight.h` (the C header), the C++ headers in `include/sharplight/`, the library and its
companion files in `lib/`, and a CMake package config in `lib/cmake/Sharplight/`. The `Sharplight.Native` NuGet package
carries the same headers and libraries per runtime. Ship everything in `lib/` next to your executable: the engine finds
its shader compiler and, for CUDA, NVRTC next to the library.

### CMake

Point CMake at the unpacked archive and link `sharplight::cpp`:

```cmake
list(APPEND CMAKE_PREFIX_PATH /opt/sharplight-c-<version>-linux-x64)   # or -DSharplight_DIR=<archive>/lib/cmake/Sharplight
find_package(Sharplight REQUIRED)                                       # targets sharplight::cpp and sharplight::native (C)
add_executable(app main.cpp)
target_link_libraries(app PRIVATE sharplight::cpp)
sharplight_copy_runtime(app)                                            # copies lib/ next to the executable
```

`sharplight_copy_runtime` matters most on Windows, where the DLLs must sit next to the program. Without CMake, put both
`include/` folders on the include path and link `Sharplight.Native`:

```sh
c++ -std=c++17 app.cpp -I $PKG/include -L $PKG/lib -lSharplight.Native -Wl,-rpath,'$ORIGIN' -o app
```

### From a source checkout

Build the C API library from a clone of the engine repository. Then either add the bindings folder to your CMake project
and set `SHARPLIGHT_ROOT` to an unpacked archive, or set `SHARPLIGHT_LIBRARY` to the folder with the library:

```sh
dotnet publish src/Sharplight.Native -c Release -r linux-x64 -o out     # linux-arm64, osx-arm64, win-x64, win-arm64
```

```cmake
set(SHARPLIGHT_ROOT /opt/sharplight-c-<version>-linux-x64)
add_subdirectory(sharplight/bindings/cpp)                               # or FetchContent
target_link_libraries(app PRIVATE sharplight::cpp)
```

## Engine, devices and loading

```cpp
sharplight::EngineOptions engine_options;
engine_options.storage_root = "kernels";                               // default: the user's cache folder
engine_options.providers = {"vulkan", "cpu"};                          // default: all of the library's
sharplight::Engine engine(engine_options);

for (const sharplight::Device &device : engine.devices())              // GPUs first; opens no device
    std::cout << device.id << " " << device.name << " " << device.total_memory << "\n";

engine.select_device("gpu");                                           // "auto", "gpu", "cpu", "vulkan", "cuda:1", ...

sharplight::ModelOptions options("model.gguf");
options.device = "auto";
options.context_length = 4096;
options.slots = 1;                                                     // independent sessions
sharplight::Fit fit = engine.plan_fit(options);                        // loads nothing
std::cout << static_cast<int>(fit.verdict) << " " << fit.required_bytes << "\n";

sharplight::LoadOptions load;
load.on_progress = [](const sharplight::Progress &p) { std::cerr << p.completed << "/" << p.total << "\n"; };
sharplight::Model model = engine.load_model(options, load);
std::cout << model.info().device_id.value_or("?") << " " << model.info().resident_bytes << "\n";
```

`engine.create_model(options)` makes the model without loading it, and `model.load(load)` loads it. `model.unload()`
frees the memory. A model keeps its engine alive, and a handle releases its object when the last copy of it goes away.

The engine stores compiled kernels in `storage_root`, by default `sharplight/cpp` in the user's cache folder (or the
folder named by `SHARPLIGHT_CPP_STORAGE`). Later loads reuse them. `engine.precompile(options)` compiles a model's
kernels ahead of time.

`ModelOptions` also takes a `task` (`"chat"` by default; others include `"speech-recognition"`, `"speech-synthesis"`,
`"text-embedding"`, `"text-reranking"` and `"text-classification"`), a `projector` for vision models, `kv_type` and
`cpu_offload`. Engine log messages go to stderr. To handle them yourself, set `engine_options.on_log` to a function that
takes the level, the category and the message.

## Chat

```cpp
sharplight::ChatRequest request({
    sharplight::ChatMessage::system("You are a helpful assistant."),
    sharplight::ChatMessage::user("Hi!"),
});
request.max_tokens = 256;
request.temperature = 0.7f;
request.top_p = 0.9f;
request.seed = 42;
request.stop = {"\n\n"};

sharplight::ChatResult result = model.chat(request);
std::cout << result.text << " (" << result.prompt_tokens << " + " << result.generated_tokens << " tokens)\n";
```

`ChatMessage::assistant(text)` adds an earlier answer, so you keep the conversation in `request.messages`. A message can
carry image, audio and video parts for models that take them, and tool calls and tool results.

```cpp
request.json_schema = R"({"type":"object","properties":{"city":{"type":"string"}},"required":["city"]})";   // JSON that matches
request.thinking = true;                                               // a reasoning model thinks first: result.reasoning
```

| Field of `ChatRequest` | Effect |
|---|---|
| `max_tokens` | answer length limit (0 means 1024) |
| `temperature`, `top_p`, `top_k`, `min_p`, `seed` | sampling |
| `repetition_penalty`, `presence_penalty`, `frequency_penalty`, `logit_bias` | penalties and token biases |
| `stop` | stop strings |
| `json_schema` / `json_object` | constrain the answer to a schema or to any JSON object |
| `tools`, `tool_choice` | functions the model may call; the calls come back in `result.tool_calls` |
| `thinking` | let a reasoning model think first |
| `timeout_ms` | queue wait plus generation; 0 means no limit |
| `cancellation` | a `sharplight::Cancellation` ([below](#errors-and-cancellation)) |

### Streaming

Pass a callback as the second argument. It receives each piece of text on the calling thread, and `chat` still returns
the complete result:

```cpp
model.chat(request, [](std::string_view piece) { std::cout << piece << std::flush; });
```

Or read the pieces from a stream, which runs the request on a worker thread. Destroying the stream before the end cancels
the request. `finish()` returns the result.

```cpp
sharplight::ChatStream stream = model.stream(request);
for (const std::string &piece : stream) {
    std::cout << piece << std::flush;
}
sharplight::ChatResult result = stream.finish();
std::cout << "\n" << result.generated_tokens << " tokens in " << static_cast<int>(result.decode_ms) << " ms\n";
```

Any thread may call a model's members at the same time. The model runs the requests on its `slots` sessions and queues
the rest in order (`result.queue_ms`). A callback must not call back into the engine, except `Cancellation::cancel`.

## Other tasks

```cpp
sharplight::Model asr = engine.load_model(sharplight::ModelOptions("whisper-tiny-Q8_0.gguf", "speech-recognition"));
sharplight::TranscriptionOptions transcription;
transcription.language = "en";
sharplight::Transcription transcript = asr.transcribe(sharplight::read_wav("recording.wav"), transcription);
std::cout << transcript.text << "\n";

sharplight::Model embedder = engine.load_model(sharplight::ModelOptions("Qwen3-Embedding-0.6B-Q8_0.gguf", "text-embedding"));
sharplight::Embeddings docs = embedder.embed({"The cat sat on the mat.", "Stocks fell on Monday."});
std::vector<float> first = docs.get(0);                                // docs.dimensions floats

sharplight::Model reranker = engine.load_model(sharplight::ModelOptions("Qwen3-Reranker-0.6B-Q8_0.gguf", "text-reranking"));
sharplight::Rerank scores = reranker.rerank("cats", {"The cat sat.", "Stocks fell."});
std::vector<size_t> order = scores.ranking();                          // document indices, most relevant first

sharplight::Model classifier = engine.load_model(sharplight::ModelOptions("sentiment.slm", "text-classification"));
sharplight::Classifications labels = classifier.classify_text({"I love it", "I hate it"});
std::cout << labels.texts[0].labels[0].label << "\n";
```

`synthesize_speech(text, options)` returns the audio as a `Speech`, and `sharplight::write_wav(path, speech.audio)`
saves it. `transcribe_live` and `converse` return session objects you push audio into. The README lists the rest:
vision, image / video / 3D generation, audio tasks, time series, and the `*_into` calls that write large results
straight into your own buffer.

## Errors and cancellation

Every call that fails throws `sharplight::Error`. `status()` returns a `sharplight::Status` (`invalid_argument`,
`invalid_state`, `file`, `model_unsupported`, `out_of_memory`, `device_lost`, `cancelled`, `abi_mismatch`, `internal`),
`what()` returns the library's message, and `cancelled()` tells whether a `Cancellation` stopped the call.
`engine.restart_required()` says whether a lost device needs a new process.

```cpp
#include <chrono>
#include <thread>

sharplight::Cancellation cancel;
std::thread timer([cancel] { std::this_thread::sleep_for(std::chrono::seconds(5)); cancel.cancel(); });   // from any thread
request.cancellation = cancel;
try {
    model.chat(request);
} catch (const sharplight::Error &e) {
    std::cerr << sharplight::status_name(e.status()) << ": " << e.what() << "\n";
}
timer.join();
```

One `Cancellation` can be passed to any number of loads and requests, and a cancelled one stays cancelled. An exception
thrown in a callback does not stop the call. The bindings rethrow it after the call has returned, so cancel a
`Cancellation` if you want to stop early.

## Plain C

`sharplight.h` is the whole C API: opaque handles, option structs with `*_INIT` initializers, and `sharplight_status`
return values with an error message you free with `sharplight_free`. The [C API
document](https://github.com/infernitytech/sharplight/blob/main/docs/c-api.md) is the reference, and the repository's
[C samples](https://github.com/infernitytech/sharplight/blob/main/samples/c-api/c/chat.c) show a full chat and live
transcription. The core of the chat sample:

```c
#include <stdio.h>
#include "sharplight.h"

char *error;                                                           // the message of a failed call
sharplight_engine_options engine_options = SHARPLIGHT_ENGINE_OPTIONS_INIT;
engine_options.storage_root = "/tmp/sharplight";                       // an absolute path
sharplight_engine *engine;
sharplight_engine_create(&engine_options, &engine, &error);

sharplight_model_options model_options = SHARPLIGHT_MODEL_OPTIONS_INIT;
model_options.path = "model.gguf";
sharplight_model *model;
sharplight_model_create(engine, &model_options, &model, &error);
sharplight_model_load(model, NULL, &error);

{% raw %}const sharplight_chat_message messages[] = {{"user", "Name three colors of the rainbow."}};{% endraw %}
sharplight_chat_request request = SHARPLIGHT_CHAT_REQUEST_INIT;
request.messages = messages;
request.message_count = 1;
request.max_tokens = 64;
sharplight_chat_result *result;
sharplight_model_chat(model, &request, &result, &error);               // each call returns a sharplight_status
printf("%s\n", result->text);
sharplight_free(result);
sharplight_model_destroy(model, &error);
sharplight_engine_destroy(engine, &error);
```

The sample checks every status and compares `sharplight_abi_version()` with `SHARPLIGHT_ABI_VERSION` first. Build it with
`cc -std=c11 chat.c -I$PKG/include -L$PKG/lib -lSharplight.Native -Wl,-rpath,$PKG/lib`.

## Further reading

- [C++ bindings README](https://github.com/infernitytech/sharplight/blob/main/bindings/cpp/README.md): the full list of
  tasks, callbacks and sessions
- [C++ bindings, maintainer notes](https://github.com/infernitytech/sharplight/blob/main/docs/cpp.md): design and
  headers
- [C API](https://github.com/infernitytech/sharplight/blob/main/docs/c-api.md): platforms, archives, library lookup and
  the contract for threads, memory and devices
