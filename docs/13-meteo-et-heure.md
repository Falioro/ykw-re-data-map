# 13 — Météo, heure et Terreur (Oni Time)

**Statut : ✅** — gestionnaire RAM (`0x005C7A30`), disposition complète de la
section `0x02` de la sauvegarde (`0x05C8..0x05DC`, 20 octets), horloge interne
(`FUN_002b3a18`), découpage jour/nuit (`FUN_002ac93c`), météo (`FUN_002b39e4`)
et fichiers Terreur (`*_orge_time.cfg.bin`) prouvés par décompilation et
recoupement sur `game1.yw`.

## Gestionnaire fixe (`0x005C7A30`) et section `0x02`

La météo, l'heure en jeu et le compteur de Terreur ne vivent **pas** dans la
section `0x01`, mais dans la **section `0x02`** de `game1.yw` (`0x05C0..0x05DC`,
20 octets de données à partir de `0x05C8`), portée en RAM par le singleton fixe
**`0x005C7A30`** (`mgr = *(*0x005C7A30 + 0x10)` ; le mot `+0x00` de `mgr` est
la vtable, d'où le décalage fixe `+4` entre la section et `mgr`).

| Offset save (`0x05C8+`) | Offset `mgr` | Type | Rôle | Preuve (`ywcmp/before.bin` + `.code`) |
|---|---|---|---|---|
| `+0x00` (`0x05C8`) | `+0x04` | `u16` | **Chapitre courant** (`× 10 000`, `CHAPTER%02d` à `0x00434DFC`) | `FUN_002aedfc` (`ch * 10000 + phase`) ; `(4, 20)` en Ch.4, `(10, 50)` en Ch.10 |
| `+0x02` (`0x05CA`) | `+0x06` | `u16` | **Phase / scène courante** dans le chapitre (`0..9999`) | `FUN_002aedfc` ; `20` en Ch.4, `50` en Ch.10 |
| `+0x04` (`0x05CC`) | `+0x08` | `u16` | **Chapitre cible** d'événement (`× 10 000`) | `FUN_00282100` / `FUN_00364cac` (`val / 10000`) |
| `+0x06` (`0x05CE`) | `+0x0A` | `u16` | **Phase / scène cible** (`0..9999`) | `FUN_00364cac` (`val % 10000`) |
| `+0x08` (`0x05D0`) | `+0x0C` | `u32` | **Horloge du jour en ticks** | `FUN_002b3a18` / `FUN_002b3afc` ; `64 800` (`06h00`) sur `save/game1.yw` |
| `+0x0C` (`0x05D4`) | `+0x10` | `u32` | **Compte à rebours caché Terreur** (frames à `60` Hz, `0..324 000`) | `FUN_0029ed28` / `FUN_0029ecfc` ; `76 030` (~21 min) sur `apres-shogunyan.yw` |
| `+0x10` (`0x05D8`) | `+0x14` | `u8` | **Météo actuelle** (`GetWeatherNow`) | `FUN_002b39e4(0)` ; vaut `0` (beau temps) |
| `+0x11..+0x13` (`0x05D9..0x05DB`) | `+0x15..+0x17` | `u8[3]` | **Prévisions / créneaux météo suivants** | `FUN_002b39e4(idx)` (`idx = 1..3`) |

## Horloge interne et cycle jour/nuit (`FUN_002b3a18`, `0x002B3A18`)

Le compteur brut `ticks = *(u32 *)(mgr + 0x0C)` (renvoyé par `FUN_002b3afc`)
utilise des divisions exactes par multiplication réciproque :

| Mode (`param_1`) | Unité | Diviseur prouvé (pool `0x002B3AEC..0x002B3AF8`) | Formule |
|---|---|---|---|
| `0` (`GetTimeHour`, `0x003B8620`) | Heure (`0..23`) | **`10 800`** (`0xC22E4507`, `>> 45`) | `ticks / 10800` |
| `1` | Minute (`0..59`) | **`180`** (`0x5B05B05B`, `>> 38`) | `(ticks / 180) % 60` |
| `2` | Seconde (`0..59`) | **`3`** (`0xAAAAAAAB`, `>> 33`) | `(ticks / 3) % 60` |
| `3` | Jour / Nuit binaire | `10 800` | **`0`** (Jour) si `6 ≤ heure < 18`, sinon **`3`** (Nuit) |
| `4` | Ticks bruts | — | `FUN_002b3afc()` → `*(u32 *)(mgr + 0x0C)` |

Une journée complète de 24 heures dure donc **`259 200` ticks** (`24 × 10 800`),
soit `1` heure en jeu = `10 800` ticks (`3 600` secondes internes à `3`
ticks/seconde). Sur `ywcmp/before.bin`, `0x05D0 = 0x0001A5E0 = 108 000` ticks =
**`10h 00m 00s`** exactes.

### Les 4 périodes de la journée (`GetTimeNow` → `FUN_002ac93c`, `0x002AC93C`)

`GetTimeNow` (`0x003B8464`, table script `0x005D6650`) appelle `FUN_002b3a18(0)`
puis `FUN_002ac93c(heure)` :

| Valeur retournée | Tranche horaire | Période |
|---|---|---|
| `0` | `6h .. 7h` (`heure - 6 < 2`) | Matin / Aube |
| `1` | `8h .. 15h` (`heure - 8 < 8`) | Journée |
| `2` | `16h .. 17h` (`heure - 16 < 2`) | Soir / Crépuscule |
| `3` | `18h .. 5h` (reste) | Nuit |

## Météo (`GetWeatherNow` → `FUN_002b39e4`, `0x002B39E4`)

- **Table script (`0x005D6650..0x005D6668`) :**
  - `GetTimeNow` (`0x005BC654`) → `0x003B8464` ;
  - `GetTimeHour` (`0x005BC648`) → `0x003B8620` ;
  - `GetWeatherNow` (`0x005BC65F`) → `0x003B878C` → `FUN_002b39e4(0)`.
- `FUN_002b39e4(idx)` lit directement l'octet `*(u8 *)(*(*0x005C7A30 + 0x10) + 0x14 + idx)`
  (`0` = beau temps, valeurs suivantes pour pluie / averse). Il est également
  injecté dans la variable texte `WEATHER` (`0x0033E748`) par `FUN_0033e578`
  pour le chargement des variantes visuelles/météo de carte.

- **Probabilité de pluie (`1/7`, `0x00371A18..0x00371A38`) :** lors du tirage
  météo, `FUN_00318a38(1.0)` est comparé à **`0x3E124925`** (`1/7 ≈ 0.14285715`
  en IEEE 754) : si inférieur, le créneau passe à `1` (pluie), sinon `0`.

## Terreur / Oni Time (`*_orge_time.cfg.bin` et décompte caché)

### 1. Compte à rebours caché (`mgr + 0x10`, `0x05D4`) et facteur `4×` sous la pluie

Prouvé en `.code` (`FUN_0029ed28` / `FUN_0029ecfc`, `FUN_00371fb4`, `0x0042F9D4..0x0042FB54` et `0x004327F4..0x00432814`) :

- **Stockage :** le compte à rebours vit à **`game1.yw @0x05D4`** (`*(u32 *)(mgr + 0x10)` dans `0x005C7A30`), en unités de `1/60` s (`60` Hz).
- **Tirage initial (`0x004327F4..0x00432814`) :** dès que le flag de déblocage `0xB443AA77` (chapitre 4+) est actif et que le compteur vaut `0`, le jeu tire `u = rand(1.0)` (`0x00318a38`) et initialise :
  `timer = floor(2160.0 + u * 321840.0)`
  soit entre **`2 160` (`36` s)** et **`324 000` (`5 400` s = `90` min)**.
- **Décompte sur le terrain (`0x0042F9D8..0x0042FAF4`, `FUN_00371fb4`) :** à chaque frame en exploration, le multiplicateur vaut `1.0f` (`0x0042FD0C`), ou **`4.0f`** (`0x0042FD14`) si la météo courante est pluvieuse (`[r0 + 0x904] == 3` à `0x0042FAD0`). `FUN_00371fb4` soustrait `dt * s16` du compteur, borné à `0`.
- **Déclenchement (`0x0042FB00..0x0042FB54`) :** lorsque `FUN_0029ed28()` atteint `0`, `0x0042FB2C` déclenche **`common_trigger 0x29`** (`bl 0x2ca10c`), qui lance l'Heure de la terreur.

### 2. Tables par carte (`*_orge_time.cfg.bin`) et poursuivants

Dans `FUN_0042d528`, le déclenchement compare le compteur courant
`FUN_002aedfc(mgr)` (`hi × 10 000 + lo` à `mgr + 0x04..+0x06`) au seuil renvoyé
par `FUN_00282100` (`mgr + 0x08..+0x0A`). Cinq cartes extérieures embarquent
chacune leur table `ORGE_CONFIG` (`N × 28` o, `5` champs `u32`), leur graphe
A* (`*_orge.astarbin`) et les `3` définitions d'Oni poursuivants
(`s_orge_t101_01..03.npcbin` à `0x203D4700..0x203D4A28`, `400` o chacun pour
Gargaros, Ogralos et Orqanos) dans `yw1_a.fa` :

| Fichier dans `yw1_a.fa` | Offset ARC0 | Taille | Arbre principal |
|---|---|---|---|
| `data/res/map/t101g00/t101g00_orge_time.cfg.bin` | `0x206B0C7C` | 3 552 o | `ORGE_CONFIG` (`95` patrouilles : `64` `0xB066727B` + `31` `0x48CF24A8`) |
| `data/res/map/t103g00/t103g00_orge_time.cfg.bin` | `0x20AFC494` | 2 064 o | `ORGE_CONFIG` |
| `data/res/map/t104g00/t104g00_orge_time.cfg.bin` | `0x20DF2528` | 2 064 o | `ORGE_CONFIG` |
| `data/res/map/t105g00/t105g00_orge_time.cfg.bin` | `0x21117000` | 2 176 o | `ORGE_CONFIG` |
| `data/res/map/t106g00/t106g00_orge_time.cfg.bin` | `0x213DA5E8` | 1 984 o | `ORGE_CONFIG` |

### Colonnes vérifiées de `ORGE_CONFIG` (`t101g00`, `95 × 28` o `@0x001C`)

- `col[0]` : hash unique de la patrouille (`u32`) ;
- `col[1]` : index de trajet (`0, 10, 20, ..., 720`) ;
- `col[2]` : **délai d'apparition en secondes** après le début de la Terreur (`0, 5, 6, 7, 13, 15, 30, 38, 48, 60, 65, 80, 90` sur `t101g00`) ;
- `col[3]` : drapeau/comportement (`7` ou `8`) ;
- `col[4]` : **type de guetteur** (`0xB066727B` = `64` Égaroni, `0x48CF24A8` = `31` Suspicioni sur `t101g00`, conforme aux `64 + 31` rondes documentées).
