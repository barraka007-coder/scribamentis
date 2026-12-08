# Scribamentis M1.4 TrOCR Kurrent Early — G_own

- **Scribamentis model ID:** `m14-kurrent-early-g-own`
- **Architecture:** TrOCR / VisionEncoderDecoderModel; line image to text
- **Base checkpoint:** [dh-unibe/trocr-kurrent-XVI-XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII), pinned at `c599751f3f93fc80542aa0f4082ecaff0dd952bf`
- **Upstream model declaration:** MIT; the original notice is included in `LICENSE`.
- **Training stages:** 155 line samples from HAD v2, then 144 samples from the private historical genealogy corpus (documents dated 1723–1857 where year metadata is present); 2,015 + 2,016 optimizer steps. The project owner confirms that FamilySearch, MyHeritage, Dresden and Bavarian dataset materials were not used.
- **Training scope:** last two image-encoder blocks and last two text-decoder blocks; AdamW, learning rate 3e-5, batch size 1; selected by generated validation CER.

## Reported evaluation

M1.4 reported 20.86% validation CER for the external-only stage and 16.58% validation CER after archive specialization (19 validation samples). The final G_own checkpoint achieved 10/19 exact validation matches, compared with 8/19 for E_own. G_own was not evaluated on the same final test set in M1.4; no final test CER/WER is claimed here.

Validation is small and was used for model selection. These measurements do not establish independently verified historical accuracy or generalization to unseen scribes and archives. No comparison against Codex is claimed.

## Training source attribution

HAD v2: Jan Kohút, *Handwriting Adaptation Dataset*, version 2.0.0, Zenodo record [10.5281/zenodo.15737665](https://zenodo.org/records/15737665), licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The M1.4 run used a 155-line subset; the training manifest does not retain the selected rows' document years, languages, or scripts. This model was fine-tuned using samples from that dataset, followed by project-archive specialization. See `ATTRIBUTION.txt`.

Private archive: 144 line-image/transcription samples. The original archive page URLs were not retained per sample. No FamilySearch, MyHeritage, Dresden or Bavarian dataset material was used, according to the project owner. No private images, transcriptions, notes, or manifests are included in this package.

## Use and limitations

Use one cropped handwritten line per inference call. Word crops are experimental. The model can produce plausible but incorrect readings; verify output against the source image. It does not identify people or prove genealogical facts. Confidence is not calibrated.