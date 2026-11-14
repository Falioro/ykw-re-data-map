# 08 — Le Médallium

**Statut : ✅ structure et emplacement** — la numérotation, la mise en page, le
champ de bits de sauvegarde et la source du rang sont mesurés. Restent ouverts
les textes (biographie, talent), la rareté du cadre et le marqueur `NOUV.`.

## Numérotation

**246 numéros, de 0 à 245, sans trou.** Le `0` est particulier : il sert aux
lignes qui n'ont pas d'entrée de Médallium, notamment des boss.

Le numéro d'une espèce est le champ **`+0xD8`** de `chara_param` (champ 49).
Il a été déplacé en jeu pour vérifier la dépendance : Jibanyan, ligne 90,
portait `93` et la fiche affichait « **N° 093** » ; passé à `245`, il a quitté
la page 07 pour la page 20.

## Mise en page : 12 par page, 21 pages

```
page        = (n − 1) // 12
emplacement = ((n − 1) % 12) + 1
```

Vérifié sur la capture du jeu : `n = 93` → page **07**, emplacement **9**.
La page 07 couvre donc les numéros 85 à 96, et le libellé de page est à base 0
(la dernière page, 20, ne porte que les numéros 241 à 245).

Les numéros sont **bloqués par tribu**, dans un ordre fixe, et les blocs se
chevauchent d'une page — une page affiche donc deux tribus :

| Tribu | Numéros | Pages |
|---|---|---|
| Vaillant | 1 → 28 | 00 à 02 |
| Mystérieux | 25 → 60 | 02 à 04 |
| Costaud | 49 → 84 | 04 à 06 |
| Mignon | 73 → 120 | 06 à 09 |
| Bienveillant | 109 → 144 | 09 à 11 |
| Sombre | 133 → 168 | 11 à 13 |
| Sinistre | 157 → 192 | 13 à 15 |
| Insaisissable | 181 → 216 | 15 à 17 |
| *(sans tribu)* | 217 → 245 | 18 à 20 |

## D'où vient chaque colonne

| Élément affiché | Source |
|---|---|
| Numéro | `chara_param` `+0xD8` |
| Tribu | `chara_param` `+0x1C` |
| Rang (E à S) | `chara_base`, `CHARA_BASE_YOKAI_INFO`, **champ 10**, avec `0=E, 1=D, 2=C, 3=B, 4=A, 5=S` |
| Attaque, technique, amultime, envoûtement | `chara_param` `+0x40`, `+0x44`, `+0x48`, `+0x4C` |
| Biographie, talent | ressources texte par langue — non localisées |

Le rang a été vérifié sur 18 fiches consécutives (numéros 93 à 110, tribu
Mignon) : **18 sur 18** concordent avec le champ 10. Exemple : Blizzaria et
Damona, rang `S`, portent `5` ; Jibanyan, rang `D`, porte `1`.

## Sauvegarde : le champ de bits des entrées obtenues

Les entrées obtenues forment un champ de bits à **`0x4DC`** du fichier
déchiffré : l'entrée `n` occupe le bit `n % 8` de l'octet `0x4DC + n // 8`.
246 entrées tiennent donc dans **31 octets**.

La sémantique est **« obtenu »**, pas « vu » : comparaison de deux sauvegardes
de la même partie, celle du 13/11 et celle du 14/11 après une session de jeu.

| Sauvegarde | Entrées actives |
|---|---|
| 13/11 | 13 : `1, 6, 19, 37, 57, 70, 84, 87, 93, 144, 166, 179, 224` |
| 14/11 | 16 : les mêmes **plus `7, 141, 169`** |

`169` est Corniot, obtenu pendant la session. À l'inverse Kappacap (`96`), croisé
en combat mais jamais recruté, est resté à `0` — et sa fiche affichait bien
`???`. Les bits allumés au-delà de 245 dans la même zone (`262`, `263`)
appartiennent à une autre structure, ce ne sont pas des entrées.

La sauvegarde **ne contient aucun `ParamHash`** : ni celui de Corniot ni celui
de Jibanyan ne s'y trouvent. Tout passe par le numéro.

Vérifier une sauvegarde déchiffrée :

```python
import sys; sys.path.insert(0, "tools")
import medallium
s = open("game1.clear.yw", "rb").read()
print([n for n in range(246) if medallium.has(s, n)])
```

## Anomalies mesurées

- **32 numéros sont portés par plusieurs lignes** de `chara_param` (398 lignes
  pour 246 numéros) : ce sont des doublons d'espèce, et c'est la première ligne
  qui remplit l'emplacement.
- **Deux collisions réelles** : le numéro `0`, partagé par toutes les tribus,
  et le **`166`**, porté à la fois par une ligne Mignon et une ligne Sinistre
  **[à confirmer]** — on ne sait pas encore laquelle gagne à l'affichage.

## Ressources dans l'archive

| Fichier | Rôle |
|---|---|
| `data/menu/mm_medal_d00_<lang>.xa` | interface du Médallium, une par langue (~240 Ko) |
| `data/menu/mm_medal_u00_<lang>_f.xa` | variante « u00 » |
| `data/menu/img/y_medal_{nml,rare,lege}01..08.xi` | cadres de médaillon : **normal, rare, légendaire** par tribu |
| `data/menu/img/y_medal_bg.xi` | fond |

Les trois familles de cadres prouvent qu'une **classe de rareté** existe, mais
le champ qui la porte n'est pas identifié **[à confirmer]** — ni dans
`chara_param` ni dans `CHARA_BASE_YOKAI_INFO` parmi les champs déjà nommés.

## Ce qui reste ouvert

1. Où sont les textes de biographie et de talent, et comment ils sont indexés
   (par numéro, par hash ?).
2. Le champ source de la rareté du cadre (normale / rare / légendaire).
3. Le stockage du marqueur `NOUV.` affiché sur les entrées récemment obtenues.
