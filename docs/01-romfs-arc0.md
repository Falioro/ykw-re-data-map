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
1 → 2 → 3 n'étant qu'une vue. **Vérifié sur la ROM** — voir ci-dessous.

### Mesures sur la version européenne

RomFS à `0x370000` du fichier `.3ds` (NCCH à `0x4000`, champ `+0x1B0` = `0x1B60`
unités de `0x200`). En-tête lu à cet offset : `IVFC 00 00 01 00`.

| Champ | Valeur |
|---|---|
| master hash size (`+0x08`) | `0x280` |
| niveau 1 — taille (`+0x14`) | `0x13A80` |
| niveau 2 — taille (`+0x2C`) | `0x9D3A00` |
| niveau 3 — taille (`+0x44`) | `0x4E9CF170` |
| tailles de bloc | `0x1000` partout |

L'arithmétique se referme : `0x1000 + L3 + L1 + L2` retombe sur le champ taille
du NCCH (`0x4F3B9000`). L'ordre physique est donc bien **en-tête, hash maître,
niveau 3, niveau 1, niveau 2**.

### La base des fichiers est dérivée, plus calibrée

Le niveau 3 commence à `0x1000` et s'ouvre sur un en-tête de `0x28` octets :

| Offset L3 | Champ | Valeur |
|---|---|---|
| `+0x00` | longueur d'en-tête | `0x28` |
| `+0x04` | table de hachage des répertoires | `0x28` |
| `+0x0C` | table des répertoires | `0x3C` |
| `+0x1C` | table des fichiers | `0x2A7C` (`0x39540` octets) |
| **`+0x24`** | **File Data Offset** | **`0x3BFC0`** |

```
base_fichiers = 0x1000 + 0x3BFC0 = 0x3CFC0   (relatif au RomFS)
```

**Preuve** : à `0x3CFC0`, les quatre octets sont `ARC0` — le début de
`yw1_a.fa`, le premier fichier du RomFS. La constante `0x3CFC0` du code devient
donc `debut_niveau3 + FileDataOffset`, calculée à chaque lecture.

> **Correction** : la version précédente de cette page justifiait `0x3CFC0` par
> « 8 `.bcstm` sur 8 commencent par `CSTM` à cet offset ». C'est incompatible
> avec ce qui précède — à `0x3CFC0` commence `ARC0`, pas un flux audio. La
> vérification portait donc sur d'autres offsets (les `.bcstm` sont plus loin
> dans la zone de données), et la vraie validation est l'arithmétique ci-dessus.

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
| Répertoires | Huffman 8 bits | 22 328 | 29 420 |
| Entrées | Huffman 8 bits | 358 928 | 445 248 = 27 828 × 16 |
| Noms | LZ10 | 123 616 | 702 479 |

> Cross-check : `runtime/src/level5.cpp` de
> [Clockwork](https://github.com/watchmakerers/clockwork) implémente les mêmes
> méthodes `0` à `4`, et décompresse les trois tables une par une au chargement
> de l'archive. La méthode `5` (zlib) n'apparaît pas dans ce fichier.

### Entrées de fichiers

16 octets, dans l'ordre :

```
u32 crc32    CRC32 standard (zlib) du nom de fichier
u32 name_off offset du nom dans le bloc de chaînes du dossier (26 469 / 27 828)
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

## Extraire correctement un fichier de l'ARC0

L'index de l'archive donne déjà la taille et l'offset de chaque fichier, mais
l'offset est **relatif au début de la zone de données**, pas au fichier :

```
absolu = offset_index + 0x7CB78
```

Contrôle, sur deux fichiers déjà localisés autrement :

| Fichier | offset d'index | + `0x7CB78` | attendu |
|---|---|---|---|
| `chara_param_0.01.cfg.bin` | `539 343 876` | `0x202D877C` | ✅ |
| `chara_param_0.02.cfg.bin` | `539 449 368` | `0x202F2390` | ✅ |

C'est la cause des extractions cassées qui ont coûté une session entière :
`chara_param_0.01.cfg.bin` faisait 3 octets, `chara_param_0.02.cfg.bin` en
faisait 0, et `yokaispot_common` contenait en réalité un fragment de la `0.02`.
Les noms, eux, venaient bien de la table ; ce sont les offsets qui étaient faux.

L'outil qui applique cette règle : `tools/arc0_extract.py`.

```python
ARC, DATA = "yw1_a.fa", 0x7CB78
with open(ARC, "rb") as f:
    for size, rel, name in index:          # lu depuis la table des fichiers
        f.seek(rel + DATA)
        blob = f.read(size)
```
