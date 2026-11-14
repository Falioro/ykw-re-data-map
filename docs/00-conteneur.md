# 00 — Conteneur : NCSD, NCCH, ExeFS

**Statut : ✅ prouvé** — chaque offset ci-dessous a été lu dans le fichier.

## En bref

Un `.3ds` (CCI) est un **NCSD** qui contient une ou plusieurs partitions
**NCCH**. Celle qui nous intéresse porte le jeu : son **ExeFS** contient le code
exécutable, son **RomFS** contient les données.

## NCSD

| Élément | Offset | Valeur mesurée |
|---|---|---|
| Signature | `0x000` | 0x100 octets, ignorés |
| Magie | `0x100` | `NCSD` |
| Table des partitions | `0x120` | 8 entrées : offset et taille en unités de `0x200` |
| Partition 0 | `0x4000` | 1271 Mo — le jeu |

## NCCH (partition 0)

| Élément | Offset | Valeur mesurée |
|---|---|---|
| Magie | `0x4000 + 0x100` | `NCCH` — **pas à `+0`**, la signature occupe le début |
| Product code | `0x4000 + 0x150` | `CTR-P-AYWP` |
| Flags crypto | `0x4000 + 0x1BF` | `0x00` → **non chiffré** |
| ExeFS | `0x4000 + 0x1A0` | `0xC00` octets, 3,42 Mo |
| RomFS | `0x4000 + 0x1B0` | `0x36C000`, 1267 Mo |

Le flag crypto à `0x00` est ce qui rend tout le reste lisible sans `boot9.bin` :
pas de déchiffrement à faire, on attaque directement les structures.

## ExeFS

La table fait `0x200` octets, en entrées de 16 octets
(`nom[8]`, `offset u32`, `taille u32`). **Les offsets sont relatifs à la fin de
la table, pas à son début** — c'est le piège classique.

| Fichier | Taille |
|---|---|
| `.code` | 3 226 676 o |
| `banner` | 333 888 o |
| `icon` | 14 016 o |
| `logo` | 8 192 o |

## Carte mémoire des segments (exheader)

L'exheader (`NCCH+0x200`, 1 Ko) déclare où chaque segment est chargé et sa
taille arrondie aux pages. `ctrtool -i` l'affiche :

| Segment | Adresse | Taille | Pages |
|---|---|---|---|
| texte | `0x00100000` | `0x3C07E8` | `0x3C1000` |
| read-only | `0x004C1000` | `0x0FD9D4` | `0x0FE000` |
| data | `0x005BF000` | `0x0402CC` | `0x041000` |
| bss | `0x005FF2CC` *(déduit)* | `0x0A8E50` | — |
| pile | — | `0x6000` | — |

Les trois tailles arrondies — `0x3C1000 + 0xFE000 + 0x41000` — donnent
exactement les **5 242 880 octets** du `.code` décompressé. Deux conséquences,
toutes deux vérifiées en désassemblant :

- le pool littéral qu'on trouve à `0x004887F8` est dans le **texte**, pas dans
  une table de données séparée ;
- les pointeurs `0x005C7xxx` qu'il contient visent le **data** (`0x5BF000` à
  `0x600000`), pas la FCRAM à `0x08000000`.

## L'outil de référence : ctrtool

[ctrtool](https://github.com/3DSGuy/Project_CTR) (Project_CTR, binaire Windows
x64) lit ces conteneurs et sert de contrôle indépendant :

```bash
ctrtool -i jeu.3ds                 # en-têtes NCSD / NCCH / exheader
ctrtool --exefsdir=exefs jeu.3ds   # .code, banner, icon, logo
ctrtool --listromfs jeu.3ds        # arborescence RomFS
```

Mesuré sur la version européenne : ses valeurs d'ExeFS (`0xC00`, `0x36B200`) et
de RomFS (`0x36C000`, `0x4F3B9000`) sont **identiques** à celles de cette page,
et le `code.bin` qu'il extrait est **octet pour octet identique** au `.code`
décompressé par `tools/lzss.py` — SHA-256 `A11CFDA1…87AEA`, 5 242 880 octets.

## Le `.code` est compressé : LZSS inverse

Le flag `CompressExefsCode` de l'exheader (`NCCH+0x20D`, bit 0) vaut **1**, et
le segment texte déclaré fait `0x3C07E8` octets pour un `.code` de `0x313CF4` :
le loader décompresse avant de mapper.

Le format n'est pas un LZSS qui avance : c'est un **LZSS inverse**, celui que la
communauté appelle *backwards LZ77* ou **BLZ**. Trois implémentations
concordent : Azahar (`src/core/file_sys/ncch_container.cpp`, `LZSS_Decompress`),
le `lz.rs` de [Clockwork](https://github.com/watchmakerers/clockwork) (outil
`ctrx`), et `tools/lzss.py`.

| Élément | Valeur |
|---|---|
| pied | 8 octets à la fin du fichier |
| `pied+0x0` | `top` (octet haut) et `bottom` (24 bits bas) |
| `pied+0x4` | `taille_décompressée − taille_compressée` |
| départ | `index = taille − top`, décroissant |
| arrêt | `index ≤ taille − bottom` |
| écriture | à rebours, depuis la fin du tampon de sortie |

Un octet de contrôle donne 8 bits, du plus fort au plus faible : bit à 1 =
recopie (2 octets : longueur `(seg >> 12) + 3`, déplacement `(seg & 0xFFF) + 2`),
bit à 0 = littéral.

**Vérification** : `tools/lzss.py` sort `5 242 880` octets, dont
**786 432 mots sur 786 432** identiques au dump mémoire sur 3 Mo. Ces 5 Mo sont
exactement la somme des trois segments déclarés : texte `0x3C1000` +
read-only `0xFE000` + data `0x41000`.

```bash
python tools/lzss.py jeu.3ds -o code.bin
```

**Conséquence pratique** : le code complet s'obtient sans émulateur. Le dump
mémoire garde son intérêt pour l'état *exécuté*, mais il n'est plus nécessaire
pour lire le code statique — et celui de référence était tronqué :
`0x00100000`–`0x00400000` ne couvre que 76 % du segment texte.

## Comment vérifier

```python
import struct
b = open("jeu.3ds", "rb").read(0x5000)
assert b[0x100:0x104] == b"NCSD"
assert b[0x4000 + 0x100:0x4000 + 0x104] == b"NCCH"
print(b[0x4000 + 0x150:0x4000 + 0x15C])   # b'CTR-P-AYWP'
print(hex(b[0x4000 + 0x1BF]))             # 0x00 -> non chiffré
```
