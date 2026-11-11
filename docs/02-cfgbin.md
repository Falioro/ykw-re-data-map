# 02 — CfgBin : le format des `.cfg.bin`

**Statut : 🟡 partiel** — les règles structurelles ci-dessous sont vérifiées sur
trois fichiers ; la sémantique de certains champs reste inconnue.

CfgBin est le format de configuration de Level-5. Les fichiers portent
l'extension `.cfg.bin` et décrivent des **arbres** : un nom d'arbre (hashé), un
nombre d'entrées, puis des entrées de taille fixe.

## En-tête

Mesuré sur trois fichiers, identique en structure :

```
+0x00  u32  nombre total de nœuds du fichier        (700 / 681 / 238)
+0x04  u32  taille de la zone de données            (104912 / 23744 / 4768)
+0x08  u32  0
+0x0C  u32  0
+0x10  u32  empreinte du fichier  (0xEEEFA832, 0x61CFF7F4, 0x63C33392)
+0x14  u32  0xFFFF0101  (constante sur les trois)
+0x18  u32  nombre d'entrées du premier arbre        (394 / 359 / 236)
+0x1C  ...  première entrée
```

Deux champs restent à éclaircir : `+0x00` n'est pas le nombre d'entrées (les
tests le montrent), et `+0x10` varie d'un fichier à l'autre — peut-être une
empreinte du schéma (jeu de champs) plutôt qu'une version. **[à confirmer]**

La constante `0xFFFF0101` ressemble à une version de parseur « 1.1 ».

## Règles vérifiées

1. **Le compte précède les entrées.** `u32` à `0x18` = nombre d'entrées du
   premier arbre ; les entrées commencent à `0x1C`.
2. **Taille fixe par arbre.** Toutes les entrées d'un arbre ont la même taille :
   52 octets pour `CAPSULE_ITEM_INFO`, 220 pour `CHARA_PARAM_INFO`, 20 pour
   `enc_chr_act_prm`.
3. **Marqueur de fin d'arbre.** Juste après la dernière entrée, à
   `entry_end + 4`, on trouve `0xFFFFFF00`. Vérifié sur les trois fichiers :

   | Fichier | fin des entrées | mot à `+4` |
   |---|---|---|
   | `capsule_config` | `0x4908` | `0xFFFFFF00` |
   | `chara_param01` | `0x152B4` | `0xFFFFFF00` |
   | `enc_chr_act_prm` | `0x128C` | `0xFFFFFF00` |

4. **La zone de données se termine à `0x30 + data_size`.** À partir de là
   commence la table des noms : des couples `(hash, offset)` puis des chaînes
   terminées par `00`, dont on lit déjà les noms d'arbres
   (`CHARA_PARAM_INFO_BEGIN`, `BOSS_CHARA_INFO`, …). La disposition exacte de
   cette table reste **[à confirmer]**.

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
| `yokaispot_common_0.08h.cfg.bin` | 19 596 | inconnu | pas de `data_size` à `+0x04`, hash `0x4BC0A14A` à `+0x14` : autre variante **[à confirmer]** |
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
