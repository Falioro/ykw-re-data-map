# 10 — La sauvegarde (`game1.yw`)

> **État : 🟡** — les ancres principales sont mesurées et recoupées à l'écran ;
> le temps de jeu, l'ordre de l'équipe et les inventaires restent à placer.

## Le fichier

`game1.yw`, **38 624 octets**, dans
`sdmc/.../title/00040000/00167800/data/00000001/`. C'est un **blob chiffré**,
pas un conteneur DISA/DIFF : ni en-tête, ni table de sections, ni CMAC.

| Élément | Valeur |
|---|---|
| Chiffrement | flux XOR, table de 256 octets + premiers impairs, graine dans les 4 derniers octets |
| Contrôle | CRC32 du corps **chiffré**, aux octets `n-8..n-5` |
| Outil | `tools/yw_save.py` : `decrypt()` rend `(clair, crc_ok)` |

**Piège vérifié** : un fichier déjà déchiffré ne se distingue pas à l'œil d'un
fichier chiffré, mais `decrypt()` renvoie alors `crc_ok = False` et un corps de
bruit. Le test rapide : si l'ASCII du nom apparaît à `0x28` **sans**
déchiffrement, le fichier est en clair. C'est le cas des copies
`game1.clear.yw` / `game1.old.clear.yw` de ce dossier — à renommer `.bin`.

## Carte du corps déchiffré

| Offset | Champ | Preuve |
|---|---|---|
| `0x24` | **temps de jeu**, u32 en secondes | `42608` = 11 h 50 min 08 s, le journal affiche 11:50 |
| `0x28` | nom du joueur, UTF-8, terminé par `00` | « Matéo » |
| `0x48` | identifiant de carte courante | `t101i02` |
| `0x84`, `0x88`, `0x8C` | position, trois flottants | x = 4.02, y = 0.00, z = 12.14 |
| `0x4DC` | **Médallium**, 31 octets de bits (bit `n%8` de `0x4DC + n//8`) | 17 entrées, recoupé par deux sauvegardes |
| `0x73CC` | **argent**, u32 en centimes | `23363` = 233,63 €, recoupé à l'écran |
| `0x1D0C` | **liste des Yo-kai**, 21 enregistrements de 92 octets | 1ᵉʳ champ = hash d'espèce `+0x14`, écarts réguliers de 92 |

## La liste des Yo-kai

Un enregistrement par **exemplaire**, pas par espèce : les doublons existent
(deux `7`, deux `19`, deux `70`, deux `1`, deux `6` dans une sauvegarde à 17
espèces). L'espèce est identifiée par **`chara_param` champ 0 (`+0x14`)** — le
même identifiant que celui du sceau légendaire — et non par le numéro de
Médallium ni par le `ParamHash` (`+0x18`), absents du fichier.

Les boss n'y figurent pas : le n° 224 (Triptyk) manque alors que son bit de
Médallium est posé. La liste est donc celle des Yo-kai **de collection**,
l'équipe étant un sous-ensemble ordonné ailleurs.

| Champ de l'enregistrement | Contenu observé |
|---|---|
| `+0x00` | hash d'espèce (`chara_param` `+0x14`) |
| `+0x28` | trois triplets `(u16 id, u8 niveau, u8 0x08)` — attaques/skills |
| `+0x34` | `0x14E` (334), constant sur plusieurs exemplaires — référence d'expérience |
| `+0x38` | deux u16 (ex. 74 et 95) — PV et une statistique |
| `+0x54` | deux u16 identiques sur plusieurs exemplaires (68/68, 43/43) |
| `+0x5C` | hash de l'enregistrement suivant = fin des 92 octets |

## L'inventaire

Une table d'enregistrements de **12 octets** à partir de **`0x608`** :

```
(u16 a, u16 b, u32 hash d'objet, u32 quantité)
```

**Mesure décisive** : le hash `0x6B85C07A` est passé de **8 à 7** entre deux
sauvegardes, exactement quand un « Riz à la prune » a été consommé en jeu
(DISPO. 8 → 7 à l'écran). C'est donc bien la quantité, et `0x6B85C07A` est
l'identifiant de cet objet.

Les deux `u16` forment une **liste chaînée** (`(2,3)`, `(3,7)`, `(4,5)`…) : quand
une quantité tombe à zéro, l'enregistrement disparaît et les suivants glissent.
Trois entrées (quantités 3, 1 et 1) ont ainsi disparu dans le même diff. Il faut
donc **parser par enregistrement**, jamais lire un offset fixe.

**Limite connue** : ce hash n'est ni un hash de `item_text_fr` (les 565 entrées
ne contiennent pas `0x6B85C07A`), ni un CRC32 du nom affiché, ni un CRC32 d'une
variante du nom. La table qui nomme les objets n'est pas dans l'archive, ou elle
passe par un autre identifiant — **[à confirmer]**. En attendant, un objet se
reconnaît par différence : consommer un objet connu et regarder quel compte
bouge.

## `head.yw` — le résumé et l'équipe

Le dossier de sauvegarde contient **deux** fichiers : `game1.yw` (38 624 o, l'état
du jeu) et **`head.yw` (10 176 o)**, chiffré de la même façon, qui porte le
résumé affiché par le menu de chargement.

| Offset | Champ | Preuve |
|---|---|---|
| `0x264C` | **équipe** : six `ParamHash` (`+0x18`), dans l'ordre des slots | six valeurs, noms résolus par la chaîne `chara_base` → `chara_text` |
| `0x2664` | **temps de jeu**, u32 en secondes | même valeur que `game1.yw` : `42608` |

Équipe mesurée : **Jibanyan** (93), **Cigalopin** (87), **Loubarbare** (70),
**Samoumouraï** (6), **Corniot** (169), **Flamente** (166) — Jibanyan en slot 0
et Samoumouraï en slot 3, ce que la capture du journal confirme.

**Les deux fichiers n'emploient pas la même clé d'espèce** : la liste de
`game1.yw` utilise `chara_param` `+0x14`, l'équipe de `head.yw` utilise le
`ParamHash` `+0x18`. Un outil doit connaître les deux.

**Piège de jointure** : `chara_param` contient des lignes en double à `+0xD8 = 0`
(Jibanyan lignes 90 et 268, Loubarbare 159 et 244, Flamente 87 et 243). Indexer
naïvement par hash fait écraser l'entrée utile par une variante et renvoie `0`.

## Le conteneur, par ctrtool

```
TitleId        0004000000167800
Product code   CTR-P-AYWP
CryptoType     00            -> contenu non chiffré, extraction directe
Media          CARD1, blocs 0x200, MediaSizeUsed 0x4F97F000
TitleVersion   v0
```

## Ce qui reste à placer

| Élément | État | Piste |
|---|---|---|
| Objets, inventaire | pas cherché | une quantité connue, puis recherche dans le clair |
| Quêtes et journal | pas cherché | l'identifiant de quête en cours, affiché en jeu |
| Compteurs annexes | `0x174` passe de 70 à 198 à 49 350 entre trois sauvegardes | trop instable pour un compteur de temps : mesurer sur deux parties consécutives |

La méthode qui marche reste la même que pour `0x4DC`, `0x73CC` et `0x24` :
**une valeur lue à l'écran, une recherche dans le clair, une confirmation par
différence** — et, si possible, trois sauvegardes plutôt que deux, pour vérifier
la monotonie.
