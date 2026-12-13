# 12 — Stats cachées, attitudes, EXP et Yo-kai possédés

**Statut : ✅** — disposition des Yo-kai en sauvegarde (section `0x07`),
**formule exacte d'interpolation cubique des stats (`lv 1..99`, vérifiée 9/9 à
l'entier près sur `ywcmp/before.bin`)**, bonus de croissance des 8 attitudes
(`CHARA_GROW_PARAM_BREED_INFO`), courbes de niveaux des compétences
(`SKILL_GROWTH_INFO`), évolutions (`CHARA_EVOLVE_INFO`) et affinités
élémentaires prouvés sur fichiers et dans `.code`.

## Yo-kai possédés en sauvegarde (section `0x07`)

Portée en RAM par le singleton fixe **`0x005C7A18`** (`*(*0x005C7A18 + 0x10)`,
voir [04](04-ram.md)) et enregistrée à **`0x1D08`** dans `game1.yw` déchiffré :
**241 emplacements × 92 octets (`0x5C`)** = `22 172` octets exacts (voir aussi
[05](05-save.md)).

| Offset | Type | Champ | Vérification (`ywcmp/before.bin`, 9 Yo-kai) |
|---|---|---|---|
| `+0x00` | `u16, u16` | `num1`, `num2` | identifiant interne cité par la roue d'équipe (`0x0A`) |
| `+0x04` | `u32` | `ParamHash` | jointure directe sur `chara_param_0.02.cfg.bin` (`+0x14`) |
| `+0x08` | `char[36]` | Surnom UTF-8 | `00` = nom par défaut |
| `+0x2C` | `u16, u8, u8` | Attaque : usages, niveau (`1..10`), flag | ex. `(usages, lv 2)` |
| `+0x30` | `u16, u8, u8` | Technique : usages, niveau (`1..10`), flag | ex. `(usages, lv 2)` |
| `+0x34` | `u16, u8, u8` | Âmultime : usages, niveau (`1..10`), flag | ex. `(usages, lv 2)` |
| `+0x38` | `u32` | Expérience accumulée | ex. `83`, `87`, `125` |
| `+0x3C` | `u16, u16` | PV actuels, jauge d'âme | ex. `58`, `48`, `70` |
| `+0x40` | `u8[5]` | **IV de base / entraînement** (PV, FOR, ESP, DÉF, VIT) | ex. `[0, 0, 0, 0, 7]`, `[3, 0, 0, 0, 2]` |
| `+0x45` | `u8[5]` | **IV innés** (PV, FOR, ESP, DÉF, VIT) | **somme = 10** sur 9/9 Yo-kai (ex. `[1, 4, 1, 1, 3]`) |
| `+0x4A` | `u8[5]` | **Bonus de niveau et d'attitude** (PV, FOR, ESP, DÉF, VIT) | ex. `[3, 3, 0, 0, 0]`, `[0, 2, 0, 0, 2]` |
| `+0x4F` | `u8` | Compteur d'entraînement | `0` sur la sauvegarde de début |
| `+0x54` | `u8` | Niveau (`1..99`) | ex. `1`, `4`, `7`, `8` |
| `+0x55` | `u8` | Attitude (`1..8`) | initialisée depuis `chara_param +0x34` (voir [03](03-tables.md)) |
| `+0x58` | `2 × u16` | Compteurs de combats | — |

## Bonus de croissance des 8 attitudes (`CHARA_GROW_PARAM_BREED_INFO`)

Dans `chara_param_0.02.cfg.bin` (`0x19F28`, **8 entrées × 52 octets**), chaque
attitude `1..8` porte 5 paires `(min, max)` correspondant à **PV, FOR, ESP, DÉF,
VIT** — chaque attitude distribue exactement **2 points min / 8 points max** :

| Attitude | Offset | PV `(min, max)` | FOR `(min, max)` | ESP `(min, max)` | DÉF `(min, max)` | VIT `(min, max)` |
|---|---|---|---|---|---|---|
| `1` | `0x19F28` | `0, 0` | **`2, 8`** | `0, 0` | `0, 0` | `0, 0` |
| `2` | `0x19F5C` | `0, 0` | `0, 0` | **`2, 8`** | `0, 0` | `0, 0` |
| `3` | `0x19F90` | `0, 0` | `0, 0` | `0, 0` | **`2, 8`** | `0, 0` |
| `4` | `0x19FC4` | `0, 0` | `0, 0` | `0, 0` | `0, 0` | **`2, 8`** |
| `5` | `0x19FF8` | `0, 0` | `0, 0` | **`1, 4`** | **`1, 4`** | `0, 0` |
| `6` | `0x1A02C` | **`1, 4`** | `0, 0` | `0, 0` | `0, 0` | **`1, 4`** |
| `7` | `0x1A060` | `0, 0` | **`1, 4`** | **`1, 4`** | `0, 0` | `0, 0` |
| `8` | `0x1A094` | **`2, 8`** | `0, 0` | `0, 0` | `0, 0` | `0, 0` |

## Progression des compétences (`SKILL_GROWTH_INFO`, niv. 1 à 10)

Dans `skill_config_0.04.cfg.bin` (`0x098E4`, **9 courbes × 136 octets** = 30
entiers par courbe = 3 tableaux de 10 valeurs pour les niveaux `1..10`) :

| Courbe | Offset | Usages requis (niv. 1 → 10) | Puissance (niv. 1 → 10, en %) | Coût / charge (niv. 1 → 10, en %) |
|---|---|---|---|---|
| `0` | `0x098E4` | `0, 30, 50, 70, 90, 120, 150, 180, 210, 250` | `100 → 450 %` (`+39 %/niv.`) | `100 %` fixe |
| `1` | `0x0996C` | `0, 50, 70, 100, 130, 160, 200, 250, 300, 350` | `100 → 220 %` | `100 %` fixe |
| `2` | `0x099F4` | `0, 60, 80, 110, 150, 190, 240, 300, 350, 400` | `100 → 150 %` | `100 %` fixe |
| `3` | `0x09A7C` | `0, 10, 15, 20, 25, 30, 40, 50, 60, 70` | `100 → 262 %` (`+18 %/niv.`) | `100 %` fixe |
| `4` | `0x09B04` | `0, 12, 20, 30, 40, 50, 60, 70, 85, 100` | `100 → 220 %` | `100 %` fixe |
| `5` | `0x09B8C` | `0, 20, 30, 40, 50, 60, 80, 100, 130, 150` | `100 → 150 %` | `100 %` fixe |
| `6` | `0x09C14` | `0, 5, 10, 20, 25, 30, 40, 50, 60, 70` | `100 %` fixe | **`100 → 75 %`** *(charge d'Âmultime)* |
| `7` | `0x09C9C` | `0, 10, 20, 30, 40, 50, 60, 70, 85, 100` | `100 %` fixe | **`100 → 70 %`** *(charge d'Âmultime)* |
| `8` | `0x09D24` | `0, 15, 30, 40, 50, 60, 80, 100, 130, 150` | `100 %` fixe | **`100 → 65 %`** *(charge d'Âmultime)* |

## Stats de base, courbes et évolutions dans `chara_param_0.02.cfg.bin`

Rappel des champs mesurés dans `CHARA_PARAM_INFO` (398 entrées × 224 o, voir
[03](03-tables.md)) :

- **Stats minimales (niv. 1) :** `+0x20` `MinHP`, `+0x24` `MinStrength`,
  `+0x28` `MinSpirit`, `+0x2C` `MinDefense`, `+0x30` `MinSpeed`.
- **Affinités élémentaires (`f32`) :** `+0x5C` Feu, `+0x60` Glace, `+0x64`
  Terre, `+0x68` Foudre, `+0x6C` Eau, `+0x70` Vent (ex. `0x3FA66666` = `1,3f`
  sur faiblesse).
- **Courbes de croissance (`0..5`) :** `+0xA8` `GrownHP`, `+0xAC`
  `GrownStrength`, `+0xB0` `GrownSpirit`, `+0xB4` `GrownDefense`, `+0xB8`
  `GrownSpeed`.
- **Courbe d'EXP (`0..6`) :** `+0xBC` `ExperienceCurve`.
- **Évolutions par niveau :** `+0xD4` `EvolveOffset` (`-1` si aucune), indexant
  `CHARA_EVOLVE_INFO` (`0x1A0DC`, **15 entrées × 16 octets** : `(u32 level, u32 target_param_hash)`).
- **Fusions (Synthèse) :** `data/res/shop/combine_config.cfg.bin` dans
  `yw1_a.fa` (`0x214719C0`, `1 760` octets).

## Formule exacte d'interpolation des stats (`FUN_00370cac`, `0x00370CAC`)

`FUN_00370cac(out_stats[5], lv, param_hash, iv_base[5], iv_innate[5], bonus[5])`
calcule les **5 stats (PV, FOR, ESP, DÉF, VIT)** à partir de `chara_param`
(`+0x08` = 5 `u16` `MinStat`, `+0x12` = 5 `u8` `GrownStat` dans `0..4`) et des
constantes du pool `0x00370F54..0x00370F84` :

- $t = \text{lv} - 1$, $u = 98 - t = 99 - \text{lv}$, $98^2 = 9604$ (`0x46161000`), $1/98 = 0{,}0102041$ (`0x3C272F05`).
- $B = \text{base} + \text{ivB} + (\text{ivI} \ \&\ \text{0xF})$, $B' = B + (\text{ivI} \gg 4)$.
- Échelle $s = 0{,}1$ (`0x3DCCCCCD`) pour les **PV** (`i == 0`), $s = 0{,}05$ (`0x3D4CCCCD`) pour **FOR/ESP/DÉF/VIT** (`i = 1..4`).
- Terme initial $\text{init} = B$ pour les **PV**, $\text{init} = 0{,}1 \times \text{base}$ pour **FOR/ESP/DÉF/VIT**.
- Bonus d'attitude/niveau : $\text{bon} \times (1 + \text{lv} / 198)$ (`0x3BA57EB5` = `0.00505051`).
- Les **5 courbes de croissance (`GrownStat = 0..4`)** :

| Courbe | Profil | Polynôme $g(\text{lv})$ |
|---|---|---|
| `0` | Linéaire | $\text{lv}$ |
| `1` | Précoce forte | $99 - \left(\frac{0{,}5\,u^3}{9604} + \frac{0{,}25\,u^2}{98} + 0{,}25\,u\right)$ |
| `2` | Précoce douce | $99 - \left(\frac{0{,}1\,u^3}{9604} + \frac{0{,}45\,u^2}{98} + 0{,}45\,u\right)$ |
| `3` | Tardive douce | $\frac{0{,}1\,t^3}{9604} + \frac{0{,}45\,t^2}{98} + 0{,}45\,t + 1$ |
| `4` | Tardive forte | $\frac{0{,}5\,t^3}{9604} + \frac{0{,}25\,t^2}{98} + 0{,}25\,t + 1$ |
| `5` *(boss)* | Fixe | retourne `base` directement (plafond PV `9999` = `0x270F`) |

$$\text{Stat}(\text{lv}) = \min\!\left(999,\;\left\lfloor \text{init} + \text{bon} \times \left(1 + \frac{\text{lv}}{198}\right) + B' \times s \times g(\text{lv}) \right\rfloor\right)$$

**Preuve croisée (`ywcmp/before.bin`, 9/9 Yo-kai exacts à l'entier près) :**

| Slot | Niv. | `MinHP` | Courbe | `ivB` | `ivI` | `bon` | PV sauvegarde | `FUN_00370cac` |
|---|---|---|---|---|---|---|---|---|
| `0` | 8 | 24 | 2 | 0 | 1 | 3 | **58** | **58** |
| `1` | 8 | 26 | 0 | 0 | 1 | 0 | **48** | **48** |
| `2` | 8 | 30 | 2 | 0 | 2 | 0 | **70** | **70** |
| `3` | 8 | 24 | 0 | 3 | 2 | 2 | **54** | **54** |
| `4` | 7 | 30 | 2 | 0 | 4 | 0 | **70** | **70** |
| `5` | 8 | 30 | 0 | 0 | 3 | 2 | **61** | **61** |
| `6` | 4 | 25 | 2 | 0 | 1 | 0 | **41** | **41** |
| `7` | 1 | 38 | 1 | 0 | 2 | 0 | **44** | **44** |
| `8` | 1 | 35 | 2 | 0 | 1 | 0 | **39** | **39** |

## Courbes d'expérience (`FUN_002a46d0`, `0x002A46D0`)

`FUN_002a46d0(lv)` calcule l'EXP requise pour passer de `lv - 1` à `lv`
(`2 <= lv <= 99`) à partir de `c = *(u8 *)(chara_param + 0x60)` (`col[42]` à
`+0xBC` dans `chara_param_0.02.cfg.bin`, `0..6`) et du tableau de **7 coefficients
flottants à `0x004D6734`** :

| `ExperienceCurve` | Coefficient (`0x004D6734`) | Entrées dans `0.02` (`398`) |
|---|---|---|
| `0` | `1.00f` | `202` |
| `1` | `0.80f` | `0` *(inutilisée)* |
| `2` | `0.87f` | `38` |
| `3` | `0.94f` | `40` |
| `4` | `1.06f` | `63` |
| `5` | `1.13f` | `48` |
| `6` | `1.20f` | `7` |

$$\text{EXP}(L - 1 \to L) = \left\lfloor \text{coeff}[c] \cdot L^3 - \text{coeff}[c] \cdot (L - 1)^3 \right\rfloor$$

*(Sur `lv < 2` ou `lv > 99`, `FUN_002a46d0` retourne `0`.)*

## Pistes d'approfondissement

- **Tables de synthèse détaillées** (`data/res/shop/combine_config.cfg.bin`, `0x214719C0`).
