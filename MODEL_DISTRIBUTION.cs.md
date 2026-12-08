# Dostupnost modelů a distribuce vah — v1.1

Tento zdrojový export neobsahuje váhy. Příkaz `download-models.bat ID_MODELU` stahuje původní model z připnuté upstream revize a ověřuje soubory podle kontrolních součtů vrácených zdrojem. Stažené váhy zůstávají v samostatném datovém adresáři.

| ID Scribamentis | Upstream zdroj / připnutá revize | Velikost z registru | Deklarovaná licence upstreamu | Ověření v čistém exportu |
|---|---|---:|---|---|
| `trocr-czech-base` | [RPalk/trocr_fine_tuned_htr_base](https://huggingface.co/RPalk/trocr_fine_tuned_htr_base) / `1bf83a8414afc1f05ad8c093c13b1bb4b404055b` | 1 335 747 032 bajtů | Apache-2.0 | V tomto auditu nestahováno |
| `trocr-czech-large` | [RPalk/trocr_fine_tuned_htr_large](https://huggingface.co/RPalk/trocr_fine_tuned_htr_large) / `8e7927cb5282faf5ae694efa53f4935aa3cf4438` | 2 232 985 336 bajtů | Apache-2.0 | V tomto auditu nestahováno |
| `trocr-kurrent-19` | [dh-unibe/trocr-kurrent](https://huggingface.co/dh-unibe/trocr-kurrent) / `2882072ac68f7aa09353a71092ebd5510f4b82cd` | 1 335 747 112 bajtů | MIT | V tomto auditu nestahováno |
| `trocr-kurrent-early` | [dh-unibe/trocr-kurrent-XVI-XVII](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII) / `c599751f3f93fc80542aa0f4082ecaff0dd952bf` | 1 335 747 112 bajtů | MIT | Staženo; manifest odpovídá připnuté revizi, SHA-256 ověřeno, CPU inference prošla |
| `kraken-bohemica` | [Zenodo 11673242](https://zenodo.org/records/11673242) / `10.5281/zenodo.11673242` | 16 225 101 bajtů | CC BY 4.0 | Oficiální Zenodo API vrátilo soubor a licenci; v tomto auditu nestahováno |
| `kraken-mccatmus` | [Zenodo 13788177](https://zenodo.org/records/13788177) / `10.5281/zenodo.13788177` | 16 173 802 bajtů | CC BY 4.0 | Oficiální Zenodo API vrátilo soubor a licenci; v tomto auditu nestahováno |

Lokálně obnovený Kurrent Early měl 1 335 747 112 bajtů a SHA-256 `DFB88D0A11FECC1FB92152A9D435E16C787BB6190C4995F277E4DFEB2976D065`. Kontrolní součet identifikuje zde ověřený upstream soubor; váha není součástí veřejného exportu.

Licence předtrénovaného modelu sama o sobě neřeší práva k odvozenému modelu ani k trénovacím datům. Interní odvozené váhy `m14-kurrent-early-e-own` a `G_own` jsou z veřejného exportu vyloučeny; trénovací výřezy a anotace jsou soukromé a oprávnění k redistribuci není doloženo.

Tento manifest odpovídá šesti upstream položkám ve zdrojovém `scriba/models.py`. Neznamená, že všech šest modelů bylo staženo a inference-otestováno v čistém exportu. Skutečné stažení, kontrola integrity a smoke inference proběhly pouze pro `trocr-kurrent-early`.
