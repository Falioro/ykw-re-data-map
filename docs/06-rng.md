# 06 — Aléa : LCG et Xorshift128

**Statut : ✅ LCG, Xorshift128 (recrutement et Bingo-kai) et appelants identifiés.**

## Le générateur

Une seule routine sert de source aléatoire, à `0x00303E68` :

```
0x00303E68  ldr r1, [0x00303E88]    ; 0x005DD4A8 = pointeur vers l'état
0x00303E6C  ldr r3, [0x00303E8C]    ; 1664525
0x00303E70  ldr r2, [0x00303E90]    ; 1013904223
0x00303E74  ldr r0, [r1]            ; graine = *état
0x00303E78  mla r2, r0, r3, r2      ; graine * a + c
0x00303E7C  str r2, [r1]            ; *état = nouvelle graine
0x00303E80  lsr r0, r2, #16         ; retourne les 16 bits hauts
0x00303E84  bx  lr
```

C'est le LCG « Numerical Recipes » : `s = s × 1664525 + 1013904223`, résultat
`s >> 16`. L'état vit à `0x005DD4A8`, dans le segment data, et il est réécrit à
chaque appel : c'est le point d'observation naturel pour vérifier une hypothèse
sans toucher au code.

## Les appelants

| `bl` depuis | Rôle observé |
|---|---|
| `0x00135174` | consommateur **par frame** (particules, bruit de fond) |
| `0x00270268` | tirage dans un intervalle `[min, max]` |
| `0x0047FC30` | opcode aléatoire de l'interpréteur de scripts `.xq` (`0x0047FB80..0x0047FC7C`) — jamais déclenché en combat ordinaire |

`0x00270268` implémente l'idiome classique :

```
résultat = min + ((max − min + 1) × rand16) >> 16
```

## Ce que le recrutement n'utilise pas

Un combat complet, instrumenté en lecture sur la classe d'amitié d'un Yo-kai,
ne produit que **deux** tirages de ce LCG : `[-2, 3]` et `[100, 127]`.

Un jet de recrutement se comparerait à un seuil de classe (1/8 à 1/1024), donc
à un intervalle du type `[0, 1000]`. **Le tirage n'est pas là** — détail du test
dans [99-impasses](99-impasses.md).

## Instrumenter coûte cher, et fausse la mesure

Le consommateur `0x00135174` tire 6 à 7 fois par frame. Un point d'arrêt y coûte
environ 1 ms par hit : l'émulation tombe de **100 % à 60 %**. Et le prix n'est
pas seulement le temps : la graine est réamorcée depuis `svc 0x28`
(GetSystemTick, 26 sites), donc **chaque arrêt du débogueur décale l'horloge
lue** — la séquence observée n'est pas celle d'une partie non instrumentée.

Pour l'aléa : préférer le statique, ou un `rwatch` unique sur la donnée qui
nous intéresse, jamais une trace sur une fonction chaude.


## La séquence se répète après rechargement

Observé en jeu, **trois fois de suite** : après rechargement de la même
sauvegarde, les lots du Bingo-kai sont identiques — **riz à la crevette**,
**Sumochi** (Yo-kai), **poupée d'or** — puis la machine disparaît.

C'est incompatible avec un réamorçage depuis `GetSystemTick` à chaque tirage :
une horloge ne redonne pas la même suite trois fois. La position dans la
séquence est donc **portée par la sauvegarde**.

Or l'état brut du générateur (`0x005DD4A8`) n'y est pas : cherché `0x4FE6D240`
puis `0x2641BA11` dans le clair déchiffré, **zéro occurrence** dans les deux
cas. Et cet état avance pendant le jeu. La position est donc stockée **sous une
autre forme** — réduite, dérivée, ou reconstruite au chargement à partir d'une
valeur de la sauvegarde.

C'est la piste ouverte la plus courte du dépôt : trouver ce dont l'état dérive,
et les tirages deviennent prévisibles.


### Le compteur du Bingo-kai est à `0x0020C`

Diff de deux sauvegardes encadrant trois tirages : un octet de la section
générale passe de `0` à `3`, et les trois pièces rouges sont consommées dans la
même opération (`0x0688` : `96` -> `93`).

Remettre cet octet à `0` dans le fichier **fait revenir la machine** : c'est le
verrou journalier, et il est dans la sauvegarde.

**Mais la séquence change.** Avant l'édition : riz à la crevette, Sumochi,
poupée d'or. Après : technique Tip-Top, riz aux œufs, Sumochi. Le compteur
n'explique donc pas la suite — il ne fait qu'autoriser les tirages. La graine
vient d'ailleurs, et ce n'est pas le fichier seul.

C'est un test de plus à faire, et il est court : remettre le compteur à `0` une
seconde fois et tirer à nouveau. Si la séquence se reproduit, elle est fixée par
un état stable ; si elle change encore, c'est le moment du chargement qui la
détermine.


## Le Bingo-kai : une suite par sauvegarde

Mesuré par différence de trois sauvegardes successives, puis par deux
modifications ciblées.

**Le verrou journalier est à `0x0020C`.** Il passe de `0` à `3` après trois
tirages, et le remettre à `0` dans le fichier rend la machine. Ce n'est pas lui
qui choisit les lots.

**La suite dépend de la sauvegarde.** Trois tirages sur une sauvegarde donnent
riz à la crevette, Sumochi, poupée d'or. Après une nouvelle sauvegarde, trois
autres tirages donnent technique Tip-Top, riz aux œufs, Sumochi. Puis, en
poussant le compteur de sauvegardes (`0x73CA`, `u16`) de `16` à `17` sans rien
changer d'autre : petit EXP, La vie en tête, Samoumourrai.

À l'inverse, **rien d'autre ne la change** : modifier l'argent d'un centime,
réécrire le fichier avec une autre graine de chiffrement, ou avancer la date
système d'un jour laisse la suite identique.

Conclusion : chaque sauvegarde ouvre une suite ; recharger une sauvegarde
rejoue la même. L'impression de prédétermination est réelle, mais elle date du
**chargement**, pas du tirage.

La section `0x0E` (16 octets) journalise les trois derniers lots sous forme de
trois `u32` et glisse de douze octets à chaque sauvegarde — c'est une trace, pas
un curseur.

Reste ouvert : **comment la suite dérive de ce compteur**. Si c'est un
générateur amorcé par lui, les tirages sont prévisibles depuis le fichier seul.


## La sauvegarde est en clair dans la mémoire

Elle est chargée **telle quelle** à `0x08685D4C` : les offsets du fichier sont
ceux de la mémoire. Vérifié sur trois champs qui doivent y être :

| Champ | Adresse | Valeur lue |
|---|---|---|
| verrou du Bingo (`+0x20C`) | `0x08685F58` | `0` |
| compteur de sauvegardes (`+0x73CA`) | `0x0868D116` | `17` |
| argent (`+0x73CC`) | `0x0868D118` | `19710` |

Conséquence pratique : un champ se lit et s'écrit **directement en mémoire**,
sans rechiffrement ni sauvegarde. Et l'argent a servi de traceur — il n'a été
trouvé qu'en comptant les lectures réussies du balayage, 1 071 échouant en
silence sur 4 096 dans la fenêtre balayée.

## Le générateur continu n'est pas la source des lots

L'état `0x005DD4A8` a été échantillonné au démarrage : il change **toutes les
200 ms**. Un tirage qui en dépendrait varierait donc d'une image à l'autre — or
les lots du Bingo-kai se répètent exactement d'un rechargement à l'autre. Et le
point d'arrêt en lecture posé sur le compteur en mémoire (`0x0868D116`) n'a pas
tiré pendant un tirage.

Deux mécanismes distincts, donc :

- un **LCG continu** (`0x00303E68`), consommé à chaque image, pour tout ce qui
  doit varier sans cesse ;
- une **suite de lots** déterminée par le numéro de sauvegarde (`0x73CA`), donc
  reproductible, et construite hors du tirage.

C'est ce second mécanisme qui donne l'impression de prédétermination.


## Correction : la suite avance au tirage, pas a la sauvegarde

Les sections precedentes disent « une suite par sauvegarde ». C'est faux.

L'index `0x73CA` gagne **un cran par tirage** : releve en memoire a `19` avant
un tirage, `20` apres. La sauvegarde ne fait que l'ecrire dans le fichier, ce
qui explique les apparences contraires — deux sauvegardes dans la meme session
ecrivent le meme nombre.

Ce qui reste vrai, et qui explique l'impression de predetermination : recharger
la meme sauvegarde rejoue la meme suite, puisque l'index revient a sa valeur
sauvegardee.

Confirmation independante sur le compteur de pieces : `0x0688` vaut `84` dans
le fichier, et le menu du jeu affiche « DISPO. 84 ».


## L'index de tirage vit sur un objet de jeu, pas dans la sauvegarde

Chaine mesuree en une traite, au moment d'un tirage :

| Etape | Adresse | Ce qui est observe |
|---|---|---|
| pose de l'index | `0x002AEE18` | `strhne r4, [r0, 0x56]` apres resolution d'un handle |
| objet obtenu | `0x08680D20` | `r0` lu a l'arrete, valeur ecrite `1245202` |
| relecture | `0x0029B0D8` | `PC` du lecteur de `objet + 0x56` |

La fonction intermediaire, `0x31A3BC`, n'est pas un accesseur de sauvegarde :
c'est un **resolveur de handle**. Elle prend une table en `r0` et un handle en
`r1`, verifie le type sur deux bits (0 ou 1), avance de **44 octets par entree**
et rend un pointeur d'objet.

Le lecteur, lui, se trouve dans un **parcours de collection** : pour chaque
entree, on resout un handle, on lit le champ `+8` de l'objet, on appelle un
filtre (`0x31A234`), et on empile les indices retenus (`str r5, [r0, r4, lsl 2]`).
C'est une selection de candidats.

**Ce qui n'est pas etabli** : l'instruction exacte qui lit `+0x56`. Le `PC`
rapporte par le stub tombe apres l'acces, et la zone est dense. Il faut reprendre
le desassemblage a froid plutot que deviner.

Ce que cela explique en revanche : l'index de tirage n'est pas dans la structure
de sauvegarde, d'ou l'echec des lectures en RAM a `0x08685D4C`.


## Desassemblage annote : le mot de tirage est construit ici

La fonction qui entoure `0x0029AC80` ne lit pas un mot deja forme : elle
**l'assemble en champs de bits**. C'est l'explication du desaccord entre le
fichier (`0x12345632`) et la memoire (`0x13345632`) — le mot n'est pas copie,
il est recalcule.

### La boucle de selection

```asm
0x0029AC80  add  r0, sp, 0x3000      ; tampon de 0x400 octets
0x0029AC84  mov  r1, 0x400
0x0029AC8C  bl   0x338358            ; memset du tampon
0x0029AC90  ldr  r6, [0x0029B10C]    ; = 0x004DDC0C, table d'empaquetage
0x0029AC94  ldr  r0, [sl, 4]         ; nombre d'entrees
0x0029ACAC  add  r0, sl, r4, lsl 2   ; entree r4
0x0029ACB4  ldr  r0, [r0, 8]
0x0029ACB8  ldr  r1, [r0, 4]         ; handle
0x0029ACC0  bl   0x31A234            ; resolution / filtrage
0x0029ACD8  bl   0x2AEF80            ; seconde resolution
```

Chaque entree est resolue deux fois avant d'etre retenue.

### Les sources du mot

```asm
0x0029ACE8  ldrb r0, [r5, 0x17]      ; un octet de l'objet
0x0029ACEC  ldrb r1, [r7, 0x18]
0x0029ACF0  ldrh r2, [r5, 0x64]      ; un u16 de l'objet
0x0029ACF8  rsbne ip, r0, 8          ; 8 - r0     <- decroissant
0x0029AD18  and  r1, r1, 0xf         ; nibble
0x0029AD1C  rsb  r5, r2, 0x100       ; 256 - r2
```

`8 - r0`, `r1 & 0xF`, `256 - r2` : des valeurs **inversees**, bornees, et un
nibble. C'est la signature d'un calcul de probabilite, pas d'un identifiant.

### L'empaquetage

```asm
0x0029AD64  mov  r1, r0              ; decalage courant
0x0029AD78  lsl  r3, r5, r1          ; champ 1
0x0029AD7C  add  r1, r1, fp          ; avance de la largeur fp
0x0029AD80  orr  r0, r0, r3
0x0029AD8C  lsl  r3, ip, r1          ; champ 2
0x0029AD90  add  r1, r1, r2
0x0029AD94  orr  r0, r0, r3
```

Trois champs au moins sont concatenes, chacun avec sa largeur propre, a partir
de `r0 = 0`. C'est exactement la forme du mot a huit nibbles qu'on observe a
`+0x80` du fichier et `+0x30` en memoire.

### Le selecteur de variante

`sb` est compare a `2`, `4`, `5`, `6`, `7`, et chaque valeur mene a un chemin
different (`0x29AD20`, `0x29ADB8`, `0x29AE0C`...). C'est le **type de tirage** —
toute la difference entre un tirage ordinaire et un tirage special passe par la.

### Ce qui reste ouvert

La valeur exacte de chaque largeur (`fp`, `r2`, `lr`) vient de la table
`0x004DDC0C`, lue champ par champ aux offsets `+0x0C`, `+0x10`, `+0x18`, `+0x20`,
`+0x30`. Lire cette table en memoire donnerait les largeurs, donc la formule
complete.


### Les largeurs des champs, lues en memoire

La table `0x004DDC0C`, lue en direct :

```
+00  00eb0006  00060000  00000000  00000000
+10  00000000  00000000  00000004  00000000
+20  00000004  00000000  00000000  00000000
+30  00000008  00000000  00000008  00000000
```

Les cinq mots que la fonction charge :

| Offset | Valeur | Usage dans l'empaquetage |
|---|---|---|
| `+0x0C` | `0` | `r8`, largeur nulle |
| `+0x10` | `0` | `r3`, teste puis saute |
| `+0x18` | `4` | `lr`, largeur **4 bits** |
| `+0x20` | `4` | `r0`, largeur **4 bits** |
| `+0x30` | `8` | `fp`, largeur **8 bits** |

Les champs concatenes font donc **4 ou 8 bits** : des nibbles et des octets.
C'est exactement la lecture en tranches de quatre bits qui avait ete faite sur
`+0x80` (`1,2,3,4,5,6` pour Woko).

Un champ de largeur nulle est **saute** (`cmp r3, 0` puis `movne`), ce qui
explique les formes differentes du mot selon la variante `sb` : tous les champs
ne sont pas toujours presents.

Le mot n'est donc pas une table recopiee mais le produit d'un calcul — les huit
echelles relevees sur 394 Yo-kai ne sont pas huit variantes fixes, mais huit
resultats d'une meme concatenation.


## Ce que la documentation publique dit des des

La page « Chance et reinitialisation » de Mt. Wildwood decrit deux jeux de des
separes :

- les **des de combat** : toucher, critiques, ecart de degats, soins, garde,
  alterations ;
- les **des de recompense** : apparition d'une Lueur, **se faire des amis**,
  objets laches, recompenses de fin de combat, attaque choisie par l'ennemi,
  temps d'attente des tours.

Trois affirmations qui nous concernent directement :

1. **Les des sont lances au demarrage depuis l'horloge de la console, a la
   seconde pres.** YKW2 et YKW3 y ajoutent un nombre propre a la console.
2. **Aucun des n'est garde dans la sauvegarde.** Chaque demarrage relance.
3. Pendant une partie, les des de recompense **continuent d'un combat a
   l'autre** : chaque tirage d'amitie, de butin ou de choix d'ennemi les fait
   avancer.

### Ou cela recoupe nos mesures

Le generateur continu a `0x00303E68`, dont l'etat change toutes les 200 ms,
correspond aux des de recompense consommes en continu. Et l'idee qu'un tour de
plus ou une autre attaque change la suite colle a ce qu'on a observe.

### Ou cela les contredit

Pour le **Bingo-kai**, nos mesures disent autre chose :

- un index `0x73CA` qui avance d'un cran **par tirage** et **qui est dans la
  sauvegarde** ;
- la meme suite de trois lots retrouvee **trois fois** apres rechargement, a
  plusieurs minutes d'intervalle — ce qu'une graine d'horloge a la seconde ne
  permet pas.

Deux lectures possibles, et aucune n'est tranchee :

- le Bingo-kai n'utilise pas les des de recompense mais son propre tirage,
  indexe et sauvegarde ;
- ou nos trois repetitions s'expliquent par un rechargement dans la meme
  seconde de graine, ce que les temps mesures rendent peu probable.

C'est ecrit ici comme **desaccord ouvert**, pas comme un fait etabli.

## Résolu : le second PRNG (Xorshift128) pour le recrutement et le Bingo-kai

Le désassemblage du `.code` décompressé (après correction du décalage d'un
octet dans `tools/lzss.py`) lève les deux inconnues d'un coup : le LCG
`0x00303E68` n'est **pas** utilisé pour le recrutement ni pour le Bingo-kai.
Le jeu utilise un **Xorshift128** à états de 16 octets `(x, y, z, w)` :

- **`0x0029FC20(state)`** : avance un état Xorshift128 (`t = x ^ (x << 11);
  t ^= t >> 8; nw = w ^ (w >> 19) ^ t; (x, y, z, w) → (y, z, w, nw)`) ;
- **`0x0029FBDC(state, max_f)`** : même pas, puis retourne
  `(float)(nw & 0x00FFFFFF) * (1.0f / 16777215.0f) * max_f` (`0x33800001`) ;
- **`0x0028F714(canal, max)`** (`func_13`) : sélectionne l'état
  `0x006297BC + canal × 16` en `.bss` et appelle `0x0029FBDC`.

### 1. Recrutement (`IsDesireFriend`)

`IsDesireFriend` (`0x004887D8`) appelle `0x0028F714(1, 10000 × n − 1)`, donc le
**canal 1 (`0x006297CC`)** du Xorshift128 — ce qui explique pourquoi aucun tirage
de recrutement n'apparaissait sur le LCG `0x00303E68`.

### 2. Séquence du Bingo-kai (`0x0036F86C..0x0036F9DC`)

Le Bingo-kai ne dépend ni du compteur `0x73CA` ni de l'horloge au chargement :
**la section `0x0E` de la sauvegarde (`0x8470..0x8670`, 512 octets) stocke 32
états Xorshift128 de 16 octets**, un par liste de `capsule_config.cfg.bin`
(index `r5` = `0..16`, `0x8470 + 16 × r5`) :

1. Lecture des 16 octets `(x, y, z, w)` du slot `r5` via `0x00483824` (depuis
   `*(*0x005C7A70 + 0x10) + 4 + r5 × 16`) ;
2. Somme des poids éligibles → `total_weight` (`100` pour une liste tirable) ;
3. Tirage **`roll = (w % total_weight) + 1`** (`0x0029F504`) et sélection du
   premier lot dont le poids cumulé est `≥ roll` ;
4. Un pas Xorshift128 (`0x0029FC20`) et réécriture des 16 octets via
   `0x00392144` — ce qui explique le « glissement de 12 octets » observé
   auparavant dans la section `0x0E` (`(x, y, z, w) → (y, z, w, nw)`).

**Preuve croisée sur `ywcmp/before.bin` → `after.bin`** : entre avant et après
un tirage de pièce rouge (`0x9A89BF7C`, liste `0`, `+0x688` : `97 → 96`), le
`slot 0` (`0x8470`) passe exactement de
`[0x90d79b96, 0xc35b4a19, 0x784beee9, 0x5a2273bc]` à son successeur
`[0xc35b4a19, 0x784beee9, 0x5a2273bc, 0x76055845]`, et
`roll = (0x5a2273bc % 100) + 1 = 93` désigne dans la liste `0` le lot
`0x78357682` → objet `0x144d2ed9`, exactement l'objet ajouté à `+0x6B4` dans
`after.bin`.
