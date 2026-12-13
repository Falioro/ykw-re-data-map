# 08 — Le Médallium

**Statut : ✅ complet sur la logique d'affichage et de sauvegarde** — la
numérotation, la mise en page, les trois champs de bits de sauvegarde (`Vu`,
`Obtenu`, `NOUV.`), la source des rangs/badges et celle des cadres de grille sont
vérifiés dans le binaire.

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
| Rang (E à S) | `chara_base`, `CHARA_BASE_YOKAI_INFO` : **champ 11** de `0.04j` (champ 10 de `0.02d`), avec `0=E, 1=D, 2=C, 3=B, 4=A, 5=S` |
| Badge `RARE` | `chara_base_0.04j`, `CHARA_BASE_YOKAI_INFO` **champ 12** : `0` normale, `1` rare (53 espèces sur 340) |
| Attaque, technique, amultime, envoûtement | `chara_param` `+0x40`, `+0x44`, `+0x48`, `+0x4C` |
| Biographie | `data/res/text/chara_text_<lang>.cfg.bin`, entrée = **ligne** de `chara_param` |
| Talent | `data/res/text/chara_ability_text_<lang>.cfg.bin` |

Le rang a été vérifié sur 18 fiches consécutives (numéros 93 à 110, tribu
Mignon) : **18 sur 18** concordent avec le champ 11 de `chara_base_0.04j` — et
avec le champ 10 de `0.02d`, les deux révisions encodant la même échelle.
Exemple : Blizzaria et Damona, rang `S`, portent `5` ; Jibanyan, rang `D`,
porte `1`. La révision réellement lue est **`0.04j`** : un patch d'un octet sur
le champ 11 du N° 090 a fait apparaître un rang `B` à l'écran.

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

## Les textes : indexés par la ligne, pas par le numéro

`data/res/text/chara_text_<lang>.cfg.bin` est un T2b (pied `0x62327401`) :
776 nœuds annoncés, bloc de chaînes à **`0xA330`** (34 066 octets, 699 chaînes),
et un premier arbre de **245 entrées de 24 octets**. Chaque entrée porte un
hash, un zéro, un **offset dans le bloc de chaînes**, un zéro.

L'entrée `n` correspond à la **ligne `n` de `chara_param`**, pas au numéro de
Médallium : Jibanyan est ligne 90, et l'entrée 90 pointe sur « Après s'être fait
rouler dessus par un camion… », exactement la biographie qu'affiche le jeu. Son
numéro 93 n'apparaît pas une seule fois dans le fichier — la seule clé est
l'indice de ligne.

| Fichier | Contenu | Mesure |
|---|---|---|
| `data/res/text/chara_text_<lang>.cfg.bin` | biographies | 245 entrées × 24 o, chaînes à `0xA330` |
| `data/res/text/chara_ability_text_<lang>.cfg.bin` | talents (« Adrénaline ») | 18 176 o, 988 chaînes |
| `data/res/text/skill_text_<lang>.cfg.bin` | compétences (« Ralentissement ») | 172 544 o |

Les trois existent par langue (`_fr`, `_en`, `_de`, `_es`, `_it`, `_engb`…). Pour
retrouver un texte : chercher les octets UTF-8 de la phrase dans `yw1_a.fa`, puis
remonter à l'offset de l'entrée par `offset = position − 0xA330 − arbre`.

## Anomalies mesurées

- **32 numéros sont portés par plusieurs lignes** de `chara_param` (398 lignes
  pour 246 numéros) : ce sont des doublons d'espèce, et c'est la première ligne
  qui remplit l'emplacement.
- **Collision résolue (`#166`)** : dans `chara_param_0.02.cfg.bin`, les deux
  lignes portant `MedaliumOffset = 166` partagent le même `BaseHash`
  (`0xADF03F88`, `chara_base_0.04j[88]`), mais seule la ligne `87`
  (`0x4C3C`, `ParamHash = 0x8443D22D`, `ScoutableHash = 0x13445632`) a
  **`ShowInMedalium = 1`** (`+0xDC`) ; la ligne `243` (`0xD4BC`,
  `ParamHash = 0xE37EB56C`, `ScoutableHash = 0`) a **`ShowInMedalium = 0`** et
  n'est pas affichée. Sur les 398 entrées de `0.02`, chaque numéro `1..245` n'a
  qu'une seule entrée avec `ShowInMedalium = 1` (seul `0` est partagé par les
  entrées hors Médallium).

## Ressources dans l'archive

| Fichier | Rôle |
|---|---|
| `data/menu/mm_medal_d00_<lang>.xa` | interface du Médallium, une par langue (~240 Ko) |
| `data/menu/mm_medal_u00_<lang>_f.xa` | variante « u00 » |
| `data/menu/face_icon/face_icon.xi` | planche `1024 × 512` (`RGBA4444` tuilé `8 × 8`) des icônes de grille `44 × 44` px **avec leur cadre pré-rendu** |
| `data/menu/img/y_medal_{nml,rare,lege}01..08.xi` | grands cadres de médaille (normal, rare, légendaire par tribu), utilisés par `win_fr.xa` (`016.pbi`, `#youkai_get 0`) |
| `data/menu/img/y_medal_bg.xi` | fond (`0x736751F2`, appelé dans `DictionaryMenu_LegendPageIconSetup`) |

La **rareté** affichée en badge est le **champ 12** de
`CHARA_BASE_YOKAI_INFO` dans `chara_base_0.04j` : `0` = normale, `1` = `RARE`
(53 espèces sur 340). Elle est **indépendante du rang**, et c'est prouvé par deux
patches d'un octet suivis d'une lecture à l'écran :

| Écriture | Rang affiché | Badge |
|---|---|---|
| champ 11 : `0 → 3` (N° 090) | **B** | aucun |
| champ 12 : `0 → 1`, rang laissé à 0 | **E** | **`RARE`** |
| champ 13 : `0 → 1` (N° 001 Woko) | **E** | **`LÉGENDAIRE`** |
| champ 13 : `0 → 1` avec `champ 12 = 1` (N° 006 Samoumouraï) | **B** | **`LÉGENDAIRE`** *(l'emporte sur `RARE`)* |
| champ 13 : `1 → 0` (N° 214 Shogunyan) | **S** | aucun |

Le **champ 13** de `CHARA_BASE_YOKAI_INFO` (`0.04j`) est donc le drapeau du
badge **`LÉGENDAIRE`** (`0` = non, `1` = `LÉGENDAIRE` ; exactement 5 espèces
sur 340 : numéros `214..218`), et quand les champs 12 et 13 valent tous deux
`1`, `LÉGENDAIRE` l'emporte sur `RARE` sur la fiche.

En revanche, ce champ 13 ne pilote **pas** le cadre doré/irisé de l'icône de
médaillon dans la grille du Médallium : Woko et Samoumouraï conservent leur
cadre normal, et Shogunyan ne perd pas le sien. Le code (`DictionaryMenu_001e.xq`,
`DictionaryMenu_IconUpdate` → `cmd_2110(2600, …, 'mm_res_face_icon', …, 44f,
53.7778f, 51.3333f)` → `0x003AA36C`, ainsi que `0x003A94C8`) ne superpose aucun
cadre sur la grille : il découpe directement la tuile
`(champ 14 × 44, champ 15 × 44)` dans `data/menu/face_icon/face_icon.xi`
(`(22, 10)` pour le `?` inconnu). Inspection directe de l'image : le bord
gris (normal, ex. `(0, 0)`), doré (rare, ex. `(2, 0)`, `(5, 0)`) ou blanc-irisé
(légendaire, ex. `(6, 9)` Shogunyan, `(7, 9)` Komashura) est **dessiné dans la
planche `face_icon.xi` elle-même**.

> **Les deux représentations des champs 14 à 17.** Dans le **fichier**
> (`CHARA_BASE_YOKAI_INFO`, entrées de 108 o), ce sont des `u32` à
> `+0x0C + 4 × k` — donc `+0x44` (champ 14), `+0x48` (15), `+0x4C` (16),
> `+0x50` (17) pour la `0.04j`. Mesuré : champ 14 sur `0..22`, 15 sur `0..10`,
> 16 et 17 sur `0..14`. Les `+0x1C`, `+0x1D`, `+0x1E` et `+0x1F` cités plus haut
> sont les **octets correspondants dans la structure runtime compacte** que lit
> `0x003B762C` — pas les offsets du fichier.

## Marqueur `NOUV.` (`0x04FC`)

La sauvegarde porte trois champs de bits consécutifs de 32 octets en section
`0x01` (base RAM `0x005C7A38`), lus et écrits sur les mêmes indices de
Médallium (`0..245`) :

| Offset déchiffré | Champ RAM | Rôle | Accesseurs dans `code.bin` |
|---|---|---|---|
| `0x04BC..0x04DB` | `+0x404` | **Vu** | lecture `0x00294188`, écriture `0x003AE394`, `0x003AE4E8`, `0x00400C10` |
| `0x04DC..0x04FB` | `+0x424` | **Obtenu** | lecture `0x00291D24`, écriture `0x003AE394` |
| `0x04FC..0x051B` | `+0x444` | **Marqueur `NOUV.`** | lecture `0x0029172C` (`DictionaryMenu_NewUpdate` = `cmd_2110(2608)` → `0x003AB1B4`), écriture `0x00372C60` (`cmd_14014` → `0x003EA87C`) |

Sur la sauvegarde de référence, `0x04FC` porte **123 bits à 1** (sous-ensemble
des 134 bits `Vu` de `0x04BC`). C'est pourquoi la recherche sur les trois seules
espèces obtenues (`7, 141, 169`) l'avait écarté : **`NOUV.` est armé dès qu'une
espèce est vue pour la première fois ou obtenue pour la première fois**
(`0x003AE394`, `0x003AE4E8`, `0x00400C10`), et **effacé au survol/sélection**
dans `DictionaryMenu_Select` et `MenuList_InfoUpdate` (`DictionaryMenu_001e.xq`,
via `cmd_14014(2, id, 0)`).
