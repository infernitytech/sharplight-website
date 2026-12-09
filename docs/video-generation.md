---
title: Video generation
lead: Text to video and image to video with Wan, LTX-Video, HunyuanVideo and MiniMax H3 (video with sound), and encoding the result.
description: Text to video, image to video and video with sound (Wan, LTX-Video, HunyuanVideo, MiniMax H3) in Sharplight.
permalink: /docs/video-generation/
---

## Generate a clip

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddVideoGenerator(o => { o.ModelPath = "Wan2.1-T2V-1.3B-Diffusers"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();
var generator = provider.GetRequiredService<IVideoGenerator>();

var request = new VideoGenerationRequest { Prompt = "a red fox trotting through snow", NegativePrompt = "blurry" };
var options = new VideoGenerationOptions { Width = 832, Height = 480, Frames = 33, Steps = 30, Seed = 7 };
await foreach (var update in generator.GenerateStreamingAsync(request, options))
{
    Console.Write($"\r{update.Phase} {update.Step}/{update.TotalSteps}");   // Denoising steps, then decoded frames (update.Preview)
    if (update.Result is { } result)
    {
        // result.Video: a VideoClip; result.Video.Frames are 8-bit RGB frames, result.Video.FramesPerSecond
    }
}
```

## Supported models

| Family | Files |
|---|---|
| Wan 2.1 (text to video), Wan 2.2 TI2V (text and image to video) | diffusers folders; transformer-only GGUF or safetensors with a Wan diffusers folder of the same family for text encoder and VAE |
| LTX-Video | diffusers folders, single files |
| HunyuanVideo | diffusers folders; transformer-only GGUF with a HunyuanVideo folder for the encoders and VAE |
| MiniMax H3 (video with stereo sound: text, first and last frame, reference pictures, videos and sounds) | transformer GGUF (fl2va for text and keyframes, ref2va for references); the text encoder is found in the sibling `text_encoders/` folder, the video and audio VAEs in `vae/` (ComfyUI's layout), or named explicitly |

Verified variants: [model list]({{ '/models/?kind=video-generation' | relative_url }}).

MiniMax H3 was checked against the reference implementation on MiniMax's released weights (the unsloth GGUF files, Q4_K
and Q8_0 transformers, Q4_K_M text encoder) on CUDA: text to video with sound, first and last frame, and a reference
picture with a sound clip. The Q4_K set (transformer, text encoder and both VAEs) peaked at 34.8 GB of GPU memory at
640×384 and 22 frames with every stage resident; with Q8_0 the generator holds one stage at a time (23.0 GB peak).

## Options

| Option | Notes |
|---|---|
| `Width`, `Height` | Multiples of 16 (Wan 2.1) or 32 (Wan 2.2 TI2V) |
| `Frames` | 1 + 4k; other counts are rounded down |
| `Sampler` | `unipc` (Wan default) or `euler` |
| `VideoGenerationRequest.Image` | Start image, on models with first-frame conditioning |
| `VideoGenerationRequest.LastImage` | Last frame, on models that take one (MiniMax H3 fl2va also takes it without a start image) |
| `VideoGenerationRequest.References` | Reference media (MiniMax H3 ref2va), see below |

`IVideoGenerator.Defaults` (`VideoGenerationDefaults`) reports a model's defaults:

| Model | Size | Frames | Steps | Guidance |
|---|---|---|---|---|
| Wan 2.1 | 832×480 | 81 at 16 fps | 50 | 5 |
| Wan 2.2 TI2V | 1280×704 | 121 at 24 fps | 50 | 5 |
| MiniMax H3 | 1376×768 | 124 at 24 fps | 8 | none (distilled) |

`IVideoGenerator.Capabilities` (`VideoGenerationCapabilities`) says what a model takes, so a front end offers only that:

| Field | Meaning |
|---|---|
| `SupportsImage`, `RequiresImage` | Takes a start image; needs one (no text to video) |
| `SupportsLastImage`, `SupportsLastImageAlone` | Takes a last frame; also without a start image |
| `MaxReferences`, `MaxReferenceImages`, `MaxReferenceVideos`, `MaxReferenceAudio` | Reference media per request, in all and per kind (0: none) |
| `GeneratesAudio` | The result has a sound track (`VideoClip.Audio`) |
| `UsesGuidance` | False for guidance-distilled models, which ignore the guidance scale and the negative prompt |
| `FixedSampler` | Only the default sampler runs |
| `SizeMultiple` | Width and height are multiples of this |
| `FrameBase`, `FrameStep` | Valid frame counts are `FrameBase + k · FrameStep` |

### MiniMax H3

- Size: multiples of 32. Frames: 22 + 17k, other counts are rounded **up**; 24 fps.
- `Steps` is the number of points of the sigma grid: the default 8 is 7 transformer evaluations.
- No guidance: the checkpoints are guidance-distilled, so the guidance scale and negative prompt are ignored, and only the
  Euler sampler runs.
- First and last frame (fl2va checkpoint): `Image` and `LastImage`, each optional.
- References (ref2va checkpoint): `VideoGenerationRequest.References` with `VideoReference.FromImage(RgbImage)`,
  `FromVideo(VideoClip)` (a video's `Audio` track counts as its sound) and `FromAudio(AudioBuffer)`; up to 9 pictures,
  3 videos and 3 sound clips, 12 together. The prompt refers to them in order (`<Picture 1>`, `<Video 1>`, `<Audio 1>`).
  The caller keeps ownership of the media.
- Sound: the result's `VideoClip.Audio` is the generated 32 kHz stereo track.

```csharp
var request = new VideoGenerationRequest
{
    Prompt = "the woman from <Picture 1> sings the tune of <Audio 1>",
    References = [VideoReference.FromImage(woman), VideoReference.FromAudio(tune)],
};
using var result = await generator.GenerateAsync(request, new VideoGenerationOptions { Width = 512, Height = 512, Frames = 22 });
// result.Video.Frames: the frames; result.Video.Audio: the sound track
```

Decoding streams over the latent frames, so memory does not grow with clip length. When weights take a large share of
device memory, the text encoder is released after encoding and the transformer before decoding.

## Save the clip

`VideoEncoderCatalog` picks an encoder by file extension.

```csharp
var videos = provider.GetRequiredService<VideoEncoderCatalog>();
var clip = new VideoClip(frames, framesPerSecond: 24);      // frames: IReadOnlyList<RgbImage>, all the same size
await videos.SaveAsync(clip, "out.mp4", new VideoEncodeOptions { Codec = VideoCodecs.Av1, Preset = VideoPresets.Slow, Quality = 85 });
```

| Format | Extensions | Codecs (default first) |
|---|---|---|
| MP4 | `.mp4`, `.m4v` | H.264, AV1, VP9; hardware encoders where they work |
| WebM | `.webm` | VP9, AV1, VP8 |
| MOV | `.mov` | ProRes, H.264, FFV1 |
| Matroska | `.mkv` | H.264, AV1, VP9, FFV1 (lossless), ProRes |
| GIF | `.gif` | optimized palette |
| Animated PNG | `.apng`, `.png` | lossless |

Encoding uses the bundled FFmpeg libraries (an LGPL-only build for Windows, Linux and macOS; a system FFmpeg is never
used). Managed GIF and animated PNG encoders are the fallback.

## Command line

`sharplight-generate-video` (samples/Sharplight.GenerateVideo). For MiniMax H3 the transformer file is the model;
`--text-encoder`, `--vae` and `--audio-vae` name the companions when they are not in ComfyUI's sibling folders,
`--image` / `--last-image` give the keyframes and `--reference` (`-r`, repeatable) the reference media (pictures, `.wav`
sound, or videos with their sound track) in the order the prompt names them.

```
sharplight-generate-video -m diffusion_models/minimax_h3_fl2va_pruned-Q4_K.gguf -p "the camera pulls back" --image first.png --last-image last.png -o out.mp4
sharplight-generate-video -m diffusion_models/minimax_h3_ref2va_pruned-Q4_K.gguf -p "the woman from <Picture 1> sings the tune of <Audio 1>" -r woman.png -r tune.wav -o out.mp4
```

Source: [api-overview.md, Video generation and Video encoding](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md),
[MiniMax H3 generator](https://github.com/infernitytech/sharplight/blob/main/docs/model-support/2339.md) and
[released weights](https://github.com/infernitytech/sharplight/blob/main/docs/model-support/2341.md).
