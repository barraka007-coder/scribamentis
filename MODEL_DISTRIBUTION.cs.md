# Dostupnost modelů a distribuce vah — v1.1.1

Modelové váhy se distribuují jako samostatné přílohy GitHub Release a nejsou součástí zdrojového Gitu. Každý ZIP obsahuje plné váhy `model.safetensors`, konfiguraci Transformers, nastavení generování, obrazový procesor, tokenizer, modelovou kartu, MIT oznámení a kontrolní součty jednotlivých souborů. Balíček G_own navíc obsahuje atribuci HAD v2. Downloader ověřuje SHA-256 archivu, bezpečně jej rozbalí a poté zkontroluje velikost i SHA-256 vah. Bez ID stáhne pouze doporučený E_own, aby omezil přenosy a spotřebu místa.

| ID Scribamentis | Balíček / původní model | Velikost | SHA-256 vah | SHA-256 archivu | Oznámení |
|---|---|---:|---|---|---|
| `m14-kurrent-early-e-own` | [Balíček v1.1.1](https://github.com/barraka007-coder/scribamentis/releases/download/v1.1.1/scribamentis-m14-kurrent-early-e-own-v1.1.1.zip) | 1 337 313 162 bajtů | `041bb186939ca4fbaeb5dbd7bbe48d30068d682b6dea37db63496d323fda82c2` | SHA-256 archivu `de272df253d8bb6d84e848abd65bd530baa85aa052a4d35eb03dbcc738d28651` | Doporučený; zachovává upstream MIT oznámení TrOCR |
| `m14-kurrent-early-g-own` | [Balíček v1.1.1](https://github.com/barraka007-coder/scribamentis/releases/download/v1.1.1/scribamentis-m14-kurrent-early-g-own-v1.1.1.zip) | 1 337 314 287 bajtů | `acf999ea4313fbdd9b61eb4d5dad485217cb6c36a573c94e454e159a3cc58120` | SHA-256 archivu `98aed0192b0fe973d52b332649d98b786ed5bfade1b477a980b93fab4f2efd9c` | Alternativa; obsahuje TrOCR MIT oznámení a atribuci HAD v2 CC BY 4.0 |
| `trocr-kurrent-early` | [dh-unibe/trocr-kurrent-XVI-XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII), revize `c599751f3f93fc80542aa0f4082ecaff0dd952bf` | 1 335 747 112 bajtů | — | Upstream downloader ověřuje připnutá metadata Hubu | Původní předtrénovaná reference; deklarovaná MIT licence |

## Stažení

```powershell
.\download-models.bat m14-kurrent-early-e-own
# Volitelná alternativa:
.\download-models.bat m14-kurrent-early-g-own
# Původní upstream reference:
.\download-models.bat trocr-kurrent-early
```

E_own byl vybrán podle 19 validačních vzorků a následně otestován na existující testovací sadě 56 vzorků. G_own dosáhl stejné validační CER (16,58 %), ale nebyl stejně vyhodnocen na závěrečném testu. Naměřené výsledky a omezení popisují [modelová karta E_own](MODEL_CARD_E_own.md) a [modelová karta G_own](MODEL_CARD_G_own.md). Balíčky neobsahují soukromé obrazy, přepisy, genealogické poznámky ani experimentální manifesty.