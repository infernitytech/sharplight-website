---
title: Robot actions
lead: Vision-language-action policies that turn camera images and an instruction into robot actions.
description: Run robot action policies (OpenVLA, OpenVLA-OFT, MiniVLA, pi0, pi0-FAST) locally with Sharplight.
permalink: /docs/robotics/
---

## Task

| Register | Client | Call | Result | Model families |
|---|---|---|---|---|
| `AddRobotActionPredictor` | `IRobotActionPredictor` | `PredictAsync(RobotObservation)` | `RobotActionResult` | OpenVLA, OpenVLA-OFT, MiniVLA, pi0, pi0-FAST |

The client is in the `Sharplight.Robotics` namespace. It loads Hugging Face checkpoints (OpenVLA, Prismatic training
runs) and LeRobot policy folders (`pi0`, `pi0_fast`), or their `.slm` packages.

## Predict an action

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddRobotActionPredictor(o => { o.ModelPath = "openvla-7b"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();
var policy = provider.GetRequiredService<IRobotActionPredictor>();

RobotActionResult result = await policy.PredictAsync(
    new RobotObservation
    {
        Images = [ImageCodec.Read("camera.png")],   // one image per name in policy.Cameras
        Instruction = "pick up the bowl",
    },
    new RobotActionOptions { Dataset = policy.Datasets[0] });

for (int step = 0; step < result.Horizon; step++)
{
    Console.WriteLine(string.Join(' ', result.Action(step).ToArray()));
}
```

- `Cameras` names the images the policy expects, in order (for example third-person and wrist camera).
- `StateDimension` is the number of `RobotObservation.State` values the policy takes (joint positions and gripper);
  0 when it takes none.
- `RobotActionOptions.Dataset` picks the action statistics that turn normalized outputs into the robot's units; it must
  be one of `Datasets`. `Seed` or `InitialNoise` fix pi0's sampling noise.
- `RobotActionResult.Actions` holds `Horizon` x `Dimension` values in the robot's units, `NormalizedActions` the values
  before un-normalization, `Tokens` the generated action tokens of autoregressive policies.

## Studio

*Images* → *Robotics* runs a policy on uploaded camera images with an instruction and, for policies that take one,
a robot state. Each run saves `action.json`.

## Verified models

See the [model list]({{ '/models/?kind=robot-action' | relative_url }}).

Source: [api-overview.md, Tasks](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md).
