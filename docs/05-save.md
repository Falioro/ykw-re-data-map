# 05 — Sauvegarde (`game1.yw`)

**Statut : ✅ tout ce qui se lit ; ✅ écriture validée en jeu.**

## Les fichiers (mesurés sur la sauvegarde testée)

| Fichier | Taille (save testée) | Rôle |
|---|---|---|
| `game1.yw` | `38 624` o | sauvegarde de partie (sections à capacité fixe en EU 1.0 ; peut varier selon la région ou la version) |
| `head.yw` | `10 176` o | en-tête (nom du joueur, carte courante, anti-triche RTC) |
| `00000001.metadata` | `16` o | métadonnées du système de fichiers 3DS / émulateur |

Sous émulateur :
`sdmc/Nintendo 3DS/<id>/<id>/title/00040000/00167800/data/00000001/`

## Format : XOR + CRC, pas d'AES

Le fichier se termine par **8 octets** :

```
0x00 .. n-8    corps chiffré
n-8  .. n-4    CRC32 du CORPS CHIFFRÉ   ← pas du clair
n-4  .. n      graine du flux
```

Le chiffrement est un **XOR** par un flux dérivé de la graine :

- un xorshift à quatre états, amorcé par la graine ;
- une table de 256 octets (identité) mélangée par 4 096 tirages ;
- pour chaque octet `i`, la clé vaut `table[(ka × (i+1)) & 0xFF]`, où `ka`
  vaut `premiers_impairs[table[i >> 8]]` et change tous les 256 octets.

C'est pourquoi le code du jeu ne contient **aucune S-box** : ce n'est pas de
l'AES, et chercher une table de substitution ne pouvait rien donner.

## Arborescence de sections

Le clair n'est pas une suite d'offsets : c'est un **arbre de sections**,
chacune encadrée par deux marqueurs.

```
ouverture (8 octets) : u16 0xFFFE, u16 flags, u8 id, u24 taille
données              : `taille` octets à partir de +8
fermeture (4 octets) : u16 0xFEFF, juste après les données
```

La fermeture tombe **exactement** à `offset + 8 + taille`. C'est le contrôle qui
attrape un décalage d'un octet, et il vaut mieux que n'importe quel offset
recopié : il se vérifie tout seul. Quatre sections en contiennent d'autres :
`0xF1`, `0xF3`, `0x03` et `0x08`.

Sur `game1` déchiffré, cela donne **19 sections**, toutes refermées à l'octet :

| Offset | Id | Taille | Fin | Contenu |
|---|---|---|---|---|
| `0x000000` | `0xF1` | 38 604 | `0x0096D4` | racine |
| `0x000008` | `0xF2` | 152 | `0x0000A8` | en-tête joueur |
| `0x0000AC` | `0xF3` | 38 428 | `0x0096D0` | corps de la sauvegarde |
| `0x0000B4` | `0x01` | 1 280 | `0x0005BC` | général, Médallium |
| `0x0005C0` | `0x02` | 20 | `0x0005DC` | chapitre/phase (`0x05C8..0x05CE`), heure (`0x05D0`), compte à rebours Terreur (`0x05D4`), météo (`0x05D8`) (voir [13](13-meteo-et-heure.md)) |
| `0x0005E0` | `0x03` | 5 908 | `0x001CFC` | conteneur inventaire |
| `0x0005E8` | `0x04` | 3 072 | `0x0011F0` | objets et nourriture |
| `0x0011F4` | `0x05` | 1 600 | `0x00183C` | équipements |
| `0x001840` | `0x06` | 1 200 | `0x001CF8` | objets clés |
| `0x001D00` | `0x07` | 22 172 | `0x0073A4` | Yo-kai possédés |
| `0x0073A8` | `0x08` | 1 012 | `0x0077A4` | conteneur équipe / argent |
| `0x0073B0` | `0x09` | 24 | `0x0073D0` | argent |
| `0x0073D4` | `0x0A` | 964 | `0x0077A0` | roue d'équipe |
| `0x0077A8` | `0x0B` | 2 924 | `0x00831C` | Manoir des Voyageurs / StreetPass (9 × 324 o + 8 o) |
| `0x008320` | `0x0C` | 236 | `0x008414` | progression secondaire |
| `0x008418` | `0x0D` | 68 | `0x008464` | compteurs de partie |
| `0x008468` | `0x0E` | 512 | `0x008670` | 32 états Xorshift128 (16 o chacun, Bingo-kai) |
| `0x008674` | `0x0F` | 4 004 | `0x009620` | historique des QR codes scannés (tampon 1 000 + curseur) |
| `0x009624` | `0x10` | 160 | `0x0096CC` | réglages, StreetPass |

Les tailles sont fixes : ces offsets sont les mêmes dans toute sauvegarde de la
version européenne.

## En-tête joueur (section `0xF2`)

| Offset | Type | Contenu |
|---|---|---|
| `0x10` | `u32` | chapitre |
| `0x14` | `4 × f32` | coordonnées `X, Y, Z, angle` |
| `0x24` | `u32` | temps de jeu, en secondes |
| `0x28` | `char[36]` | nom du joueur, UTF-8 terminé par `00` |
| `0x48` | `char[16]` | identifiant de carte (`t101i02`, `t102g00`…) |

Deux sauvegardes de la même partie donnent des coordonnées qui bougent de
quelques dixièmes et un temps de jeu qui avance : c'est le test le plus simple
pour vérifier qu'on lit la bonne zone.

## Médallium (section `0x01`)

Bitfields de 32 octets chacun en section `0x01` (base RAM `0x005C7A38`),
indexés par numéro de Médallium (`0..245`) :

- `0x04BC..0x04DB` (`+0x404`) : **Vu** (`0x00294188`) ;
- `0x04DC..0x04FB` (`+0x424`) : **Obtenu** (`0x00291D24`) ;
- `0x04FC..0x051B` (`+0x444`) : **Marqueur `NOUV.`** (`0x0029172C`, effacé par `0x00372C60` à l'ouverture dans le Médallium).

Sur notre sauvegarde à douze Yo-kai, les vingt premiers octets de `0x04BC`
valent `c2 00 08 00 20 00 00 02 40 00 90 24 00 00 04 00 00 21 41 02`. Le reste de
la section porte la montre, la météo et l'heure.

L'ordre des bits est bien le **numéro de Médallium** (`0..245`), et non l'ordre
des emplacements de la section `0x07` (`1..245` vs slots d'équipe par ordre
d'arrivée) ; le détail et les adresses sont dans [08](08-medallium.md).

## Inventaire

| Offset | Entrées | Taille | Structure |
|---|---|---|---|
| `0x05F0` | 256 | 12 o | `u16 num1, u16 num2, u32 item_id, u32 quantité` |
| `0x11FC` | 100 | 16 o | `u16 num1, u16 num2, u32 item_id, u32 compte, u32 flags` |
| `0x1848` | 150 | 8 o | `u16 num1, u16 num2, u32 item_id` |

`0x11FC` est la table des **équipements**, pas une seconde table d'objets.
`0x1848` est celle des **objets clés**. Dans les trois, `num1`/`num2` forment une
référence interne : c'est elle que cite la roue d'équipe.

## Yo-kai possédés (section `0x07`)

**241 emplacements de 92 octets** à partir de `0x1D08`. Un emplacement vide a
`param_id == 0`.

| Offset | Type | Contenu |
|---|---|---|
| `+0x00` | `u16` | `num1`, index 0-based |
| `+0x02` | `u16` | `num2`, numéro de série 1-based |
| `+0x04` | `u32` | `param_id` de l'espèce |
| `+0x08` | `char[36]` | surnom, `00` = nom par défaut |
| `+0x2C` | `u16, u8, u8` | attaque : usages, niveau, `0x08` |
| `+0x30` | `u16, u8, u8` | technique |
| `+0x34` | `u16, u8, u8` | âmultime |
| `+0x38` | `u32` | expérience totale |
| `+0x3C` | `u16` | PV actuels |
| `+0x3E` | `u16` | jauge d'âme |
| `+0x40` | `u8[5]` | IV de base : PV, FOR, ESP, DÉF, VIT |
| `+0x45` | `u8[5]` | IV innés — **somme = 10** |
| `+0x4A` | `u8[5]` | bonus de niveau et d'attitude |
| `+0x4F` | `u8` | entraînement |
| `+0x54` | `u8` | niveau, 1 à 99 |
| `+0x55` | `u8` | attitude |
| `+0x58` | `2 × u16` | compteurs de combats |

## Argent et roue d'équipe

L'argent est le dernier mot de la section `0x09` : `u32` à **`0x73CC`**, en
**centimes d'euro**.

Vérifié en jeu, pas déduit : la sauvegarde dont `0x73CC` vaut `19006` affiche
**`190,06 €`** dans le menu. Les prix de `item_config_0.05d.cfg.bin` (`1000`,
`5000`) sont donc eux aussi en centimes — 10 € et 50 € — et se comparent
directement à l'argent.

C'est l'un des rares points du dépôt validé par l'affichage réel. Une capture
d'écran suffit à le contrôler, et elle vaut mieux que n'importe quel
raisonnement sur les ordres de grandeur : `19006` et `13680` semblaient tous
deux plausibles en euros, et c'est le séparateur décimal du menu qui tranche.

La roue d'équipe occupe la section `0x0A` à partir de `0x73DC` : **six couples
`(u16 num1, u16 num2)`**, dans l'ordre des Yo-kai emportés. Chacun doit
correspondre à un emplacement de `0x1D08` — c'est le second invariant gratuit
de la page.

## Preuves

| Contrôle | Résultat |
|---|---|
| `crc32(fichier[:-8]) == u32(fichier[-8:-4])` | ✅ sur les deux fichiers |
| entropie du clair | 0,54 (`game1`) et 0,12 (`head`) — 95,8 % et 99,2 % de zéros |
| 19 sections refermées à `offset + 8 + taille` | ✅ 19/19 |
| somme des IV `+0x45..+0x4A` | ✅ 10 sur 12 Yo-kai |
| roue d'équipe → emplacements | ✅ 6/6 |
| nom du joueur *(champ fixe, ex. « Matéo » sur la sauvegarde testée)* | `« Matéo »` en UTF-8 nul-terminé à `0x28` (`game1.yw`), et `0x261C` dans `head.yw` |
| identifiant de carte | `t101i02` à `0x48` |
| argent | `19006` à `0x73CC` → **`190,06 €`** à l'écran |
| écriture | `19006` → `19007` rechiffré, le jeu affiche **`190,07 €`** |

Le CRC porte sur le chiffré : c'est lui qui valide la graine, et il rend le
déchiffrement auto-vérifiant. Un clair qui ne « ressemble à rien » signifie une
graine ou un algorithme faux, pas un format exotique.

## Usage

```bash
python tools/yw_save.py decrypt game1.yw game1.dec
python tools/yw_sections.py game1.dec        # arbre des sections
python tools/yw_save.py encrypt game1.dec game1.yw --seed 0x12db84e3
```

Le chiffrement refait le CRC tout seul. **Sauvegarder le dossier avant toute
écriture**, et ne pas oublier que `head.yw` porte aussi le nom et la carte : une
modification de l'un sans l'autre peut être détectée.

## Écriture validée en jeu

Le test qui manquait, fait le 11/11 sur une copie de la sauvegarde :

1. `game1.yw` déchiffré, `u32` à `0x73CC` passé de `19006` à `19007` ;
2. rechiffré avec la **même graine** (`0x12db84e3`), ce qui refait le CRC ;
3. fichier remis en place, émulérateur réinitialisé, partie rechargée.

L'écran affiche **`190,07 €`**. Le jeu accepte donc un fichier qu'il n'a pas
écrit : le format est réversible, le CRC suffit, et **aucun contrôle
supplémentaire ne valide la sauvegarde**. `head.yw` n'a pas eu besoin d'être
touché.

C'est le seul point du dépôt où l'on écrit dans le jeu au lieu de le lire, et
c'est ce qui transforme la carte des champs en outil : un offset publié devient
une valeur qu'on peut changer.

## Sections `0x0B` et `0x0F` — résolues par décompilation

`FUN_0033a3b4` (dispatcheur de la section conteneur `0xF3`) a permis d'identifier les gestionnaires de `0x0B` (`0x005c7a50`) et `0x0F` (`0x005c7a78`), qui ne sont **pas** les flags de carte ni les quêtes :

### Section `0x0B` (`2 924` octets = `0xB6C`) — Manoir des Voyageurs (StreetPass)

Allouée par `FUN_003b8298`, lue par `FUN_00393d00` et écrite par `FUN_00394478` (`0x005c7a50`, `case 0xb` dans `FUN_0033a3b4`).

- Contient **9 emplacements de `0x144` (324 octets)** dans **`0x77B0..0x831B`** (en-tête `0x77A8..0x77AF`, pied `0x831C..0x831F`, plus 8 octets d'état interne = `2 924` o), construits par `FUN_00336adc(..., 0x144, 9)`.
- Chaque chambre se découpe en `36` o d'en-tête visiteur (`+0x00..+0x23`) + `3 × 96` o (`0x60`) d'équipe Yo-kai (`+0x24`, `+0x84`, `+0xE4`, leader à `+0xB4`), avec tirage à `10 %` de Pandanoko via `FUN_00372cf4` (voir [15](15-quotidien-et-auberge.md)).
- Explique pourquoi la section reste intégralement nulle sans rencontre StreetPass.

### Section `0x0F` (`4 004` octets = `0xFA4`) — Historique des QR codes scannés

Allouée par `FUN_00363204` (`0xFB8` octets au total en RAM), lue par `FUN_0033ad08` et écrite par `FUN_0033b2cc` (`0x005c7a78`, `case 0xf` dans `FUN_0033a3b4`) via `FUN_002ae60c` / `FUN_002ae414` avec l'identifiant `0xf` et la taille fixe `0xFA4`.

| Offset dans `0x0F` | Type | Contenu |
|---|---|---|
| `+0x000..+0xF9F` | `1 000 × u32` | Tampon circulaire des préfixes base-36 (6 caractères `0-9A-Z`) des QR codes déjà scannés, encodés en **`prefix_b36 + 1`** (`0` = vide) |
| `+0xFA0` | `u32` | Curseur d'écriture dans le tampon (`0..999`, rebouclage à `0` dans `FUN_0033ad50`) |

Les champs suivants en RAM (`0xFA8..0xFB4`) sont éphémères et ne sont pas sérialisés (statut du dernier scan, ID de récompense résolu par `FUN_004813d0`, chaîne scannée après `'/'`).

Vérifié directement sur une sauvegarde réelle contenant six scans (`game1.yw.bak`, `+0xFA0 = 6`) : les six mots `0x08025002..0x08025008`, après soustraction de `1` et conversion en base 36, redonnent exactement `280001`, `280002`, `280003`, `280005`, `280006` et `280007`.

## Ce qui reste

- le contenu détaillé des sections `0x0C` (`0x005c7a68`, 236 o), `0x0D` (`0x005c7a60`, 68 o) et `0x10` (`0x005c7a80`, 160 o) ;
- le lien exact d'indexation entre les 241 emplacements de `0x07` et le Médallium (un Yo-kai recruté arme un bit, mais l'ordre des emplacements est chronologique et non par espèce).


## Le Medallium est un champ de bits a `0x004DC`

Mesure : Sumochi arrive dans l'equipe entre deux sauvegardes, et son entree de
Medallium s'active dans le meme mouvement. Son `MedaliumOffset` vaut `7` ; dans
la section generale, l'octet `0` du champ est passe de `0x42` a `0xC2` — le bit
`7`, et rien d'autre.

La regle, verifiee sur ce cas :

    entree n  ->  bit (n % 8) de l'octet (0x004DC + n // 8)

Onze octets sont non nuls dans la sauvegarde de reference, ce qui tient pour une
progression normale. Le champ couvre les 245 numeros utilises par `chara_param`
(maximum releve : 244).

`tools/medallium.py` applique la regle : il dechiffre, active les bits demandes
et reecrit la sauvegarde avec son CRC.


## Retractation : la sauvegarde n'est pas en clair a `0x08685D4C`

Cette page a affirme que la sauvegarde etait chargee en clair a `0x08685D4C`,
aux offsets du fichier — sur la foi de trois champs concordants : le verrou du
Bingo, l'index de tirage et l'argent.

Un quatrieme les contredit. `0x0688`, qui vaut `84` dans le fichier (et que le
menu affiche « DISPO. 84 »), vaut `0` a cette adresse. Et l'index lu en memoire
est revenu de `20` a `19` sans aucune sauvegarde.

Cette adresse est donc une **copie figee**, pas l'etat vivant. Toutes les
lectures qui s'y appuient — y compris celles citees plus haut — sont a
considerer comme non fiables jusqu'a nouvel examen.

La piste propre pour retrouver le vrai etat : suivre le pointeur rendu par
`0x31A3BC`, la fonction qui renvoie l'objet ou l'index de tirage est range a
`+0x56`.


## Le champ suit la numerotation du Medallium

Verification sur trois entrees eloignees, confrontees a la numerotation
officielle :

| Entree | Numero | Bit allume |
|---|---|---|
| Woko | `001` | `1` |
| Benkei | `019` | `19` |
| Toutouie | `037` | `37` |

Le bit `n` est donc l'entree `n` du Medallium — pas un index interne, pas un
`MedaliumOffset` quelconque. Sumochi, dont le `MedaliumOffset` vaut `7`, tombait
deja juste.

### « Vu » n'est pas « obtenu »

La sauvegarde de reference a **15 bits allumes** alors que le Medallium du joueur
n'affiche que **six entrees**. Le champ enregistre donc les Yo-kai **croises**,
pas seulement les recrues.

Les bits sans entree correspondante dans la liste : `1`, `6`, `19`, `37`, `57`,
`70`, `84`, `87`, `93`, `141`, `144`, `166`, `179`, `224` — dont les trois
verifies ci-dessus, qui sont bien des Yo-kai du joueur.

Allumer un bit fera donc apparaitre l'entree comme **deja rencontree** ; cela
n'ajoute pas le Yo-kai a l'equipe.


### Les quinze bits de la sauvegarde de reference, nommes

Numerotation confrontee a la liste publique du Medallium (wiki Fandom FR, via
l'export HTML) :

| Bit | Nom | Possede |
|---|---|---|
| 1 | Woko | oui |
| 6 | Samoumourai | oui |
| 7 | Sumochi | oui |
| 19 | Benkei | oui |
| 141 | Nihilistik | oui |
| 37 | Toutouie | non |
| 57 | Darabajoie | non |
| 70 | Loubarbare | non |
| 84 | Squarlett | non |
| 87 | Cigalopin | non |
| 93 | Jibanyan | non |
| 144 | Marcognito | non |
| 166 | Flamente | non |
| 179 | Lulugubre | non |
| 224 | Triptyk | non |

Cinq possedes, dix croises sans recrutement — dont Jibanyan, que l'histoire
impose de rencontrer. Le champ est donc bien un **registre de rencontres** :
il s'allume quand le Yo-kai est vu, pas quand il rejoint l'equipe.

La correspondance numero -> nom vient de l'exterieur et n'est pas dans le jeu ;
elle n'est reportee ici que pour verifier la numerotation.


## La liste des objets

Section `0x04`, en-tete a `0x05E8` : marqueur `FE FF`, puis la taille d'un
element (`12`). Les emplacements commencent a `0x05F0`, douze octets chacun :

    u16 id          identifiant stable de l'emplacement
    u16 suivant     chaînage (voir plus bas)
    u32 hash        identifiant de l'objet
    u32 quantite

Un emplacement libre a un hash et une quantite nuls.

**Correction (21/11)** : ce dépôt affirmait que « le numéro d'emplacement doit
égaler l'index ». C'est vrai dans une sauvegarde neuve, faux dès qu'on a supprimé
des objets. Mesuré sur une sauvegarde de 31 h :

| Slot | `id` | `suivant` |
|---|---|---|
| 36 | **37** | 40 |
| 67 | **70** | 77 |
| 68 | **71** | 78 |
| 70 | **76** | 79 |

Les identifiants ne sont ni contigus ni égaux à l'index : ce sont des
**identifiants stables**, et le second champ un **chaînage** entre eux. Le
garde-fou `id == index` ne vaut donc que pour une liste jamais amputée, et
`tools/items.py` doit lire **le hash**, pas la position.

## Ajouter un objet : ce qui tient, ce qui ne tient pas

Trois tentatives, trois résultats différents — tous mesurés sur la même
sauvegarde, CRC valide à chaque fois :

| Écriture | À l'écran | Après sauvegarde |
|---|---|---|
| quantité d'un objet existant : 8 → 7 (riz) | 7 | **tient** |
| nouvelle entrée à la suite de la liste (slot 71, identifiants inventés) | l'objet apparaît | **perdu** — le jeu réécrit sa liste |
| recyclage d'un emplacement à quantité nulle : hash changé, quantité 99 | l'objet apparaît à 99 | **perdu** |
| **remplacement du hash d'un emplacement actif** : Pièce rouge `0x9A89BF7C` → Pièce bleue `0x04ED2ADF` | `DISPO. 74` sous le nouveau nom | **tient** |

Conclusion : le jeu reconstruit la **composition** de l'inventaire au chargement
et ne se fie au fichier que pour les **compteurs**. Il refuse une entrée ajoutée,
et refuse aussi le recyclage d'un emplacement **mort** — dont les identifiants
`num1`/`num2` ne sont plus actifs dans la table compactée. En revanche, changer
le `item_id` d'un emplacement **actif** fonctionne : c'est le moyen le plus
simple d'injecter un objet qu'on ne possède pas encore, au prix d'un emplacement
sacrifié.

## La table des objets : `item_config`

Les hashs d'objets ne viennent ni de `item_text_fr`, ni d'un CRC32 du nom :
ils sont dans `data/res/item/item_config_0.05d.cfg.bin` (45 376 o). Son arbre
principal est à `0x08F40` — **381 entrées de 20 octets** `(hash, catégorie,
index)` — et sa première entrée est `0x6B85C07A`, le riz à la prune, ce qui
identifie le fichier sans ambiguïté.

| Catégorie | Contenu observé |
|---|---|
| `10` | nourriture |
| `20` | pièces et monnaie |
| `30` | animaux (poissons, insectes) |
| `40` | objets (dont les équipements) |
| `50` | objets clés |

Le **Grand EXPorbe** (2 000 points d'EXP) porte le hash `0xFD2E8BEC` : identifié
par différence, en observant qu'il **disparaît** de la liste quand le dernier
exemplaire est consommé.

`tools/items.py` s'arrête à la première case dont le hash est nul — c'est la
seule borne fiable, l'identifiant de tête ne valant l'index que sur une liste
intacte.

## Preuve par consommation

La quantite se confirme par difference : entre deux sauvegardes encadrant un
« Riz à la prune » consommé (DISPO. 8 → 7), **un seul compte bouge** — le hash
`0x6B85C07A` passe de 8 à 7. C'est la confirmation directe que le 2ᵉ `u32` de la
table est bien la quantité.

Le même diff prouve que la table se **compacte** : une entrée qui tombe à zéro
disparaît et les suivantes glissent (trois y ont laissé la place d'un coup,
quantités 3, 1 et 1). C'est pourquoi il faut lire **par hash** et jamais à un
offset fixe.

Ce hash n'est ni celui de `item_text_fr`, ni un CRC32 du nom affiché : la table
qui les nomme est `item_config` (voir plus bas).

## `head.yw` : le résumé du menu de chargement

`head.yw` ne porte pas que le nom et la carte ; il contient la copie que lit le
menu de chargement pour ses vignettes.

| Offset | Contenu |
|---|---|
| `0x264C` | six `ParamHash` (`chara_param` `+0x18`), dans l'ordre des slots |
| `0x2664` | temps de jeu, u32 en secondes — même valeur que `game1.yw` `0x24` |

Les six hashs redonnent l'équipe de la roue `0x73DC` : Jibanyan, Cigalopin,
Loubarbare, Samoumouraï, Corniot, Flamente. Deux représentations du même état,
donc un contrôle croisé gratuit — avec un piège : `chara_param` contient des
lignes en double à `+0xD8 = 0` (Jibanyan lignes 90 et 268) qui écrasent une
jointure naïve par hash.
