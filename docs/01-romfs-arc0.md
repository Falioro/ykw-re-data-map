# 01 — RomFS et archive ARC0

**Statut : ✅ prouvé** pour la localisation des données ; 🟡 pour l'en-tête IVFC.

## RomFS : en-tête IVFC non standard

L'en-tête `IVFC` du RomFS annonce la **version `0x10000`** — une variante que ni
les parseurs usuels ni `pyctr` n'acceptent en l'état.

Contournement utilisé ici :

- les **noms de fichiers sont en UTF-16** et lisibles tels quels dans l'en-tête ;
- la base des données de fichiers a été calibrée empiriquement à **`0x3CFC0`**
  (relatif au début du RomFS).

Vérification : **8 fichiers `.bcstm` sur 8** commencent bien par `CSTM` à cet
offset. C'est une preuve solide, mais la valeur reste *calibrée*, pas *dérivée*
de la structure IVFC — d'où le statut 🟡.

> **À faire** : écrire un parseur IVFC `0x10000` propre. Une fois la base
> dérivée des niveaux IVFC au lieu d'être devinée, le hack `0x3CFC0` disparaît
> et le parseur devient réutilisable (Kuriimu2, pyctr).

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
