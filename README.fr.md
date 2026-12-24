# ykw1-re-data-map

[![Tests](https://github.com/Falioro/ykw1-re-data-map/actions/workflows/test.yml/badge.svg)](https://github.com/Falioro/ykw1-re-data-map/actions/workflows/test.yml)
[![Release v1.4](https://img.shields.io/badge/release-v1.4-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/code-MIT-green.svg)](LICENSE)
[![Docs: CC BY-NC-SA 4.0](https://img.shields.io/badge/docs%20%26%20data-CC%20BY--NC--SA%204.0-lightgrey.svg)](LICENSE-docs.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B%20(stdlib%20only)-blue.svg)](https://www.python.org/)

[Français](README.fr.md) | [English](README.md) | [Changelog](CHANGELOG.md) | [Licence](LICENSE)

> **Écosystème Yo-kai Watch 3DS RE :** **[YKW1 Data Map](https://github.com/Falioro/ykw1-re-data-map)** · [YKW2 Spectres Psychiques Data Map](https://github.com/Falioro/ykw2-re-data-map) · [YKW3 Data Map](https://github.com/Falioro/ykw3-re-data-map)

Cartographie technique de **Yo-kai Watch 1** (Nintendo 3DS, version
européenne) : conteneurs NCSD/NCCH/ExeFS/RomFS, archives `ARC0`, tables
`.cfg.bin` T2b, scripts `.xq`, PRNG, sauvegarde, formules de combat et adresses
mémoire vive/`.code` vérifiées — accompagnée d'outils Python autonomes
(bibliothèque standard uniquement) pour re-vérifier chaque mesure soi-même.

**Discipline de preuve :** chaque affirmation cite son **offset fichier** ou son
**adresse mémoire**. Ce qui n'est pas encore prouvé porte la balise
`[à confirmer]`. Aucun fichier du jeu, binaire `.code`, sauvegarde ou clé n'est
présent dans ce dépôt (voir [LEGAL.md](LEGAL.md)).

## Cible mesurée

| Champ | Valeur |
|---|---|
| Jeu | Yo-kai Watch (Level-5, 2013) — **Europe** |
| Support | `.3ds` (CCI/NCSD), `1,24 Go`, **non chiffrée** |
| Product Code | `CTR-P-AYWP` |
| Title ID | `0004000000167800` |
| Émulateur | Azahar 2126.2, stub GDB intégré (`-g 24689`) |
| Débogueur | `arm-none-eabi-gdb` 14.2 |

## Carte des systèmes

| # | Page | Système | Statut |
|---|---|---|---|
| 00 | [Conteneur](docs/00-conteneur.md) | NCSD / NCCH / ExeFS | ✅ |
| 01 | [RomFS & ARC0](docs/01-romfs-arc0.md) | IVFC, archive `yw1_a.fa`, L5CC | ✅ |
| 02 | [CfgBin](docs/02-cfgbin.md) | format des `.cfg.bin` | ✅ |
| 03 | [Tables](docs/03-tables.md) | capsule, paramètres, révisions de `chara_base`, rencontres | ✅ |
| 04 | [Mémoire vive](docs/04-ram.md) | carnet d'adresses FCRAM et racines fixes `0x005C7xxx` | ✅ |
| 05 | [Sauvegarde](docs/05-save.md) | `game1.yw` + `head.yw` : argent, inventaire, équipe | ✅ |
| 06 | [Aléa](docs/06-rng.md) | LCG, Xorshift128, Bingo-kai et recrutement | ✅ |
| 07 | [Table d'amitié](docs/07-friend-rate.md) | les neuf classes et les hashes du pool | ✅ |
| 08 | [Médallium](docs/08-medallium.md) | numérotation, mise en page, bits de sauvegarde | ✅ |
| 09 | [Sceau légendaire](docs/09-legende.md) | les cinq sceaux et leurs listes | ✅ |
| 10 | [Scripts `.xq`](docs/10-xq.md) | format `XQ32`/`XSEQ`, sections L5CC et bytecode | ✅ |
| 11 | [Combat & IA](docs/11-combat.md) | tables de combat, compétences, envoûtements, formules dégâts/précision/critique/soin | ✅ |
| 12 | [Stats & Yo-kai](docs/12-stats-et-yokai.md) | stats cachées (IV), formule cubique des stats (`1..99`), attitudes et évolutions | ✅ |
| 13 | [Météo & Heure](docs/13-meteo-et-heure.md) | horloge interne (`0x005C7A30`), périodes jour/nuit, météo et Terreur | ✅ |
| 14 | [Insectes & Pêche](docs/14-insectes-et-peche.md) | `watchmap_common`, `ITEM_CREATURE`, roue de capture et variantes Rare ★ | ✅ |
| 15 | [Quotidien & Auberge](docs/15-quotidien-et-auberge.md) | reset `06:00` (`0x0098`), anti-triche RTC (`head.yw`), Manoir & Pandanoko | ✅ |
| 16 | [Objets, Fusions & Boutiques](docs/16-objets-fusions-boutiques.md) | `item_config_0.05d` (`381` objets, `60` équipements), `combine_config` (`44` fusions), `30` boutiques | ✅ |
| 17 | [Quêtes, Monde & Codes](docs/17-quetes-monde-et-codes.md) | `quest_config_0.02` (`142` quêtes), `52` Yo-kai recherchés, `common_enc_0.02m`, mots de passe & QR | ✅ |
| 18 | [Méthodologie RE](docs/18-methodologie-re.md) | procédure complète : `lzss`/`arc0`/`cfgbin`/`xq`, Ghidra, Rizin, REA, Azahar + GDB | ✅ |
| 19 | [Catalogue Yo-kai & Boss](docs/19-catalogue-yokai.md) | liste exhaustive des `398` entrées (`5` légendaires, `59` rares, `213` normaux, `121` boss) avec offsets et hashes | ✅ |
| 20 | [Catalogue des objets](docs/20-catalogue-objets.md) | liste exhaustive des `381` objets (`60` équipements, `132` consommables, `129` objets clés, `60` créatures) avec offsets, prix et stats | ✅ |
| 21 | [Catalogue des boutiques](docs/21-catalogue-boutiques.md) | les `30` boutiques (`shop_shp*.cfg.bin`, `241` articles) avec prix et conditions | ✅ |
| 99 | [Impasses](docs/99-impasses.md) | hypothèses réfutées | — |

✅ prouvé · 🟡 partiel · ❌ inconnu

## Outils (`tools/` — stdlib Python uniquement)

| Script | Rôle |
|---|---|
| `tools/cfgbin.py` | Bibliothèque `.cfg.bin` (en-tête, parcours des nœuds, `nombre × pas`, pied T2b) — sans CLI |
| `tools/lzss.py` | Décompresser le `.code` d'ExeFS (LZSS inverse vérifié contre un dump RAM : **0 octet d'écart sur 3 934 184**) |
| `tools/arc0_extract.py` | Lister, chercher (`--grep`) et extraire un fichier nommé de l'archive `yw1_a.fa` |
| `tools/capsule.py` | Inspecter les listes de lots du Bingo-kai et leurs poids |
| `tools/crank_predict.py` | Prédire les prochains tirages du Bingo-kai (17 pièces) depuis `game1.yw` (section `0x0E`, Xorshift128) ou un état manuel |
| `tools/friend_rate.py` | Lister les neuf classes de recrutement de `chara_param` |
| `tools/yw_save.py` | Déchiffrer ou re-chiffrer `game1.yw` / `head.yw` |
| `tools/yw_sections.py` | Parcourir l'arbre des sections TLV d'une sauvegarde déchiffrée |
| `tools/items.py` | Lire l'inventaire depuis un `game1.yw` chiffré |
| `tools/medallium.py` | Activer des entrées du Médallium dans une sauvegarde |
| `tools/live_session.py` | Lire la FCRAM par le stub GDB d'Azahar (`-g 24689`), en refusant les adresses non mappées |
| `tools/xq.py` | Décompresser et désassembler un script `.xq` (`XQ32` / `XSEQ`) |
| `tools/validate.py` | Valider en lecture seule les tables extraites contre [`data/tables.json`](data/tables.json) |

Les données sont dans `data/` : [`data/addresses.yml`](data/addresses.yml)
(carnet d'adresses RAM éditable à la main) et [`data/tables.json`](data/tables.json)
(description des tables et invariants).

## Miroir CLI Rust (`rust/` — `ykw1`)

Un miroir autonome en Rust pur de tous les outils Python est disponible dans
[`rust/`](rust/), sans dépendance Python à l'exécution (incluant un client TCP
GDB RSP natif pour `live-session`) et vérifié par tests différentiels Rust vs
Python (`cargo test`). `tools/` reste intact.

| Outil Python | Sous-commande Rust |
|---|---|
| `tools/cfgbin.py` | `ykw1 cfgbin <file>` |
| `tools/lzss.py` | `ykw1 lzss <rom> [-o <file>]` |
| `tools/arc0_extract.py` | `ykw1 arc0 --archive <fa> [--list \| --name <path>]` |
| `tools/capsule.py` | `ykw1 capsule <capsule_config.cfg.bin>` |
| `tools/crank_predict.py` | `ykw1 crank-predict --capsule <file> (--save \| --state)` |
| `tools/friend_rate.py` | `ykw1 friend-rate <chara_param_0.01.cfg.bin>` |
| `tools/yw_save.py` | `ykw1 save {decrypt\|encrypt} <src> <dst> [--seed <n>]` |
| `tools/yw_sections.py` | `ykw1 sections <decrypted_save>` |
| `tools/items.py` | `ykw1 items <save.yw>` |
| `tools/medallium.py` | `ykw1 medallium <save.yw> <medal>...` |
| `tools/live_session.py` | `ykw1 live-session --rom <3ds> [--read <addr>] [--rsp]` |
| `tools/xq.py` | `ykw1 xq <script.xq> [--common <file>]` |
| `tools/validate.py` | `ykw1 validate [--dir <dir>] [--spec <json>] [--quiet]` |

```powershell
cd rust
cargo build --release
cargo test            # tests unitaires + parité différentielle Rust vs Python
cargo clippy --all-targets -- -D warnings
```

## Démarrage rapide

```powershell
# 1. Tests unitaires autonomes (aucune ROM requise, 173 tests / 21 ignorés)
python -W error::ResourceWarning -m unittest discover -s tests -v

# 2. Validation des tables extraites de votre propre dump
python tools/validate.py --dir C:\chemin\vers\fichiers_extraits

# 3. Tests complets avec artefacts locaux (hors dépôt)
$env:YKW_DATA = "C:\chemin\vers\extraits"
$env:YKW_CODE = "C:\chemin\vers\code.bin"
$env:YKW_ROM  = "C:\chemin\vers\jeu.3ds"
$env:YKW_SAVE = "C:\chemin\vers\game1_body.bin"
python -W error::ResourceWarning -m unittest discover -s tests -v
```

## FAQ pratique

- **Peut-on prédire l'aléatoire du Bingo-kai (Crank-a-kai) depuis `game1.yw` ?**
  Oui, c'est **100 % déterministe** et validé en direct sur Azahar : chaque pièce possède son propre état Xorshift128 de `16` octets dans la section `0x0E` de `game1.yw` (`0x8470..0x8670`, voir [docs/06](docs/06-rng.md)) :
  ```bash
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --all --count 5
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --names-dir <dossier_extrait> --find "Damona"
  ```
- **Peut-on aussi prédire le recrutement ou les combats depuis `game1.yw` ?**
  Non : les tirages de combat et de recrutement (`IsDesireFriend`, canal 1 Xorshift128 à `0x006297CC`) vivent uniquement en RAM et sont amorcés depuis l'horloge système au démarrage (voir [docs/06](docs/06-rng.md) et [docs/07](docs/07-friend-rate.md)).
- **Où trouver l'offset ou le hash d'un Yo-kai, d'un objet ou d'une boutique ?**
  Dans les catalogues complets : [19 — Catalogue Yo-kai & Boss](docs/19-catalogue-yokai.md) (`398` entrées), [20 — Catalogue des objets](docs/20-catalogue-objets.md) (`381` objets) et [21 — Catalogue des boutiques](docs/21-catalogue-boutiques.md) (`30` boutiques).
- **Comment vérifier une autre région (US / JP) ou reproduire cette démarche ?**
  Extrayez les fichiers avec `tools/arc0_extract.py` puis lancez `tools/validate.py` pour voir les écarts de compteurs ou de tailles. La procédure complète ([Azahar](https://github.com/azahar-emu/azahar), [Ghidra](https://github.com/NationalSecurityAgency/ghidra), [Rizin](https://github.com/rizinorg/rizin), [REA](https://github.com/morluto/rea), [CfgBinEditor](https://github.com/onepiecefreak3/CfgBinEditor)) est dans [docs/18-methodologie-re.md](docs/18-methodologie-re.md).
- **Pourquoi aucune ROM ni aucun `.cfg.bin` n'est fourni ?**
  Par sécurité et légalité ([LEGAL.md](LEGAL.md)). Tous les tests unitaires fonctionnent hors ligne grâce à des images binaires synthétiques en mémoire.

## Licence

- `docs/` et `data/`: [CC BY-NC-SA 4.0](LICENSE-docs.md)
- `tools/`, `tests/` et `rust/`: [MIT](LICENSE)

## Avertissement

Projet de recherche indépendant, sans affiliation avec Nintendo, Level-5 ou
leurs filiales. Aucun fichier du jeu n'est hébergé ni distribué ici : uniquement
des notes, des structures, des mesures et des scripts. Vous devez fournir votre
propre dump. Voir [LEGAL.md](LEGAL.md).
