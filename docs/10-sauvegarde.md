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

## Le conteneur, par ctrtool

```
TitleId        0004000000167800
Product code   CTR-P-AYWP
CryptoType     00            -> contenu non chiffré, extraction directe
Media          CARD1, blocs 0x200, MediaSizeUsed 0x4F97F000
TitleVersion   v0
```

## Ce qui reste à placer

| Élément | Mesure négative | Piste |
|---|---|---|
| Temps de jeu (`11:50`) | absent en secondes (42 600), minutes (710), dixièmes (4 260) et frames (2 556 000) | deux champs heure/minute séparés, ou compteur de pas |
| Ordre de l'équipe (6 actifs) | des suites d'indices `0..20` existent dans la zone, aucune ne forme 6 slots nets | diffé de deux sauvegardes en changeant un membre |
| Objets, quêtes, journal | pas encore cherchés | injecter une valeur connue puis chercher |

La méthode qui marche reste la même que pour `0x4DC` et `0x73CC` : **une valeur
lue à l'écran, une recherche dans le clair, une confirmation par différence.**
