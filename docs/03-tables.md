# 03 — Les tables de données

**Statut : ✅** — comptes, tailles, jointures, invariants, champs `11..17` de
`chara_base_0.04j`, rôle exact de `+0x34` / `+0x80` et identification des
16 pièces nommées de `CAPSULE_RATE_DATA` sont vérifiés dans `code.bin` et
`item_config_0.05d.cfg.bin`. Seuls certains champs résiduels (`Unk7..9/11/12/18`
et `chara_base` `18..23`) restent à tracer. Voir « Ce qui reste, et pourquoi » en
fin de page.

Les trois fichiers ci-dessous suivent le [format CfgBin](02-cfgbin.md). Les
chiffres sont ceux de la version **européenne** et sont revérifiés par
`tools/validate.py`.

---

## `capsule_config.cfg.bin` — machine à capsules

`data/res/capsule/capsule_config.cfg.bin` · 24 032 octets

- nombre annoncé à `+0x00` : **681** → nœuds au total, **pas** des capsules ;
- premier arbre **`CAPSULE_CONFIG_INFO`**, hash **`0x8E7C5F77`**, compte à `0x18` :
  **359 entrées** de **52 octets**, à partir de `0x1C`.

```
+0x00  u32  hash d'arbre        0x8E7C5F77
+0x04  u32  descripteur de type 0x1555550B  (11 champs Int)
+0x08  u32  RewardID
+0x0C  u32  IsItem              0 = Yo-kai, 1 = objet
+0x10  u32  ParamID \ ItemID
+0x14  u32  CapsuleBefriendID
+0x18  u32  1                   (constante)
+0x1C  u32  0                   (constante)
+0x20  u32  ColorPercentageA
+0x24  u32  ColorPercentageB
+0x28  u32  ColorPercentageC
+0x2C  u32  ColorPercentageD
+0x30  u32  ColorPercentageE
```

Première entrée : `RewardID 0x85BCF84D`, `IsItem 0`, `ParamID 0xAD283FB7`,
`CapsuleBefriendID 0x61925B18`, A..E = `0, 100, 0, 0, 0`.

Le nom de l'arbre n'était pas `CAPSULE_ITEM_INFO` : `crc32("CAPSULE_ITEM_INFO")`
vaut `0x3CA9E440`. La table des chaînes du fichier donne le vrai nom,
`CAPSULE_CONFIG_INFO`.

**Invariant** : `A + B + C + D + E == 100`, vérifié sur **359/359**.
C'est le test le plus rapide pour savoir si un parseur est aligné.

Après le marqueur `0xFFFFFF00` de fin d'arbre (`0x4908`) viennent **17 listes de
lots**, chacune encadrée par `CAPSULE_RATE_DATA_BEGIN` (`0x9B0BF14A`) et un
marqueur de fin (`0x99DC9304`), et composée de nœuds `CAPSULE_RATE_DATA`
(`0x6DE7D080`, 16 octets : `RewardID` puis poids).

| Listes | Lots par liste | Somme des poids |
|---|---|---|
| 8 | 25 | 100 |
| 1 | 24 | 100 |
| 1 | 21 | 100 |
| 2 | 17 | 100 |
| 5 | 1 | 1 |

**284 lots** au total. Les cinq listes à un seul lot ont un poids de `1` : ce
sont des récompenses forcées, pas des tirages. Les douze autres somment à 100,
ce qui donne directement la probabilité de chaque lot.

Chaque liste s'ouvre sur un nœud à trois champs : un identifiant (`0x9A89BF7C`
pour la première), `0`, et le nombre de lots. Ces identifiants sont des **hashes
d'objets** : celui de la liste 0 est la **pièce rouge**, retrouvé dans
l'inventaire de la sauvegarde avec une quantité de `84` — voir « La liste 0 de
`CAPSULE_RATE_DATA` est la pièce rouge », plus bas.

Ces listes ne sont pas une découverte isolée : le nombre de lots par liste
(25, 21, 17) recoupe exactement les pages « Crank-a-kai » de Mt. Wildwood pour
les pièces standard, celle à 21 lots et celle à 17 lots.

---

## `chara_param_*.cfg.bin` — paramètres des Yo-kai

`data/res/character/chara_param_0.01.cfg.bin` · 105 488 octets (non compressé)
`data/res/character/chara_param_0.02.cfg.bin` · 107 968 octets

**Le jeu lit la `0.02`** — et elle est bien dans l'archive, à l'offset
`0x202F2390` : **704** nœuds, table de chaînes à `0x1A380`, **398 entrées de
224 octets**. Nos deux extractions (`chara_param_0.01.cfg.bin` : 3 octets,
`chara_param_0.02.cfg.bin` : 0 octet) sont cassées, et c'est ce qui a fait
croire un moment que la `0.02` n'était pas un CfgBin : le tampon de
107 968 octets examiné alors ne venait pas de cet offset.

Les deux révisions partagent le **même début d'enregistrement** (`+0x14` =
`ParamHash`, `+0x34` = **`Attitude`** initiale `1..8`) et diffèrent par la taille :

| | `0.01` | `0.02` |
|---|---|---|
| Nœuds | 700 | 704 |
| Entrées | 394 | 398 |
| Taille d'entrée | 220 | 224 |
| Champs | 50 | 51 (un `u32` de plus à `+0xDC`) |

Le champ supplémentaire est **ajouté à la fin**, pas inséré : en alignant
l'entrée de Woko des deux révisions, les 49 premiers champs coïncident et seul
le 51ᵉ n'existe qu'en `0.02`. Les stats, elles, ont été rééquilibrées
(`MinHP` 30 → 29, `MinStrength` 25 → 27, `MinDefense` 18 → 17).

Les différences de données ne se limitent pas aux stats : les entrées **238 à
241** ont `+0x34 = 7` en `0.01` et **`1` en `0.02`**. C'est là toute
l'explication de l'écart « 7 → 1 » observé en mémoire — le jeu charge la `0.02`.

- nombre annoncé à `+0x00` : **700** → nœuds de **tous** les arbres du fichier ;
- premier arbre `CHARA_PARAM_INFO`, hash **`0x4BC0A14A`**, compte à `0x18` :
  **394 entrées** de **220 octets**, à partir de `0x1C` (fin `0x152B4`) ;
- les cinq arbres suivants sont listés ci-dessous, avec leurs offsets mesures.

Les six arbres du fichier, localisés par le CRC32 de leur nom — la table des
noms à `0x199D0` les liste tous :

| Arbre | `_BEGIN` | `_END` |
|---|---|---|
| `CHARA_PARAM_INFO` | `0x10` | `0x152B4` |
| `BOSS_CHARA_INFO` | `0x152BC` | `0x1956C` |
| `BOSS_PARTS_INFO` | `0x152CC` | `0x15364` |
| `CHARA_GROW_PARAM_BREED_INFO` | `0x19574` | `0x19720` |
| `CHARA_EVOLVE_INFO` | `0x19728` | `0x19824` |
| `CHARA_FRIEND_RATE_INFO` | `0x1982C` | `0x199C4` |

`0x1C + 394 × 220 = 0x152B4` : les 394 entrées tombent exactement sur la
frontière de l'arbre, ce qui valide d'un coup le nombre d'entrées et la taille
de 220 octets. Le nœud de fermeture y commence (`0xDDD7A899` =
`crc32("CHARA_PARAM_INFO_END")`, puis `0xFFFFFF00`).

```
+0x00  0x14 octets   descripteur de champs (masque de types, 0x5555…)
+0x14  50 × u32      champs, dans l'ordre ci-dessous (0x14 + 50×4 = 220)
```

| # | Offset | Champ | # | Offset | Champ |
|---|---|---|---|---|---|
| 0 | `+0x14` | `ParamHash` | 25 | `+0x78` | `Unk8` |
| 1 | `+0x18` | `BaseHash` | 26 | `+0x7C` | `Unk9` |
| 2 | `+0x1C` | **`Tribe`** | 27 | `+0x80` | `Unk10` |
| 3 | `+0x20` | `MinHP` | 28 | `+0x84` | `AbilityHash` |
| 4 | `+0x24` | `MinStrength` | 29 | `+0x88` | `Money` |
| 5 | `+0x28` | `MinSpirit` | 30 | `+0x8C` | `Experience` |
| 6 | `+0x2C` | `MinDefense` | 31 | `+0x90` | `Drop1Hash` |
| 7 | `+0x30` | `MinSpeed` | 32 | `+0x94` | `Drop1Rate` |
| 8 | `+0x34` | **`Attitude`** (`sys_personal_ai_%02d`) | 33 | `+0x98` | `Drop2Hash` |
| 9 | `+0x38` | `AttackHash` | 34 | `+0x9C` | `Drop2Rate` |
| 10 | `+0x3C` | `AttackPercentage` (Int, 0–100) | 35 | `+0xA0` | `Unk11` |
| 11 | `+0x40` | `TechniqueHash` | 36 | `+0xA4` | `Unk12` |
| 12 | `+0x44` | `TechniquePercentage` (Int) | 37 | `+0xA8` | `Unk13` |
| 13 | `+0x48` | `InspiritHash` | 38 | `+0xAC` | `Unk14` |
| 14 | `+0x4C` | `InspiritPercentage` (Int) | 39 | `+0xB0` | `Unk15` |
| 15 | `+0x50` | `GuardHash` | 40 | `+0xB4` | `Unk16` |
| 16 | `+0x54` | `GuardPercentage` (Int) | 41 | `+0xB8` | `Unk17` |
| 17 | `+0x58` | `Unk7` | 42 | `+0xBC` | `ExperienceCurve` |
| 18 | `+0x5C` | dégâts Feu (Int ou Float) | 43 | `+0xC0` | `Quote1` |
| 19 | `+0x60` | dégâts Glace (Int ou Float) | 44 | `+0xC4` | `Quote2` |
| 20 | `+0x64` | dégâts Terre (Int ou Float) | 45 | `+0xC8` | `Quote3` |
| 21 | `+0x68` | dégâts Foudre (Int ou Float) | 46 | `+0xCC` | `BefriendQuote` |
| 22 | `+0x6C` | dégâts Eau (Int ou Float) | 47 | `+0xD0` | `Unk18` |
| 23 | `+0x70` | dégâts Vent (Int ou Float) | 48 | `+0xD4` | `EvolveOffset` |
| 24 | `+0x74` | `SoultimateHash` | 49 | `+0xD8` | **`MedaliumOffset`** |

> **Les types sont dans le descripteur, et ils ne sont pas fixes.** Les 16
> octets à `+0x04` commencent par le nombre de champs (`0x32` = 50) puis
> donnent 2 bits par champ (`01` = `Int`, `10` = `Float`, `00` = `String`).
> Décodé sur les 394 entrées, cela donne **47 descripteurs différents** : le
> type est choisi **par entrée**, pas par colonne. Sur l'entrée de Woko, un
> seul champ est un `Float` — `#18` (`+0x5C`) — et il vaut `0.7`. Les champs
> `#10`, `#12`, `#14`, `#16` sont des `Int` (60, 25, 10, 5) : les lire en
> `f32` donne des dénormaux, pas des pourcentages.
>
> L'ordre des champs vient du modèle `Charaparam` d'
> [Albatross](https://github.com/Tiniifan/Albatross) (`Games/YW1/Logic`), et les
> noms de `MyTags`. Les deux concordent : après les cinq statistiques vient
> `Unk1`, que MyTags nomme `FriendRateDescriptor`.

Exemples vérifiés :

| Yo-kai | n° | tribu | `Unk1` | Médallium | stats |
|---|---|---|---|---|---|
| Woko | 0 | 1 — Vaillant | 1 | `+0xD8` = 1 | 30, 25, 19, 18, 26 |
| Jibanyan | 90 | 4 — Mignon | 1 | `+0xD8` = 93 | 30, 19, 21, 23, 35 |
| Komasan | 103 | 4 — Mignon | 2 | `+0xD8` = 99 | 25, 22, 30, 23, 27 |
| Corniot | 121 | 7 — Sinistre | 5 | `+0xD8` = 169 | 24, 25, 23, 20, 25 |

### `+0x1C` est la tribu, pas une classe de rareté

Huit tribus, numérotées `1` à `8` : Vaillant, Mystérieux, Costaud, Mignon,
Bienveillant, Sombre, Sinistre, Insaisissable. Vérifié contre la liste du
Médallium : Jibanyan et Komasan sont Mignons (`4`), Corniot est Sinistre (`7`).

### `+0x34` : **l'attitude initiale** (`sys_personal_ai_%02d`, `1..8`), pas la classe de recrutement

**Résolu par décompilation (21/11).** MyTags le nomme `FriendRateDescriptor` et
Albatross le laisse en `Unk1` ; ni l'un ni l'autre n'expliquait les valeurs
`1..8`. Le champ est un **octet** recopié tel quel en RAM, qui fixe
l'**attitude initiale** (`sys_personal_ai_%02d`) attribuée au Yo-kai.

**Pourquoi ce n'est pas la classe de recrutement.** Le descripteur à six nibbles
est au champ **#27 (`+0x80`)**, et `+0x34` ne concorde avec son premier nibble
que sur **136 entrées sur 394**. [07](07-friend-rate.md) mesure la classe sur
`+0x80`, où les 97 boss portent aussi `0`.

Distribution sur les 394 entrées (`0.01`) :

| Valeur | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Entrées | 97 | 109 | 83 | 18 | 23 | 42 | 14 | 7 | 1 |

Sur la `0.02` (398 entrées) : `0` (97), `1` (115), `2` (83), `3` (18), `4` (23),
`5` (43), `6` (15), `7` (3), `8` (1). Les 97 entrées à `0` correspondent aux
boss non recrutables (Médalliums **224 à 242**).

**Chaîne exacte dans `code.bin` :**

- **Table runtime réelle** : `"data/res/character/chara_param_0.02.cfg.bin"`
  (`0x005b8679`, pointeur `0x005c7fc4`) charge dans le gestionnaire
  **`0x005c7a90`** (`FUN_00442ac0` → `FUN_00392e98` → `FUN_003b7c80`).
  `FUN_003c7604` alloue les enregistrements au pas de **`0x84` (132 octets)**,
  `FUN_003c6900` parse les champs et `FUN_003c6f40` trie la table. *(À ne pas
  confondre avec `0x005c7bb8` / `FUN_002acc18`, au pas `0xe4`, qui porte les
  commandes/compétences de combat `"seq/battle/spcmnd/%s"` dans `FUN_00421dd4`.)*
- **Offset runtime** : `FUN_003c6900` écrit dans la structure de `0x84` octets :
  `+0x00` `ParamHash`, `+0x04` `BaseHash`, `+0x08..+0x10` `MinHP..MinSpeed` en
  `u16`, `+0x17` `Tribe` (`u8`), **`+0x18` `Attitude` (`u8`, champ `#8`)** et
  **`+0x1C` `ScoutableHash` (`u32`, champ `#27`, relu tel quel par
  `FUN_00486468` en [07](07-friend-rate.md))**. *(Note : `FUN_002af20c` à
  `0x002AF240` lit `ldr r1, [r0, #0xdc]` sur `0x005c7bb8` au pas `0xe4`, pas sur
  `0x005c7a90`.)*
- **Copie à la création / évolution** : à l'obtention d'un Yo-kai
  (`FUN_002af018`) et lors d'une fusion/évolution (`FUN_00361dc4`), le jeu
  recopie `*(u8 *)(chara_param + 0x18)` dans **`*(u8 *)(unit + 0x59)`** — qui
  correspond au champ `attitude` de la section `0x07` (`+0x55`, voir
  [05](05-save.md)).
- **Usages directs de `+0x59`** :
  - `FUN_00382bc4` formate **`"sys_personal_ai_%02d"`** avec `*(u8 *)(unit + 0x59) - 1` ;
  - `FUN_00338e44` applique un `switch` sur `1..12` pour distribuer les **bonus
    d'EV d'attitude** (plafond `20`, `+0x4e..+0x52`, `+1/+1` pour `1..6` et
    `12`, `+2` sur une stat pour `7..11`) ;
  - `FUN_0040c924` / `FUN_0040cf80` lisent et modifient `+0x59` lors de
    l'utilisation des **livres d'attitude** (objets de catégorie `'8'`) ;
  - `FUN_00286214` copie `*(unit + 0x59)` vers l'acteur de combat à `+0x132`.

**Pourquoi les tests LayeredFS précédents n'avaient rien montré.** Changer
`Jibanyan` (`1 → 8`) dans le `.cfg.bin` ne modifie pas une sauvegarde déjà
créée (`+0x59` n'est copié qu'à l'acquisition ou l'évolution), et mettre
`Corniot` à `0` n'empêche ni l'apparition ni le recrutement parce que `FUN_001e1880`
ne lit pas ce champ (rectification ci-dessous et dans [99](99-impasses.md)).

L'effet du nombre d'exemplaires possédés (`1/8` → `1/32` → …) n'est **pas** dans
cette table : elle n'a qu'une ligne par classe.

**Il est dans `func_6`, et c'est la formule de la documentation publique.**
Désassemblage relevé en [07](07-friend-rate.md) — le troisième argument **est**
le nombre d'exemplaires possédés :

```asm
0x00486468  cmp   r2, #5              ; r2 = exemplaires possédés
0x0048646c  bhi   0x004864ac          ; > 5  ->  NULL
0x00486478  rsb   r2, r2, #0
0x0048647c  ldr   r1, [r1, #0x1c]     ; descripteur à six nibbles
0x00486484  add   r2, r3, r2, lsl #2  ; 28 - 4*exemplaires
0x00486488  lsr   r1, r1, r2
0x00486490  and   r1, r1, #0xf        ; classe
```

La classe vaut donc `(descripteur >> (28 − 4 × exemplaires)) & 0xF`, et la ligne
se lit à `base + 18 × classe`. Plus on possède d'exemplaires, plus on lit un
nibble bas : c'est exactement l'effet `1/8 → 1/32`. **Résolu.**

> **Correction (15/11).** Une version précédente de ce paragraphe affirmait que
> le troisième argument était un index de nibble et que `func_6(table, param,
> owned)` était une signature inventée. C'était faux : la fonction prend bien le
> nombre d'exemplaires, et c'est ce nombre qui **choisit** le nibble. La lecture
> de la décompilation seule (`>> (param_3 * −4 + 0x1c)`) ne montrait pas le lien ;
> le désassemblage de 07 le montre.

### Quatre révisions de `chara_base`

L'archive ne contient pas un `chara_base` mais **quatre**, et la plus récente
porte le plus de champs :

| Fichier | Taille | `CHARA_BASE_INFO` | `CHARA_BASE_YOKAI_INFO` |
|---|---|---|---|
| `chara_base_0.01.cfg.bin` | 3 136 | — | — |
| `chara_base_0.02d.cfg.bin` | 32 016 | 157 × 10 champs | 263 × 20 |
| `chara_base_0.04h.cfg.bin` | 41 280 | 170 × 11 | 335 × 21 |
| `chara_base_0.04j.cfg.bin` | 48 272 | 213 × 11 | 340 × 24 |

`0.04j` passe les invariants du format : 565 nœuds annoncés, `data_size`
`0xBB60`, `CHARA_BASE_INFO` 213 × 52 o depuis `0x1C` (marqueur `0xFFFFFF00` à
`0x2B64`), `CHARA_BASE_YOKAI_INFO` 340 × 108 o depuis `0x2B74` (marqueur à
`0xBAE8`), pied `0x62327401` à `0xBC80`. Il est décrit dans `data/tables.json`
et vérifié par `tools/validate.py`.

**Le rang change de champ selon la révision** : champ 10 en `0.02d`, champ 11 en
`0.04h` et `0.04j`. Les deux encodent la même échelle `0=E … 5=S` et tombent
juste sur les 18 rangs relevés à l'écran. La révision réellement lue est
**`0.04j`** : un patch d'un octet sur son champ 11 a changé le rang affiché d'une
fiche, ce que `0.02d` n'avait pas fait.

### `chara_base_0.02d` — la jointure `BaseHash`, et ce qu'elle donne

Le fichier fait **32 016 octets** et porte deux arbres : `CHARA_BASE_INFO`
(`0xAFD7B691`, 157 nœuds de 10 champs) et un second (`0x247BF9EA`, 263 nœuds de
20 champs). C'est le second que référence `chara_param` : les `BaseHash` de
`+0x18` tombent sur son premier champ pour **366 entrées sur 394**.

Sur ces 366 — 93 boss et 273 jouables — trois champs séparent les deux groupes
sans ambiguïté :

| Champ | Boss | Jouables | Lecture probable |
|---|---|---|---|
| 10 | `0` | `0..5` | rang |
| 11 | `0` | `0..11` | nourriture préférée |
| 12 | `0` | `0..11` | seconde catégorie de nourriture |
| 13 | `0xD4` et suivants | `1..6` | taille ou catégorie |
| 18, 19 | `0` | constant `0x6C8C68A6`, `0x9A89BF7C` | hashes partagés |

Seule la **partition boss / jouable** est mesurée ; les noms restent
**[à confirmer]**. Elle recoupe en revanche l'hypothèse d'un rang et d'un goût
alimentaire portés par la base et non par `chara_param`.

> **Ces indices sont ceux de la `0.02d`.** Dans la `0.04j` — la révision que le
> jeu lit réellement — les champs identifiés par patch LayeredFS (21/11) sont
> les suivants :
>
> | Champ (`0.04j`) | Rôle | Preuve |
> |---|---|---|
> | `11` | **rang** (`0=E … 5=S`, `+0x18 & 0xF`) | patch d'un octet sur Jibanyan (`0.04j`) et parseur `FUN_003B762C` |
> | `12` | **badge `RARE`** (`0`/`1`, `+0x18` bit `4` `0x10`, 53 espèces) | patch `0 → 1` ([08](08-medallium.md)) et `FUN_003FCD28` (`cmd_15169(5, …)`) |
> | `13` | **badge `LÉGENDAIRE`** (`0`/`1`, `+0x18` bit `5` `0x20`, `214..218`, écrase `12`) | patchs sur Woko, Samoumouraï et Shogunyan ([08](08-medallium.md)) et `FUN_003FCD28` (`cmd_15169(6, …)`) |
> | `14`, `15` | **coordonnée `(X, Y)` de tuile `44 × 44` px dans `data/menu/face_icon/face_icon.xi`** (`+0x1C`, `0..22` ; `+0x1D`, `0..10`) | `FUN_003AA36C` (`cmd_2110(2600)`), `FUN_003A94C8`, `FUN_003FEFB4` (`* 0x2C`), `FUN_003FCD28` |
> | `16` | **nourriture préférée** (`+0x1E`, `1..14`, `1` = Boules de riz, `14` = Barre choc) | patch `14 → 1` sur Shogunyan ; `FUN_002873F8` (retourne `1`) → `IsDesireFriend` (`0x0048853C`) |
> | `17` | **nourriture détestée** (`+0x1F`, `1..14`) | `FUN_002873F8` (`*(char *)(iVar1 + 0x19) == *(char *)(iVar2 + 0x1F)`, retourne `2`) → `IsDesireFriend` (`0x0048853C`, facteur `0x0EEE0DA5`) |
>
> Les noms du tableau `0.02d` ci-dessus restent donc des hypothèses valables
> pour la seule `0.02d`.

**Ce qui explique le mythe des « `flags` » (`& 0x10`, `& 0xf == 5`, `& 0x20`).**
Cette description correspond en réalité à l'**octet runtime `*(u8 *)(chara_base + 0x18)`**
assemblé en mémoire par `FUN_003B762C` à partir des champs `11`, `12` et `13` de
`chara_base_0.04j` (`rank & 0xF` où `5 = S`, `rare << 4` = `0x10`, `legend << 5` =
`0x20`, relu tel quel par `FUN_003FCD28` = `cmd_15169`). Il encode le rang et
les badges du Médallium, **pas** la refusabilité des boss dans
`IsDesireFriend` (`FUN_0048853C`), qui s'appuie sur `ScoutableHash` (`+0x80` du
`.cfg.bin`, `+0x1C` en RAM via `FUN_002AF240`). Voilà pourquoi aucune des cinq
recherches suivantes n'avait trouvé ces trois bits côte à côte dans le `.cfg.bin`
ni dans `chara_param` (détails en [99](99-impasses.md)) :

| Recherche | Résultat |
|---|---|
| `chara_base_0.02d` (20 champs) et `0.04j` (24 champs, 280 entrées jointes) | champs `11/12/13` séparés dans le fichier, packés ensemble à `+0x18` seulement en RAM |
| `CHARA_BASE_INFO` (11 champs, 213 entrées) | parsé dans `0x00..0x17` par `FUN_003B6FC4` (pas de bitfield `flags`) |
| `chara_param`, balayage **octet par octet** des 224 octets | négatif ; `+0xA8`–`+0xB8` porte les taux de croissance `0..5` |
| **RAM** : dump de FCRAM (3 Mo), **398 entrées** de `chara_param` | négatif côté `chara_param` |
| **Code** : `IsDesireFriend` (`0x0048853C`) | lit `chara_param + 0x1C` (`ScoutableHash`), jamais `+0x18` |



---

## Ce que YKWrandomizer confirme, et ce qu'il nomme

La classe `Charaparam` du randomizer de Tiniifan (`Games/YW1/Logic/Charaparam.cs`)
liste les champs **dans l'ordre** : chaque entrée vaut quatre octets, à partir de
`+0x14`. Confrontée à nos mesures, elle confirme la carte et en nomme cinq qui
restaient `Unk`.

| Offset | Notre nom | Nom du randomizer | Vérification |
|---|---|---|---|
| `+0x34` | `Attitude` | **`Unk1`** | résolu : `sys_personal_ai_%02d` (voir plus haut) |
| `+0x80` | `Unk10` | **`ScoutableHash`** | c'est notre échelle à huit valeurs |
| `+0x84` | `AbilityHash` | `AbilityHash` | jointure 262/262 sur `chara_ability` |
| `+0xA8` | `Unk13` | **`GrownHP`** | énumération 0-5, cohérent avec un taux de croissance |
| `+0xAC` | `Unk14` | **`GrownStrength`** | idem |
| `+0xB0` | `Unk15` | **`GrownSpirit`** | idem |
| `+0xB4` | `Unk16` | **`GrownDefense`** | idem |
| `+0xB8` | `Unk17` | **`GrownSpeed`** | idem |
| `+0xBC` | `ExperienceCurve` | `ExperienceCurve` | 0..6, huit courbes dans l'arbre |
| `+0xD4` | `EvolveOffset` | `EvolveOffset` | `-1` = pas d'évolution, sinon index |
| `+0xD8` | `MedaliumOffset` | `MedaliumOffset` | numéro de Médallium |
| `+0xDC` | *(hors 0.01)* | **`ShowInMedalium`** | 51ᵉ champ, donc la `0.02` en a 51 |

Deux conséquences immédiates.

**`+0x34` : rôle complet établi.** Le randomizer l'appelle `Unk1`, et la
décompilation de `FUN_003c6900`, `FUN_002af018`, `FUN_00361dc4`, `FUN_00338e44`
et `FUN_00382bc4` montre qu'il s'agit de l'**attitude initiale** (`sys_personal_ai_%02d`,
valeurs `1..8`, copiée à `+0x18` en runtime puis vers `+0x59` à l'obtention ou
à l'évolution). *(Note : l'attribution antérieure à `FUN_001e1880` était erronée ;
`FUN_001e1880` ne lit pas `chara_param +0x18`.)*

**`+0x80` s'appelle `ScoutableHash`,** et c'est bien lui qui porte les huit
échelles de recrutement. Le nom surprend — ce n'est pas un hachage mais une
suite de nibbles — mais l'usage qu'en fait le randomizer le confirme : la
condition de recrutabilité s'écrit `ScoutableHash != 0 && ShowInMedalium`.

**La liste compte 51 champs**, soit 224 octets : c'est la révision `0.02`. La
`0.01` que nous avions mesurée en compte 50 et s'arrête à `MedaliumOffset`,
sans `ShowInMedalium`.

## Profil mesuré des 50 champs

Chaque colonne est profilée sur les 394 entrées : nombre de valeurs distinctes,
plage, forme, et combien des 97 boss y portent `0`. Ce n'est pas une lecture de
noms — c'est ce que le fichier affirme seul, et c'est vérifiable en trois lignes.

| # | offset | nom (Albatross) | distinctes | plage | forme | boss à 0 |
|---|---|---|---|---|---|---|
| 0 | `+0x14` | ParamHash | 394 | 32 bits | hash | 0/97 |
| 1 | `+0x18` | BaseHash | 281 | 32 bits | hash | 0/97 |
| 2 | `+0x1C` | Tribe | 9 | `0..8` | énumération | 97/97 |
| 3 | `+0x20` | MinHP | 78 | `10..9999` | valeur | 0/97 |
| 4 | `+0x24` | MinStrength | 69 | `1..999` | valeur | 0/97 |
| 5 | `+0x28` | MinSpirit | 69 | `1..999` | valeur | 0/97 |
| 6 | `+0x2C` | MinDefense | 55 | `0..999` | valeur | 1/97 |
| 7 | `+0x30` | MinSpeed | 56 | `1..999` | valeur | 0/97 |
| 8 | `+0x34` | Attitude | 9 | `0..8` | énumération | 97/97 |
| 9 | `+0x38` | AttackHash | 44 | 32 bits | valeur | 97/97 |
| 10 | `+0x3C` | AttackPct | 15 | `0..75` | énumération | 97/97 |
| 11 | `+0x40` | TechniqueHash | 27 | 32 bits | valeur | 97/97 |
| 12 | `+0x44` | TechniquePct | 16 | `0..75` | énumération | 97/97 |
| 13 | `+0x48` | InspiritHash | 224 | 32 bits | valeur | 97/97 |
| 14 | `+0x4C` | InspiritPct | 12 | `0..70` | énumération | 97/97 |
| 15 | `+0x50` | GuardHash | 2 | 32 bits | énumération | 97/97 |
| 16 | `+0x54` | GuardPct | 7 | `0..30` | énumération | 97/97 |
| 17 | `+0x58` | Unk7 | 8 | `0..40` | énumération | 97/97 |
| 18 | `+0x5C` | dmg Feu | 17 | 32 bits | valeur | 1/97 |
| 19 | `+0x60` | dmg Glace | 16 | 32 bits | énumération | 1/97 |
| 20 | `+0x64` | dmg Terre | 15 | 32 bits | énumération | 1/97 |
| 21 | `+0x68` | dmg Foudre | 14 | 32 bits | énumération | 1/97 |
| 22 | `+0x6C` | dmg Eau | 17 | 32 bits | valeur | 1/97 |
| 23 | `+0x70` | dmg Vent | 15 | 32 bits | énumération | 1/97 |
| 24 | `+0x74` | SoultimateHash | 230 | 32 bits | valeur | 97/97 |
| 25 | `+0x78` | Unk8 | 2 | `0..1` | énumération | 95/97 |
| 26 | `+0x7C` | Unk9 | 224 | 32 bits | valeur | 97/97 |
| 27 | `+0x80` | Unk10 | 31 | 32 bits | valeur | 97/97 |
| 28 | `+0x84` | AbilityHash | 90 | 32 bits | valeur | 97/97 |
| 29 | `+0x88` | Money | 71 | `0..90000` | valeur | 77/97 |
| 30 | `+0x8C` | Experience | 77 | `0..15000` | valeur | 77/97 |
| 31 | `+0x90` | Drop1Hash | 86 | 32 bits | valeur | 77/97 |
| 32 | `+0x94` | Drop1Rate | 8 | `0..50` | énumération | 97/97 |
| 33 | `+0x98` | Drop2Hash | 91 | 32 bits | valeur | 77/97 |
| 34 | `+0x9C` | Drop2Rate | 12 | `0..100` | énumération | 77/97 |
| 35 | `+0xA0` | Unk11 | 6 | `0..5` | énumération | 97/97 |
| 36 | `+0xA4` | Unk12 | 20 | `0..100` | valeur | 61/97 |
| 37 | `+0xA8` | Unk13 | 5 | `0..5` | énumération | 1/97 |
| 38 | `+0xAC` | Unk14 | 6 | `0..5` | énumération | 1/97 |
| 39 | `+0xB0` | Unk15 | 5 | `0..5` | énumération | 1/97 |
| 40 | `+0xB4` | Unk16 | 5 | `0..5` | énumération | 1/97 |
| 41 | `+0xB8` | Unk17 | 6 | `0..5` | énumération | 1/97 |
| 42 | `+0xBC` | ExperienceCurve | 6 | `0..6` | énumération | 97/97 |
| 43 | `+0xC0` | Quote1 | 228 | 32 bits | valeur | 97/97 |
| 44 | `+0xC4` | Quote2 | 228 | 32 bits | valeur | 97/97 |
| 45 | `+0xC8` | Quote3 | 228 | 32 bits | valeur | 97/97 |
| 46 | `+0xCC` | BefriendQuote | 223 | 32 bits | valeur | 97/97 |
| 47 | `+0xD0` | Unk18 | 2 | `0..1` | énumération | 97/97 |
| 48 | `+0xD4` | EvolveOffset | 16 | `-1` | hash | 0/97 |
| 49 | `+0xD8` | MedaliumOffset | 246 | `0..245` | valeur | 78/97 |

Trois conclusions se déduisent de la forme, sans aucun dictionnaire :

- une colonne à **394 valeurs distinctes** sur 32 bits ne peut pas être une
  statistique : c'est une clé, et `#0` en est une ;
- une colonne à **2 ou 6 valeurs** est une énumération, jamais un hash ;
- une colonne **nulle sur les 97 boss** décrit une propriété de Yo-kai jouable
  (tribu, palier, attaque, citations), pas un identifiant de boss.

Le reste — les noms eux-mêmes — vient toujours d'Albatross et de MyTags, et
n'est pas mesuré ici. La table dit ce que chaque colonne **est**, pas comment
elle s'appelle.

### `+0x84` est bien `AbilityHash`, mais par deux étages

`chara_ability_0.02j.cfg.bin` — 7 008 octets, deux arbres de 117 et 95 nœuds —
porte les talents. Les **262** valeurs non nulles de `+0x84` sont **toutes** la
première valeur d'un nœud de ce fichier ; les **132** autres valent `0`.

Le hash d'effet n'est donc pas dans `chara_param`. `0xD73492CD` (Sympathie) est
le **quatrième champ** du nœud `0x2CB901EE` situé à `0x0BB4`. C'est pourquoi le
test direct « `+0x84 == 0xD73492CD` » donnait `0/394` : il supposait un seul
étage là où il y en a deux.

### Numéro de Médallium : un champ, pas une formule

`+0xD8` donne directement le numéro de Médallium (`1` pour Woko, `93` pour
Jibanyan, `169` pour Corniot, conformes au wiki). L'écart avec le `ParamID`
n'est donc pas une constante à deviner — c'est une donnée du fichier.

`+0xD4` (`EvolveOffset`) vaut `0xFFFFFFFF` pour un Yo-kai sans évolution.
L'ancien champ `ShowInMedalium` d'Albatross tombe à `+0xDC`, et il y tient
exactement : les deux révisions n'ont pas le même nombre de champs — `0.01`
porte **394 entrées de 220 octets (50 champs)**, `0.02` **398 entrées de
224 octets (51 champs)**. `+0xDC` est donc le **51ᵉ champ**, présent dans la
`0.02` et absent de la `0.01` ; c'est aussi pourquoi certains noms du randomizer
ne se lisent que sur la `0.02`.

### Nom français d'un `ParamID`

`index = ParamID + 2407` dans `data/res/text/chara_text_fr.cfg.bin`. Vérifié :
`0 → Woko`, `1 → Pagno`, `90 → Jibanyan`, `121 → Corniot`.

> **Piège** : le tableau ci-dessus commence à la clé (`+0x14`), pas au début de
> l'entrée. L'entrée *n* est à `0x1C + n*220` ; sa clé est à `+0x14`.
> L'ancienne formule `0x30 + n*220` tombe juste par coïncidence
> (`0x30 = 0x1C + 0x14`) mais décale tout le reste de 20 octets.

> **Piège 2** : les stats **affichées** dans le jeu ne sont pas ces valeurs :
> elles sont recalculées à partir du niveau et de la personnalité. À Niv. 2,
> Cigalopin affiche FOR 6 / ESP 3 / DÉF 3 / VIT 7 pour la table ci-dessus.

Les clés sont listées sur
[YW1 Param IDs](https://ykw-modding.github.io/yo-docs/modding-resources/param-ids/yw1-param-ids.html).

---

## `enc_chr_act_prm.cfg.bin` — paramètres d'action des rencontres

`data/res/battle/enc_chr_act_prm.cfg.bin` · 4 896 octets

- nombre annoncé à `+0x00` : **238** nœuds ;
- arbre **`ENC_CHR_PRM_INFO`** (nom lu dans sa table de chaînes), hash
  **`0x83FB3FA8`**, compte à `0x18` : **236 entrées** de **20 octets**.

```
+0x00  u32    hash d'entrée     0x83FB3FA8
+0x04  u32    flags             0xFFFF2903
+0x08  u32    clé               (236 clés distinctes)
+0x0C  f32    champ A
+0x10  f32    champ B
```

**Relation mesurée** : `B = 3·A + 0,3` sur **233 / 236** entrées.

| A | B |
|---|---|
| 0,3 | 1,2 |
| 0,4 | 1,5 |
| 0,5 | 1,8 |
| 0,6 | 2,1 |
| 0,7 | 2,4 |

Trois exceptions à `(A, B) = (0,5 ; 4,0)` — donc **deux champs corrélés, pas un
seul** : la relation est une régularité de données, pas une contrainte de format.

Distribution de A : 0,3 ×48 · 0,4 ×50 · 0,5 ×64 · 0,6 ×50 · 0,7 ×24.

**Les 236 clés sont des espèces.** Jointure mesurée : ce sont les `chara_param`
**champ 0 (`+0x14`)** — le même identifiant que le sceau légendaire et la liste
de sauvegarde — sur **236 / 236**. La table couvre exactement les Médalliums
**1 à 223** et **aucun boss** : les numéros 224 et suivants n'y figurent pas, et
les numéros portés par deux lignes expliquent l'écart entre 236 entrées et 223
numéros.

**Ce que A et B ne sont pas.** « Taux de recrutement » était déjà écarté : les
six paliers sont trop grossiers et `B ≈ 3A + 0,3` n'a pas de sens pour un taux.
La tribu non plus — A moyen va de 0,33 (tribu 3) à 0,57 (tribu 4), et les cinq
paliers se retrouvent dans chaque tribu. Ni les PV (−0,07) ni la force (+0,05).

**Ce qu'elles suggèrent.** A est corrélé à la **vitesse** (+0,41) et
négativement à la défense (−0,29) ; les valeurs se regroupent par **lignée**
(1-2-3 à 0,6 ; 4-7-8-10 à 0,3). Un paramètre cinétique par espèce — vitesse de
déplacement ou rayon d'aggro — colle à ces trois observations.

**Deux tests négatifs de plus.** Ce n'est pas la **taille du modèle** :
`chara_scale.cfg.bin` (305 entrées de 32 o, clé = `+0x18`) donne des flottants
sans corrélation avec A ni B (|r| < 0,26 sur ses trois champs utiles). Et ce
n'est pas une constante du code : le chemin du fichier est dans la table de
ressources (`0x5B922D`), mais ni le tag de l'arbre ni les valeurs ne sont
référencés en dur.

**Le test en jeu (15/11) : des vitesses, et c'est mesuré.** Sonde LayeredFS sur
les 236 entrées passées à `A = 20,0` et `B = 60,3` — 1 760 octets modifiés,
236 valeurs relues une à une après installation. Effet observé : **les Yo-kai
sauvages se téléportent**.

Mesure sur une capture du **radar à 30 fps** (314 × 416, sonde en place),
centroïde de l'icône d'un Yo-kai d'une frame à la suivante :

| Écart entre frames | Déplacement du centroïde |
|---|---|
| 33 ms | **43 à 51 px** |

Sur un panneau large de 314 px, cela fait une traversée en ~0,2 s, et l'icône
alterne entre deux positions distantes de ~50 px. À vitesse normale, elle
avancerait de quelques pixels par seconde.

**Réserve levée.** Une partie d'un premier enregistrement affichait
`Vitesse : 316 %` dans la barre d'Azahar ; un facteur 3,16 ne peut pas produire un
saut de 50 px par frame. Il expliquait au plus une partie de l'impression
initiale, pas le phénomène. Le facteur 30 à 60 de la sonde, lui, le produit
exactement.

**Ce que cela explique.** Les cinq paliers, le regroupement par lignée, la
corrélation avec la statistique de vitesse (+0,41) et `B = 3A + 0,3` : A et B sont
un couple cinétique par espèce, B étant la vitesse de poursuite dérivée de celle
de déplacement. Le compagnon qui suit le joueur n'est pas accéléré — il n'est pas
un Yo-kai de rencontre et ne passe pas par cette table.

**Les deux rôles, séparés (sonde inversée).** Même protocole avec `A = 0,05` et
`B = 60,3` : les Yo-kai **rampent** tant qu'ils ne t'ont pas repéré, et **fusent**
dès qu'ils te repèrent. Le partage est donc net :

| Champ | Rôle mesuré |
|---|---|
| **A** | vitesse d'errance — Yo-kai **non repéré** |
| **B** | vitesse de poursuite — Yo-kai **repéré** |

`B = 3A + 0,3` s'explique alors comme une valeur d'équilibrage : la poursuite vaut
environ trois fois l'errance, plus une constante. A et B sont **entièrement
établis**.


### La liste 0 de `CAPSULE_RATE_DATA` est la Piece rouge

La section des objets de la sauvegarde porte, a l'emplacement 12, le hash
`0x9A89BF7C` avec une quantite de **84** — et le menu du jeu affiche « Piece
rouge — DISPO. 84 ».

Or `0x9A89BF7C` est exactement l'identifiant de la **liste 0** de
`CAPSULE_RATE_DATA`, celle qui compte 25 lots.

Les cles des dix-sept listes sont donc des **hashes d'objets**, pas des
identifiants abstraits : la liste 0 est la piece rouge, et ses 25 lots sont les
prix qu'elle peut donner. C'est la premiere des dix-sept a etre nommee, et la
methode pour les autres est la meme — lire le hash de la piece dans l'inventaire
et le retrouver dans les cles.


### Les dix-sept listes, nommees par leur taille

La page publique du Bingo-kai donne, pour chaque piece, la liste de ses lots. Le
decompte tombe exactement sur nos listes mesurees dans `CAPSULE_RATE_DATA` :

| Piece | Lots annonces | Nos listes |
|---|---|---|
| rouge, jaune, rose, orange, verte, bleue, mauve, bleu ciel | 8 x 25 | **8 x 25** |
| d'euphorie | 21 | **1 x 21** |
| special | 17 | **1 x 17** |
| 5 etoiles | 12 (tableau peut-etre tronque) | ? |
| de jeu | 20 (idem) | ? |

Les huit pieces colorees ont donc chacune **25 lots**, et ce sont nos huit
listes de 25. L'euphorie en a 21, le special 17 : les deux listes de 17 lots
correspondent donc a deux pieces differentes, dont le special.

La jointure de `CAPSULE_RATE_DATA_BEGIN` avec `data/res/item/item_config_0.05d.cfg.bin`
(entrées `473..488` = indices d'objet `83..98`) et `data/res/text/item_text_fr.cfg.bin`
(`NOUN_INFO`, table de chaînes à `0xE6F0`) nomme **16 listes sur 17** sans
ambiguïté (la 17ᵉ porte l'identifiant `0x00000000`, 24 lots sommant à `100`) :

| Liste | Hash | Lots | Pièce (`item_text_fr`) |
|---|---|---|---|
| `0` | `0x9A89BF7C` | `25` | Pièce rouge |
| `1` | `0x0380EEC6` | `25` | Pièce jaune |
| `2` | `0x7487DE50` | `25` | Pièce orange |
| `3` | `0xEAE34BF3` | `25` | Pièce rose |
| `4` | `0x9DE47B65` | `25` | Pièce verte |
| `5` | `0x04ED2ADF` | `25` | Pièce bleue |
| `6` | `0x73EA1A49` | `25` | Pièce mauve |
| `7` | `0xE35507D8` | `25` | Pièce bleu ciel |
| `8` | `0xBC514DBA` | `21` | Pièce d'euphorie |
| `9` | `0xCB567D2C` | `17` | Pièce 5 étoiles |
| `10` | `0x5BE960BD` | `17` | Pièce spéciale |
| `11..15` | `0xBB3C89A3`, `0xCC3BB935`, `0x525F2C96`, `0x25581C00`, `0x2235D819` | `5 × 1` | Pièces saphir, émeraude, rubis, topaze, diamant *(récompenses forcées)* |
| `16` | `0x00000000` | `24` | **Pièces de jeu 3DS** *(10 Play Coins : `field1 = 0x0A` à `0x5B1C`, 4 Yo-kai + 20 objets, poids = 100 ; mode `r1 = 1` sur `tmp_gacha_game_coin_num` à `0x0036FAD0` quand `tmp_gacha_coin_1..4 == 0` dans `0x0036F700..0x0036F7E4`)* |


### Les lots de chaque piece

Tables relevees sur la page publique du Bingo-kai (wiki Fandom FR). Les noms
sont ceux du wiki ; aucun hash n'y figure, et ils ne sont donc pas reportes ici.

**Piece rouge** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Woko | Riz a la Prune |
| Sumochi | Petit EXPOrbe |
| Bonneto | Poupee de bronze |
| Benkei | Riz dans une feuille |
| Samoumourai | EXPOrbe moyen |
| Siro | Riz oeufs saumon |
| Kapunki | Talisman de force |
| Scarnage | Grand EXPOrbe |
| | Poupee d'argent |
| | Riz a la crevette |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece jaune** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Morvobec | Raviolis chinois |
| Padrezo | Petit EXPOrbe |
| Bastata | Poupee de bronze |
| Espi | Foie a l'oignon |
| Hibourling | EXPOrbe moyen |
| Emettor | Omelette au crabe |
| Nonjuan | Talisman d'esprit |
| Barakabo | Grand EXPOrbe |
| | Poupee d'argent |
| | Crevette au piment |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece rose** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Chihuaglagla | Y-Cola |
| Komajiro | Petit EXPOrbe |
| Pitou | Poupee de bronze |
| Cigaillard | The de l'ame |
| Squelebelle | EXPOrbe moyen |
| Cigazouille | Spiritizer Y |
| Kappaloha | Talisman de vitesse |
| Damona | Grand EXPOrbe |
| | Poupee d'argent |
| | VoltXtreme |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece orange** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Nanpart | Hamburger |
| Bouldacier | Petit EXPOrbe |
| Lama Laya | Poupee de bronze |
| Racaid | Cheeseburger |
| Darumastar | EXPOrbe moyen |
| Freosse | Double burger |
| Granpart | Talisman de defense |
| Oronyan | Grand EXPOrbe |
| | Poupee d'argent |
| | Burger miam |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece verte** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Granpapeti | Carotte |
| Nomone | Petit EXPOrbe |
| Jojoyeux | Poupee de bronze |
| Puissanfon | Concombre |
| Supernoel | EXPOrbe moyen |
| Detestin | Pousse de bambou |
| Potaumorose | Talisman de defense |
| Tata calin | Grand EXPOrbe |
| | Poupee d'argent |
| | Matsutake |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece bleue** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Nihilistik | Ramen minute |
| Onisoi | Petit EXPOrbe |
| Tengubre | Poupee de bronze |
| Contrarioni | Ramen au poulet |
| Nihilo | EXPOrbe moyen |
| Contracto | Ramen deluxe |
| Grattoptere | Talisman d'esprit |
| Dente | Grand EXPOrbe |
| | Poupee d'argent |
| | Ramen complets |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece mauve** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Corniot | Cuisse de poulet |
| Chiperpiou | Petit EXPOrbe |
| Umilie | Poupee de bronze |
| Cenridion | Morceau de lard |
| Bicorniot | EXPOrbe moyen |
| Mephito | Langue de boeuf |
| Cerbebert | Talisman de vitesse |
| Eterna | Grand EXPOrbe |
| | Poupee d'argent |
| | Boeuf persille |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece bleu ciel** — 25 lots.

| Yo-kai | Objet |
|---|---|
| Murhaine | Maquereau seche |
| Angihihille | Petit EXPOrbe |
| Croquin | Poupee de bronze |
| Saumhonni | Seriole |
| Viperale | EXPOrbe moyen |
| Vipairflay | Oursin cru |
| Vexturgeon | Talisman de force |
| Octogombre | Grand EXPOrbe |
| | Poupee d'argent |
| | Thon premier choix |
| | Mega EXPOrbe |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | EXPOrbe sacre |
| | Poupee d'or |

**Piece d'euphorie** — 21 lots.

| Yo-kai | Objet |
|---|---|
| Bababou | Secrets de l'ame |
| Tourneboull | Mega EXPOrbe |
| Nimpegase | Poupee d'or |
| Hennimi | Coups secrets |
| Squelebelle | Techniques tip-top |
| Jibanyan | La vie en tete |
| Nihilo | Poupee d'argent |
| | Grand EXPOrbe |
| | Vivez Karate |
| | Techni-clopedie |
| | Tout sur la defense |
| | Au revoir, Tit'ange |
| | La teigne parfaite |
| | Secours hors-serie |

**Piece 5 etoiles** — 12 lots visibles (tableau peut-etre tronque).

Scarnage, Barakabo, Oronyan, Damona, Tata calin, Dente, Eterna, Octogombre,
Sabri, Choubidou, Angelik, Sushiyama. Les cinq premiers sont associes a un
objet : Poupee d'or, Secrets de l'ame, Mega EXPOrbe, Coups secrets, Techniques
tip-top.

**Piece speciale** — 17 Yo-kai, aucun objet.

Scarnage, Barakabo, Oronyan, Damona, Tata calin, Dente, Eterna, Octogombre,
Angelik, Sushiyama, Coleoptere, Espi, Pitou, Bonneto, Croquin, Chauvekipeut,
Padrezo.

**Piece de jeu** — 20 lots.

| Yo-kai | Objet |
|---|---|
| Robonyan | Petit EXPOrbe |
| Satandre | EXPOrbe moyen |
| Cerbebert | Grand EXPOrbe |
| Vexturgeon | Mega EXPOrbe |
| | Poupee de bronze |
| | Poupee d'argent |
| | Coups secrets |
| | Techniques tip-top |
| | Secrets de l'ame |
| | La vie en tete |
| | Riz oeufs saumon |
| | Langue de boeuf |
| | Oursin cru |
| | Staminum Alpha |
| | Vivez Karate |
| | Techni-clopedie |
| | Tout sur la defense |
| | Au revoir, Tit'ange |
| | La teigne parfaite |
| | Secours hors-serie |

Ces tables ne portent que des noms. Associer chaque ligne a son hash demande la
liste des hashes d'objets, qui n'est pas encore etablie.

---

## Ce qui reste, et pourquoi

L'essentiel de la page est désormais vérifié dans le code et les données :

| Point | État | Détail |
|---|---|---|
| `flags` (`& 0x10`, `& 0xf == 5`, `& 0x20`) | **résolu** | octet runtime `*(u8 *)(chara_base + 0x18)` packé par `FUN_003B762C` depuis `11/12/13` ; `IsDesireFriend` lit `ScoutableHash` (`+0x80` → `+0x1C`) |
| `chara_base_0.04j` (`11..17`) | **résolu** | rang (`11`), `RARE` (`12`), `LÉGENDAIRE` (`13`), tuile `(X, Y)` de `face_icon.xi` (`14/15`), nourriture aimée/détestée (`16/17`, `FUN_002873F8`) |
| `CAPSULE_RATE_DATA` (`0..16`) | **résolu** | 16 pièces nommées via `item_config_0.05d` + `item_text_fr` + liste `16` (`0x00000000`, `field1 = 10`, 24 lots) prouvée comme **Pièces de jeu 3DS** (`tmp_gacha_game_coin_num` à `0x0036FAD0`) |
| Champs résiduels | **ouvert** | `Unk7/8/9/11/12/18` de `chara_param` et `18..23` de `chara_base_0.04j` (seul `+0x28` en `0.04j` est vu comme masque Médallium dans `FUN_003A6D00` / `FUN_003A85E4`) |

Le reste de la page est mesuré : comptes, pas, marqueurs, sommes de poids,
jointures par `+0x14` et `+0x18`, distribution et chaîne complète de `+0x34`,
**les deux vitesses de `enc_chr_act_prm`**, quatre révisions de `chara_base`,
correspondance `ParamID` → nom.
