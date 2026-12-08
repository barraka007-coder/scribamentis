# Scribamentis

![Scribamentis logo](assets/scribamentis-logo.png)


**Dáváme historickému rukopisu druhý život.**

Rozpoznávání historických rukopisů pro genealogii a archivní výzkum.

[English](README.md) · [Návod](docs/QUICKSTART.cs.md) · [Trénování](docs/TRAINING.cs.md) · [Modelové karty](MODEL_CARD_E_own.md) · [Dostupnost modelů](MODEL_DISTRIBUTION.cs.md) · [Plán vývoje](docs/ROADMAP_PUBLIC.md)

> **v1.1.1 — experimentální výzkumný software.** Pomocník při čtení, nikoliv autorita potvrzující správnost historických záznamů.

## Proč Scribamentis?

Jediné špatně přečtené písmeno může v matrice změnit identitu hledané osoby. Automatické rozpoznávání rukopisu (HTR) může při bádání pomoci, ale strojový přepis sám o sobě není důkaz.

Scribamentis je lokálně provozovaný nástroj pro zkoumání historických rukopisů, především českých, německých a latinských dokumentů ze střední Evropy. Spojuje přípravu obrazových podkladů, existující neuronové modely a evidenci badatelské práce. Veřejný zdrojový export obsahuje experimentální CPU nástroj pro dotrénování TrOCR; soukromá trénovací data neobsahuje. Váhy E_own a G_own lze stáhnout samostatně z GitHub Release.

Cílem není nahradit badatele, ale nabídnout mu další způsob, jak přečíst obtížný zápis.

## Co umí

- Lokální rozpoznávání rukopisu na výřezech řádků a slov.
- Ořez, úpravy obrazu a segmentaci bez přepisování originálu.
- Oddělenou evidenci strojových přepisů, hypotéz a ověřených čtení.
- Obsahuje experimentální nástroj pro dotrénování TrOCR; soukromá trénovací data zůstávají neveřejná, dotrénované váhy E_own a G_own jsou dostupné jako samostatné release balíčky.
- Příkazovou řádku (CLI) a volitelnou integraci s Codexem prostřednictvím MCP.
- Lokální rozpoznávání bez placeného externího API. Volitelný AI asistent může data zpracovávat samostatně podle podmínek své služby.

## První výsledky

Vybraný model M1.4 byl porovnán s původním TrOCR na stávající testovací sadě 56 genealogických vzorků.

| Metrika | Původní model | Dotrénovaný model |
|---|---:|---:|
| Chybovost znaků (CER) | 38,56 % | 31,17 % |
| Chybovost slov (WER) | 106,19 % | 80,41 % |
| Úplně správné přepisy | 5/56 | 15/56 |

Relativní snížení znakové chybovosti činí 19,2 %. Vybraná varianta se učila pouze ze 144 vlastních archivních vzorků. Testovací reference jsou pracovní přepisy, nikoliv nezávisle certifikovaný ground truth; test byl použit již v minulosti. Jde o předběžné interní měření, nikoliv obecnou garanci přesnosti ani důkaz překonání Codexu.

## Instalace a použití

Současná implementace je určena především pro Windows a 64bitový Python 3.12. Provoz na CPU byl ověřen. Grafické rozhraní zatím není součástí vydání.

Doporučený model E_own stáhneš příkazem `download-models.bat m14-kurrent-early-e-own`; alternativní G_own příkazem `download-models.bat m14-kurrent-early-g-own`. Původní předtrénovaný Kurrent Early zůstává dostupný přes `download-models.bat trocr-kurrent-early`. Stažené balíčky se ověřují pomocí SHA-256. Podrobný postup najdeš v [uživatelském návodu](docs/QUICKSTART.cs.md) a [manifestu modelů](MODEL_DISTRIBUTION.cs.md).

## Kam projekt směřuje

Další etapy zahrnují větší trénovací datasety, nezávislé ověřování, oddělování překrývajících se tahů písmen a učení z přepisů potvrzených člověkem během běžného bádání. Automatické průběžné učení není v této verzi prezentováno jako hotová funkce.

## Poděkování a licence

Scribamentis staví na existujících technologiích [TrOCR/Transformers](https://huggingface.co/docs/transformers/model_doc/trocr), [PyTorch](https://pytorch.org/), [Kraken](https://github.com/mittagessen/kraken) a [modelu kurentu Univerzity v Bernu](https://huggingface.co/dh-unibe/trocr-kurrent-XVI-XVII).

Zdrojový kód projektu je licencován pod MIT; viz `LICENSE`. Modelové váhy, trénovací data a logo mají samostatné podmínky; viz `THIRD_PARTY_NOTICES.md` a `SBOM.cdx.json`. Soukromé genealogické obrazy a přepisy nejsou zveřejněny. Dotrénované váhy E_own a G_own jsou distribuovány odděleně; viz [modelové karty](MODEL_CARD_E_own.md) a [manifest](MODEL_DISTRIBUTION.cs.md).

Technické připomínky a hlášení chyb jsou vítány. Do veřejných hlášení nevkládej soukromé dokumenty ani osobní údaje.
