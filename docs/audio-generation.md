---
title: Music and audio
lead: Music and sound generation, source separation, audio tagging and spoken conversation.
description: Generate music and sound (MusicGen, Stable Audio, ACE-Step), separate stems (Demucs), tag audio (CLAP) and run speech-to-speech models (Moshi) locally with Sharplight.
permalink: /docs/audio-generation/
---

## Tasks

| Task | Register | Client | Call | Result | Model families |
|---|---|---|---|---|---|
| Music from a prompt | `AddMusicGenerator` | `IMusicGenerator` | `GenerateAsync(MusicGenerationRequest)`, `GenerateStreamingAsync` | `AudioGenerationResult` (audio, seed) | MusicGen (mono, stereo, melody) |
| Music and sound by diffusion | `AddAudioGenerator` | `IAudioGenerator` | `GenerateAsync(AudioGenerationRequest)`, `GenerateStreamingAsync` | `AudioGenerationResult` | Stable Audio Open, Stable Audio 3, ACE-Step 1.5 |
| Source separation | `AddAudioSeparator` | `IAudioSeparator` | `SeparateAsync(mixture)` | one `SeparatedStem` per entry of `Stems` | Demucs v4 |
| Audio embeddings and tagging | `AddAudioEmbedder` | `IAudioEmbedder` | `EmbedAudioAsync`, `EmbedTextAsync`, `ClassifyZeroShotAsync` | `AudioEmbeddingResult` (`Embedding`), `AudioClassification` | CLAP |
| Speech to speech | `AddTaskClient<ISpeechConversation>` | `ISpeechConversation` | `RespondAsync(audio)`, `RespondStreamingAsync(audio stream)` | `SpeechConversationResult`: the reply's audio, text and words | Moshi |

The audio clients are in the `Sharplight.Audio` namespace, `ISpeechConversation` in `Sharplight.Speech`. Audio is an
`AudioBuffer` (interleaved float samples). `AddSharplight()` registers WAV reading and writing (`IAudioFileDecoder`,
`IAudioFileEncoder`); `services.AddSharplightAudio()` adds FLAC, MP3, Ogg Vorbis and Opus.

## Generate music

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddMusicGenerator(o => { o.ModelPath = "facebook/musicgen-small"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();
var musicgen = provider.GetRequiredService<IMusicGenerator>();

using AudioGenerationResult music = await musicgen.GenerateAsync(
    new MusicGenerationRequest { Prompt = "lo-fi beat with warm piano", Duration = TimeSpan.FromSeconds(15) },
    new MusicGenerationOptions { Seed = 42 });
provider.GetRequiredService<IAudioFileEncoder>().Save(music.Audio, "beat.wav");
```

- `MusicGenerationOptions` sets the guidance and the token sampling (`Greedy`, `Temperature`, `TopK`, `TopP`, `Seed`);
  unset values take the model's `Defaults`. `MaxDuration` is the longest request.
- MusicGen melody models (`Capabilities.SupportsMelody`) follow a reference melody: set `MusicGenerationRequest.Melody`
  to an `AudioBuffer` of any rate and channel count.
- `GenerateStreamingAsync` yields `AudioGenerationUpdate`s: MusicGen's next piece of audio while it generates
  (`Preview`), the result on the last one.

The diffusion models take an `AudioGenerationRequest`: `Prompt`, `Duration`, a `NegativePrompt` where
`Capabilities.SupportsNegativePrompt`, and for ACE-Step `Lyrics` with section tags (`[verse]`, `[chorus]`) and their
`Language`. `AudioGenerationOptions` sets `Steps`, `GuidanceScale`, `Shift` and `Seed`.

## Separate stems

```csharp
var demucs = provider.GetRequiredService<IAudioSeparator>();   // AddAudioSeparator(o => { o.ModelPath = "htdemucs"; })
var song = provider.GetRequiredService<IAudioFileDecoder>().Decode("song.wav");
foreach (SeparatedStem stem in await demucs.SeparateAsync(song))
{
    using (stem)
    {
        provider.GetRequiredService<IAudioFileEncoder>().Save(stem.Audio, $"{stem.Name}.wav");
    }
}
```

The mixture is cut into overlapping chunks (`AudioSeparationOptions.Overlap`, default 0.25); the optional `progress`
argument reports the fraction done.

## Tag audio and find sounds

`IAudioEmbedder` (CLAP) embeds audio and text into one space. `ClassifyZeroShotAsync(audio, candidates)` scores a
recording against labels you write ("dog barking", "rain"), and `EmbedTextAsync` turns a query into a vector for
search. `AudioClassificationOptions.LongAudio` decides how recordings longer than the model's `ClipDuration` are read.

## Speech to speech

`ISpeechConversation` is a full-duplex spoken conversation with Kyutai's Moshi: `RespondAsync` answers a whole
recording, `RespondStreamingAsync` takes the user's audio as an `IAsyncEnumerable<AudioBuffer>` and yields the model's
audio and words while the user is still speaking. `SpeechConversationOptions` sets the audio and text sampling and
`ListenAfter`, the time the model keeps listening after the input ends.

## HTTP

Of these tasks, speech to speech has a route: `sharplight serve --model moshi=PATH,task=speech-to-speech` serves
`/v1/audio/conversation` (`POST` a WAV for the whole reply as JSON or WAV, or `GET` with a WebSocket upgrade for a live
conversation with events shaped after OpenAI's Realtime API). In your own ASP.NET Core app, register the client with
`services.AddSharplightSpeechConversation(conversation, name)`. Music generation, separation and tagging have no
HTTP route; call the clients from your application.

## Studio

*Audio* → *Music & tools* follows the kind of the chosen model: music generation (prompt, duration, seed, lyrics for
ACE-Step, a reference melody for MusicGen melody), source separation, audio tagging, codecs and voice activity.
*Audio* → *Converse* runs Moshi live from the microphone or on a recording.

## Verified models

See the model list for [music generation]({{ '/models/?kind=music-generation' | relative_url }}),
[audio generation]({{ '/models/?kind=audio-generation' | relative_url }}),
[audio separation]({{ '/models/?kind=audio-separation' | relative_url }}),
[audio embeddings]({{ '/models/?kind=audio-embedding' | relative_url }}) and
[speech to speech]({{ '/models/?kind=speech-to-speech' | relative_url }}).

Source: [api-overview.md, Tasks](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md#tasks-one-model-concept-one-client-pattern).
