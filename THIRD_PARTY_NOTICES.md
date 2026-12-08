# Third-party notices — public-release draft

This file records the current release audit state. It is not a substitute for notices required by a final, approved release. No third-party model weights, training images or annotations are bundled in this documentation package.

## Recognition models

| Component | Upstream license recorded by Scribamentis | Release treatment |
|---|---|---|
| `dh-unibe/trocr-kurrent-XVI-XVII` (TrOCR Kurrent Early) | MIT on the upstream model page | Not bundled. Download separately from upstream; the license on the base model does not resolve rights to SCRIBAMENTIS-derived weights. |
| `RPalk/trocr_fine_tuned_htr_base` and `..._large` | Apache-2.0 on the upstream model cards | Not bundled. |
| `dh-unibe/trocr-kurrent` (Kurrent 19) | MIT in the current Scribamentis model registry | Not bundled. Confirm upstream revision and its license file at release time. |
| Kraken Bohemica | CC BY 4.0 in the current model registry | Not bundled. Attribution and any upstream conditions must be preserved if ever redistributed. |
| McCATMuS Kraken model | CC BY 4.0 in the current model registry | Not bundled. Attribution and any upstream conditions must be preserved if ever redistributed. |
| `m14-kurrent-early-e-own` and `G_own` | Derived weights; redistribution rights unresolved | Excluded. They were trained using private genealogical research material; no public redistribution permission has been established. |

Upstream pages: [University of Bern Kurrent XVI–XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII), [Palkovič Czech TrOCR Large](https://huggingface.co/RPalk/trocr_fine_tuned_htr_large), [Kraken source license](https://github.com/mittagessen/kraken/blob/main/LICENSE).

### Direct runtime dependencies (not vendored)

The following licenses were read from metadata in the fresh Python 3.12 environments. Dependency wheels are installed separately; their own license texts remain with those distributions. This is not a full legal review of every transitive component.

| Package | Locked version | Metadata license |
|---|---:|---|
| Pillow | 13.0.0 | MIT-CMU |
| NumPy | 2.5.5 core / 2.2.6 TrOCR / 2.0.2 Kraken | BSD-3-Clause; wheel metadata also reports bundled subcomponents under 0BSD, MIT, Zlib and CC0-1.0 |
| opencv-python-headless | 5.1.0.95 | Apache-2.0 |
| psutil | 7.2.2 | BSD-3-Clause |
| MCP | 1.30.0 | MIT |
| huggingface-hub | 0.36.2 | Apache-2.0 |
| filelock | 4.3.2 | MIT |
| PyTorch (CPU) | 2.9.1 TrOCR / 2.7.1 Kraken | BSD-3-Clause |
| Transformers | 4.57.6 | Apache-2.0 |
| Kraken | 6.0.2 | Apache-2.0 |
| torchvision (CPU) | 0.22.1 | BSD-3-Clause |
| pytest | 9.2.0 | MIT |

See the exact dependency pins in `requirements-*.lock.txt`. These declarations are based on installed package metadata; a final publication should archive the full notices/SBOM for every locked wheel.
## Runtime dependencies

Dependencies are installed from the version lock files and are not vendored in this draft package. A final source-code release needs a generated dependency inventory (including transitive packages and their licenses) for the exact release environment.

## Scribamentis source code

No project license is applied by this draft. MIT was suggested as a proposal in `GITHUB_ABOUT.md`, but the author has not approved it. Do not infer permission to use, modify or redistribute project code until an explicit license is selected and included.

## Training data

Private genealogical images and transcriptions are excluded. External training corpora require source-by-source attribution and rights review; this package does not redistribute them.
