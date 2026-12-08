# Scribamentis M1.4 TrOCR Kurrent Early — E_own

- **Scribamentis model ID:** `m14-kurrent-early-e-own`
- **Architecture:** TrOCR / VisionEncoderDecoderModel; line image to text
- **Base checkpoint:** [dh-unibe/trocr-kurrent-XVI-XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII), pinned at `c599751f3f93fc80542aa0f4082ecaff0dd952bf`
- **Upstream model declaration:** MIT; the original notice is included in `LICENSE`.
- **Training:** 144 line-image/transcription samples from the private historical genealogy corpus, documents dated 1723–1857 where year metadata is present; 1,584 optimizer steps. The project owner confirms that FamilySearch, MyHeritage, Dresden and Bavarian dataset materials were not used.
- **Training scope:** last two image-encoder blocks and last two text-decoder blocks; AdamW, learning rate 3e-5, batch size 1; selected by generated validation CER.

## Reported evaluation

M1.4 reported 16.58% validation CER (19 samples). On the existing 56-sample test set: 31.17% CER, 80.41% WER, and 15/56 exact sample matches. The original upstream model scored 38.56% CER, 106.19% WER, and 5/56 exact matches on that same set.

These are internal comparative measurements, not an accuracy guarantee. Test references were category B working transcriptions, the test set had been used in earlier experiments, and the measurements do not establish independently verified historical accuracy or superiority over Codex. Generalization to unseen scribes and archives remains unproven.

## Use and limitations

Use one cropped handwritten line per inference call. Word crops are experimental. The model can produce plausible but incorrect readings; verify output against the source image. It does not identify people or prove genealogical facts. Confidence is not calibrated.

No training images, transcriptions, genealogical notes, or private experiment manifests are included in this package. The original archive source URLs were not retained per sample. The project owner reports that the training material was not sourced from FamilySearch or MyHeritage.

## Source

The model is an adaptation of the upstream MIT-declared Bern TrOCR Kurrent checkpoint. This card records training provenance and measured limits; see the upstream [model card](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII).