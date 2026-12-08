# Model availability and distribution — v1.1.1

Model weights are separate GitHub Release assets; they are not committed to the source repository. Each ZIP contains full `model.safetensors` weights, Transformers configuration, generation settings, image processor, tokenizer files, model card, MIT notice and a per-file SHA-256 list. The G_own package also contains HAD v2 attribution. The downloader checks the archive SHA-256, safely extracts it, then verifies model weight size and SHA-256. With no ID, `download-models.bat` installs only recommended E_own to reduce disk and network use.

| Scribamentis ID | Package / upstream source | Size | Weight SHA-256 | Archive SHA-256 | Notice |
|---|---|---:|---|---|---|
| `m14-kurrent-early-e-own` | [v1.1.1 model package](https://github.com/barraka007-coder/scribamentis/releases/download/v1.1.1/scribamentis-m14-kurrent-early-e-own-v1.1.1.zip) | 1,337,313,162 bytes | `041bb186939ca4fbaeb5dbd7bbe48d30068d682b6dea37db63496d323fda82c2` | Archive SHA-256 `de272df253d8bb6d84e848abd65bd530baa85aa052a4d35eb03dbcc738d28651` | Recommended; retains upstream TrOCR MIT notice |
| `m14-kurrent-early-g-own` | [v1.1.1 model package](https://github.com/barraka007-coder/scribamentis/releases/download/v1.1.1/scribamentis-m14-kurrent-early-g-own-v1.1.1.zip) | 1,337,314,287 bytes | `acf999ea4313fbdd9b61eb4d5dad485217cb6c36a573c94e454e159a3cc58120` | Archive SHA-256 `98aed0192b0fe973d52b332649d98b786ed5bfade1b477a980b93fab4f2efd9c` | Alternative; includes TrOCR MIT notice and HAD v2 CC BY 4.0 attribution |
| `trocr-kurrent-early` | [dh-unibe/trocr-kurrent-XVI-XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII) at `c599751f3f93fc80542aa0f4082ecaff0dd952bf` | 1,335,747,112 bytes | — | Upstream download is checked against its pinned Hub metadata | Original pretrained reference; MIT declaration |

## Install

```powershell
.\download-models.bat m14-kurrent-early-e-own
# Optional alternative:
.\download-models.bat m14-kurrent-early-g-own
# Original upstream reference:
.\download-models.bat trocr-kurrent-early
```

E_own was selected using the 19-sample validation set and was evaluated on the existing 56-sample test set. G_own reached the same validation CER (16.58%) but did not receive the same final test evaluation. Read [E_own's model card](MODEL_CARD_E_own.md) and [G_own's model card](MODEL_CARD_G_own.md) for measured results and limitations. These weights do not include private images, transcriptions, genealogical notes or experiment manifests.
