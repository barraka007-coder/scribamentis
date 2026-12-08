# Scribamentis

![Scribamentis logo](assets/scribamentis-logo.png)


**Giving historical handwriting a second life.**

Historical handwriting recognition for genealogy and archival research.

[Česky](README.cs.md) · [Quick start](docs/QUICKSTART.md) · [Training](docs/TRAINING.md) · [Model cards](MODEL_CARD_E_own.md) · [Model downloads](MODEL_DISTRIBUTION.md) · [Roadmap](docs/ROADMAP_PUBLIC.md)

> **v1.1.1 — experimental research software.** A reading aid, not an authority on historical records.

## Why Scribamentis?

A single ambiguous letter can change the identity of a person in a parish register. Historical handwriting recognition (HTR) can help, but an automatically generated transcription is not necessarily a correct one.

Scribamentis is a local-first toolkit for exploring historical handwritten documents, particularly Czech, German and Latin records from Central Europe. It brings image preparation, existing HTR models and research evidence together. The public source export also includes an experimental CPU TrOCR fine-tuning utility; private training data is not included. Separately downloadable M1.4 E_own and G_own model packages are available from the GitHub release.

The goal is not to replace the researcher, but to give the researcher another way to read a difficult record.

## What it does

- Reads handwritten line and word images using locally available recognition models.
- Crops, enhances and segments document images without overwriting the originals.
- Keeps raw model outputs separate from contextual hypotheses and verified transcriptions.
- Includes an experimental TrOCR fine-tuning utility; private training data remains excluded. E_own and G_own are distributed separately as model release assets.
- Exposes a command-line interface (CLI) and an optional Model Context Protocol (MCP) integration for Codex.
- Runs recognition locally without a paid recognition API; an external AI assistant is optional and has its own data handling.

## How it works

```mermaid
flowchart LR
    A[Original image] --> B[Crop and prepare]
    B --> C[Local HTR models]
    C --> D[Separate transcriptions]
    D --> E[Researcher verification]
```

The source release provides inference, image preparation and a limited experimental TrOCR fine-tuning script. Large model weights are downloaded separately; private training images and transcriptions are excluded.

## Recommended trained models

`m14-kurrent-early-e-own` is the recommended model. `m14-kurrent-early-g-own` is an alternative trained first on a subset of HAD v2, then specialized on the project archive. The original `trocr-kurrent-early` remains downloadable as a reference.

```powershell
.\download-models.bat m14-kurrent-early-e-own
# Optional alternative:
.\download-models.bat m14-kurrent-early-g-own
# Original pretrained reference:
.\download-models.bat trocr-kurrent-early
```

Downloads are SHA-256 checked. E_own's existing test-set results and G_own's validation-only results have important limitations; read the separate [E_own](MODEL_CARD_E_own.md) and [G_own](MODEL_CARD_G_own.md) model cards before interpreting them. The packages contain no source images or transcriptions.

## Early results

On the project's existing 56-sample genealogical test set, the selected M1.4 TrOCR variant improved over its original pretrained baseline:

| Metric | Baseline | Fine-tuned | Change |
|---|---:|---:|---:|
| Character error rate (CER) | 38.56% | 31.17% | 19.2% relative reduction |
| Word error rate (WER) | 106.19% | 80.41% | 24.3% relative reduction |
| Exact sample matches | 5/56 | 15/56 | +10 samples |

Only 144 archive training samples were used for this selected variant. Test references are working transcriptions, not independently certified ground truth; the test set had been used in earlier experiments. These are preliminary internal results, not a general accuracy claim or proof of superiority over Codex. See the [model card](docs/MODEL_CARD.md) for details.

## Getting started

The existing implementation targets Windows and 64-bit Python 3.12. CPU operation has been tested. A graphical interface is not part of this release.

Clone the repository, follow the [installation guide](docs/QUICKSTART.md), configure the local data directory and obtain the compatible model weights. Model availability and redistribution terms are documented separately from the source code.

## Project status

Scribamentis is under active development. The next steps are larger, relevant historical datasets, stronger independent benchmarks, better separation of overlapping handwriting and a streamlined researcher-feedback workflow.

## Credits and licensing

Scribamentis uses existing research and software, including [TrOCR/Transformers](https://huggingface.co/docs/transformers/model_doc/trocr), [PyTorch](https://pytorch.org/), [Kraken](https://github.com/mittagessen/kraken) and the [University of Bern Kurrent model](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII).

The project source code is licensed under MIT; see `LICENSE`. Model packages preserve the upstream TrOCR MIT notice; G_own also includes HAD v2 attribution under CC BY 4.0. Private research images and transcriptions are not distributed. See `THIRD_PARTY_NOTICES.md` and the model cards.

Bug reports and technical feedback are welcome. Please do not attach private archival material or personal information to public issues.
