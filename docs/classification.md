---
title: Classification
lead: Text and token classification, entity extraction, zero-shot labels and decision scoring.
description: Classify text, tag tokens, extract entities with GLiNER, classify zero-shot with NLI models and score decisions locally with Sharplight.
permalink: /docs/classification/
---

## Tasks

| Task | Register | Client | Call | Result | Model families |
|---|---|---|---|---|---|
| Text classification | `AddTextClassifier` | `ITextClassifier` | `ClassifyAsync(texts)`, `ClassifyPairsAsync(texts, pairs)` | `TextClassificationResult`: labels with scores, best first (`Top`) | BERT, RoBERTa, DeBERTa, ModernBERT sequence classifiers |
| Token classification | `AddTokenClassifier` | `ITokenClassifier` | `ClassifyAsync(texts)` | `TokenClassificationResult`: `TextEntity` spans with character offsets | `*ForTokenClassification` encoders (NER, part of speech) |
| Entity extraction | `AddEntityExtractor` | `IEntityExtractor` | `ExtractAsync(texts, entityTypes)` | `EntityExtractionResult`: `TextEntity` spans | GLiNER, ModernGLiNER (uni- and bi-encoders) |
| Zero-shot classification | `AddZeroShotTextClassifier` | `IZeroShotTextClassifier` | `ClassifyAsync(texts, candidateLabels)` | `TextClassificationResult` over the candidates | NLI models (MNLI / FEVER / ANLI) |
| Span scoring | `AddSpanScorer` | `ISpanScorer` | `ScoreAsync(segments)`, `DecideAsync(DecisionRequest)` | `SpanScoringResult` (one score per option), `DecisionResult` | decision models (Clef, Decision 2.0) |

The classifiers are in the `Sharplight.Classification` namespace, the span scorer in `Sharplight.Scoring`. Every call
takes a list of texts and returns one result per text.

## Classify text and extract entities

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddTextClassifier(o => { o.ModelPath = "SamLowe/roberta-base-go_emotions"; o.Devices = [slot]; })
    .AddEntityExtractor(o => { o.ModelPath = "urchade/gliner_small-v2.1"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();

var classifier = provider.GetRequiredService<ITextClassifier>();
var labels = await classifier.ClassifyAsync(["I loved it", "Not worth the money"],
    new TextClassificationOptions { TopK = 3 });
Console.WriteLine($"{labels[0].Top!.Label} {labels[0].Top!.Score:F2}");

var gliner = provider.GetRequiredService<IEntityExtractor>();
var found = await gliner.ExtractAsync(["Cristiano Ronaldo was born in Funchal, Portugal."], ["person", "location"]);
foreach (TextEntity entity in found[0].Entities)
{
    Console.WriteLine($"{entity.Label} \"{entity.Text}\" [{entity.Start}, {entity.End}) {entity.Score:F2}");
}
```

- Text classification scores are the softmax over the labels, or a sigmoid per label for multi-label and single-logit
  models, as the transformers pipeline computes them. `TextClassificationOptions.Scoring` overrides that.
- Token classification merges word pieces into words and BIO tags into entities (`TokenClassificationOptions`,
  `TokenAggregation`: none, simple, first, average, max). Texts longer than `MaxSequenceLength` are read in windows.
- Entity types are free-form labels ("person", "date of birth", "medication"). `EntityExtractionOptions` sets the
  `Threshold` (0.5), `Flat` (no overlapping entities) and `MultiLabel`. Bi-encoder models (`PrecomputesEntityTypes`)
  encode the types once: `PrepareEntityTypesAsync` keeps them for any number of requests.
- Zero-shot classification turns each candidate label into a hypothesis (`HypothesisTemplate`, default
  `"This example is {}."`) and reads it against the text. `MultiLabel` scores each candidate on its own.

## Decisions with a span scorer

A decision model reads one prompt with questions and their options and scores every option instead of generating text.
`DecideAsync` builds that prompt in the model's own format from typed questions:

```csharp
var scorer = provider.GetRequiredService<ISpanScorer>();   // AddSpanScorer(o => { o.ModelPath = ...; })
DecisionResult decision = await scorer.DecideAsync(new DecisionRequest(
    JsonValue.Create("Customer message: I was charged twice."),
    [
        DecisionQuestion.Choice("route", JsonValue.Create("Which team?"),
            new DecisionOption("billing", JsonValue.Create("payments")), new DecisionOption("shipping")),
        DecisionQuestion.Binary("angry", JsonValue.Create("Is the customer angry?")),
    ]));
foreach (DecisionAnswer answer in decision.Answers)
{
    Console.WriteLine($"{answer.Id}: {answer.Choice ?? answer.ProbabilityTrue?.ToString("F2")}");
}
```

`DecisionQuestion.Score` asks for a level on a scale (`DecisionAnswer.Score` is the expected level). `ScoreAsync` takes
the prompt as `PromptSegment`s with the roles `Question` and `Option` when you write the prompt yourself;
`SpanScoringResult.Best(question)` and `Probabilities()` read the scores.

## HTTP

`sharplight serve --model NAME=PATH,task=KIND` with the kind `text-classification`, `token-classification`,
`entity-extraction`, `zero-shot-classification` or `span-scoring` serves these routes:

| Route | Body | Returns |
|---|---|---|
| `POST /v1/classify` | `model`, `input`, `text_pair`, `top_k`, `function_to_apply`, `truncate` | per text its `labels`, best first |
| `POST /v1/classify/zero-shot` | `model`, `input`, `candidate_labels`, `hypothesis_template`, `multi_label` | the same shape over the candidates |
| `POST /v1/classify/tokens` | `model`, `input`, `aggregation_strategy`, `ignore_labels` | per text its `entities` with `word`, `start`, `end` |
| `POST /v1/classify/entities` | `model`, `input`, `labels`, `threshold`, `flat_ner`, `multi_label` | per text its `entities` with `label`, `text`, `start`, `end` |
| `POST /v1/score/spans` | `model`, `segments` or `prompts`, `parse_special_tokens` | per option its score and probability, per question the best option |
| `POST /v1/systemone` | `model`, `state`, `questions` (`choice`, `score`, `noul`), `images` | llama.cpp's typed answers: choice, score or yes/no probability |

In your own ASP.NET Core app, register clients with `services.AddSharplightTextClassifier(classifier, name)` (also
`AddSharplightZeroShotTextClassifier`, `AddSharplightTokenClassifier`, `AddSharplightEntityExtractor`,
`AddSharplightSpanScorer`) and map them with `MapSharplightServer()`; limits are `ClassificationApiOptions` and
`SpanScoringApiOptions`.

## Studio

*Text* → *Classify* runs text, zero-shot and token classification and entity extraction; the mode follows the loaded
model. Labels show as score bars, entities are highlighted in the text, and results export as JSON.

## Verified models

See the model list for [text classification]({{ '/models/?kind=text-classification' | relative_url }}),
[token classification]({{ '/models/?kind=token-classification' | relative_url }}),
[entity extraction]({{ '/models/?kind=entity-extraction' | relative_url }}) and
[zero-shot classification]({{ '/models/?kind=zero-shot-classification' | relative_url }}).

Source: [api-overview.md, Tasks](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md#tasks-one-model-concept-one-client-pattern).
