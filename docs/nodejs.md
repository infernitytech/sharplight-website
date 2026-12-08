---
title: Node.js, Bun and Deno
lead: Run models from JavaScript and TypeScript with the sharplight package.
description: Use the Sharplight engine from Node.js, Bun and Deno. Covers install, devices, loading models, chat and streaming, speech, embeddings, reranking, classification, errors, cancellation with AbortSignal and single executables.
permalink: /docs/nodejs/
---

The `sharplight` package calls the engine's C API (the native library `Sharplight.Native`) through
[koffi](https://koffi.dev). It needs no .NET runtime, no compiler and no native build step. Every call that does work
returns a promise and runs off the main thread, so a server keeps serving while models load and answer. The package is an
ES module and includes TypeScript types. Its
[README](https://github.com/infernitytech/sharplight/blob/main/bindings/node/README.md) lists every task. This page covers
the common ones.

```js
import { Engine } from 'sharplight';

const engine = await Engine.create();
const model = await engine.loadModel('SmolLM2-135M-Instruct-Q8_0.gguf');   // the best GPU, else the CPU
console.log((await model.chat('What is the capital of France?', { maxTokens: 64 })).text);
await engine.close();
```

Models are GGUF files or `.slm` packages. To use a Hugging Face checkpoint or an ONNX model, convert it once with the
`sharplight convert` command-line tool ([model formats]({{ '/docs/model-formats/' | relative_url }})).

## Requirements

- Node.js 20 or later, Bun, or Deno 2
- ES modules (`import`); CommonJS `require` is not supported
- Linux x64 or ARM64 (glibc 2.34 or later), macOS 14 or later on Apple silicon, or Windows x64 or ARM64
- For GPU use, the same drivers as the .NET packages ([hardware]({{ '/docs/hardware/' | relative_url }})). Without a GPU
  driver, models run on the CPU.

## Install

The package is not on npm yet. The engine's release process publishes `sharplight` and one `@sharplight/native-<os>-<cpu>`
package per platform to npm; once that has happened, this is all you need:

```sh
npm install sharplight
```

npm then installs the one platform package that matches the machine (`@sharplight/native-linux-x64`, `-linux-arm64`,
`-darwin-arm64`, `-win32-x64` or `-win32-arm64`). It holds the native library, the Slang compiler and, on x86-64, NVIDIA's
runtime compiler for the CUDA provider.

Until then, install the package from a source checkout and take the library from a release. Download the C API archive
`sharplight-c-<version>-<rid>` for your platform from the assets of a
[GitHub release](https://github.com/infernitytech/sharplight/releases), unpack it, and point `SHARPLIGHT_LIBRARY` at its `lib`
folder:

```sh
git clone https://github.com/infernitytech/sharplight
npm install ./sharplight/bindings/node
export SHARPLIGHT_LIBRARY=/path/to/sharplight-c-<version>-<rid>/lib      # the library file or its folder
```

### From a source checkout

To build the library yourself, publish the C API project from the clone, then point `SHARPLIGHT_LIBRARY` at the output:

```sh
dotnet publish src/Sharplight.Native -c Release -r linux-x64 -o out     # linux-arm64, osx-arm64, win-x64, win-arm64
export SHARPLIGHT_LIBRARY=$PWD/out
node bindings/node/examples/chat.js model.gguf cpu
```

Keep the whole folder together: Slang and, on x86-64, NVRTC next to the library compile the GPU kernels. The same applies
where npm installs no platform package (`--omit=optional`, Alpine / musl, Android, 32-bit systems). The package looks for the
library in this order:

1. the path given to `loadLibrary(path)`, called before anything else
2. `SHARPLIGHT_LIBRARY`
3. the folder of the running executable (`node`, `bun`, `deno` or an executable made by `deno compile`), then the folder of
   the main script
4. the platform package
5. the system's library path

`libraryPath()` tells which one was loaded. The package checks the library's version when it loads it and fails with
`abi_mismatch` if they do not match.

## Engine, devices and loading

```js
const engine = await Engine.create({
  storageRoot: '/var/cache/myapp/sharplight',      // compiled kernels
  providers: ['vulkan', 'cpu'],                    // default: all
  logLevel: 'warning',                             // default "info"
  onLog: (level, category, message) => console.error(level, category, message),
});
for (const device of await engine.devices()) {     // GPUs first; opens no device
  console.log(device.id, device.provider, device.kind, device.totalMemory);
}

await engine.selectDevice('gpu');                  // "auto", "gpu", "cpu", "vulkan", "cuda:1", ...
const options = { path: 'model.gguf', device: 'auto', contextLength: 8192, slots: 2 };
console.log(await engine.planFit(options));        // { verdict: 'fits', requiredBytes, ... }; loads nothing

const model = await engine.loadModel({
  ...options,
  task: 'chat',                                    // the default; see the task names below
  onProgress: (p) => console.log(p.phase, p.completed, p.total),
  signal: AbortSignal.timeout(60_000),
});
console.log(await model.info());                   // { state: 'loaded', deviceId, residentBytes, ... }
await model.close();                               // engine.close() closes the engine's models too
await engine.close();
```

`slots` is the number of independent sessions of the model (default 1). The engine stores compiled kernels in
`storageRoot`, by default the folder `sharplight/node` in the user's cache directory (or `SHARPLIGHT_NODE_STORAGE`). Later
loads reuse them. `engine.precompile(options)` compiles a model's kernels ahead of time. Engines and models also work with
`await using`.

Common `task` values: `'chat'`, `'speech-recognition'`, `'speech-synthesis'`, `'text-embedding'`, `'text-reranking'`,
`'text-classification'`. The README lists the vision, generation and audio tasks.

## Chat

```js
const result = await model.chat(
  [{ role: 'system', content: 'You are a helpful assistant.' }, { role: 'user', content: 'Hi!' }],
  { maxTokens: 256, temperature: 0.7, topP: 0.9, seed: 42, stop: ['\n\n'] },
);
console.log(result.text, result.finishReason, result.promptTokens, result.generatedTokens);
```

A plain string is one user message. A message's `content` is a string or a list of parts: `{ type: 'text', text }`,
`{ type: 'image', path }` (or `data`) and `{ type: 'audio', data | path | samples, sampleRate }` for models that take images
or audio. Replay tool calls with `{ role: 'assistant', toolCalls: [{ id, name, arguments }] }` and
`{ role: 'tool', toolCallId, content }`.

```js
const answer = await model.chat('Name a city.', {
  jsonSchema: { type: 'object', properties: { city: { type: 'string' } }, required: ['city'] },
});
console.log(answer.text);                          // JSON that matches the schema

const weather = { name: 'weather', parameters: { type: 'object', properties: { city: { type: 'string' } } } };
const call = await model.chat("What's the weather in Paris?", { tools: [weather] });
for (const { name, arguments: args } of call.toolCalls) console.log(name, args);   // arguments: JSON text

console.log((await model.chat('Think first: 17 * 23?', { thinking: true })).reasoning);
```

| Option | Effect |
|---|---|
| `maxTokens` | answer length limit |
| `temperature`, `topP`, `topK`, `minP`, `seed` | sampling |
| `repetitionPenalty`, `presencePenalty`, `frequencyPenalty`, `logitBias` | penalties and token biases |
| `stop` | stop strings |
| `jsonSchema` / `jsonObject` | constrain the answer to a schema or to any JSON object |
| `tools`, `toolChoice` | functions the model may call; `'auto'`, `'none'`, `'required'` or `{ name }` |
| `thinking` | let a reasoning model think first (`result.reasoning`) |
| `timeoutMs` | milliseconds |
| `signal` | an `AbortSignal` ([below](#errors-and-cancellation)) |

### Streaming

`model.stream(messages, options)` takes the same arguments as `chat` and is an async iterable of the text pieces. Its
`result` is a promise for the complete result. Leaving the loop early, with `break`, `return` or an exception, cancels the
request.

```js
const stream = model.stream([{ role: 'system', content: 'You are terse.' }, 'Tell me a story.'], { maxTokens: 512 });
for await (const piece of stream) process.stdout.write(piece);
const { generatedTokens, decodeMs } = await stream.result;
console.log(`\n${generatedTokens} tokens in ${Math.round(decodeMs)} ms`);
```

To get the pieces in a callback, call `chat(..., { onText: (piece) => ... })`.

Any number of requests may be in flight on one model at the same time. The model runs them on its `slots` sessions (one by
default, so one request at a time) and queues the rest in order (`result.queueMs`).

## Speech, embeddings, reranking and classification

```js
import { readWav, writeWav } from 'sharplight';

const recognizer = await engine.loadModel({ path: 'whisper-tiny-Q8_0.gguf', task: 'speech-recognition' });
const transcript = await recognizer.transcribe(await readWav('recording.wav'), { language: 'en' });
console.log(transcript.text, transcript.segments);

const tts = await engine.loadModel({
  path: 'pocket-tts-english-f32.gguf', projector: 'mmproj-pocket-tts-english-f32.gguf', task: 'speech-synthesis',
});
const speech = await tts.synthesizeSpeech('Hello there.', { voice: (await tts.taskInfo()).voices[0] });
await writeWav('hello.wav', speech);

const embedder = await engine.loadModel({ path: 'Qwen3-Embedding-0.6B-Q8_0.gguf', task: 'text-embedding' });
const docs = await embedder.embed(['The cat sat on the mat.', 'Stocks fell on Monday.'], { document: true });
console.log(docs.embeddings[0]);                   // a Float32Array

const reranker = await engine.loadModel({ path: 'Qwen3-Reranker-0.6B-Q8_0.gguf', task: 'text-reranking' });
console.log((await reranker.rerank('cats', ['The cat sat.', 'Stocks fell.'])).ranking);   // document indices, best first

const classifier = await engine.loadModel({ path: 'sentiment.slm', task: 'text-classification' });
console.log((await classifier.classifyText(['I love it', 'I hate it'], { topK: 1 })).texts[0].labels[0]);
```

`readWav` reads PCM and float WAV files into `{ samples: Float32Array, sampleRate, channels }`. `transcribeLive` and
`converse` take audio in pieces for live transcription and spoken conversations, and `output` places large results in
memory you own. The README covers these, multi-vector (ColBERT) and sparse (SPLADE) embeddings, zero-shot and token
classification, entity extraction, vision, generation and the other tasks.

## Errors and cancellation

Every failure is a `SharplightError` with a `status` and the library's message:

| `status` | When |
|---|---|
| `invalid_argument` | an argument the engine rejects |
| `invalid_state` | for example, the model is not loaded |
| `file` | the model file is missing or unreadable |
| `model_unsupported` | the engine cannot run this model or task |
| `out_of_memory` | the device or host ran out of memory |
| `device_lost` | the GPU was lost |
| `cancelled` | a `signal` stopped the call; the error's `name` is `AbortError` |
| `internal` | an error inside the library |

Pass an `AbortSignal` as `signal` to a load, precompile, chat or task call. Aborting ends the call soon.

```js
import { SharplightError } from 'sharplight';

try {
  await model.chat('Write a long essay.', { maxTokens: 4096, signal: AbortSignal.timeout(5000) });
} catch (error) {
  if (error instanceof SharplightError && error.status === 'cancelled') console.log('stopped');
  else throw error;
}
```

Callbacks (`onText`, `onAudio`, `onProgress`, `onLog`) run on the main thread while the engine waits for them. Keep them short
and do not block the main thread while requests run. An exception thrown in a request's callback is ignored; cancel through
the `signal` instead.

On Node.js each running call holds one thread of libuv's pool, which defaults to 4 threads and also serves `fs` and other
work. A server that runs more requests at once sets `UV_THREADPOOL_SIZE` to that number plus a few when it starts Node, for
example `UV_THREADPOOL_SIZE=64 node server.js`.

## Bun and Deno

The same package runs unchanged on [Bun](https://bun.sh) and [Deno](https://deno.com) 2.

```sh
bun add sharplight                 # then: bun app.js
deno add npm:sharplight            # or import from 'npm:sharplight' directly
deno run --allow-ffi --allow-env --allow-read --allow-sys app.js
```

Deno needs `--allow-ffi` (to load koffi and the library), `--allow-env` (for `SHARPLIGHT_LIBRARY`), `--allow-read` (to find
the library) and `--allow-sys` (for the home folder of the default storage root; or pass `storageRoot`). `writeWav` also
needs `--allow-write`. Native code is not sandboxed: with `--allow-ffi`, the library reads models and writes its cache
whatever the other flags say.

Both can build a single executable. Ship the library folder next to the executable, or set `SHARPLIGHT_LIBRARY`:

- `deno compile` makes a working executable.
- `bun build --compile app.js --outfile app` also works and embeds koffi's native module. To build for another platform
  (`--target=bun-linux-x64`, ...), install that platform's koffi package first, for example
  `bun install --os=linux --cpu=x64`. Otherwise the executable fails at start with "Cannot find the native Koffi module".

`bun install` may report a blocked postinstall script of koffi. That is fine. Bun and Deno run the calls on their own thread
pools, so `UV_THREADPOOL_SIZE` applies to Node.js only.

## Further reading

- [Package README](https://github.com/infernitytech/sharplight/blob/main/bindings/node/README.md): vision, image / video
  / 3D generation, audio tasks, retrieval, time series, output buffers
- [Node.js bindings, maintainer notes](https://github.com/infernitytech/sharplight/blob/main/docs/node.md): design,
  packages, runtimes, tests
- [C API](https://github.com/infernitytech/sharplight/blob/main/docs/c-api.md): the contract for threads, memory and
  devices that the package follows
