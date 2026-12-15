# 11 — Combat, techniques, envoûtements et IA

**Statut : ✅** — toutes les tables `.cfg.bin` actives du moteur de combat sont
localisées et mesurées, et les formules complètes de **dégâts bruts (physique,
élémentaire, critique, garde)**, **précision/esquive**, **coups critiques**,
**paliers de buffs/debuffs**, **soins/nourriture**, **unité de tribu** et
**disposition d'une unité en RAM** sont prouvées par décompilation (`.code`).

## Tables actives dans `yw1_a.fa`

Le binaire `.code` référence explicitement ces révisions (`0x005B8534..0x005B9255`) :

| Fichier dans `yw1_a.fa` | Offset ARC0 | Taille | Réf. `.code` | Arbres principaux (`compte × pas`) |
|---|---|---|---|---|
| `data/res/battle/battle_command_0.02f.cfg.bin` | `0x202724E0` | 131 664 o | `0x005B8CF0` | `BATTLE_COMMAND_INFO` (801, 34 champs), `BATTLE_COMMAND_STEFF_INFO` (96, 8 champs), `BATTLE_AI_ACT_CONDITION` (62, 2 champs) |
| `data/res/skill/skill_config_0.04.cfg.bin` | `0x21476CA0` | 40 704 o | `0x005B875E` | `SKILL_CONFIG_INFO` (`650 × 48 o` depuis `0x0001C`), `SKILL_TORITUKU_INFO` (`328 × 24 o` depuis `0x07A10`, envoûtements), `SKILL_GROWTH_INFO` (`9 × 136 o` depuis `0x098E4`) |
| `data/res/battle/battle_config_0.02i.cfg.bin` | `0x20294908` | 5 904 o | `0x005B9003` | `BTL_FRIEND_BONUS_INFO` (`16 × 28 o` depuis `0x0001C`), `BTL_PURIFY_EXP_INFO` (100), `BTL_ACT_WAIT_TIME_INFO` (`87 × 24 o` depuis `0x00C9C`), `BTL_SPIRIT_APPEAR_LV_INFO` (`3 × 16 o`), `BTL_SPIRIT_APPEAR_TIME_INFO` (9) |
| `data/res/battle/battle_states_effect_0.01p.cfg.bin` | `0x20296A28` | 2 320 o | `0x005B9255` | `BATTLE_STEFF_INFO` (`77 × 28 o` depuis `0x0001C`, effets d'état) |
| `data/res/battle/battle_ai_0.01.cfg.bin` | `0x20261864` | 4 384 o | `0x005B8534` | `BTL_AI_GAMBIT_INFO` (13), `BTL_AI_GAMBIT_DATA` (105, 6 champs), `BTL_AI_SP_RATE_INFO` (3), `BTL_AI_PURIFY_RATE_INFO` (5) |
| `data/res/battle/battle_variable_config.cfg.bin` | `0x2029733C` | 2 672 o | — | `VALUE_INFO` (`157 × 16 o` depuis `0x0001C`, paires `(crc32, f32)` lues par `FUN_002AE38C`) |

## Unité de combat en RAM (`0x005C79E8` / `FUN_0026fac4`)

Le gestionnaire de combat est porté par le pointeur racine fixe **`0x005C79E8`**
(lu via `FUN_002ad1f4` dans `FUN_00411408`, `FUN_00411a98`, `FUN_00413248`).

`FUN_0026fac4(unit, stat_id)` lit les statistiques d'une unité de combat (et
basculent sur les copies `+0x10..+0x16` si `FUN_0026f6b8() != 0`) :

| Offset | Type | Rôle | Preuve |
|---|---|---|---|
| `+0x00` | `u8` | Niveau (`case 1`) | `FUN_0026fac4` |
| `+0x02` | `u16` | PV max (`case 3`) | `FUN_0026fac4`, `FUN_00411824` |
| `+0x04` | `u16` | PV actuels (`case 2`) | `FUN_0026fac4` |
| `+0x08` / `+0x10` | `u16` | FOR (`case 4`, normal / alternatif) | `FUN_0026fac4` |
| `+0x0A` / `+0x12` | `u16` | DÉF (`case 6`) | `FUN_0026fac4` |
| `+0x0C` / `+0x14` | `u16` | ESP (`case 5`) | `FUN_0026fac4`, `FUN_00287530` |
| `+0x0E` / `+0x16` | `u16` | VIT (`case 7`) | `FUN_0026fac4`, `FUN_0028739c` |
| `+0x188` | `u16` | Esquive cible (en %) | `FUN_00411a98` (`0x00411E68..0x00411E88`) |
| `+0x1A6` | `u8` | Camp / côté d'équipe | `FUN_00411408`, `FUN_00411a98` |
| `+0x1E0` | `u32` | Drapeaux d'état (bit `0x08` : `+2` paliers critique ; bit `0x20` : garde/esquive) | `FUN_00413248`, `FUN_00411a98` |

## Bonus d'unité de tribu (`BTL_FRIEND_BONUS_INFO`)

Dans `battle_config_0.02i.cfg.bin` (`0x0001C`, **16 entrées × 28 o** = 8 tribus
× `{2, 3}` alliés adjacents) :

| Tribu | 2 alliés | 3 alliés | Effet |
|---|---|---|---|
| `1` (Vaillant) | `15` | `30` | +15 % / +30 % FOR |
| `2` (Mystérieux) | `15` | `30` | +15 % / +30 % ESP |
| `3` (Costaud) | `15` | `30` | +15 % / +30 % DÉF |
| `4` (Mignon) | `12` | `24` | +12 % / +24 % VIT |
| `5` (Bienveillant) | `15` | `30` | +15 % / +30 % Soins (confirmé dans `FUN_00411408`, `case 5` à `0x326E`) |
| `6` (Sombre) | `20`, `10` | `40`, `20` | Bonus d'envoûtement ennemi |
| `7` (Sinistre) | `10`, `20` | `20`, `40` | Bonus d'envoûtement / résistance |
| `8` (Insaisissable) | `20` | `40` | Bonus d'esquive / résistance envoûtement |

## Formules prouvées dans `.code`

Toutes les constantes flottantes ci-dessous sont lues dans
`battle_variable_config.cfg.bin` (`VALUE_INFO`) par `FUN_002AE38C(crc32)`, et
tous les tirages aléatoires utilisent **Xorshift128 canal 0** (`FUN_0028f714(0, max)`).

### 1. Dégâts bruts, garde et plafond (`FUN_00411f90`, `0x00411F90`)

Les constantes flottantes proviennent directement des pools littéraux
`0x004122B8..0x004122E8` et `0x00412798..0x004127D0` :

- **Attaque physique (`0x7E496729`) :**
  - Normal (`crit == 0`) :
    `dmg = ((FOR_att + puiss * hits) * 0.5 - DEF_def * 0.25) / hits`
    (`0x3F000000` = `1/2`, `0x3E800000` = `1/4`).
  - Critique (`crit != 0`) :
    `dmg = ((FOR_att + puiss * hits) * (2/3) - DEF_crit * 0.1) / hits`
    (`0x3F2AAAAB` = `2/3`, `0x3DCCCCCD` = `0.1`), multiplié par le talent critique
    (`0x44AABF89`) si actif.
- **Technique élémentaire (`0x094E57BF`, 6 éléments `1..6` via `FUN_0028a298`) :**
  - Normal (`crit == 0`) :
    `dmg = (((ESP_att + puiss * hits) * (1/3 + 0.1) - DEF_def * (1/7)) * affinite) / hits`
    (`0x3EAAAAAB` = `1/3`, `0x3DCCCCCD` = `0.1`, `0x3E124925` = `1/7`).
  - Critique (`crit != 0`) :
    `dmg = (((ESP_att + puiss * hits) * (0.4 + 0.2) - DEF_crit * (1/14)) * affinite) / hits`
    (`0x3ECCCCCD` = `0.4`, `0x3E4CCCCD` = `0.2`, `0x3D924925` = `1/14`).
  - Si l'attaquant possède le talent `0x3706C3FE` et que `affinite < 1.0`,
    `affinite` est remontée à `1.0`.
- **Garde (`param_7 == 1`) :** divise les dégâts par **`2.0`** (`0x40000000`),
  ou **`4.0`** (`0x40800000`) si le bit `0x20` est actif sur `def + 0x19C`
  (multiplié par le talent de garde `0xBEA2EF2E` si présent), puis arrondi au
  supérieur (`ceil`).
- **Variance et bornage final :** variance via `FUN_002874c0`, puis
  **`clamp(int(dmg), 1, 999)`** (`DAT_004127D0 = 0x3E7 = 999`).

### 2. Précision et esquive (`FUN_00411a98`, `0x00411A98`)

Constantes lues dans `VALUE_INFO` (`DAT_00411ED8..0x00411EE4`) :
`base = 98.0` (`0x7113CE94`), `diviseur = 5.0` (`0x01CC86DE`),
`min = 75.0` (`0x0DA2CCCB`), `max = 98.0` (`0x31AFF392`).

```
hit_base = clamp(int(98.0 + (VIT_att - VIT_def) / 5.0), 75, 98)
facteur  = clamp(precision_commande, 0.5, 4.0) - bonus_talents_esquive
roll     = Xorshift128(canal=0, 0..99)
touche   si (100 - esquive_def) * int(hit_base * facteur) > roll * 100
```

### 3. Coups critiques (`FUN_00413248`, `0x00413248`)

Le palier de critique `tier` démarre au palier de la commande, reçoit **`+2`**
(`0x5CC46934`) si la cible porte le bit `*(u32 *)(def + 0x1E0) & 8`, plus les
éventuels modificateurs de talents (`FUN_0028a75c`). Le tirage réussit si
`Xorshift128(canal=0, N - 1) == 0` :

| Palier (`tier`) | Hash `VALUE_INFO` | `N` | Probabilité |
|---|---|---|---|
| `0` | `0xDAF55DF0` | `64` | `1 / 64` (1,56 %) |
| `1` | `0xADF26D66` | `32` | `1 / 32` (3,125 %) |
| `2` | `0x34FB3CDC` | `16` | `1 / 16` (6,25 %) |
| `≥ 3` | `0x43FC0C4A` | `8` | `1 / 8` (12,5 %) |

### 4. Paliers de buffs et debuffs (`FUN_00411824`, `0x00411824`)

Les envoûtements et modificateurs de stats s'appliquent sur 10 paliers
symétriques **`-5..+5`** par pas de **5 %** (`VALUE_INFO` `DAT_004119EC..0x00411A10`) :

| Palier | `-5` | `-4` | `-3` | `-2` | `-1` | `+1` | `+2` | `+3` | `+4` | `+5` |
|---|---|---|---|---|---|---|---|---|---|---|
| Variation | `-25 %` | `-20 %` | `-15 %` | `-10 %` | `-5 %` | `+5 %` | `+10 %` | `+15 %` | `+20 %` | `+25 %` |

Appliqué en pourcentage de la stat de base (`base * pct * 0.01`, plancher `±1`
si non nul).

### 5. Soins et nourriture (`FUN_00411408`, `0x00411408`)

- **Technique de soin :** `max(1, int((ESP_lanceur + puissance) * 0.4))`, puis
  bonus d'unité de tribu **Bienveillant** (`case 5` : `+15 %` ou `+30 %`).
- **Soin en % des PV max :** `max(1, int(PV_max * pct * 0.01))`.
- **Nourriture (`0xFF996DE5`) :** `FUN_002873f8` retourne la préférence
  alimentaire du Yo-kai et multiplie le soin par :
  - neutre (`0`, `0xC20262BF`) : **`× 1,00`** ;
  - aimée (`1`, `0xA3E5E31F`) : **`× 1,25`** ;
  - détestée (`2`, `0x390FC314`) : **`× 0,75`**.

## Vitesse et temps d'attente (`BTL_ACT_WAIT_TIME_INFO`)

`battle_config_0.02i.cfg.bin` (`0x00C9C`, **87 entrées × 24 o**) associe chaque
palier de Vitesse (`1, 5, 8, 11, 14, 17, …`) à trois temps d'attente
décroissants (ex. `VIT 1` → `116, 137, 91` ; `VIT 5` → `115, 136, 90`).

## Envoûtements, Âmultimes et IA des Attitudes

### 1. Envoûtements (`SKILL_TORITUKU_INFO` & `BATTLE_STEFF_INFO`)

- **`SKILL_TORITUKU_INFO`** (`0xACE6C110` dans `skill_config_0.04.cfg.bin`, `328 × 24 o @0x7A10`) : répartit les envoûtements en 4 classes `col[0]` (`{0: 67, 1: 113, 2: 80, 3: 68}`).
- **`BATTLE_STEFF_INFO`** (`0x1A51740F` dans `battle_states_effect_0.01p.cfg.bin`, `77 × 28 o @0x001C`) : `24` types (`col[0] = 1..24`, effectifs : `type 12` = 20 états spéciaux, `type 2` = 8, `types 3/6/7/10/11` = 5 chacun, `type 4` = 4, `type 9` = 3, `types 8/13` = 2 chacun, `types 1/5/14..24` = 1 chacun), chargés dans `0x005D6858` / `0x005C7BB8` (`0x003DF3B0`). `FUN_00286fe0` convertit leurs hashes (`col[1]`) en masques d'état 64 bits `(r0, r1)` sur 3 branches :
  - **Branche 1 (`r1 != 0`, buffs / garde)** : `0x175CCE22` → `0x8000000`, `0xF952AF0E` → `0x4000000`, `0x1EA8DE9F` (`type = 21`) → `0x0F00000F`, buffs unitaires `0x1..0x8` et `0x1000000..0x8000000` (`0x0F000000` global) ;
  - **Branche 2 (`r2 != 0`, debuffs / garde)** : `0x61999483` (`type = 7`) → `0x10000` (`0x10000..0x80000`, `0xF0000` global), `0x62792C28` (`type = 5`) → `0x100`, `0x1000` et `0x2000` ;
  - **Branche 3 (`r3 != 0`, états spéciaux `type = 12`)** : `0x158B226D` → `r0 = 0x2`, `0xF048566A` → `0x4000000`, `0x00287318..0x0028734C` → bits `0x8`, `0x100`, `0x20000`, `0x40000`, `0x2000000`.
- **Bonus d'Unité de Tribu (`BTL_FRIEND_BONUS_INFO`, `16 × 28 o @0x0001C` dans `battle_config_0.02i.cfg.bin`) :** `8` tribus (`1..8`) × `2` ou `3` Yo-kai adjacents de la même tribu :
  - Tribus `1` (Vaillant), `2` (Mystérieux), `3` (Costaud), `5` (Bienveillant) : `2` → **`+15 %`**, `3` → **`+30 %`** ;
  - Tribu `4` (Mignon) : `2` → **`+12 %`**, `3` → **`+24 %`** ;
  - Tribu `7` (Sinistre) : `2` → **`+10 %`**, `3` → **`+20 %`** ;
  - Tribus `6` (Sombre), `8` (Insaisissable) : `2` → **`+20 %`**, `3` → **`+40 %`**.
- **Lueurs / Wisps en combat (`battle_config_0.02i.cfg.bin`) :**
  - **`BTL_SPIRIT_APPEAR_LV_INFO`** (`3 × 16 o @0x00BB4`) : probabilité de base selon `niv_ennemi - niv_joueur` : `>= 5` → **`30 %`**, `>= 0` → **`20 %`**, `< 0` (`-1`) → **`10 %`** ;
  - **`BTL_SPIRIT_APPEAR_TIME_INFO`** (`9 × 16 o @0x00BF8`) : bonus de temps par palier de `6` s : `6 s` (`+0 %`), `12 s` (`+5 %`), `18 s` (`+10 %`), `24 s` (`+15 %`), `30 s` (`+20 %`), `36 s` (`+25 %`), `42 s` (`+30 %`), `48 s` (`+35 %`), `54 s` (`+40 %`) ;
  - **`BTL_PURIFY_EXP_INFO`** (`100 × 24 o @0x001F0`, 5 groupes) : courbe d'EXP bonus de purification.

### 2. Commandes et Âmultimes (`BATTLE_COMMAND_INFO` & `BATTLE_COMMAND_STEFF_INFO`)

Dans `battle_command_0.02f.cfg.bin` (`0x202724E0`, `131 664` o) :

- **`BATTLE_COMMAND_INFO`** (`0xB2F72C72`, `801` nœuds de `152` o, `pc=34`) :
  - `col[1]` : CRC32 du nom dans `skill_text_fr` (`631 / 801` résolus) ;
  - `col[2]` : catégorie (`0` = `20`, `1` = `7`, `2` = `27`, `3` = `496`, **`5` = `251` Âmultimes**) ;
  - `col[3]` : sous-type des 251 Âmultimes (`0` = `90` Physique, `1` = `111` Technique/Magique, `2` = `50` Soutien/Soin/Envoûtement).
- **`BATTLE_COMMAND_STEFF_INFO`** (`0x831DE266`, `96` nœuds de `40` o, premier enfant à `0x16AC`) : imbriqués comme nœuds enfants sous `BATTLE_COMMAND_INFO`, tous liés à `BATTLE_STEFF_INFO` (`96 / 96`).

### 3. IA et Attitudes en combat (`battle_ai_0.01.cfg.bin`)

- **`BTL_AI_GAMBIT_INFO`** (`0xF0A82550`, `13 × 20 o @0x001C`, `id = 1..13`) indexe les `105` règles de **`BTL_AI_GAMBIT_DATA`** (`0x96D2E764`, `105 × 32 o @0x0134`), qui pointent toutes (`105 / 105`) sur les `62` conditions de **`BTL_AI_ACT_CONDITION`** (`0xFB15989F` dans `battle_command_0.02f.cfg.bin`, `62 × 16 o @0x1EAC8`, entrée `[0]` = `0` o toujours vraie, évaluées par `FUN_00281320`).
- **`BTL_AI_SP_RATE_INFO`** (`3 × 24 o @0x0E68`) et **`BTL_AI_PURIFY_RATE_INFO`** (`5 × 36 o @0x0EC4`, ex. palier 0 à `0` partout, palier 4 de `1000` à `9000`) pondèrent la fréquence d'action spéciale et de purification.
- Dans `system_text_fr.cfg.bin` (`+0x29F7..+0x2A7D`), le jeu définit **5 tendances de paresse** (*Sérieux*, *Ferme*, *Frivole*, *Flâneur*, *Méchant*) et **12 attitudes** numérotées `1..12`. Prouvé en `.code` : `0x002864B8` copie l'octet d'attitude `[src + 0x59]` vers `BattleUnit + 0x132`, puis `0x0041D02C` passe `*(u8 *)(unit + 0x132)` à `0x00483BC8` (recherche binaire par ID `1..13` dans `[0x005C7BD0]->0x10` via `0x004BF35C`) avant d'appeler `FUN_0041c9c0` (`0x0041D040`). La correspondance entre les 12 attitudes et les 13 profils `BTL_AI_GAMBIT_INFO` est donc directe **1-à-1** :
  - `1` **grognon** → Profil `1` (Attaque ×5) ; `2` **logique** → Profil `2` (Technique ×5) ; `3` **prudent** → Profil `3` (Garde ×10, Technique ×4) ; `4` **gentil** → Profil `4` (Technique soin ×5, Garde ×5) ;
  - `5` **bizarre** → Profil `5` (Envoûtement ×3) ; `6` **altruiste** → Profil `6` (Envoûtement ×5, Technique ×5) ; `7` **dur** → Profil `7` (Attaque ×10) ; `8` **futé** → Profil `8` (Technique ×10) ;
  - `9` **calme** → Profil `9` (Garde ×10, Technique ×4) ; `10` **tendre** → Profil `10` (Technique soin ×5, Garde ×5) ; `11` **cruel** → Profil `11` (Envoûtement ×5) ; `12` **dévoué** → Profil `12` (Envoûtement ×10, Technique ×10) ;
  - `13` *(profil spécial hors attitudes joueur)* → Profil `13` (Attaque/Technique uniquement, `0` Envoûtement / `0` Garde).

## Pistes d'approfondissement

- **Noms complets** des 157 hashes de `battle_variable_config.cfg.bin`
  (`VALUE_INFO`) et mappage détaillé des 34 champs de `BATTLE_COMMAND_INFO`.
