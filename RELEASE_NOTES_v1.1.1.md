# Scribamentis v1.1.1

## Model release

- Published standalone TrOCR Kurrent Early packages for `m14-kurrent-early-e-own` (recommended) and `m14-kurrent-early-g-own` (alternative) as GitHub Release assets.
- Both packages include full safetensors weights, processor/tokenizer configuration, the upstream MIT notice, model card and SHA-256 manifest. G_own also includes HAD v2 attribution under CC BY 4.0.
- Updated the model registry, resumable/checksummed downloader, quick starts, READMEs and distribution notices. The downloader defaults to E_own; G_own and the original upstream Kurrent Early can be selected explicitly.
- No private training images, transcriptions, genealogical notes, or private repository history are included.

## M1.4 measurements

E_own: validation CER 16.58% on 19 samples; test CER 31.17%, WER 80.41%, and 15/56 exact sample matches on the existing test set. G_own: validation CER 16.58% and 10/19 exact validation matches; no final test result is claimed for G_own.

The references are working transcriptions, the validation/test sets are small and have prior experimental use, and these results do not prove historical correctness or broad generalization. See the separate model cards for detail.

## Verification

The existing checkpoint exports were reloaded and compared with their composed checkpoint inference on three private local smoke inputs per model; generated strings matched exactly. No images or transcriptions were included in the release packages.