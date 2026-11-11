# 02 — CfgBin : le format des `.cfg.bin`

**Statut : ✅ structure** — l'en-tête, la taille des nœuds, le descripteur de
types, la section de sommes de contrôle et le pied sont mesurés et recoupés
avec l'implémentation de référence. La sémantique des champs, elle, appartient
à [03](03-tables.md).

CfgBin est le format de configuration de Level-5. Les fichiers portent
l'extension `.cfg.bin` et décrivent des **arbres** : un nom d'arbre (hashé), un
nombre d'entrées, puis des entrées de taille fixe.

## En-tête

Mesuré sur trois fichiers, identique en structure :

```
+0x00  u32  nombre total de nœuds du fichier        (700 / 681 / 238)
+0x04  u32  offset de la table des chaînes          (0x199D0 / 0x5CC0 / 0x12A0)
+0x08  u32  0
+0x0C  u32  0
+0x10  u32  crc32("<NOM>_BEGIN")   0xEEEFA832 = CHARA_PARAM_INFO_BEGIN
+0x14  u32  descripteur de type    0xFFFF0101 = 1 champ Int
+0x18  u32  valeur du nœud d'ouverture              (394 / 359 / 236)
+0x1C  ...  première entrée de l'arbre
```

Les deux champs qui restaient obscurs sont identifiés. `+0x10` est le
`crc32` du nom du nœud d'ouverture : `0xEEEFA832` = `CHARA_PARAM_INFO_BEGIN`,
`0x61CFF7F4` = `CAPSULE_CONFIG_INFO_BEGIN`, `0x63C33392` =
`ENC_CHR_PRM_INFO_BEGIN`. Il varie donc d'un fichier à l'autre parce que chaque
fichier ouvre un arbre différent.

`0xFFFF0101` n'est pas une version de parseur mais le **descripteur de type** du
nœud : octet 0 = nombre de champs (1), octets suivants = 2 bits par champ
(`01` = `Int`), complétés par des `FF`. Les nœuds de fermeture portent le même
schéma avec la valeur `0xFFFFFF00`.

## Règles vérifiées

1. **Le compte précède les entrées.** `u32` à `0x18` = nombre d'entrées du
   premier arbre ; les entrées commencent à `0x1C`.
2. **Taille fixe par arbre.** Toutes les entrées d'un arbre ont la même taille :
   52 octets pour `CAPSULE_CONFIG_INFO`, 220 pour `CHARA_PARAM_INFO`, 20 pour
   `ENC_CHR_PRM_INFO`.
3. **Marqueur de fin d'arbre.** Juste après la dernière entrée, à
   `entry_end + 4`, on trouve `0xFFFFFF00`. Vérifié sur les trois fichiers :

   | Fichier | fin des entrées | mot à `+4` |
   |---|---|---|
   | `capsule_config` | `0x4908` | `0xFFFFFF00` |
   | `chara_param01` | `0x152B4` | `0xFFFFFF00` |
   | `enc_chr_act_prm` | `0x128C` | `0xFFFFFF00` |

4. **La table des chaînes commence à l'offset donné par `+0x04`.** Elle
   s'ouvre sur quatre mots — taille, nombre, offset du texte, taille du texte —
   puis `nombre` couples `(crc32, offset)` — 17 couples dans `chara_param`,
   dont `(0xEEEFA832, 0)`, `(0x4BC0A14A, 23)`, `(0xDDD7A899, 40)` — et enfin
   les noms, terminés par `00`, aux offsets annoncés. C'est ce qui permet de
   nommer un arbre à partir de son tag : `zlib.crc32(nom) == tag`.

5. **Le fichier se termine par un pied de 16 octets** dont la magie est
   `0x62327401`. C'est le contrôle le plus rapide pour savoir si on tient un
   T2b — voir la section suivante.

> **Conséquence** : un parseur qui avance à taille fixe sans lire le compte
> finit par avaler le nœud de fin et produit une entrée fantôme. C'est
> exactement ce qui donne 360 au lieu de 359, ou 238 au lieu de 236.
> **Le nombre d'entrées vient du fichier, jamais du parcours.**

## Vérifier une table en une ligne

```python
count  = u32(b, 0x18)          # nombre d'entrées annoncé
stride = 52                    # taille d'une entrée
assert 0x1C + count * stride <= 0x30 + u32(b, 4)
assert u32(b, 0x1C + count * stride + 4) == 0xFFFFFF00
```

Si l'une des deux assertions casse, la taille ou le compte est faux — inutile
d'aller plus loin.

## Tous les `.cfg.bin` ne sont pas des CfgBin bruts

Mesuré sur le dossier de travail : `tools/cfgbin.sniff()` classe les six
fichiers rencontrés, et deux seulement sont des CfgBin au sens de cette page.

| Fichier | Taille | Classe | Indice |
|---|---|---|---|
| `capsule_config.cfg.bin` | 24 032 | **CfgBin** | compteur `0x2A9`, `data_size` `0x5CC0` |
| `enc_chr_act_prm.cfg.bin` | 4 896 | **CfgBin** | compteur `0xEE` |
| `chara_ability_0.02j.cfg.bin` | 7 004 | inconnu | premier mot `0x4FA8AF03` : entropie haute, aucun en-tête CfgBin |
| `chara_base_0.02d.cfg.bin` | 86 776 | inconnu | idem — flux compressé, pas le conteneur |
| `yokaispot_common_0.08h.cfg.bin` | 19 596 | mal extrait | pas d'en-tête CfgBin, et des `CHARA_PARAM_INFO` au pas de **224** : c'est un fragment de `chara_param_0.02`, pas ce fichier |
| `chara_param_0.01.cfg.bin` | 3 | tronqué | extraction incomplète |

Conséquence : **ne jamais supposer qu'un `.cfg.bin` est un CfgBin**. Classer
d'abord, parser ensuite. Un parseur qui accepte tout produit des tables fausses
qui « ont l'air » de fonctionner — c'est exactement comme ça qu'on publie un
« 681 capsules » au lieu de 359.

## Outils

- [CfgBin Editor](https://github.com/onepiecefreak3/CfgBinEditor/releases/latest)
  avec [MyTags.txt](https://raw.githubusercontent.com/n123git/yw-stuff/master/MyTags.txt) :
  affiche les **noms de champs** (`BaseProbability`, `HPCurve`, `ItemID`…) au
  lieu d'entiers anonymes. C'est le raccourci le plus rentable du dossier.
- `tools/validate.py` : vérifie les invariants ci-dessus en lecture seule.


---

## Le pied de fichier, et ce que CfgBinEditor ajoute

Le dépôt décrivait ce format par ses octets mesurés. Il existe une
implémentation de référence, [CfgBinEditor](https://github.com/onepiecefreak3/CfgBinEditor)
(`src/Logic.Domain.Level5Management/T2bReader.cs`), qui l'appelle **T2b** et
confirme la structure — en ajoutant le pied, que nous n'avions pas vu.

**Pied de 16 octets, à la fin.** Les trois fichiers lisibles se terminent par
`01 74 32 62`, soit `0x62327401` en little-endian, à l'offset `taille - 0x10`.
C'est la magie que le lecteur de référence vérifie avant tout le reste, et le
pied porte aussi l'encodage du texte.

```python
assert u32(buf, len(buf) - 0x10) == 0x62327401
```

Les trois fichiers qui résistent à la lecture — `chara_base`, `chara_ability`,
`yokaispot_common` — n'ont **pas** ce pied. Ce ne sont donc pas des T2b valides,
ce qui recoupe le diagnostic d'extraction de `docs/01`.

**Les quatre mots de l'en-tête** ont un nom dans le lecteur de référence :
`entryCount`, `stringDataOffset`, `stringDataLength`, `stringDataCount`. Les
deux derniers valent `0` dans `chara_param` (pas de bloc de texte) mais sont
renseignés ailleurs — `0x107` et `7` dans `shop_shpT001.cfg.bin`.

**La table qui suit les données est une section de sommes de contrôle** :
`size`, `count`, `stringOffset`, `stringSize`, puis `count` entrées de huit
octets (`crc32`, offset dans le bloc de texte). C'est exactement ce qu'on lit à
`0x199D0` dans `chara_param` : `560`, `17`, `160`, `398`.

**Les valeurs peuvent faire 4 ou 8 octets.** Le lecteur de référence essaie
`Int` puis `Long`, et garde celui qui fait tomber la fin des entrées sur l'offset
de la section suivante. Nos fichiers sont tous en `Int`, mais un parseur qui
suppose 4 octets partout se trompera sur un fichier en `Long` : une raison de
plus de vérifier `count x stride` avant de publier une table.

Ce que la référence **ne** donne pas : la règle de taille des nœuds. Elle la
contourne en essayant les deux largeurs. La formule de `tools/cfgbin.py` —
un octet de compte, deux bits par champ, complétés à un mot — la remplace, et
elle est vérifiée sur 681 nœuds.
