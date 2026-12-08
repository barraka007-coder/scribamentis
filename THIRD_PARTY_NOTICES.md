# Third-party notices and software bill of materials

Scribamentis first-party source code is MIT licensed; the logo is a project identity asset and is not included in that source-code grant. This inventory covers the exact locked dependency releases for the `core`, `trocr` and `kraken` Windows CPU profiles. Dependencies are fetched from their package sources during installation; binaries and wheels are not bundled in this repository. `SBOM.cdx.json` is the machine-readable CycloneDX 1.5 inventory for these lock profiles.

The entries below record package license expressions from exact-release PyPI metadata, normalized to SPDX identifiers where the release metadata is non-standard. Multi-license expressions are preserved. Some binary wheels ship additional separately licensed native components; their notices accompany the upstream wheel. Scribamentis does not redistribute those wheels.

## Locked Python dependencies

| Package | Locked version | SPDX license expression | Lock profiles | Release metadata |
|---|---:|---|---|---|
| `aiohappyeyeballs` | `2.7.1` | `PSF-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/aiohappyeyeballs/2.7.1/json) |
| `aiohttp` | `3.14.5` | `Apache-2.0 AND MIT` | kraken.lock | [PyPI release](https://pypi.org/pypi/aiohttp/3.14.5/json) |
| `aiosignal` | `1.4.0` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/aiosignal/1.4.0/json) |
| `annotated-types` | `0.8.0` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/annotated-types/0.8.0/json) |
| `anyio` | `4.16.0` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/anyio/4.16.0/json) |
| `atpublic` | `9.0.0` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/atpublic/9.0.0/json) |
| `attrs` | `26.1.0` | `MIT` | core.lock,kraken.lock | [PyPI release](https://pypi.org/pypi/attrs/26.1.0/json) |
| `cattrs` | `26.2.1` | `MIT` | kraken.lock | [PyPI release](https://pypi.org/pypi/cattrs/26.2.1/json) |
| `certifi` | `2026.11.20` | `MPL-2.0` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/certifi/2026.11.20/json) |
| `cffi` | `2.1.1` | `MIT-0` | core.lock | [PyPI release](https://pypi.org/pypi/cffi/2.1.1/json) |
| `charset-normalizer` | `3.5.3` | `MIT` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/charset-normalizer/3.5.3/json) |
| `click` | `8.2.1` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/click/8.2.1/json) |
| `click` | `8.5.1` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/click/8.5.1/json) |
| `cloudpickle` | `3.1.3` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/cloudpickle/3.1.3/json) |
| `colorama` | `0.4.6` | `BSD-3-Clause` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/colorama/0.4.6/json) |
| `coremltools` | `8.3.0` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/coremltools/8.3.0/json) |
| `cryptography` | `51.0.0` | `Apache-2.0 OR BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/cryptography/51.0.0/json) |
| `filelock` | `4.2.4` | `MIT` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/filelock/4.2.4/json) |
| `filelock` | `4.3.2` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/filelock/4.3.2/json) |
| `flufl.lock` | `10.0.0` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/flufl.lock/10.0.0/json) |
| `frozenlist` | `1.8.0` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/frozenlist/1.8.0/json) |
| `fsspec` | `2025.12.0` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/fsspec/2025.12.0/json) |
| `fsspec` | `2026.9.0` | `BSD-3-Clause` | core.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/fsspec/2026.9.0/json) |
| `h11` | `0.16.0` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/h11/0.16.0/json) |
| `htrmopo` | `0.6` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/htrmopo/0.6/json) |
| `httpcore` | `1.0.9` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/httpcore/1.0.9/json) |
| `httpx` | `0.29.0` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/httpx/0.29.0/json) |
| `httpx-sse` | `0.4.3` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/httpx-sse/0.4.3/json) |
| `huggingface_hub` | `0.36.2` | `Apache-2.0` | core.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/huggingface-hub/0.36.2/json) |
| `idna` | `3.20` | `BSD-3-Clause` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/idna/3.20/json) |
| `ImageIO` | `2.38.2` | `BSD-2-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/imageio/2.38.2/json) |
| `iniconfig` | `2.3.1` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/iniconfig/2.3.1/json) |
| `iso639-lang` | `2.6.3` | `MIT` | kraken.lock | [PyPI release](https://pypi.org/pypi/iso639-lang/2.6.3/json) |
| `Jinja2` | `3.1.6` | `BSD-3-Clause` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/jinja2/3.1.6/json) |
| `joblib` | `1.6.0` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/joblib/1.6.0/json) |
| `jsonschema` | `4.26.0` | `MIT` | core.lock,kraken.lock | [PyPI release](https://pypi.org/pypi/jsonschema/4.26.0/json) |
| `jsonschema-specifications` | `2025.9.1` | `MIT` | core.lock,kraken.lock | [PyPI release](https://pypi.org/pypi/jsonschema-specifications/2025.9.1/json) |
| `kraken` | `6.0.2` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/kraken/6.0.2/json) |
| `lazy-loader` | `0.6` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/lazy-loader/0.6/json) |
| `lightning` | `2.4.0` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/lightning/2.4.0/json) |
| `lightning-utilities` | `0.15.3` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/lightning-utilities/0.15.3/json) |
| `lxml` | `6.2.1` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/lxml/6.2.1/json) |
| `Markdown` | `3.11.4` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/markdown/3.11.4/json) |
| `markdown-it-py` | `4.3.0` | `MIT` | kraken.lock | [PyPI release](https://pypi.org/pypi/markdown-it-py/4.3.0/json) |
| `MarkupSafe` | `3.0.3` | `BSD-3-Clause` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/markupsafe/3.0.3/json) |
| `mcp` | `1.30.0` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/mcp/1.30.0/json) |
| `mdurl` | `0.1.2` | `MIT` | kraken.lock | [PyPI release](https://pypi.org/pypi/mdurl/0.1.2/json) |
| `mpmath` | `1.3.0` | `BSD-3-Clause` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/mpmath/1.3.0/json) |
| `multidict` | `7.2.1` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/multidict/7.2.1/json) |
| `networkx` | `3.7` | `BSD-3-Clause` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/networkx/3.7/json) |
| `numpy` | `2.0.2` | `BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/numpy/2.0.2/json) |
| `numpy` | `2.2.6` | `BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0` | trocr.lock | [PyPI release](https://pypi.org/pypi/numpy/2.2.6/json) |
| `numpy` | `2.5.5` | `BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0` | core.lock | [PyPI release](https://pypi.org/pypi/numpy/2.5.5/json) |
| `opencv-python-headless` | `5.1.0.95` | `Apache-2.0` | core.lock | [PyPI release](https://pypi.org/pypi/opencv-python-headless/5.1.0.95/json) |
| `packaging` | `24.2` | `Apache-2.0 OR BSD-2-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/packaging/24.2/json) |
| `packaging` | `26.4` | `Apache-2.0 OR BSD-2-Clause` | core.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/packaging/26.4/json) |
| `pillow` | `13.0.0` | `MIT-CMU` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/pillow/13.0.0/json) |
| `platformdirs` | `4.14.9` | `MIT` | kraken.lock | [PyPI release](https://pypi.org/pypi/platformdirs/4.14.9/json) |
| `pluggy` | `1.7.0` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/pluggy/1.7.0/json) |
| `propcache` | `0.5.4` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/propcache/0.5.4/json) |
| `protobuf` | `7.36.2` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/protobuf/7.36.2/json) |
| `psutil` | `7.2.2` | `BSD-3-Clause` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/psutil/7.2.2/json) |
| `pyaml` | `26.7.0` | `WTFPL` | kraken.lock | [PyPI release](https://pypi.org/pypi/pyaml/26.7.0/json) |
| `pyarrow` | `26.0.1` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/pyarrow/26.0.1/json) |
| `pycparser` | `3.12` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/pycparser/3.12/json) |
| `pydantic` | `2.14.4` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/pydantic/2.14.4/json) |
| `pydantic-settings` | `2.16.4` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/pydantic-settings/2.16.4/json) |
| `pydantic_core` | `2.50.5` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/pydantic-core/2.50.5/json) |
| `Pygments` | `2.21.0` | `BSD-2-Clause` | core.lock,kraken.lock | [PyPI release](https://pypi.org/pypi/pygments/2.21.0/json) |
| `PyJWT` | `2.15.1` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/pyjwt/2.15.1/json) |
| `pytest` | `9.2.0` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/pytest/9.2.0/json) |
| `python-bidi` | `0.6.12` | `LGPL-3.0-only` | kraken.lock | [PyPI release](https://pypi.org/pypi/python-bidi/0.6.12/json) |
| `python-dateutil` | `4.0.0` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/python-dateutil/4.0.0/json) |
| `python-dotenv` | `1.2.4` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/python-dotenv/1.2.4/json) |
| `python-multipart` | `0.0.34` | `Apache-2.0` | core.lock | [PyPI release](https://pypi.org/pypi/python-multipart/0.0.34/json) |
| `pytorch-lightning` | `2.6.6` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/pytorch-lightning/2.6.6/json) |
| `pywin32` | `312` | `PSF-2.0` | core.lock | [PyPI release](https://pypi.org/pypi/pywin32/312/json) |
| `PyYAML` | `6.0.4` | `MIT` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/pyyaml/6.0.4/json) |
| `referencing` | `0.37.0` | `MIT` | core.lock,kraken.lock | [PyPI release](https://pypi.org/pypi/referencing/0.37.0/json) |
| `regex` | `2026.12.2` | `Apache-2.0 AND CNRI-Python` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/regex/2026.12.2/json) |
| `requests` | `2.34.2` | `Apache-2.0` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/requests/2.34.2/json) |
| `rich` | `15.0.0` | `MIT` | kraken.lock | [PyPI release](https://pypi.org/pypi/rich/15.0.0/json) |
| `rpds-py` | `2026.9.1` | `MIT` | core.lock,kraken.lock | [PyPI release](https://pypi.org/pypi/rpds-py/2026.9.1/json) |
| `safetensors` | `0.8.0` | `Apache-2.0` | trocr.lock | [PyPI release](https://pypi.org/pypi/safetensors/0.8.0/json) |
| `scikit-image` | `0.24.0` | `BSD-3-Clause AND BSD-2-Clause AND MIT AND LGPL-2.1-or-later AND CC0-1.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/scikit-image/0.24.0/json) |
| `scikit-learn` | `1.5.2` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/scikit-learn/1.5.2/json) |
| `scipy` | `1.13.1` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/scipy/1.13.1/json) |
| `setuptools` | `78.1.0` | `MIT` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/setuptools/78.1.0/json) |
| `shapely` | `2.0.7` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/shapely/2.0.7/json) |
| `Sickle` | `0.7.0` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/sickle/0.7.0/json) |
| `sse-starlette` | `3.7.1` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/sse-starlette/3.7.1/json) |
| `starlette` | `1.10.0` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/starlette/1.10.0/json) |
| `sympy` | `1.14.0` | `BSD-3-Clause` | kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/sympy/1.14.0/json) |
| `threadpoolctl` | `3.5.0` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/threadpoolctl/3.5.0/json) |
| `tifffile` | `2026.4.11` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/tifffile/2026.4.11/json) |
| `tokenizers` | `0.22.2` | `Apache-2.0` | trocr.lock | [PyPI release](https://pypi.org/pypi/tokenizers/0.22.2/json) |
| `torch` | `2.7.1+cpu` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/torch/2.7.1/json) |
| `torch` | `2.9.1+cpu` | `BSD-3-Clause` | trocr.lock | [PyPI release](https://pypi.org/pypi/torch/2.9.1/json) |
| `torchmetrics` | `1.9.0` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/torchmetrics/1.9.0/json) |
| `torchvision` | `0.22.1+cpu` | `BSD-3-Clause` | kraken.lock | [PyPI release](https://pypi.org/pypi/torchvision/0.22.1/json) |
| `tqdm` | `4.70.1` | `MPL-2.0 AND MIT` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/tqdm/4.70.1/json) |
| `transformers` | `4.57.6` | `Apache-2.0` | trocr.lock | [PyPI release](https://pypi.org/pypi/transformers/4.57.6/json) |
| `typing-inspection` | `0.4.5` | `MIT` | core.lock | [PyPI release](https://pypi.org/pypi/typing-inspection/0.4.5/json) |
| `typing_extensions` | `4.16.0` | `PSF-2.0` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/typing-extensions/4.16.0/json) |
| `tzdata` | `2026.6` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/tzdata/2026.6/json) |
| `urllib3` | `2.8.0` | `MIT` | core.lock,kraken.lock,trocr.lock | [PyPI release](https://pypi.org/pypi/urllib3/2.8.0/json) |
| `uvicorn` | `0.55.0` | `BSD-3-Clause` | core.lock | [PyPI release](https://pypi.org/pypi/uvicorn/0.55.0/json) |
| `yarl` | `1.25.1` | `Apache-2.0` | kraken.lock | [PyPI release](https://pypi.org/pypi/yarl/1.25.1/json) |

## Recognition models and data sources

Six upstream models remain available through the runtime downloader from their pinned sources. Scribamentis v1.1.1 also distributes E_own and G_own as separate model packages in GitHub Release assets; packages are not committed to this source repository.

| Model or source | Declared notice/license | Distribution note |
|---|---|---|
| [`RPalk/trocr_fine_tuned_htr_base`](https://huggingface.co/RPalk/trocr_fine_tuned_htr_base) | Apache-2.0 (model card) | Upstream download |
| [`RPalk/trocr_fine_tuned_htr_large`](https://huggingface.co/RPalk/trocr_fine_tuned_htr_large) | Apache-2.0 (model card) | Upstream download |
| [`dh-unibe/trocr-kurrent`](https://huggingface.co/dh-unibe/trocr-kurrent) | MIT | Upstream download |
| [`dh-unibe/trocr-kurrent-XVI-XVII`](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII) | MIT | Base checkpoint for E_own and G_own; original remains downloadable |
| `m14-kurrent-early-e-own` | Includes upstream TrOCR MIT notice in package | Distributed as a v1.1.1 release asset; no training data is included |
| `m14-kurrent-early-g-own` | Includes upstream TrOCR MIT notice and HAD v2 attribution | Distributed as a v1.1.1 release asset; no training data is included |
| [HAD v2](https://zenodo.org/records/15737665) | CC BY 4.0; Jan Kohút | 155-line subset used in G_own. Attribution and license link are included in its package and model card. |
| [Kraken Bohemica (Zenodo 11673242)](https://zenodo.org/records/11673242) | CC BY 4.0 | Upstream download |
| [McCATMuS Kraken model (Zenodo 13788177)](https://zenodo.org/records/13788177) | CC BY 4.0 | Upstream download |

Private genealogical images, transcriptions, notes and experiment manifests are not distributed. Model source and result descriptions are in `MODEL_CARD_E_own.md`, `MODEL_CARD_G_own.md` and `MODEL_DISTRIBUTION.md`.
## Image asset

The `assets/scribamentis-logo.png` image was supplied by the project maintainer for this release. It is included to identify the project; the MIT source-code grant does not grant separate rights to reuse the logo.

## First-party source

Copyright (c) 2026 Scribamentis contributors. Source-code terms are in [`LICENSE`](LICENSE). Model weights, datasets and the logo have separate terms described above.
