# ykw-re-data-map

[![Tests](https://github.com/Falioro/ykw-re-data-map/actions/workflows/test.yml/badge.svg)](https://github.com/Falioro/ykw-re-data-map/actions/workflows/test.yml)
[![Release v1.3](https://img.shields.io/badge/release-v1.3-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B%20(stdlib%20only)-blue.svg)](https://www.python.org/)

[Français](README.fr.md) | [English](README.md) | [Changelog](CHANGELOG.md)

> **Écosystème Yo-kai Watch 3DS RE :** **[YKW1 Data Map](https://github.com/Falioro/ykw-re-data-map)** · [YKW2 Spectres Psychiques Data Map](https://github.com/Falioro/Yo-kai-Watch-2-Psychic-Specters-data-map) · [YKW3 Data Map](https://github.com/Falioro/ykw3-re-data-map) · [YKW1 Mod Kaizo](https://github.com/Falioro/ykw-kaizo)

Cartographie des données de **Yo-kai Watch 1** (Nintendo 3DS) : conteneurs,
tables `.cfg.bin`, adresses mémoire vive, sauvegarde — et les outils pour
re-vérifier chaque ligne soi-même.

Chaque affirmation porte son **offset** (dans un fichier) ou son **adresse**
(en mémoire). Ce qui n'est pas prouvé est marqué `[à confirmer]`.

## Cible

| | |
|---|---|
| Jeu | Yo-kai Watch (Level-5, 2013) — version **européenne** |
| Support | `.3ds` (CCI/NCSD), 1,24 Go, **non chiffrée** |
| Product code | `CTR-P-AYWP` |
| Title ID | `0004000000167800` |
| Émulateur | Azahar 2126.2, stub GDB intégré (`-g 24689`) |
| Débogueur | `arm-none-eabi-gdb` 14.2 |

Tout ce qui est publié ici a été mesuré sur **cette** version. Sur US/JP la
structure logique reste valable, mais les tailles et les compteurs changent :
c'est à ça que sert `tools/validate.py`.

## La carte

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

## Ce que répondent les outils

| Script | Question |
|---|---|
| `tools/cfgbin.py` | Comment est fait un `.cfg.bin` ? En-tête, parcours des nœuds, `nombre × pas`, pied T2b — bibliothèque utilisée par les autres scripts, sans ligne de commande |
| `tools/lzss.py` | Décompresser le `.code` d'ExeFS (le LZSS à rebours que le loader applique) ; la sortie est vérifiée contre un dump de la mémoire (**0 octet d'écart sur 3 934 184**) |
| `tools/arc0_extract.py` | Extraire un fichier nommé de l'archive `yw1_a.fa` |
| `tools/capsule.py` | Quelles sont les listes de lots du Bingo-kai et leurs poids ? |
| `tools/crank_predict.py` | Prédire les prochains tirages du Bingo-kai (les 17 pièces) depuis `game1.yw` (section `0x0E`, Xorshift128) ou un état manuel |
| `tools/friend_rate.py` | Quelles sont les neuf classes de recrutement de `chara_param` ? |
| `tools/yw_save.py` | Déchiffrer ou re-chiffrer `game1.yw` |
| `tools/yw_sections.py` | Parcourir l'arbre des sections d'une sauvegarde déchiffrée |
| `tools/items.py` | Quels objets contient cette sauvegarde ? |
| `tools/medallium.py` | Activer des entrées du Médallium dans cette sauvegarde |
| `tools/live_session.py` | Lire la FCRAM par le stub GDB d'Azahar, en refusant les adresses que l'exheader ne mappe pas |
| `tools/xq.py` | Décompresser et désassembler un script `.xq` (`XQ32` / `XSEQ`) |
| `tools/validate.py` | Re-vérifier `data/tables.json` sur des fichiers que vous avez extraits |

Les données sont dans `data/` : `addresses.yml` (le carnet d'adresses RAM,
éditable à la main) et `tables.json` (description des tables et invariants que
vérifie le validateur).

## Miroir CLI Rust (`rust/` — `ykw1`)

Un miroir autonome en Rust pur de tous les outils Python est disponible dans
[`rust/`](rust/), sans aucune dépendance Python à l'exécution et vérifié par
tests différentiels Rust vs Python (`cargo test`). Les scripts de `tools/`
restent intacts.

| Outil Python | Sous-commande Rust | Notes |
|---|---|---|
| `tools/cfgbin.py` | `ykw1 cfgbin <file>` | Inspecteur d'en-tête, pied T2b et nœuds |
| `tools/lzss.py` | `ykw1 lzss <rom> [-o <file>]` | Décompresseur LZSS inverse de `.code` |
| `tools/arc0_extract.py` | `ykw1 arc0 --archive <fa> [--list \| --name <path>]` | Sort avec le code `3` sans pied T2b |
| `tools/capsule.py` | `ykw1 capsule <capsule_config.cfg.bin>` | Listes de lots du Bingo-kai |
| `tools/crank_predict.py` | `ykw1 crank-predict --capsule <file> (--save \| --state)` | Prédicteur Xorshift128 des 17 pièces |
| `tools/friend_rate.py` | `ykw1 friend-rate <chara_param_0.01.cfg.bin>` | 9 classes de recrutement |
| `tools/yw_save.py` | `ykw1 save {decrypt\|encrypt} <src> <dst> [--seed <n>]` | Chiffrement `game1.yw` / `head.yw` |
| `tools/yw_sections.py` | `ykw1 sections <decrypted_save>` | Parcours de l'arbre TLV |
| `tools/items.py` | `ykw1 items <save.yw>` | Lecture de l'inventaire |
| `tools/medallium.py` | `ykw1 medallium <save.yw> <medal>...` | Activation in-place du Médallium |
| `tools/live_session.py` | `ykw1 live-session --rom <3ds> [--read <addr>] [--rsp]` | Lanceur GDB + client TCP `--rsp` natif |
| `tools/xq.py` | `ykw1 xq <script.xq> [--common <file>]` | Désassembleur `XQ32` / `XSEQ` |
| `tools/validate.py` | `ykw1 validate [--dir <dir>] [--spec <json>] [--quiet]` | Validateur `data/tables.json` |

```bash
cd rust
cargo build --release
cargo test            # tests unitaires + parité différentielle Rust vs Python
cargo clippy --all-targets -- -D warnings
```

## Installation

Python 3.10 ou plus récent, bibliothèque standard uniquement — rien à installer :

```bash
git clone https://github.com/Falioro/ykw-re-data-map
cd ykw-re-data-map
```

Il faut un dump du jeu que **vous** possédez, et ses fichiers extraits dans un
dossier (voir [docs/01](docs/01-romfs-arc0.md) pour l'extraction).

## Démarrage rapide

La suite de tests n'a besoin d'aucun fichier du jeu — elle construit ses propres
images CfgBin en mémoire :

```bash
python -m unittest discover -s tests
# Ran 173 tests in 0.08s
# OK (skipped=21)
```

Ensuite, vérifier que les tables extraites correspondent à ce qui est documenté :

```bash
python tools/validate.py --dir /chemin/vers/fichiers_extraits
```

`validate.py` ne modifie rien : il ouvre les fichiers en lecture seule et
compare aux valeurs de `data/tables.json`. Sortie attendue :

```
capsule_config.cfg.bin
  [ok]   taille = 24032
  [ok]   data_size @0x04 = 23744
  [ok]   nœuds @0x00 = 681
  [ok]   CAPSULE_CONFIG_INFO : compte à 0x18 = 359
  [ok]   CAPSULE_CONFIG_INFO : 359 entrées x 52 o depuis 0x1C
  [ok]   CAPSULE_CONFIG_INFO : somme A..E == 100 sur 359/359
  ...
```

## Usage

**Une sauvegarde, du fichier chiffré aux sections lisibles.** `items.py` et
`medallium.py` prennent le fichier chiffré et déchiffrent en mémoire ; les deux
autres travaillent sur une copie déchiffrée :

```bash
python tools/yw_save.py decrypt game1.yw game1.clear.yw
python tools/yw_sections.py game1.clear.yw
python tools/items.py game1.yw
```

**Un fichier de l'archive.** `tools/arc0_extract.py` décode seul les tables de
répertoires, d'entrées et de noms de l'ARC0 (`--index` est optionnel) ; `--list`
et `--grep` le fouillent :

```bash
python tools/arc0_extract.py --archive yw1_a.fa \
    --name data/res/character/chara_param_0.01.cfg.bin
```

**La mémoire pendant que le jeu tourne.** Lancer Azahar avec `-g 24689` **et**
cocher *Debugging → Enable GDB stub* (`-g` ne fait que fixer le port) :

```bash
python tools/live_session.py --rom game.3ds --read 0x0853A000 --words 16
```

## Configuration

| Variable | Utilisée par | Sens |
|---|---|---|
| `YKW_DATA` | `tests/` | Dossier des `.cfg.bin` extraits ; les tests qui en ont besoin s'ignorent tant qu'elle n'est pas définie |
| `YKW_CODE` | `tests/` | Chemin du `.code` d'ExeFS décompressé ; les trois tests d'aléa s'ignorent tant qu'il n'est pas défini |

## FAQ

- **« Je veux prédire l'aléatoire du Bingo-kai (Crank-a-kai) »**
  Oui, c'est **100 % déterministe** et validé en direct sur Azahar : chaque pièce possède son propre état Xorshift128 de `16` octets dans la section `0x0E` de `game1.yw` (`0x8470..0x8670`, voir [docs/06](docs/06-rng.md)). Lancer :
  ```bash
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --all --count 5
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --names-dir <dossier_extrait> --find "Damona"
  ```
  Ajouter `--names-dir <dossier_extrait>` (contenant `item_config_0.05d`, `item_text_fr`, `chara_param_0.02`, `chara_base_0.04j`, `chara_text_fr`) pour afficher les noms français des Yo-kai et objets.
- **« Peut-on aussi prédire le recrutement ou les combats depuis `game1.yw` ? »**
  Non depuis la sauvegarde seule : les tirages de combat et de recrutement (`IsDesireFriend`, canal 1 Xorshift128 à `0x006297CC`) vivent uniquement en RAM et sont amorcés depuis l'horloge système au démarrage (voir [docs/06](docs/06-rng.md) et [docs/07](docs/07-friend-rate.md)).
- **« Je cherche l'offset ou le hash d'un Yo-kai, d'un objet ou d'une boutique »**
  Tout est indexé dans les catalogues complets : [19 — Catalogue Yo-kai & Boss](docs/19-catalogue-yokai.md) (`398` entrées), [20 — Catalogue des objets](docs/20-catalogue-objets.md) (`381` objets) et [21 — Catalogue des boutiques](docs/21-catalogue-boutiques.md) (`30` boutiques).
- **« Je veux faire pareil sur un autre système ou un autre jeu Level-5 3DS »**
  La procédure complète (extraction ARC0, décompression LZSS, Rizin, Ghidra headless, REA, Azahar + stub GDB) est détaillée pas à pas dans [docs/18-methodologie-re.md](docs/18-methodologie-re.md).

## Dépannage

| Symptôme | Cause et correctif |
|---|---|
| `FileNotFoundError: chara_param_0.01.cfg.bin` | Le dossier n'a pas été indiqué : définir `YKW_DATA`, ou ne lancer que les tests autonomes |
| `gdb: connection timed out` | Le stub est désactivé dans l'émulateur, `-g` ne l'active pas : *Debugging → Enable GDB stub* |
| CRC incorrect dans `yw_save.py` | Ce n'est pas un `game1.yw` de cette version, ou le fichier est déjà déchiffré |
| `validate.py` signale une taille fausse | Le fichier extrait vient d'une autre région — la structure tient, les compteurs non |
| Une adresse ne contient plus la valeur | La FCRAM bouge à chaque redémarrage de l'émulateur : la re-localiser, voir [docs/04](docs/04-ram.md) |

## Conventions

- **Offsets de fichier** : hexadécimal, relatifs au début du fichier.
- **Adresses** : hexadécimal, absolues en FCRAM (`0x08xxxxxx`). Elles changent
  à chaque redémarrage de l'émulateur — les re-localiser avant de s'en servir.
- **Statut** d'une affirmation : `prouvé` (mesuré, avec la preuve),
  `[à confirmer]` (hypothèse en cours), ou listé dans
  [99-impasses](docs/99-impasses.md) (réfuté, avec le test qui l'a réfuté).
- Un compteur se valide toujours par `nombre × taille == taille de section`.
  Une table dont le produit ne tombe pas juste est mal parsée.

## Tests

```bash
python -m unittest discover -s tests -v          # 173 tests, 21 ignorés
YKW_DATA=/chemin/vers/fichiers_extraits YKW_CODE=/chemin/vers/code.bin \
    YKW_ROM=/chemin/vers/jeu.3ds YKW_SAVE=/chemin/vers/game1_body.bin \
    python -m unittest discover -s tests -v      # tout s'exécute (0 ignoré)
```

Les 20 ignorés sont des mesures, pas du code : ils vérifient sur les vrais
fichiers les invariants qu'affirment les pages (`chara_param`, `chara_base`,
`chara_ability`, le LCG) et ont besoin de `YKW_DATA` / `YKW_CODE`.

## Dépôts et outils utilisés

Voir [docs/18-methodologie-re.md](docs/18-methodologie-re.md) pour la procédure complète :

- **[Azahar](https://github.com/azahar-emu/azahar)** — émulateur Nintendo 3DS et stub GDB intégré (`-g 24689`) ;
- **[Ghidra](https://github.com/NationalSecurityAgency/ghidra)** — analyse statique et décompilation ARM32 en mode headless ;
- **[Rizin](https://github.com/rizinorg/rizin)** — désassemblage ARM32 rapide et inspection des tables binaires ;
- **[REA (Reverse Engineer Anything)](https://github.com/morluto/rea)** — serveur MCP de rétro-ingénierie assistée ;
- **[CfgBinEditor](https://github.com/onepiecefreak3/CfgBinEditor)** — implémentation de référence du format Level-5 T2b (`.cfg.bin`) ;
- **[Mt. Wildwood Wiki](https://mtwildwood.net/fr/yw1/)** — référence communautaire utilisée pour vérifier la couverture des mécaniques ;
- **[ykw-kaizo](https://github.com/Falioro/ykw-kaizo)** — projet dérivé de mod Kaizo / Hardcore utilisant cette cartographie.

## Contribuer

Les corrections sont bienvenues, surtout celles qui **contredisent** une page :
ouvrez une issue avec l'offset, la valeur lue et la commande qui l'a produite.
Une affirmation réfutée vaut autant qu'une confirmation — elle va dans
[99-impasses](docs/99-impasses.md).

## Licence

- `docs/` et `data/` : [CC BY-NC-SA 4.0](LICENSE-docs.md)
- `tools/` : [MIT](LICENSE)

## Avertissement

Projet de recherche indépendant, sans affiliation avec Nintendo, Level-5 ou
leurs filiales. Aucun fichier du jeu n'est hébergé ni distribué ici : uniquement
des notes, des structures et des scripts. Vous devez fournir votre propre dump.
Voir [LEGAL.md](LEGAL.md).
