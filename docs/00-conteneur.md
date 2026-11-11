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

## Piège : le `.code` du ROM n'est pas l'image exécutée

Comparaison mot à mot entre le `.code` extrait de l'ExeFS et la mémoire de
l'émulateur : identique sur les premiers `0x50` octets (la table de sauts),
**divergent ensuite**. Le `.code` du conteneur n'est donc pas ce que le CPU
exécute.

**Conséquence pratique : toujours dumper le code depuis la mémoire.**

```bash
# Azahar lancé avec le stub GDB sur 4003
arm-none-eabi-gdb -q -batch \
  -ex "set confirm off" -ex "target remote 127.0.0.1:4003" \
  -ex "dump binary memory ykw_code_mem.bin 0x00100000 0x00400000" \
  -ex "detach"
```

Dump de référence : 3 Mo à la base `0x00100000`, recoupé à `0x288C38`.

> **Hypothèse en cours** : le `.code` serait compressé **BLZ** (format 3DS
> documenté sur [3dbrew](https://www.3dbrew.org/wiki/BLZ)), éventuellement
> signalé par un flag de l'exheader NCCH. Test : décompresser le `.code` et
> comparer à `ykw_code_mem.bin`. Si ça recoupe, l'énigme est résolue.
> **[à confirmer]**

## Comment vérifier

```python
import struct
b = open("jeu.3ds", "rb").read(0x5000)
assert b[0x100:0x104] == b"NCSD"
assert b[0x4000 + 0x100:0x4000 + 0x104] == b"NCCH"
print(b[0x4000 + 0x150:0x4000 + 0x15C])   # b'CTR-P-AYWP'
print(hex(b[0x4000 + 0x1BF]))             # 0x00 -> non chiffré
```
