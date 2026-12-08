# Scribamentis 1.1 — uživatelský návod

[English](QUICKSTART.md)

## 1. Požadavky

Windows, 64bitový Python 3.12, Git a alespoň 6 GiB volného místa pro Python prostředí; další prostor podle zvoleného modelu. Pro rozpoznávání stačí CPU. GPU není nutná; režim CUDA závisí na konkrétním hardwaru a není ověřen výsledky M1.4.

## 2. Instalace

V PowerShellu otevři složku, kam chceš projekt nainstalovat:

```powershell
git clone https://github.com/barraka007-coder/scribamentis.git
cd scribamentis
.\install.bat
```

Modelové váhy se distribuují samostatně od zdrojového repozitáře. Doporučený model je E_own, G_own je alternativa a původní Kurrent Early zůstává dostupný jako reference. Přehled ID, kontrolních součtů a atribuce je v [manifestu modelů](../MODEL_DISTRIBUTION.cs.md).

```powershell
.\download-models.bat m14-kurrent-early-e-own
.\check.bat
.\scribamentis.bat status
.\scribamentis.bat list-models
```

## 3. Nastavení dat

Pokud instalátor nevytvořil `config.local.toml`, zkopíruj `config.example.toml` pod tímto názvem. V konfiguraci nastav vlastní umístění `data_dir`, `model_dir` a povolené vstupní složky `input_roots`. Data a váhy patří mimo zdrojový repozitář. Původní snímky používej pouze jako vstupy pro čtení.

## 4. První přepis

Vyber obrázek jednoho řádku historického rukopisu. Nahraď ukázkovou cestu vlastním souborem z povolené složky.

```powershell
.\work-mode.bat
.\scribamentis.bat transcribe "C:\MojeMatriky\radek.png" --model trocr-kurrent-early --level line
```

Konkrétní model lze vybrat pomocí `--model ID_MODELU`; přesný identifikátor zjistíš z `list-models`. Pro izolované slovo použij `--level word`. Segmentace celé stránky je experimentální. PDF nejprve převeď na obrazové soubory.

Výstup je JSON v UTF-8. Přepis vždy porovnej s originálem. Jména, data, čísla domů a místa vyžadují zvláštní pozornost. Strojový odhad není potvrzený historický údaj.

## 5. Volitelné propojení s Codexem

```powershell
.\register-codex.bat
codex mcp get scribamentis --json
```

Otevři novou relaci Codexu nebo klienta restartuj. Zkus například:

> Použij Scribamentis, prohlédni originální výřez a ukaž oddělené přepisy dostupných modelů. Rozliš skutečně čitelné znaky od kontextových hypotéz.

Codex není podmínkou lokálního rozpoznávání. Při použití cloudového asistenta posílej jen dokumenty, které smíš sdílet.

## 6. Rozsah balíčku

Zdrojový export neobsahuje soukromé trénovací obrazy ani přepisy. E_own a G_own jsou dostupné jako samostatné release balíčky s model cards a kontrolními součty. Výsledky a jejich omezení popisují samostatné karty [E_own](../MODEL_CARD_E_own.md) a [G_own](../MODEL_CARD_G_own.md).

## 7. Nejčastější problémy

| Problém | Co zkontrolovat |
|---|---|
| Model nelze načíst | Nainstalované soubory, ID modelu a seznam modelů |
| Vstupní obraz odmítnut | Povolené složky `input_roots`, formát a cesta |
| Pomalé rozpoznávání | Velikost výřezu, RAM, počet CPU vláken |
| MCP není v Codexu vidět | Registrace a nová relace |
| Přepis nedává smysl | Segmentace, originální obraz, alternativní model |

Tento zdrojový export byl ověřen s nainstalovaným inference jádrem; neobsahuje váhy modelů.
