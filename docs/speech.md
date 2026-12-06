---
title: Speech
lead: Speech to text and text to speech, including cloned voices.
description: Speech to text and text to speech with local models in Sharplight.
permalink: /docs/speech/
---

## Speech to text

```csharp
var services = new ServiceCollection().AddSharplight()
    .AddSpeechRecognizer(o => { o.ModelPath = "ggml-small.bin"; o.Devices = [slot]; });   // or a HF directory / .slm
await using var provider = services.BuildServiceProvider();
var recognizer = provider.GetRequiredService<ISpeechRecognizer>();
var decoder = provider.GetRequiredService<IAudioFileDecoder>();   // registered by AddSharplight()
var result = await recognizer.TranscribeAsync(decoder.Decode("talk.wav"), new SpeechRecognitionOptions { Language = "en" });
foreach (var segment in result.Segments)
{
    Console.WriteLine($"[{segment.Start:mm\\:ss\\.ff} - {segment.End:mm\\:ss\\.ff}] {segment.Text}");
}
```

`TranscribeStreamingAsync` yields segments as they are decoded.

| Family | Examples | Notes |
|---|---|---|
| Encoder-decoder | Whisper and derivatives, Moonshine, Canary | Detects the language when `Language` is null; Canary translates to English with `Translate` |
| Frame-aligned (CTC, transducer) | Parakeet | Word timestamps with `TimestampGranularity.Word` |

### Options

`SpeechRecognitionOptions`:

| Option | Meaning |
|---|---|
| `Language` | null detects it |
| `Translate` | translate to English |
| `Timestamps` | `TimestampGranularity`: segment (default), word where the model supports it (Whisper included), or none |
| `BeamSize`, `Sampling` | beam search, or sampling instead of greedy decoding |
| `TemperatureFallback` | decodes a failed window again at rising temperatures (`TemperatureFallbackOptions.Whisper`); off by default |
| `Prompt` | conditions the first window |
| `ConditionOnPreviousText` | prompts each window with the text so far |
| `VoiceActivity` | `VoiceActivityDetectionOptions`: when set, the recording is split by a voice-activity model first |

Recordings are processed in windows of up to 30 seconds. Each segment carries its mean log probability and no-speech
probability.

### Audio input

`IAudioFileDecoder` (from the container) reads PCM and float WAV, and with `services.AddSharplightAudio()` also FLAC, MP3,
Ogg Vorbis and Ogg Opus. `AudioBuffer` converts to mono and resamples (`ConvertTo`, `Resample`). The same native library
opens microphones and playback devices. `IAudioFileEncoder.Save(audio, path)` writes WAV, and Ogg Opus with `AddSharplightAudio()`.

## Text to speech

```csharp
var services = new ServiceCollection().AddSharplight()
    .AddSpeechSynthesizer(o => { o.ModelPath = "Kokoro-82M"; o.Devices = [slot]; });   // the checkpoint folder of hexgrad/Kokoro-82M
await using var provider = services.BuildServiceProvider();
var synthesizer = provider.GetRequiredService<ISpeechSynthesizer>();

SpeechSynthesisResult speech = await synthesizer.SynthesizeAsync("Hello from a local model.");
provider.GetRequiredService<IAudioFileEncoder>().Save(speech.Audio, "hello.wav");
```

`SynthesizeStreamingAsync` yields audio chunks during generation.

### Voices

`SpeechSynthesisOptions`:

| Option | Meaning |
|---|---|
| `Voice` | a `SpeechVoice`: `SpeechVoice.Named(name)` for a built-in voice (a string converts), `SpeechVoice.FromRecording(audio, text)` to clone a recording (`text`: its words, for models that align them: F5-TTS, CosyVoice 3), `SpeechVoice.FromProfile(profile)` for a saved voice |
| `Instructions` | how to speak, in natural language (CosyVoice 3) |
| `Language`, `Speed` | |
| `TextNormalizer` | null is the model's default; `TextNormalizers.None` passes the text as written |

```csharp
var options = new SpeechSynthesisOptions
{
    Voice = SpeechVoice.FromRecording(decoder.Decode("my-voice.wav"), "The words spoken in the recording."),
};
var speech = await synthesizer.SynthesizeAsync("This is said in the cloned voice.", options);
```

Cloning models (Chatterbox, XTTS v2, CosyVoice 3, F5-TTS) can save a recording as a `VoiceProfile` (through `IVoiceCloner`) and reuse it
(`SpeechVoice.FromProfile`) without running the encoders again. Clone only voices you have the right to use.

Numbers, dates, times, currency amounts and common abbreviations are spelled out for English, German, French, Spanish,
Italian, Portuguese, Chinese and Japanese.

Verified models: [model list]({{ '/models/?kind=speech-synthesis' | relative_url }}).

## HTTP and Microsoft.Extensions.AI

- `services.AddSharplightSpeechRecognizer(name: "whisper-1")` serves `/v1/audio/transcriptions` and `/v1/audio/translations`
  (WAV upload; `json`, `text`, `srt`, `vtt`, `verbose_json`).
- `SharplightSpeechToTextClient` and `SharplightTextToSpeechClient` implement `ISpeechToTextClient` and `ITextToSpeechClient`.

## Command line

`samples/Sharplight.Transcribe`:
`sharplight-transcribe model audio.wav [--language en] [--translate] [--beam-size 5] [--format srt]`

Source: [api-overview.md, Tasks and Speech recognition](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md).
