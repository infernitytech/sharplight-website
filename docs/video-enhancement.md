---
title: Video enhancement
lead: Restore and enlarge videos and images.
description: Restore and upscale videos and images with SeedVR2 locally in Sharplight.
permalink: /docs/video-enhancement/
---

## Task

| Register | Client | Call | Result | Model families |
|---|---|---|---|---|
| `AddVideoEnhancer` | `IVideoEnhancer` | `EnhanceAsync(VideoEnhancementRequest)`, `EnhanceStreamingAsync`, `EnhanceImageAsync(image)` | `VideoEnhancementResult`: the frames as a `VideoClip` (`Video`) and the seed | SeedVR2 3B, SeedVR2 7B |

The client is in the `Sharplight.VideoEnhancement` namespace. The frames of a clip (or one image) go in; restored and
usually enlarged frames come out, one per input frame. SeedVR2 loads from its checkpoint folder (`seedvr2_ema_3b.pth`,
`ema_vae.pth`, `pos_emb.pt`) or a `.slm` package.

## Enhance a video

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddVideoEnhancer(o => { o.ModelPath = "SeedVR2-3B"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();
var enhancer = provider.GetRequiredService<IVideoEnhancer>();

var clip = await provider.GetRequiredService<VideoDecoderCatalog>().ReadClipAsync("input-480p.mp4");
var options = new VideoEnhancementOptions { Height = 1080, FramesPerBatch = 33, Seed = 7 };
await foreach (var update in enhancer.EnhanceStreamingAsync(VideoEnhancementRequest.FromClip(clip), options))
{
    Console.Write($"\r{update.Phase} batch {update.Step + 1}/{update.TotalSteps}");
    if (update.Result is { } result)
    {
        await provider.GetRequiredService<VideoEncoderCatalog>().SaveAsync(result.Video, "output-1080p.mp4");
    }
}

RgbImage still = await enhancer.EnhanceImageAsync(ImageCodec.Read("photo.png"), new VideoEnhancementOptions { Scale = 2 });
```

- Size: `Width` or `Height` (the other keeps the aspect ratio), or `Scale` (default: the model's, 2). The result has
  exactly that size.
- `FramesPerBatch`: frames restored together (default: the whole clip). Smaller batches bound memory for long clips.
- `ColorCorrection`: `Wavelet` (default), `AdaIn` or `None`. `Seed` makes a run repeatable.
- `Defaults` reports the default scale, colour correction and frames per batch; `Capabilities` the size and frame
  multiples.
- The streaming call reports each batch's stage (`Phase`) and hands over finished batches as a `Preview` clip. When the
  device runs out of memory, compiled graphs are released and compiled again from cached kernels, so only one network
  has to fit at a time.

## Command line

`samples/Sharplight.EnhanceVideo`: `sharplight-enhance-video -m SeedVR2-3B -i input.mp4 -H 1080 -b 33 -o output.mp4`
(also takes a PNG).

## HTTP

Video enhancement has no HTTP route; call the client from your application.

## Studio

*Video* → *Enhance* restores and enlarges a video or an image with SeedVR2.

## Verified models

See the [model list]({{ '/models/?kind=video-enhancement' | relative_url }}).

Source: [api-overview.md, Video enhancement](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md#video-enhancement).
