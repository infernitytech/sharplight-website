---
title: Time-series forecasting
lead: Probabilistic forecasts of one or many series, with optional covariates.
description: Forecast time series locally with Chronos, Chronos-Bolt, Chronos-2, TimesFM and Moirai in Sharplight.
permalink: /docs/time-series/
---

## Task

| Register | Client | Call | Result | Model families |
|---|---|---|---|---|
| `AddTimeSeriesForecaster` | `ITimeSeriesForecaster` | `ForecastSeriesAsync(history)`, `ForecastSeriesBatchAsync(histories)`, `ForecastAsync(TimeSeriesForecastRequest)` | `TimeSeriesForecast`: quantiles of every step, `Mean` | Chronos, Chronos-Bolt, Chronos-2, TimesFM 2.0 / 2.5, Moirai 1.1, Moirai 2.0, Moirai-MoE |

The client is in the `Sharplight.TimeSeries` namespace and loads the Hugging Face (or uni2ts) checkpoint folders or
their `.slm` packages.

## Forecast a series

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddTimeSeriesForecaster(o => { o.ModelPath = "amazon/chronos-bolt-base"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();
var forecaster = provider.GetRequiredService<ITimeSeriesForecaster>();

var table = TimeSeriesTable.Load("sales.csv");
TimeSeriesForecast forecast = await forecaster.ForecastSeriesAsync(table.Column("sales").Values,
    new TimeSeriesForecastOptions { Horizon = 48 });
IReadOnlyList<float> median = forecast.Quantile(0.5f), low = forecast.Quantile(0.1f), high = forecast.Quantile(0.9f);
```

- History values are floats; `NaN` marks a missing value. A history of any length up to `ContextLength` runs through the
  same compiled graph.
- `TimeSeriesForecastOptions` sets `Horizon` (default: the model's `DefaultHorizon`), `QuantileLevels` and, for sampling
  models (Chronos, Moirai 1.1), `SampleCount`, `Temperature`, `TopK` and `Seed`. Moirai 1.1 takes a `PatchSize`;
  `TimeSeriesForecastOptions.AutoPatchSize` lets it pick one by validation loss.
- Levels the model does not predict natively are interpolated. Longer horizons than one model pass are forecast step by
  step, as the reference pipelines do.
- `TimeSeriesTable` reads CSV, semicolon- or tab-separated text into a time column and numeric columns.
- `ForecastSeriesBatchAsync` forecasts many independent series with shared options. Chronos-Bolt runs up to 64 of them
  in one model pass.

## Covariates

Chronos-2 forecasts several related series jointly. Pass the targets and covariates in one `TimeSeriesForecastRequest`;
a `TimeSeriesCovariate` is past-only, or also known over the horizon (`Future`):

```csharp
var joint = await forecaster.ForecastAsync(new TimeSeriesForecastRequest
{
    Targets = [table.Column("sales").Values],
    Covariates =
    [
        new TimeSeriesCovariate { Name = "visits", History = table.Column("visits").Values },
        new TimeSeriesCovariate { Name = "promo", History = promoHistory, Future = promoPlan },
    ],
});
TimeSeriesForecast sales = joint.Targets[0];
```

Models without covariate support (`SupportsCovariates` is false) forecast the targets of a request one by one and
reject covariates.

## HTTP

`sharplight serve --model bolt=PATH,task=time-series` serves `POST /v1/timeseries/forecast`:

| Field | Meaning |
|---|---|
| `model`, `series` | the model name and one or more series (`null` = missing; a flat array is one series) |
| `horizon`, `quantile_levels` | steps to forecast and the levels to return |
| `samples`, `temperature`, `top_k`, `seed`, `patch_size` | sampling models only; `"patch_size": "auto"` for Moirai 1.1 |
| `covariates`, `joint` | `[{ "name", "history", "future" }]`, or `"joint": true` to forecast the series together |

The response holds per series its `mean` and per level the `quantiles` of every step. In your own ASP.NET Core app,
register a forecaster with `services.AddSharplightTimeSeriesForecaster(forecaster, name)` and map the endpoints with
`MapSharplightServer()`; limits are `TimeSeriesApiOptions`.

## Studio

*Data* → *Time series* reads a CSV, TSV or semicolon-separated file, forecasts the chosen column and plots the history,
the point forecast and an interval band (50, 80 or 90 %). The forecast exports as CSV.

## Verified models

See the [model list]({{ '/models/?kind=time-series' | relative_url }}).

Source: [api-overview.md, Time series](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md#time-series).
