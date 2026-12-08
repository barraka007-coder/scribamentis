# Model availability and distribution — v1.1 export

No model weights are bundled in this source export. The `download-models.bat MODEL_ID` command retrieves each original model from its pinned upstream revision and records/verifies the upstream file checksums. Downloaded weights stay in the separately configured model data directory.

| Scribamentis ID | Upstream source / pinned revision | Registry size | Declared upstream license | Clean-export verification |
|---|---|---:|---|---|
| `trocr-czech-base` | [RPalk/trocr_fine_tuned_htr_base](https://huggingface.co/RPalk/trocr_fine_tuned_htr_base) / `1bf83a8414afc1f05ad8c093c13b1bb4b404055b` | 1,335,747,032 bytes | Apache-2.0 | Not downloaded in this audit |
| `trocr-czech-large` | [RPalk/trocr_fine_tuned_htr_large](https://huggingface.co/RPalk/trocr_fine_tuned_htr_large) / `8e7927cb5282faf5ae694efa53f4935aa3cf4438` | 2,232,985,336 bytes | Apache-2.0 | Not downloaded in this audit |
| `trocr-kurrent-19` | [dh-unibe/trocr-kurrent](https://huggingface.co/dh-unibe/trocr-kurrent) / `2882072ac68f7aa09353a71092ebd5510f4b82cd` | 1,335,747,112 bytes | MIT | Not downloaded in this audit |
| `trocr-kurrent-early` | [dh-unibe/trocr-kurrent-XVI-XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII) / `c599751f3f93fc80542aa0f4082ecaff0dd952bf` | 1,335,747,112 bytes | MIT | Downloaded, manifest matched pinned revision, SHA-256 verified; CPU inference passed |
| `kraken-bohemica` | [Zenodo 11673242](https://zenodo.org/records/11673242) / `10.5281/zenodo.11673242` | 16,225,101 bytes | CC BY 4.0 | Official Zenodo API returned model file and license; not downloaded in this audit |
| `kraken-mccatmus` | [Zenodo 13788177](https://zenodo.org/records/13788177) / `10.5281/zenodo.13788177` | 16,173,802 bytes | CC BY 4.0 | Official Zenodo API returned model file and license; not downloaded in this audit |

For the clean-export Kurrent Early smoke test, the local weight file was 1,335,747,112 bytes with SHA-256 `DFB88D0A11FECC1FB92152A9D435E16C787BB6190C4995F277E4DFEB2976D065`. This hash identifies the locally downloaded upstream file and is not included as a public bundled asset.

The license of a pretrained model does not resolve rights to any project-adapted model or the training material used to create it. The internal derived weights `m14-kurrent-early-e-own` and `G_own` are not part of this public export. Their training images and annotations are private; no redistribution permission has been documented.

This manifest covers the six upstream entries in the current `scriba/models.py`. It does not claim that all six engines were downloaded and inference-tested in the clean export. Only `trocr-kurrent-early` received an actual download-integrity and inference smoke test in this audit.
