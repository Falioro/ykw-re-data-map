# 01 — RomFS et archive ARC0

**Statut : ✅ prouvé** pour la localisation des données ; 🟡 pour l'en-tête IVFC.

## RomFS : en-tête IVFC

L'en-tête s'ouvre sur `IVFC` suivi des octets `00 00 01 00`. Lus comme un `u32`
little-endian à `+0x04`, ils donnent **`0x10000`** — et ce n'est **pas** une
variante exotique : c'est la version standard du RomFS 3DS, documentée par
GBATEK, section *3DS Files — NCCH RomFS*
([gbatek.htm](http://problemkaputt.de/gbatek.htm), [page isolée](https://www3.retrolib.info/_misc/problemkaputt.de/gbatek-3ds-files-ncch-romfs.htm)).
Le refus de `pyctr` venait donc d'autre chose que du format.

Disposition de l'en-tête (`0x5C` octets), d'après GBATEK :

| Offset | Taille | Champ |
|---|---|---|
| `0x00` | 8 | magie `IVFC` + version `00 00 01 00` |
| `0x08` | 4 | taille du hash maître (souvent `0x20`) |
| `0x0C` | 8 | offset logique niveau 1 |
| `0x14` | 8 | taille des SHA256 du niveau 1 |
| `0x1C` | 4 | taille de bloc niveau 1 (`1 SHL N`, souvent `0x0C`) |
| `0x24` | 8 | offset logique niveau 2 |
| `0x2C` | 8 | taille des SHA256 du niveau 2 |
| `0x34` | 4 | taille de bloc niveau 2 |
| `0x3C` | 8 | offset logique niveau 3 |
| `0x44` | 8 | **taille de la zone répertoires/fichiers** |
| `0x4C` | 4 | taille de bloc niveau 3 |
| `0x54` | 4 | taille de l'en-tête (souvent `0x5C`) |

GBATEK annonce un ordre **physique** niveau 3 → 1 → 2, les niveaux logiques
1 → 2 → 3 n'étant qu'une vue. **[à confirmer]** sur la ROM : c'est ce point qui
décide si `0x3CFC0` désigne le début du niveau 3 ou la base des données de
fichiers à l'intérieur du niveau 3.

### Mesure actuelle (contournement)

- les **noms de fichiers sont en UTF-16** et lisibles tels quels ;
- la base des données de fichiers a été calibrée à **`0x3CFC0`** (relatif au
  début du RomFS) ;
- vérification : **8 fichiers `.bcstm` sur 8** commencent par `CSTM` à cet
  offset.

C'est une preuve solide, mais la valeur reste *calibrée*, pas *dérivée*.

### Remplacer `0x3CFC0` par une valeur dérivée

Le niveau 3 commence lui-même par un en-tête de `0x28` octets dont le champ
`File Data Offset` (`+0x24`) donne l'offset des données de fichiers, relatif au
début du niveau 3 :

```
base_fichiers = debut_niveau3 + u32(romfs + debut_niveau3 + 0x24)
```

Le contrôle ne change pas : les **8 `.bcstm` sur 8** doivent toujours commencer
par `CSTM`. Si la formule retrouve `0x3CFC0`, la constante disparaît du code et
le parseur devient réutilisable.

Contenu du RomFS : 2 613 fichiers audio, 43 vidéos `.moflex`, et les gros
conteneurs de données.

## Archive ARC0 : `yw1_a.fa`

Le conteneur principal, **546 Mo**, rangé dans le RomFS.

```
0x00  "ARC0"
0x04  0x48          taille de l'en-tête
0x08  0x5784        22404
0x0C  0x6E80        offset de la table des entrées
0x10  0x5E894       offset de la table des noms
0x14  0x7CB78       offset des données de fichiers
0x1C  0x6CB4        27828  nombre d'entrées
```

### Compression L5CC

Chaque table est précédée d'un en-tête 32 bits :

- bits 0–2 : méthode — `0` brut, `1` LZ10, `2` Huffman 4 bits, `3` Huffman 8 bits,
  `4` RLE, `5` zlib ;
- bits 3–31 : taille décompressée.

| Table | Méthode | Compressé | Décompressé |
|---|---|---|---|
| Entrées | Huffman 8 bits | 358 928 | 445 248 = 27 828 × 16 |
| Noms | LZ10 | 123 616 | 702 479 |

### Entrées de fichiers

16 octets, dans l'ordre :

```
u32 crc32    CRC32 standard (zlib) du nom de fichier
u32 ?        inconnu [à confirmer]
u32 offset   relatif à la base des données (0x7CB78)
u32 taille
```

### Noms

Suite de chaînes ASCII terminées par `00`. Un nom finissant par `/` est un
dossier ; les fichiers suivants en héritent jusqu'au prochain dossier.

> **Piège** : les offsets sont relatifs à `dataOffset` (`0x7CB78`).
> `data[offset:offset+size]` donne des données fausses ; il faut
> `data[0x7CB78+offset : 0x7CB78+offset+size]`.

### Résultat

**27 828 fichiers, 100 % des CRC appariés** — c'est la validation du parseur :
si un seul nom ne tombe pas sur son CRC, la lecture des noms est décalée.

```
data/   26 493   (res 11 283, txt 7 220, menu 3 304, character 1 514,
                  map 1 185, event 1 035, eff 681, snd 263, spr 8)
seq/     1 319   scripts .xq
sky/ 8 · ctr/ 4 · fnt/ 3
```

Extensions : `.bin` 15 507, `.npcbin` 3 350, `.xc` 3 201, `.xi` 2 538,
`.xq` 1 319, `.xa` 1 024, `.xv` 495, `.cfg` 231.

## Ordre d'extraction

```
jeu.3ds → NCSD → NCCH → RomFS (IVFC) → yw1_a.fa (ARC0/L5CC) → data/res/...cfg.bin
```

Chaque étage a son piège (signature avant la magie, offsets relatifs, données
compressées par table) : d'où la règle de valider chaque étage par un compte
connu avant de passer au suivant.
