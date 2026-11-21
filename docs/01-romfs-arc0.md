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
0x04  0x48          offset de la table des dossiers
0x08  0x5784        offset de la table de hachages des dossiers (`22 404`)
0x0C  0x6E80        offset de la table des entrées
0x10  0x5E894       offset de la table des noms
0x14  0x7CB78       offset des données de fichiers (`DATA_BASE`)
0x1C  0x6CB4        27 828  nombre d'entrées
```

### Compression L5CC

Chaque table est précédée d'un en-tête 32 bits :

- bits 0–2 : méthode — `0` brut, `1` LZ10, `2` Huffman 4 bits, `3` Huffman 8 bits,
  `4` RLE, `5` zlib ;
- bits 3–31 : taille décompressée.

| Table | Plage dans `yw1_a.fa` | Méthode | Bloc L5CC (données) | Décompressé |
|---|---|---|---|---|
| Dossiers | `0x48..0x5784` | Huffman 8 bits (`3`) | 22 332 o (`22 328`) | 29 420 = 1 471 × 20 |
| Hachages dossiers | `0x5784..0x6E80` | brut (`0`) | 5 884 o (`5 880`) | 5 880 = 1 470 × 4 |
| Entrées | `0x6E80..0x5E894` | Huffman 8 bits (`3`) | 358 932 o (`358 928`) | 445 248 = 27 828 × 16 |
| Noms | `0x5E894..0x7CB78` | LZ10 (`1`) | 123 620 o (`123 616`) | 702 479 (CP932) |

> Cross-check : `runtime/src/level5.cpp` de
> [Clockwork](https://github.com/watchmakerers/clockwork) implémente les mêmes
> méthodes `0` à `4`, et décompresse les tables une par une au chargement de
> l'archive (`tools/xq.py::decompress_l5` décode les quatre sans erreur). La
> méthode `5` (zlib) n'apparaît pas dans ce fichier.

### Dossiers (20 octets)

`1 471` entrées de 20 octets (`<IHHHHII`) :

```
u32 dir_crc      CRC32 (zlib) du nom de dossier, ou 0xFFFFFFFF pour la racine ""
u16 child_start  premier sous-dossier
u16 child_cnt    nombre de sous-dossiers
u16 first_file   indice du premier fichier dans `entries`
u16 file_cnt     nombre de fichiers dans ce dossier
u32 fnames_off   base des noms de fichiers du dossier dans `names`
u32 dname_off    offset du nom de dossier dans `names` (`0` = "")
```

Les `1 470` premiers dossiers (`0..1469`) ont tous un `dir_crc` exact
(`1 470 / 1 470`). L'entrée `1 470` porte `dir_crc = 0xFFFFFFFF`, `dname_off = 0`
(`""`), `first_file = 0`, `file_cnt = 1`, `fnames_off = 1` : c'est la **racine**,
qui référence `entries[0]` (`fix.xr`, `57 888` o à `0x7CB78`).

### Entrées de fichiers (16 octets)

```
u32 crc32    CRC32 standard (zlib) du nom de fichier seul (`fname`)
u32 name_off offset relatif à `dir[d].fnames_off` dans `names`
u32 offset   relatif à la base des données (`0x7CB78`)
u32 taille
```

### Noms

Chaînes CP932/ASCII terminées par `00` : d'abord les noms de dossiers (`…/`),
suivis des noms de fichiers du dossier courant depuis `fnames_off`. Ignorer la
table des dossiers et lire `name_off` séquentiellement ne résolvait que
`26 469 / 27 828` chemins (avec `819` doublons) ; avec `dir[d].fnames_off +
entry.name_off`, tous les noms tombent juste.

> **Piège** : les offsets sont relatifs à `dataOffset` (`0x7CB78`).
> `data[offset:offset+size]` donne des données fausses ; il faut
> `data[0x7CB78+offset : 0x7CB78+offset+size]`.

### Résultat

**27 828 / 27 828 fichiers, 100 % des CRC appariés (`1 470 / 1 470` dossiers +
`27 828 / 27 828` fichiers)** — reconstruits de façon autonome par
`tools/arc0_extract.py --archive yw1_a.fa` sans index externe.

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

L'outil qui applique cette règle : `tools/arc0_extract.py` (autonome sur
`--archive yw1_a.fa` ; `--index` reste optionnel).

```python
ARC, DATA = "yw1_a.fa", 0x7CB78
with open(ARC, "rb") as f:
    for entry in entries.values():         # reconstruit depuis dirs + entries + names
        f.seek(entry.offset + DATA)
        blob = f.read(entry.size)
```
