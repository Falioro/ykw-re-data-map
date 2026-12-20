# 14 — Insectes et pêche (`WatchAnalyze`)

**Statut : ✅** — tables globales (`watchmap_common_0.12e.cfg.bin`,
`ITEM_CREATURE` dans `item_config_0.05d.cfg.bin`), presets par carte
(`t101g00_watchmap_0.02j.cfg.bin`), script actif (`WatchAnalyze_Common_008h.xq`)
et logique de la roue de capture (`FUN_003899ec`, `0x003FAA24`, `FUN_0039075c`,
`FUN_0038ee20`) prouvés sur fichiers et dans `.code`.

## Tables dans `yw1_a.fa`

| Fichier dans `yw1_a.fa` | Offset ARC0 (abs.) | Taille | Arbres principaux (`compte × pas`) |
|---|---|---|---|
| `data/res/map/watchmap_common_0.12e.cfg.bin` | `0x20373334` | 11 904 o | `WM_YOKAI_DIFFICULTY` (`24 × 96 o @0x001C`), `WM_OBJECT_DIFFICULTY` (`30 × 84 o @0x0930`), `WM_MAP_ATTR` (`17 × 84 o @0x131C`), `WM_YOKAI_INFO` (`108 × 24 o @0x18C4`), `WM_INSECT_INFO` (`14 × 40 o @0x22F8`), `WM_FISH_INFO` (`16 × 36 o @0x253C`), `WM_ITEM_INFO` (`44 × 20 o @0x2790`), `WM_MAX_NUM_INFO` (`14 × 12 o @0x2B14`) |
| `data/res/item/item_config_0.05d.cfg.bin` | `0x20354408` | 45 376 o | `ITEM_CREATURE` (`0xE2DC2279`, **`60 × 88 o @0x7A8C`** : `28` insectes `14 × 2` + `32` poissons `16 × 2`, normal & Rare ★) |
| `data/res/map/t101g00/t101g00_watchmap_0.02j.cfg.bin` | `0x206B84BC` | 30 832 o | 4 ensembles : `WM_YOKAI_PRESET_*`, `WM_INSECT_PRESET_*` (`4×28 o`, `40×20 o`, `319×28 o`), `WM_FISH_PRESET_*` (`4×28 o`, `8×20 o`, `28×28 o`), et objets ramassables (`1×20 o`, `8×20 o`, `163×28 o`) |
| `seq/watchanalyze/WatchAnalyze_Common_008h.xq` | `0x2223B610` | 26 432 o | Script actif de recherche & capture (référencé à `0x005B978E` dans `.code`) |

### Prix et variantes Rare ★ (`ITEM_CREATURE`, `WM_INSECT_INFO`, `WM_FISH_INFO`)

- **`WM_INSECT_INFO` (`14 × 40 o @0x22F8`, `pc=8`, chargé à `0x003F98D4..0x003F995C` en struct runtime de `24` o) :** `col[0]` = item normal (`+0x00`),
  `col[6]` = item Rare ★ (`+0x10`), `col[4]` = CRC vers `WM_OBJECT_DIFFICULTY` (`+0x0C` via `0x0048796C`),
  `col[5]` = `u16` chargé à `+0x08` (`0x003F9920`, vaut `70` sur les 3 cigales, `0` ailleurs).
- **`WM_FISH_INFO` (`16 × 36 o @0x253C`, `pc=7`, chargé à `0x003F95CC..0x003F9658` en struct runtime de `20` o) :** `col[0]` = item normal (`+0x00`),
  `col[4]` = item Rare ★ (`+0x0C`), `col[2]` = CRC vers `WM_OBJECT_DIFFICULTY` (`+0x08` via `0x0048796C`),
  `col[6]` = drapeau `u8` chargé à `+0x07` (`0x003F9654`, vaut `1` sur Huchon géant / Têtes-de-serpent / Marlin, `0` ailleurs).
- **`ITEM_CREATURE` (`60 × 88 o @0x7A8C`) :** `col[10]` est le **prix de revente**
  (`54..2400` pour les insectes, `108..4800` pour ★ ; `60..3000` et `120..6000`
  pour les poissons), et `col[11]` la **valeur nominale** (`180..8000` /
  `200..10000`, soit `col[10] = 0,3 × col[11]`, doublés sur les variantes ★).

## Roue de capture et calcul des chances (`FUN_003899ec`, `0x003FAA24`, `FUN_0039075c`)

Le script `WatchAnalyze_Common_008h.xq` communique avec le dispatcher natif
`cmd_2110` **`FUN_003899ec`** (vtable `0x005B4510`) ; à ne pas confondre avec
`FUN_003a6d00` (`0x005B4A58`), qui gère la lentille et les Yo-kai Spots
(`FUN_003a8280` marque un Yo-kai *Vu* dans le Médallium).

### 1. Construction d'une entrée de difficulté (`0x003FAA24`)

`0x003FAA24` lit `WM_OBJECT_DIFFICULTY` (`84 o`, `18` champs) vers une
structure runtime de **`28` (`0x1C`) octets** :

- `+0x00` : identifiant ; `+0x04` : `u16 = 32` ;
- `+0x06` : **`col[16]`** = taux de base **Rare ★ (%)** (`12, 16, 18, 20, 24`) ;
- `+0x07` : **`col[17]`** = taux **sirop / appât (%)** (`8`) ;
- `+0x08` : vitesse de rotation de base `col[2] × (π / 180)` (`0x003FAB80`, ex. `660°/s` → `11,519` rad/s) ;
- `+0x0C` : accélération `(col[3] - col[2]) × (π / 180)` (ex. `(780 - 660)°/s` → `2,094` rad/s) ;
- `+0x10..+0x1B` : **`col[4..15]`** = **12 longueurs alternées** `vide (0), touche (1), vide (0), ...` formant les 12 secteurs de la roue.

### 2. Génération de la roue et case Or ★ (`case 53` → `FUN_0039075c`, `__WM_OnTapObject_Catch[607]`)

1. Lit les 12 longueurs `col[4..15]` et répartit aléatoirement les `12 - sum`
   cases manquantes dans les zones `vide (0)` (`0x003908D8..0x003908F8`).
2. Déroule les 12 cases sur la roue à partir d'une rotation initiale aléatoire
   `rand(12)` (`0x00390900..0x00390988`).
3. Tire **`rand(100) < col[16]`** (`12 %` à `24 %`, `0x0039098C..0x0039099C`) :
   en cas de succès, mélange `[0..11]`, remplace **une case `touche (1)` par
   `2` (Or ★)** et positionne la variable script `g22 = 1` (`0x00390A1C..0x00390A50`).
4. Dans `__WM_OnTapObject_Catch[632..644]`, si `g22 == 0` et que `cmd_1101(8)`
   est vrai (`0x001682A8 → 0x003005FC`, test du bit `8` = `0x100` parmi les `14`
   boutons `0..13` du pad dans `[r0 + 0xBC]`, verrouillé si `[r3 + 0x1D] != 0`),
   force `g22 = 1` et place `2` sur une case aléatoire.
   À l'arrêt du curseur sur une case `0` adjacente à `> 0`, le jeu accorde
   **`1/8`** de chance (`cmd_520(8) == 0`) de glisser sur la case gagnante.
5. **Mélasse / Appât (`case 56` → `FUN_0038ee20`, `WM_UseItem[1128]`) :** tire
   `rand(100) < col[17]` (`8 %`).
