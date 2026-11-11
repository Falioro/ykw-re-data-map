# ykw-re-data-map

[French](README.fr.md) | [English](README.md)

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
| Émulateur | Azahar 2126.2, stub GDB intégré (`-g 4003`) |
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
| 03 | [Tables](docs/03-tables.md) | capsule, paramètres, rencontres | 🟡 |
| 04 | [Mémoire vive](docs/04-ram.md) | carnet d'adresses FCRAM | 🟡 |
| 05 | [Sauvegarde](docs/05-save.md) | `game1.yw` | ✅ |
| 06 | [Aléa](docs/06-rng.md) | LCG, tirages, instrumentation | 🟡 |
| 07 | [Table d'amitié](docs/07-friend-rate.md) | les neuf classes de recrutement | ✅ |
| 99 | [Impasses](docs/99-impasses.md) | hypothèses réfutées | — |

✅ prouvé · 🟡 partiel · ❌ inconnu

## Ce qu'il y a dans le dépôt

```
docs/     la carte : une page par système, au même format
data/     les données de la carte, lisibles par machine
  addresses.yml   carnet d'adresses RAM (éditable à la main)
  tables.json     description des tables + invariants vérifiables
tools/    les scripts
  validate.py     re-vérifie tables.json sur des fichiers extraits
  friend_rate.py  lit la table d'amitié dans chara_param
  yw_sections.py  parcourt l'arbre des sections d'une sauvegarde
  capsule.py      liste les lots du Bingo-kai
  arc0_extract.py extrait un fichier nomme de l'archive
```

## Démarrage rapide

Il faut un dump du jeu que **vous** possédez, et les fichiers extraits dans un
dossier (voir [docs/01](docs/01-romfs-arc0.md) pour l'extraction) :

```bash
# 1. vérifier que les tables extraites correspondent à ce qui est documenté
python tools/validate.py --dir /chemin/vers/fichiers_extraits

# 2. lire le carnet d'adresses (fichier texte, aucune dépendance)
cat data/addresses.yml
```

`validate.py` n'a besoin d'aucune bibliothèque externe.

`validate.py` ne modifie rien : il ouvre les fichiers en lecture seule et
compare aux valeurs de `data/tables.json`. Sortie attendue :

```
capsule_config.cfg.bin
  [ok]   taille = 24032
  [ok]   data_size @0x04 = 23744
  [ok]   nœuds @0x00 = 681
  [ok]   fin des données 0x5CF0, table des noms sur 240 o
  [ok]   CAPSULE_CONFIG_INFO : compte à 0x18 = 359
  [ok]   CAPSULE_CONFIG_INFO : 359 entrées x 52 o depuis 0x1C
  [ok]   CAPSULE_CONFIG_INFO : hash d'arbre 0x8E7C5F77 sur 359/359
  [ok]   CAPSULE_CONFIG_INFO : somme A..E == 100 sur 359/359
  [ok]   CAPSULE_CONFIG_INFO : séparateur 0xFFFFFF00 @0x490C
  ...
```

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

Les règles du format CfgBin sont couvertes par une suite sans dépendance, qui
construit ses propres fichiers en mémoire — aucun fichier du jeu n'est requis :

```bash
python -m unittest discover -s tests -v
```

Il y en a 137 ; ceux qui exigent les fichiers du jeu s'ignorent quand aucun
dossier n'est indique.

```bash
YKW_DATA=/chemin/vers/fichiers_extraits python -m unittest discover -s tests -v
```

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
