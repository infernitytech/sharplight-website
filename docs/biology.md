---
title: Protein and DNA models
lead: Sequence embeddings, masked prediction, variant scores, likelihoods and protein structure.
description: Run protein and DNA language models (ESM-2, Nucleotide Transformer, DNABERT, Evo) and ESMFold structure prediction locally with Sharplight.
permalink: /docs/biology/
---

## Tasks

| Task | Register | Client | Calls | Model families |
|---|---|---|---|---|
| Protein and DNA sequences | `AddBioSequenceModel` | `IBioSequenceModel` | `EmbedAsync`, `PredictAsync`, `ScoreVariantsAsync`, `PredictContactsAsync`, `ScoreSequencesAsync` | ESM-2, ESM-1b, Nucleotide Transformer v2, DNABERT, DNABERT-2, Evo |
| Protein structure | `AddProteinStructurePredictor` | `IProteinStructurePredictor` | `PredictStructureAsync` | ESMFold |

Both clients are in the `Sharplight.Bio` namespace and load Hugging Face checkpoint folders or `.slm` packages.

## Sequence models

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddBioSequenceModel(o => { o.ModelPath = "facebook/esm2_t33_650M_UR50D"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();
var esm = provider.GetRequiredService<IBioSequenceModel>();

using var embeddings = await esm.EmbedAsync(["MKTAYIAKQRQISFVKSHFSRQ"]);
ReadOnlyMemory<float> vector = embeddings.Embeddings[0].Vector;

using var prediction = await esm.PredictAsync("MKTAYIAK" + esm.MaskToken + "QRQISFVKSHFSRQ");
string filled = prediction.MostLikelySequence();

IReadOnlyList<BioVariantScore> scores =
    await esm.ScoreVariantsAsync("MKTAYIAKQRQISFVKSHFSRQ", ["K2R", "A4G:Y5F"]);
```

- `EmbedAsync` returns the mean final hidden state over the residues; `BioSequenceEmbeddingOptions.IncludeResidues`
  adds one vector per residue. Results own pooled buffers, so dispose them (`using var`).
- `PredictAsync` gives log-probabilities over `Vocabulary` at every position. Write `MaskToken` where a residue is
  unknown.
- `ScoreVariantsAsync` scores substitutions zero-shot: the masked marginal by default, `BioVariantScoring.WildTypeMarginal`
  in one pass.
- `PredictContactsAsync` returns a residue contact map for models with a contact head (`PredictsContacts`: ESM-2, ESM-1b).
- Causal models (`IsCausal`: Evo) have no masked prediction or contacts. `ScoreSequencesAsync` returns each sequence's
  log-likelihood, and variants are scored by log-likelihood ratio.

DNA models use the same client with `Alphabet` "dna". Their positions are tokens (k-mers or BPE pieces), not single
nucleotides.

## Protein structure

```csharp
var services = new ServiceCollection()
    .AddSharplight()
    .AddProteinStructurePredictor(o => { o.ModelPath = "facebook/esmfold_v1"; o.Devices = [slot]; });
await using var provider = services.BuildServiceProvider();
var folder = provider.GetRequiredService<IProteinStructurePredictor>();

using var structure = await folder.PredictStructureAsync("MKTAYIAKQRQISFVKSHFSRQ",
    new ProteinStructureOptions { Recycles = 3 });
File.WriteAllText("prediction.pdb", structure.ToPdb());
Console.WriteLine($"pLDDT {structure.MeanPlddt:F1}, pTM {structure.Ptm:F3}");
```

The result holds atom coordinates and mask, per-residue and mean pLDDT (0-100), pTM and the predicted aligned error.
`ToPdb()` writes the structure with the pLDDT as B-factor. The folding trunk and structure module run on CUDA, Metal
and discrete Vulkan GPUs; on the CPU, folding takes seconds per pass even for short sequences.

## HTTP

`sharplight serve --model esm=PATH,task=bio-sequence` (or `task=protein-structure` for ESMFold) serves these routes
from ASP.NET Core:

| Route | Body | Returns |
|---|---|---|
| `POST /v1/bio/embeddings` | `model`, `sequences`, `residues` | one vector per sequence, optional residue vectors |
| `POST /v1/bio/predict` | `model`, `sequence`, `top_k`, `all_positions` | the filled sequence and the top residues per position |
| `POST /v1/bio/variants` | `model`, `sequence`, `variants`, `method` | one score per variant |
| `POST /v1/bio/contacts` | `model`, `sequence`, `map`, `top`, `min_separation` | the contact map and the most likely pairs |
| `POST /v1/bio/likelihood` | `model`, `sequences` | log-likelihood, mean and scored tokens per sequence (causal models) |
| `POST /v1/bio/structure` | `model`, `sequence`, `recycles`, `pae` | PDB text, pLDDT, pTM, optional aligned error |

Request limits (sequences per request, structure residues, recycles) are `BioSequenceApiOptions`.

## Studio

*Data* → *Protein / DNA* runs the same models: embeddings, masked prediction, variant scans, contacts, likelihoods
for Evo and a *Structure* mode with a 3D trace coloured by pLDDT. Results export as CSV, `.npy` and PDB.

Source: [api-overview.md, Biological sequences](https://github.com/infernitytech/sharplight/blob/main/docs/api-overview.md#biological-sequences).
