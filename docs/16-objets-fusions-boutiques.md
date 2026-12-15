# 16 — Objets, équipements, fusions et boutiques

Toutes les tables ci-dessous sont extraites de `yw1_a.fa` (EU `CTR-P-AYWP`)
et vérifiées en format T2b (`tools/cfgbin.py`).

## Index des fichiers dans `yw1_a.fa`

| Chemin ARC0 | Offset `yw1_a.fa` | Taille | Rôle |
|---|---|---|---|
| `data/res/item/item_config_0.05d.cfg.bin` | `0x20354408` | `45 376` o | Objets, équipements, consommables, objets clés, créatures |
| `data/res/shop/combine_config.cfg.bin` | `0x214719C0` | `1 760` o | Recettes de fusion (Yo-kai et objets) |
| `data/res/shop/def_shoplist.cfg.bin` | `0x214720A4` | `512` o | Registre des 30 boutiques |
| `data/res/shop/shop_shpM001..003.cfg.bin` | `0x214722A8..` | `272` o chacun | 3 boutiques spéciales (`M`) |
| `data/res/shop/shop_shpN001..025.cfg.bin` | `0x214725E4..` | `224..1 280` o | 25 boutiques standards (`N`) |
| `data/res/shop/shop_shpT001..002.cfg.bin` | `0x214758B8..` | `4 496` / `592` o | 2 boutiques d'échange / bazar (`T`) |
| `seq/menu/CombineMenu_001e.xq` | `0x221BEF38` | `28 796` o | Script du menu de fusion |
| `seq/menu/ShopMenu_001e.xq` | `0x22210F60` | `24 324` o | Script du menu des boutiques |

## 1. Catalogue d'objets (`item_config_0.05d.cfg.bin`)

`807` nœuds (`data_end = 0xAF10`), découpé en **4 tables d'objets** + un index
global et les restrictions d'équipement :

| Table | Offset | Entrées × pas | Paramètres | Rôle |
|---|---|---|---|---|
| `ITEM_EQUIPMENT` | `0x0001C` | `60 × 112` o | `25` | Les `60` pièces d'équipement |
| `ITEM_CONSUME` | `0x01A70` | `132 × 104` o | `23` | Nourritures, talismans, médicaments, manuels |
| `ITEM_IMPORTANT` | `0x05024` | `129 × 84` o | `18` | Objets clés, pièces Bingo-kai, objets de fusion |
| `ITEM_CREATURE` | `0x07A8C` | `60 × 88` o | `19` | `30` insectes + `30` poissons (voir [14](14-insectes-et-peche.md)) |
| `ITEM_INDEX` | `0x08F40` | `381 × 20` o | `3` | Index unifié (`60 + 132 + 129 + 60 = 381`) |
| `ITEM_EQUIP_COND` | `0x0AD18` | `7 × 20` o | `3` | Groupes de restriction d'équipement |
| `ITEM_EQUIP_COND_CHARA` | `0x0ADB8` | `24 × 12` o | `1` | Hashes de Yo-kai liés aux restrictions |

### Champs vérifiés de `ITEM_EQUIPMENT` (`60 × 112` o)

Sur les trois premiers équipements (`@0x0001C`, `@0x0008C`, `@0x000FC`) :
- `col[0]` : `ItemHash` (`u32`, ex. `0x4511AA26`, `0xDC18FB9C`, `0xAB1FCB0A`) ;
- `col[10]` : **prix de vente** (`1 000`, `3 200`, `7 600` = exactement `1/5` du prix d'achat) ;
- `col[11]` : **prix d'achat** (`5 000`, `16 000`, `38 000`) ;
- `col[16..20]` (`s32`) : **modificateurs de stats** signés (ex. `(+10, 0, 0, -5, 0)` → `(+18, 0, 0, -10, 0)` → `(+25, 0, 0, -15, 0)` pour la lignée de bracelets Force+/Vitesse-).

## 2. Fusions (`combine_config.cfg.bin`)

`46` nœuds (`data_end = 0x690`), contenant une unique table **`COMBINE_INFO`**
de **`44 × 36` o** à partir de `0x0001C` (`7` paramètres `u32` par recette) :

| Colonne | Type | Sens |
|---|---|---|
| `col[0]` | `u32` | Type du composant A (`0` = Yo-kai, `1` = Objet) |
| `col[1]` | `u32` | Hash du composant A (`ParamHash` ou `ItemHash`) |
| `col[2]` | `u32` | Type du composant B (`0` = Yo-kai, `1` = Objet) |
| `col[3]` | `u32` | Hash du composant B |
| `col[4]` | `u32` | Type du résultat (`0` = Yo-kai, `1` = Objet) |
| `col[5]` | `u32` | Hash du résultat |
| `col[6]` | `u32` | Hash unique de la recette |

Répartition exacte mesurée sur les `44` entrées :
- **`12`** fusions **Yo-kai + Yo-kai** (`col[0] = 0, col[2] = 0`) ;
- **`16`** fusions **Yo-kai + Objet** (`col[0] = 0, col[2] = 1`) ;
- **`16`** fusions **Objet + Objet** (`col[0] = 1, col[2] = 1`).

## 3. Boutiques (`def_shoplist.cfg.bin` & `shop_shp*.cfg.bin`)

- **`def_shoplist.cfg.bin`** (`32` nœuds, `512` o) déclare **`30`** entrées
  `SHOP_LIST_INFO` (`30 × 12` o `@0x0001C`), pointant vers les 30 fichiers
  `shop_shpM001..003`, `shop_shpN001..025` et `shop_shpT001..002`.
- Chaque fichier boutique contient **`SHOP_CONFIG_INFO`** (`N × 52` o depuis
  `0x00020`, `11` paramètres) :
  - `col[0]` : identifiant d'entrée (`u32`) ;
  - `col[1]` : `ItemHash` (`u32`, lien direct avec `item_config_0.05d`) ;
  - `col[2]` : **prix unitaire** en boutique (ex. `100`, `140`, `300`, `120`, `220` dans `shop_shpN001.cfg.bin`, `7` articles) ;
  - `col[10]` : condition / seuil de déblocage (ex. `0` disponible immédiatement, `29` débloqué plus tard dans `shop_shpN001`).
- La plus grande boutique est `shop_shpT001.cfg.bin` (`4 496` o, **`78`** articles).
