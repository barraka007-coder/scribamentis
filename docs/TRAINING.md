# TrOCR fine-tuning — experimental utility

The public export includes a minimal local fine-tuner derived from the verified M1 training process. It uses the existing TrOCR architecture and pretrained weights. No private genealogical data or adapted weights are distributed, and training never starts automatically.

## Scope and limits

- Trains only the final TrOCR decoder block; the encoder stays frozen and its outputs are cached.
- The current implementation is CPU-only and fixed to the verified batch size 1, seed 17 and five epochs. The experiment configuration is recorded explicitly in JSON.
- Inputs are prepared line images with literal transcriptions. The script does not segment pages or validate annotation truth.
- It accepts only explicitly eligible category A/B samples. Split by document/page, and never use test data to select a checkpoint.
- Metrics and checkpoint/resume files are written under `data_dir/m1/`, outside the source repository. The original model remains unchanged.
- M1.4 private experiment scripts/configurations and datasets are not included in this source export. E_own and G_own weights are distributed separately as release assets.

## Prepare

1. Install with Python 3.12: `install.bat`.
2. Download a compatible TrOCR model: `download-models.bat trocr-kurrent-early`.
3. Edit `config.local.toml` so `data_dir` and `model_dir` point to local storage outside the repository.
4. Prepare train/validation JSONL manifests. Each line is a JSON object with `id`, `split` (`train` or `validation`), `training_eligible` (`true`), `category` (`A` or `B`), `literal_text`, `image`, `image_sha256`, `source_page_id`, `source_sha256`, and `document_id`. `image` may be an absolute path or a source path remapped with `--path-map`. The trainer verifies image hashes, non-empty targets and train/validation leakage at page/image level.
5. Copy and edit `examples/training-spec.example.json`; replace sample paths with existing local paths. `base_model` must point to the local model directory.
6. If manifest paths differ on this machine, copy and edit `examples/training-path-map.example.json`. Keep the edited file local; do not commit private paths.

## Run and resume

Switch Scribamentis to TRAINING mode, then run: `train-trocr-decoder.bat --config C:\path\to\experiment.json --path-map C:\path\to\path-map.json`. Omit `--path-map` when not needed. The first run writes checkpoints; add `--resume` to continue the same experiment. Switch back to WORK with `work-mode.bat` after training. The shared operation lock prevents TRAINING and WORK operations from running at the same time.

Experiment outputs are stored at `data_dir/m1/experiments/<id>/`. They include resumable checkpoints, the best validation checkpoint, input/weight hashes and generated validation transcriptions.

This utility retains the original diagnostic trainer's limitations; it is not a general fine-tuning framework and does not claim improved accuracy. See the model card for the M1.4 baseline results.
