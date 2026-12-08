# Model card — M1.4 / Scribamentis v1.1

## Model and intended use

Selected candidate: `m14-kurrent-early-e-own` (E_own). Based on the [University of Bern TrOCR Kurrent XVI–XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII) model. It is an encoder–decoder HTR model, adapted for the project's historical genealogical material. It is not a new neural architecture.

The model is intended as a transcription aid for historical line and word crops. It is not intended to certify identities, dates, family relations or other historical facts. It may invent plausible-looking text.

## Training and model selection

- 144 archival samples; 19 validation samples; existing 56-sample test set.
- Last two encoder blocks and last two decoder blocks; AdamW; learning rate 3e-5; batch size 1.
- Best validation checkpoint: epoch 6; validation CER 16.58%.
- Corrected target alignment in the training loss; checkpoint selected by generated validation CER, not by training loss.

Alternative G_own: external training followed by archive specialization, also 16.58% validation CER. It achieved 10/19 exact validation matches, versus 8/19 for E_own. It did not receive the same final test evaluation in M1.4. The original model remains a reference.

## Internal benchmark (M1.4, 8 December 2026)

| Metric | Original | Previous full fine-tuning | E_own |
|---|---:|---:|---:|
| Test CER | 38.56% | 37.66% | 31.17% |
| Test WER | 106.19% | 106.19% | 80.41% |
| Exact sample matches | 5/56 | 6/56 | 15/56 |

Compared with the original, 25 of the 56 samples improved, 26 were unchanged and 5 worsened. CER and WER count substitutions, omissions and insertions; the result can exceed 100%.

| Test subgroup | n | Baseline CER | New CER |
|---|---:|---:|---:|
| 18th century | 26 | 29.07% | 20.42% |
| 19th century | 23 | 43.68% | 38.95% |
| Czech | 27 | 48.65% | 40.88% |
| German | 11 | 27.63% | 13.16% |
| Latin | 15 | 24.24% | 22.42% |
| Word crops | 34 | 41.51% | 27.04% |
| Lines | 22 | 37.37% | 32.83% |

Subgroups overlap and are small. These figures are descriptive, not statistically established performance guarantees.

## Limitations

The test references are category B working transcriptions, mostly derived from prior research by Codex rather than independent human confirmation. The test set had been used in earlier experiments. Model selection used the small validation set. Results measure agreement with these references, not definitive historical accuracy. Generalization to unseen scribes, archives and periods is not established. Superiority over Codex itself is not established. The model's confidence is not calibrated.

## Reproducibility and distribution

The exact M1.4 run report, source images and weight files are internal and are not included in this public export. This card provides only aggregate results and methodological limits. The upstream base model is identified above; adapted project weights are excluded until provenance and redistribution permissions are established.
