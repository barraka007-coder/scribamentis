# Quick start — Scribamentis 1.1

[Česká verze](QUICKSTART.cs.md)

## Requirements

- Windows, 64-bit Python 3.12 and Git.
- At least 6 GiB free disk space for the Python environments; allow additional space for each model you choose to download.
- A CPU is sufficient for recognition. CUDA support is hardware-dependent and not certified by the current benchmark.

## Install

Open PowerShell in a directory of your choice:

```powershell
git clone https://github.com/barraka007-coder/scribamentis.git
cd scribamentis
.\install.bat
```

No model weights are bundled. Download only a model you intend to use from its pinned upstream source: `download-models.bat trocr-kurrent-early`. See the [model distribution manifest](../MODEL_DISTRIBUTION.md) for all IDs, revisions and license declarations. Derived E_own and G_own weights from internal experiments are not included.

```powershell
.\download-models.bat trocr-kurrent-early
.\check.bat
.\scribamentis.bat status
.\scribamentis.bat list-models
```

Select a model identifier shown by `list-models`. A functioning original model is not a substitute for missing fine-tuned weights.

## Configure local data

The installer may create `config.local.toml` from `config.example.toml`. Otherwise copy the example and edit it. Set `data_dir` and `model_dir` to local folders outside the source tree. Add the directory containing your own scans to `input_roots`; do not change another user's drive letters blindly. Originals are read-only inputs. Keep the local configuration private.

## Read your first image

Start with a small image of a single handwritten line, rather than a whole table or a PDF. Replace the sample path with a file that exists in your permitted input directory.

```powershell
.\work-mode.bat
.\scribamentis.bat transcribe "C:\MyScans\line.png" --model trocr-kurrent-early --level line
```

You can select a particular installed model with `--model MODEL_ID`. Use `list-models` to obtain the exact identifier. For a single word, use `--level word`; whole-page segmentation is experimental. Convert PDF pages to images first.

The CLI returns JSON in UTF-8. Treat the transcription as a suggestion: compare it with the original, record uncertainty, and verify names, dates and places before accepting them as evidence.

## Optional Codex integration

```powershell
.\register-codex.bat
codex mcp get scribamentis --json
```

Restart Codex or open a new session. An example instruction:

> Use Scribamentis to inspect this historical line and obtain separate model transcriptions. Distinguish visible letters from contextual hypotheses. Do not treat agreement as proof.

Local inference does not require Codex. If using a hosted assistant, only submit material that you are allowed to share.

## Included scope

This public source export covers inference only. It does not include private training data or the derived E_own/G_own weights. M1.4 results describe prior internal experiments and do not imply that these adapted weights are downloadable.

## Troubleshooting

| Problem | First check |
|---|---|
| Model unavailable | Installed files, selected model ID and `list-models` |
| Image rejected | `input_roots`, file format, path |
| Slow recognition | Start with a single line; check available RAM and CPU threads |
| MCP tool missing | Registration and a newly opened Codex session |
| Implausible reading | Inspect segmentation and compare with the original |

This source export was verified with the inference core installed; no model weights are bundled.
