# 17 — Quêtes, Yo-kai recherchés, monde et codes

Cartographie des tables de progression, d'exploration et de bonus extraites de
`yw1_a.fa` (EU `CTR-P-AYWP`).

## Index des fichiers dans `yw1_a.fa`

| Chemin ARC0 | Offset `yw1_a.fa` | Taille | Rôle |
|---|---|---|---|
| `data/res/quest/quest_config_0.02.cfg.bin` | `0x2145E1A4` | `74 368` o | Les `142` quêtes (étapes, objectifs, prérequis, récompenses) |
| `data/res/quest/quest_bonus_config.cfg.bin` | `0x2145D1E0` | `4 032` o | Récompenses bonus (`73` objets, `33` cinématiques) |
| `data/res/quest/wanted_config_0.04l.cfg.bin` | `0x2147115C` | `2 144` o | Les `52` Yo-kai recherchés (cycle hebdomadaire sur 1 an) |
| `data/res/battle/common_enc_0.02m.cfg.bin` | `0x202A1040` | `51 792` o | `371` tables de rencontre (`ENCOUNT_TABLE`) et `474` groupes (`ENCOUNT_CHARA`) |
| `data/res/text/password_text_fr.cfg.bin` | `0x215FEEFC` | `1 984` o | Textes et chaînes du système de mots de passe (`56` entrées `TEXT_INFO`) |
| `seq/qr/qr_001e.xq` | `0x2222D47C` | `1 316` o | Script du lecteur de Codes QR (`QRMenuMain`) |
| `seq/menu/YSpotMenu.xq` | `0x2222222C` | `11 236` o | Menu des Repaires de Yo-kai (Yo-kai Spots) |

## 1. Quêtes (`quest_config_0.02.cfg.bin`)

`2 043` nœuds (`data_end = 0xF6A0`), structurés en **5 sous-tables** :

| Table | Offset | Entrées × pas | Paramètres | Rôle |
|---|---|---|---|---|
| `QUEST_CONFIG` | `0x0001C` | `142 × 68` o | `14` | Définition des `142` quêtes (histoire + requêtes) |
| `QUEST_PHASE` | `0x025E8` | `655 × 40` o | `8` | Phases / étapes de progression de chaque quête |
| `QUEST_PURPOSE_POS` | `0x08C54` | `736 × 24` o | `4` | Marqueurs de position d'objectif sur la carte |
| `QUEST_NECESSARY_CONDITION` | `0x0D168` | `363 × 20` o | `3` | Prérequis de déblocage (chapitre, rang de montre, quête) |
| `QUEST_RSLT_ITEM` | `0x0EDD8` | `137 × 16` o | `2` | Objets remis en récompense (`ItemHash`, quantité) |

Complément dans `quest_bonus_config.cfg.bin` (`118` nœuds, `data_end = 0xD50`) :
- `QUEST_BONUS_CONFIG` (`6 × 24` o `@0x0001C`) ;
- `BONUS_ITEM_INFO` (`73 × 32` o `@0x000C0`) ;
- `BONUS_MOVIE_CONFIG` (`33 × 24` o `@0x009F4`).

## 2. Yo-kai recherchés (`wanted_config_0.04l.cfg.bin`)

En complément de la fonction de calcul de semaine `FUN_00376088` (époque
`2016/05/02`, cycle de `7` jours, voir [15](15-quotidien-et-auberge.md)), les
données résident dans `wanted_config_0.04l.cfg.bin` (`93` nœuds, `data_end = 0x710`) :

| Table | Offset | Entrées × pas | Rôle |
|---|---|---|---|
| `WANTED_INFO` | `0x0001C` | `52 × 16` o | Les `52` Yo-kai recherchés (1 par semaine de l'année) |
| `WANTED_MAP` | `0x00370` | `5 × 24` o | Les `5` zones d'apparition |
| `WANTED_ACT` | `0x003FC` | `30 × 24` o | Comportements / trajets de fuite |

## 3. Rencontres globales et Enfer infini (`common_enc_0.02m.cfg.bin`)

`common_enc_0.02m.cfg.bin` (`849` nœuds, `data_end = 0xC870`) est la révision
finale des tables de rencontre communes (en complément des fichiers par carte
`data/res/map/<map_id>/*.cfg.bin`) :
- **`ENCOUNT_TABLE`** (`371 × 92` o `@0x0001C`, `20` paramètres) : définit les
  formations de combat (slots Yo-kai, niveaux, poids et flags de boss / Enfer infini) ;
- **`ENCOUNT_CHARA`** (`474 × 36` o `@0x08584`, `7` paramètres) : associe les
  identifiants de rencontre aux entrées de `chara_param_0.02.cfg.bin`.

## 4. Repaires de Yo-kai, mots de passe et Codes QR

- **Repaires de Yo-kai (Yo-kai Spots) :** pilotés par `seq/menu/YSpotMenu.xq`
  (`0x2222222C`) et localisés dans `data/res/text/menu/yspotmenu_text_fr.cfg.bin`
  (`0x2182EBCC`, `11 360` o).
- **Mots de passe :** `data/res/text/password_text_fr.cfg.bin` (`0x215FEEFC`,
  `60` nœuds, `56 × 24` o `TEXT_INFO` `@0x0001C`) contient les chaînes et
  messages du bureau de poste ; la validation des codes est gérée en `.code`.
- **Codes QR (`seq/qr/qr_001e.xq`, `3` fonctions, `73` instructions) :**
  `QRMenuMain` charge les ressources UI (`data/menu/qr_code.xa`), initialise la
  caméra (`cmd_14803('tr0004')`), attend la lecture (`cmd_14805` / `cmd_2110`),
  ferme la session (`cmd_14806`) puis délivre la récompense associée au code
  scanné via `cmd_13732(0xD8A6B00F)` et l'appel `0x70DD6BB3`.
