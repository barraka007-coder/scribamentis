# Scribamentis

![Scribamentis logo](assets/scribamentis-logo.png)


**Giving historical handwriting a second life.**

Historical handwriting recognition for genealogy and archival research.

[Česky](README.cs.md) · [Quick start](docs/QUICKSTART.md) · [Training](docs/TRAINING.md) · [Model card & benchmark](docs/MODEL_CARD.md) · [Model downloads](MODEL_DISTRIBUTION.md) · [Roadmap](docs/ROADMAP_PUBLIC.md)

> **v1.1 — experimental research software.** A reading aid, not an authority on historical records.

## Why Scribamentis?

A single ambiguous letter can change the identity of a person in a parish register. Historical handwriting recognition (HTR) can help, but an automatically generated transcription is not necessarily a correct one.

Scribamentis is a local-first toolkit for exploring historical handwritten documents, particularly Czech, German and Latin records from Central Europe. It brings image preparation, existing HTR models and research evidence together. The public source export also includes an experimental CPU TrOCR fine-tuning utility; it contains no private training data or adapted weights.

The goal is not to replace the researcher, but to give the researcher another way to read a difficult record.

## What it does

- Reads handwritten line and word images using locally available recognition models.
- Crops, enhances and segments document images without overwriting the originals.
- Keeps raw model outputs separate from contextual hypotheses and verified transcriptions.
- Includes an experimental TrOCR fine-tuning utility; private training data and derived model weights remain excluded.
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

This release provides inference, image preparation and a limited experimental TrOCR fine-tuning script. Training data and adapted weights are excluded.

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

The project source code is licensed under MIT; see `LICENSE`. Third-party model weights and training data have separate terms. Private research images, transcriptions and adapted weights are excluded; see `THIRD_PARTY_NOTICES.md` and `SBOM.cdx.json`.

Bug reports and technical feedback are welcome. Please do not attach private archival material or personal information to public issues.
