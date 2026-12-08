# Trénování TrOCR — experimentální nástroj

Veřejný export obsahuje minimální, lokálně spustitelný fine-tuner založený na našem ověřeném M1 procesu. Používá existující TrOCR architekturu a váhy; vlastní genealogická data ani odvozené modely se nedistribuují. Trénování se nespouští automaticky.

## Rozsah a omezení

- Trénuje pouze poslední blok TrOCR decoderu; encoder zůstává zmrazený a jeho výstupy se cachují.
- Aktuální implementace je určena pro CPU a ověřené nastavení batch 1, seed 17 a pět epoch. Nastavení experimentu je výslovně uloženo v JSON.
- Vstupem jsou již připravené obrazové řádky s doslovnými přepisy. Skript neprovádí segmentaci stránky ani kontrolu správnosti anotací.
- Přijímá jen výslovně trénování způsobilé vzorky kategorií A/B. Vždy odděl trénink a validaci po dokumentu/stránce a nepoužívej testovací data pro výběr checkpointu.
- Metriky a checkpoint/resume ukládají do `data_dir/m1/` mimo zdrojový repozitář. Původní model zůstává nezměněný.
- M1.4 experimentální skripty, konfigurace, datasety a derived váhy nejsou součástí tohoto veřejného exportu.

## Příprava

1. Nainstaluj projekt v Pythonu 3.12: `install.bat`.
2. Stáhni kompatibilní TrOCR model: `download-models.bat trocr-kurrent-early`.
3. Uprav `config.local.toml`, aby `data_dir` a `model_dir` mířily do lokálního adresáře mimo repozitář.
4. Připrav JSONL soubory train/validation. Každý řádek musí být JSON objekt s poli `id`, `split` (`train` nebo `validation`), `training_eligible` (`true`), `category` (`A` nebo `B`), `literal_text`, `image`, `image_sha256`, `source_page_id`, `source_sha256` a `document_id`. `image` může být absolutní cesta nebo původní cesta přemapovaná pomocí `--path-map`. Skript ověří hash obrázku, ne-prázdné texty a únik stejné stránky/obrazu mezi splitům.
5. Zkopíruj a uprav `examples/training-spec.example.json`; nahraď ukázkové cesty existujícími lokálními cestami. `base_model` musí ukazovat na lokální složku modelu.
6. Pokud se cesty ve vašem manifestu liší od aktuálního stroje, zkopíruj `examples/training-path-map.example.json` a uprav mapování absolutních kořenů. Tento soubor je lokální konfigurace a necommituj jej s privátními cestami.

## Spuštění a obnovení

Přepni Scribamentis do režimu TRAINING a spusť: `train-trocr-decoder.bat --config C:\path\to\experiment.json --path-map C:\path\to\path-map.json`. Volbu `--path-map` vynech, pokud ji nepotřebuješ. Při prvním spuštění se vytvoří checkpoint; pro pokračování stejného běhu přidej `--resume`. Po ukončení přepni zpět do WORK (`work-mode.bat`). Společný provozní zámek brání souběžnému běhu TRAINING a WORK operací.

Výstup experimentu je v `data_dir/m1/experiments/<id>/`. Zahrnuje průběžný checkpoint, nejlepší validační checkpoint, manifest s hashi vstupů a vah a skutečně generované validační přepisy.

Tento nástroj zachovává omezení původního diagnostického traineru; nepředstavuje obecný fine-tuning framework a není tvrzením o zlepšení přesnosti. Výchozí M1.4 výsledky jsou shrnuté v model card.
