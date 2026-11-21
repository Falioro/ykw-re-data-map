# 99 — Impasses : hypothèses réfutées

Cette page existe pour qu'on ne refasse pas deux fois le même détour. Chaque
entrée indique **le test qui a réfuté l'hypothèse**, pas seulement la
conclusion.

## Sur les fichiers

**« `capsule_config` contient 681 capsules. »**
Faux. `u32@0x00` (681) est le nombre total de nœuds du CfgBin. Le compte de
l'arbre est à `0x18` : **359**, et `A+B+C+D+E == 100` sur 359/359. Le test :
un parcours à taille fixe depuis `0x1C` donnait 360 entrées, dont la dernière
avait un `RewardID` qui n'était pas un hash — c'était le nœud de fin.

**« `chara_param` = 700 entrées × 220 octets. »**
Arithmétiquement impossible : `700 × 220 = 154 000` pour `104 912` octets de
données. Test : `48 + u32@0x04` tombe exactement sur la table des noms. En
réalité 700 = total des nœuds de tous les arbres ; `CHARA_PARAM_INFO` en
compte **394**, à `0x18`.

**« Les deux flottants de `enc_chr_act_prm` sont indépendants. »**
Non : `B = 3·A + 0,3` sur 233/236 entrées (3 exceptions à `(0,5 ; 4,0)`).
Test : histogramme des couples — six couples seulement, alors que 236 entrées
seraient attendues pour deux réglages indépendants.

**« `ndspy` suffit pour lire L5CC. »**
Non. `ndspy` documente les formats **DS** ; il ne connaît ni ARC0 ni L5CC. Il
reste utile pour LZ10, mais l'extraction ARC0 a dû être écrite à la main.

## Sur la mémoire

**« `0x0868D880` est la quantité d'objets. »**
Faux : ce compteur valait `1` alors que l'inventaire était vide. La bonne
adresse est `0x0868D8B0` (5 → 4 → 3 sur deux usages). Leçon : chercher la
transition `5 → 4`, pas « une valeur qui baisse de 1 ».

**« Le `.code` de l'ExeFS est le code exécuté. »**
Faux : identique sur les `0x50` premiers octets (table de sauts), divergent
ensuite. Le code exécuté doit être dumpé depuis la mémoire.
Hypothèse en cours : compression BLZ — voir [00](00-conteneur.md).

**« On peut lire une valeur avec `rwatch`. »**
Non : le stub d'Azahar refuse les watchpoints de lecture. Seul `watch`
(écriture) fonctionne.

**« Deux sessions GDB en parallèle accélèrent le travail. »**
Non : la seconde casse la première et renvoie des lectures vides.
Une connexion à la fois.

**« Un diff RAM sur un combat entier isole le recrutement. »**
Non : 82 entiers et 24 flottants changent sur une fin de combat. Le bruit noie
le signal ; il faut deux snapshots rapprochés autour d'une action unique.

## Sur les scripts

**« `capsule.xq` décide de la récompense. »**
Non : le script ne fait que la présentation. La récompense est choisie avant
l'exécution du script. Chercher dans le code, pas dans le `.xq`.

## Sur la méthode

**« Un écart de 20 octets dans les offsets est anodin. »**
Non : il fait lire les stats d'une entrée voisine. Toujours valider par
`count × stride == section` avant de publier une table.

## Sur le code exécutable et l'aléa (session du 11/11)

**« Le `.code` de l'ExeFS est compressé en BLZ. »**
Vrai — mais l'appellation nous a égarés. C'est le **LZ77 à rebours** que la
communauté appelle BLZ : pied de 8 octets à la fin, décodage depuis la fin,
écriture à rebours dans le tampon de sortie. Nos 32 768 offsets testés avec deux
conventions n'ont rien donné parce que le balayage cherchait un en-tête **en
début** de fichier ; le pied est **à la fin**.

Deux implémentations indépendantes concordent avec `tools/lzss.py` : Azahar
(`ncch_container.cpp`) et le `lz.rs` de
[Clockwork](https://github.com/watchmakerers/clockwork), qui l'écrit noir sur
blanc : *« Decompressor for the backwards LZ77 ("BLZ") used on ExeFS `.code` »*.

La leçon n'est pas « l'hypothèse était fausse » mais « le test était mal
orienté » : un format à pied se valide par la **taille décompressée** et un
motif connu, jamais par une recherche d'en-tête.

**« Le LCG du jeu décide du recrutement. »**
Non étayé. Un combat complet, avec surveillance en lecture de la classe
d'amitié, n'a produit que deux tirages : `[-2, 3]` et `[100, 127]`. Un jet de
recrutement se comparerait à un seuil de classe, donc un intervalle du type
`[0, 1000]`. Voir [06-rng](06-rng.md).

**« La classe d'amitié est lue par le code de recrutement à `0x002619DC`. »**
Faux : ce chemin **remplit une structure** (appel virtuel, écriture de champs
`u16`) pour l'affichage. La lecture de `[r0, #0x17]` y est réelle — elle valide
l'offset du champ dans la structure runtime — mais elle ne décide de rien.

**« Tracer le RNG avec un point d'arrêt ne change que la vitesse. »**
Faux : la graine est réamorcée depuis `GetSystemTick`. Chaque arrêt décale
l'horloge lue, donc la séquence observée n'est pas celle d'une partie non
instrumentée. Une trace sur le consommateur par frame fait en plus tomber
l'émulation de 100 % à 60 %.

## Sur la table d'amitié (session du 11/11, deuxième passe)

Quatre affirmations sont arrivées de l'extérieur avec des sources sérieuses.
Trois sont tombées au contact du fichier ; la quatrième a déplacé le problème
au lieu de le résoudre.

**« Il existe un fichier `chara_friend_rate.cfg.bin`. »**
Non : la table est un arbre **secondaire** de `chara_param`, entre `0x1982C` et
`0x199C4`. Aucun fichier de ce nom dans les 27 828 entrées de l'ARC0.

**« `+0x34` est un descripteur de 32 bits dont six nibbles donnent la classe
selon le nombre d'exemplaires possédés. »**
Faux au niveau du stockage. Le mot à `+0x34` vaut `1`, `4`, `7` — c'est un
**entier de 0 à 8** qui indexe directement les neuf lignes de
`CHARA_FRIEND_RATE_INFO`. Il n'y a ni nibble ni décalage à appliquer ici.
Test : `u32@+0x34` sur les 394 entrées ne sort jamais de `[0, 8]`, et la table
visée possède exactement neuf lignes — dont une de dénominateur nul.
L'effet du nombre d'exemplaires existe, mais il est calculé par `func_6`, pas
lu dans ce champ.

**Correction, quelques heures plus tard** : les deux affirmations sont vraies à
des niveaux différents, et la nôtre était la moins utile. `func_6`
(`0x00486468`) applique bel et bien
`(descripteur >> (28 - 4 x exemplaires)) & 0xF`, avec un refus au-delà de cinq
exemplaires. Le fichier, lui, stocke un simple index de classe à `+0x34`. C'est
donc le **runtime** qui travaille en nibbles, pas la table — et conclure « pas
de nibbles » parce que le fichier n'en contient pas était une erreur de
niveau.

**« L'écart 7 → 1 en mémoire vient de la révision `0.02`. »**
✅ **Vrai — et nous l'avons réfuté à tort pendant une heure.** Le raisonnement
était juste, la prémisse fausse : nous avions examiné un tampon de 107 968
octets sans aucun tag d'arbre, et conclu « la `0.02` n'est pas un CfgBin ».
Ce tampon ne venait pas de la bonne extraction.

La vraie `0.02` est dans l'archive à **`0x202F2390`** : 704 nœuds, 398 entrées
de **224** octets. Ses entrées 238 à 241 valent `1` là où la `0.01` vaut `7` :

| Entrée | `ParamHash` | `0.01` | `0.02` |
|---|---|---|---|
| 238 | `0x99860887` | 7 | **1** |
| 239 | `0x008F593D` | 7 | **1** |
| 240 | `0x778869AB` | 7 | **1** |
| 241 | `0xE9ECFC08` | 7 | **1** |

Le test qui tranche, sans émulateur : chercher dans `yw1_a.fa` la signature
`32 A8 EF EE 01 01 FF FF 8A 01 00 00` (nœud `CHARA_PARAM_INFO_BEGIN` suivi du
compte `394`). Elle n'apparaît **qu'une fois**, à `0x202D878C`, parce que la
`0.02` a 398 entrées et ne peut pas produire les mêmes octets. En revanche
`CHARA_FRIEND_RATE_INFO_BEGIN` apparaît **deux fois** — `0x202F1FA8` et
`0x2030C564` — et la seconde trahit le second fichier.

**La leçon vaut plus que le résultat.** Une réfutation fondée sur un fichier
extrait de travers ne réfute que l'extraction : deux révisions d'un même
CfgBin peuvent avoir des tailles d'enregistrement différentes (220 et 224), et
c'est la `0.02` — celle que le jeu charge — qui a les 224 octets. Avant de
déclarer faux un fait établi par d'autres, il faut vérifier qu'on lit bien le
même fichier qu'eux.

**« `yokaispot_common_0.08h.cfg.bin` est un fragment de `chara_param` décalé de
`0x14`. »**
✅ **Vrai — et nous l'avons nié à tort.** Le tampon contient des
`CHARA_PARAM_INFO` au pas de **224 octets**, qui est celui de la révision
`0.02`, pas de la `0.01` (220). C'est donc bien un fragment de `chara_param`,
simplement de l'autre révision. Notre réfutation ne tenait qu'en oubliant la
`0.02`, découverte une heure plus tôt.

La leçon est la même que pour l'écart 7 → 1 : avant de conclure « ce n'est pas
le même fichier », il faut se demander *de quelle révision* on parle. L'ARC0
contient deux `chara_param`, de tailles d'enregistrement différentes.

**« Le seul Yo-kai de palier `8` est Papilmitation. »**
Faux, et cette erreur a vécu une journée dans `docs/03`. L'entrée 254 a la
**tribu `0`**, le Médallium **244** et des statistiques de boss — PV `8500`,
FOR `360`, ESP `420` — là où une espèce normale tient dans 20-40. C'est Ogralos,
pas un Yo-kai rare.

Test qui tranche, sans émulateur : lire `+0x1C` (tribu) et `+0x20` (PV) de
l'entrée à `+0x34 == 8`. Une tribu hors `1..8` suffit à disqualifier l'entrée
comme espèce jouable.

La leçon dépasse le champ : un palier de difficulté n'a de sens que pour une
entrée recrutable. Sur un boss, il est là parce que la table est uniforme, et
`IsDesireFriend` l'ignore de toute façon — elle refuse les boss sur leurs
`flags` de `chara_base` avant de lire le taux.

**« Les huit hashes du recrutement sont dans le binaire. »**
Six sur huit. `0xABCB4EE6`, `0xD854C36D`, `0x0EEE0DA5`, `0x1DD878BF`,
`0xFFE7D897` et `0xD73492CD` sont présents ; `0xB69495A4` (antipathie) et
`0x8B049510` (cloche) sont **absents**. Le pool littéral à `0x388804` contient
deux hashes que personne n'a documentés — `0xFB93BD3A` et `0x8C948DAC` — qui
sont les remplaçants probables dans la version européenne. C'est la piste
ouverte la plus courte pour retrouver le recrutement.

**Correction** : les hashes absents ne manquaient pas au binaire, ils étaient
dans un autre fichier. `chara_ability_0.02j.cfg.bin` contient `0xD73492CD` au
nœud `0x0BB4`, et les 262 valeurs non nulles de `+0x84` joignent ses deux
arbres sur 394. Le test qui échouait était mal posé, pas le binaire incomplet.

**« Le tirage peut passer par le wrapper 16 bits `0x00270268`. »**
Non : les bonus sont en dix-millièmes, donc le seuil vaut `n × 10 000`, soit une
borne haute entre `79 999` et `10 239 999`. Le wrapper
`((max - min + 1) × rand16) >> 16` déborde bien au-delà de 65 535. C'est
pourquoi la surveillance du consommateur par frame n'a jamais vu le jet : ce
n'est pas le bon appelant du générateur.


**« `+0x34` est l'index de la classe d'amitié. »**
Faux, et c'est une erreur qui a structuré la page `03` pendant une journée. Le
descripteur à six nibbles est au champ **#27 (`+0x80`)** : huit échelles, zéro
sur les 97 boss. `+0x34` ne concorde avec le premier nibble que sur 136 entrées,
donc il mesure autre chose.

Test qui tranche : `u32 @ +0x80`, décalé de 28 bits, doit égaler la classe — et
les sept échelles non nulles (`123456`, `223456`, `334567`, `444567`, `555678`,
`666678`, `777788`) doivent apparaître, ce qui n'est pas le cas de `+0x34`.


**« `+0x34` mesure quelque chose qu'on sait nommer. »**
Non — et c'est maintenant mesuré, pas supposé. Trois croisements le montrent
indépendant de tout ce qu'on sait lire :

| Croisement | Résultat |
|---|---|
| avec la classe (`descriptor >> 28`) | aucune diagonale : un `+0x34 = 1` couvre les classes 0 à 7 |
| avec le rang (`chara_base`, champ 10) | réparti uniformément de 0 à 5 |
| avec l'octet bas du descripteur | sept valeurs, réparties sur toutes les classes |

Deux choses tiennent seulement : `+0x34 = 0` exactement sur les 97 boss, et
`+0x34 = 8` sur une seule entrée (Ogralos). C'est donc un classement propre,
corrélé aux boss mais pas au taux d'amitié.

Piste non testée : il pourrait s'agir du palier d'une **autre mécanique** —
apparition sur la carte, rareté de Médallium, ou tirage de capsule — et le seul
moyen de le dire serait de le faire varier en mémoire et d'observer.


**« La graine du générateur est réamorcée depuis l'horloge à chaque tirage. »**
Faux, et c'est une observation de jeu qui le dit : trois rechargements de la
même sauvegarde donnent exactement les mêmes trois lots au Bingo-kai — riz à la
crevette, Sumochi, poupée d'or — puis la machine disparaît. Une graine d'horloge
ne reproduit pas une suite trois fois.

L'état du générateur avance pourtant en jeu, et il n'est pas dans le fichier de
sauvegarde sous sa forme brute. Les deux faits ensemble imposent une troisième
voie : une position stockée sous forme dérivée, ou un réamorçage au chargement
depuis une valeur de la sauvegarde.

## Sur les fichiers « compressés » qui ne l'étaient pas (14/11)

**« `chara_base_0.02d.cfg.bin` et `chara_ability_0.02j.cfg.bin` sont des flux
compressés, sans en-tête CfgBin. »**
Faux — et c'est [02](02-cfgbin.md) qui était en retard, pas les fichiers.
L'archive les stocke **en clair** : 32 016 et 7 008 octets, pied T2b
`0x62327401`, quatre arbres nommés, et deux fermetures exactes
(`4 + 157 + 263 = 424` nœuds, `4 + 117 + 95 = 216`).

Le test qui tranche : lire l'index ARC0 (`data/res/character/…`), puis comparer
octet à octet avec la copie locale. Les copies de 86 776 et 7 004 octets ne
sont **pas** des préfixes des octets de l'archive — ce sont des extractions
décalées. Ce qui a égaré : `tools/cfgbin.sniff()` avait raison de dire « pas un
en-tête CfgBin » sur ces copies, mais la conclusion « fichier compressé » était
une conclusion sur l'extraction, pas sur le format.

Indice qui aurait dû alerter plus tôt : `tests/test_data_invariants.py`
(classes `TestJoins`) lisait déjà ces deux fichiers et en tirait 263 et 212
clés. Un fichier illisible ne produit pas des invariants qui passent.

**La leçon** rejoint celle des deux révisions de `chara_param` : avant de
déclarer un fichier illisible, vérifier qu'on lit bien ses octets, et qu'ils
viennent de l'archive et non d'une extraction précédente.

## Sur les hashes du recrutement (14/11)

**« Les deux hashes non documentés de `0x388804` sont les remplaçants EU des
hashes de recrutement. »**
Faux : `0xFB93BD3A` et `0x8C948DAC` ne sont pas des hashes de recrutement, ce
sont des **clés de `chara_ability`**. On les lit à `+0x634` et `+0x650`, qui
sont le champ 3 des entrées 55 et 56 de `CHARA_ABILITY_CONFIG_INFO`
(117 × 28 depuis `0x1C`), puis de nouveau en champ 0 des entrées 55 et 56 de
`CHARA_ABILITY_EFFECT_INFO` (95 × 36 depuis `0xCFC`). Le lien configuration →
effet se fait donc **par hash**, et ces deux valeurs nomment des effets.

**Le « pool » de `0x388804` n'est pas une liste de recrutement.** Un balayage
des 572 843 144 octets de `yw1_a.fa`, puis l'index ARC0, donnent :

| Hash | Fichier | Offset |
|---|---|---|
| `0xABCB4EE6` | `data/res/sys/flag_config_0.01.cfg.bin` | `+0x15C` |
| `0x1DD878BF` | `flag_config_0.01.cfg.bin` | `+0x3DC` (aussi `seq/phs/c02_trigger_0.01.xq`) |
| `0xD854C36D` | `data/res/battle/battle_variable_config.cfg.bin` | `+0x5F4` |
| `0xFFE7D897` | `battle_variable_config.cfg.bin` | `+0x5E4` |
| `0x0EEE0DA5` | `battle_variable_config.cfg.bin` | `+0x614` |
| `0xD73492CD` | `chara_ability_0.02j.cfg.bin` | `+0xBC8` (CONFIG 106 champ 3), `+0x18D4` (EFFECT 84 champ 0) |
| `0xFB93BD3A` | `chara_ability_0.02j.cfg.bin` | `+0x634`, `+0x14C0` |
| `0x8C948DAC` | `chara_ability_0.02j.cfg.bin` | `+0x650`, `+0x14E4` |
| `0xB69495A4`, `0x8B049510` | **absents de l'archive entière** | — |

Huit clés réparties sur **trois** tables : l'hypothèse « ces 8 hashes sont le
mécanisme de recrutement » est donc affaiblie, et le mot « pool littéral » est
trompeur — les hashes sont entrelacés avec des valeurs `0x005C7xxx`
(`0x005C7DB0`, `0x005C7DB2`…), donc `0x388804` est un tableau
d'enregistrements `{pointeur, hash}`, pas une liste de constantes.

Ce que le code fait de ces clés reste **ouvert** : c'est la prochaine mesure,
statique cette fois, maintenant que la table est identifiée.

## Sur `+0x34` dans `chara_param` (14/11)

Le champ 8 de `CHARA_PARAM_INFO` — les valeurs commencent à `+0x14`, un `u32`
par champ, donc `+0x14 + 4 x 8 = +0x34` — est un **octet**, pas un entier : les
routines de copie de structure le lisent et l'écrivent comme tel,
`ldrb r0,[r1,#0x34]` puis `strb r0,[r3,#0x34]` (`0x0034BA70` et `0x0034BCEC`).
C'est donc un attribut statique de la ligne, recopié tel quel dans l'unité
runtime, pas une valeur calculée.

Distribution sur la `0.02`, 398 lignes :

| Valeur | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Lignes | 97 | 115 | 83 | 18 | 23 | 43 | 15 | 3 | 1 |

Ce que la mesure sépare nettement, c'est la **puissance** :

| `+0x34` | Lignes | Tribu moyenne | PV moyens | FOR moyenne | Lecture |
|---|---|---|---|---|---|
| 0 | 97 | 0,00 | 1 695 | 97 | boss — les 97 lignes de tribu 0 |
| 7 | 3 | 0,67 | 2 032 | 124 | boss hors échelle |
| 8 | 1 | 0,00 | 8 000 | 300 | Ogralos, seul cas |
| 1 | 115 | 3,10 | 251 | 48 | mélange : espèces normales et quelques gros PV |
| 2 à 6 | 182 | — | 30 à 37 | 24 à 32 | espèces normales |

Ce n'est donc pas un taux, mais un **classement de puissance**, corrélé aux
boss sans les identifier : 22 lignes de tribu 0 sont en classe 1, une en 7.

### Ce que ce champ n'est pas — mesuré, pas supposé

- **Aucun autre champ de `chara_param` ne lui est équivalent.** Test de
  bijection dans les deux sens sur les 50 champs — une valeur de l'un doit
  fixer l'autre, et réciproquement : zéro candidat. Le seul champ à neuf
  valeurs comparable est la tribu (`+0x1C`), qui ne coïncide que sur 163/398.
- **Aucun champ de `CHARA_BASE_YOKAI_INFO` ne le détermine** (jointure 370/398
  sur le `ParamHash`) : le rang (champ 10) ne couvre que 46 % des lignes, les
  champs 11, 12 et 15 tournent autour de 52 %, et le numéro de Médallium
  (champ 13, `0..243`) est unique par ligne, donc sans pouvoir explicatif.
- Ce n'est pas la classe d'amitié, qui est au champ 27 (`+0x80`) — établi plus
  haut.

### Deux indices qui orientent

1. **La table contient des doublons** : 398 lignes pour 281 `ParamHash`
   distincts. Les lignes 238 à 241 sont quatre copies du même hash
   `0xD54B09A0` (tribu 1, PV 50), toutes à `+0x34 = 1`. Le champ qualifie donc
   la **ligne**, pas l'espèce.
2. **Entre `0.01` et `0.02`, 43 lignes changent, toujours à la hausse** en
   appariant par `ParamHash` — 1→2, 1→3, 1→6, 2→4, 2→5 — et jamais à la
   baisse. Un rééquilibrage monotone ressemble à un palier de difficulté ou de
   rareté ajusté par correctif, pas à un index technique.

**Hypothèse de travail** : le palier d'une autre mécanique — rencontre sur la
carte, rareté de Médallium ou tirage de capsule. **[à confirmer]**

### Le test a été fait (14/11)

Deux copies modifiées servies par LayeredFS, l'archive d'origine jamais touchée
et vérifiée par son SHA-256 avant et après :

| Test | Écriture | Résultat |
|---|---|---|
| Fiche et Médallium | Jibanyan, `+0x34` : `1 → 8` | fiche **page 1 et page 2** identiques (rang D, stats, talent, attaque, technique, amultime, envoûtement) ; même page et même emplacement dans le Médallium |
| Apparition | Corniot, `+0x34` : `5 → 0` | il apparaît toujours en combat **et** se laisse recruter |

Deux éliminations de plus, donc : le champ ne pilote **ni l'affichage, ni
l'apparition**. Et la valeur `0` n'empêche pas une espèce de sortir, ce qui
affaiblit beaucoup l'idée d'un simple drapeau « espèce réelle » : le seul site
de lecture identifié (`0x001E18D0`) ne teste pourtant que zéro / non-zéro.

**Et le code a donné la réponse dans la même soirée.** `FUN_001e1880` décompile
en clair : c'est une routine de création d'entité, et elle ne transmet le
`ParamHash` de l'espèce au constructeur que si `+0x34` est **non nul** — sinon
elle passe `NULL`. Le champ n'est donc pas un réglage mais un **drapeau « cette
ligne porte une identité d'espèce »**, ce qui explique le `0` des 97 lignes de
tribu 0 et le fait qu'aucune valeur de 1 à 8 ne soit jamais comparée dans ce
chemin. Restent la capsule et les événements scriptés, qui n'ont plus besoin
d'être testés pour expliquer `+0x34` lui-même.

> **Rectificatif (21/11 — décompilation complète).** La lecture attribuée à
> `FUN_001e1880` et aux instructions `0x0034BA70`/`0x0034BCEC` ne concernait pas
> `chara_param` : `FUN_001e1880` et `FUN_00320244` ne lisent pas `+0x34` ni
> `+0x18`. Le vrai chargeur de `chara_param_0.02.cfg.bin` (`0x005c7a90`, pas
> `0x84`) est `FUN_003c6900`, qui range le champ `#8` (`+0x34`) à
> **`*(u8 *)(chara_param + 0x18)`**. À l'obtention (`FUN_002af018`) et à
> l'évolution (`FUN_00361dc4`), cette valeur `1..8` est copiée dans
> `unit + 0x59` (sauvegarde `0x07` `+0x55`) : c'est l'**attitude initiale**
> (`"sys_personal_ai_%02d"` dans `FUN_00382bc4`), qui pilote la répartition des EV
> (`FUN_00338e44`), les livres d'attitude (`FUN_0040c924` / `FUN_0040cf80`) et le
> combat (`FUN_00286214` → `+0x132`). Cela explique directement les deux négatifs
> du tableau ci-dessus (`Jibanyan 1 → 8` sur une sauvegarde existante et
> `Corniot 5 → 0`).

**« `0x005c7bb8` (`FUN_002acc18`, pas `0xe4`) est `chara_param`. »**
Faux : `FUN_00421dd4` y charge `"seq/battle/spcmnd/%s"` (compétences / commandes
de combat). La vraie table `chara_param_0.02.cfg.bin` est `0x005c7a90`
(`FUN_00392e98` → `FUN_003b7c80`, parseur `FUN_003c6900`, pas `0x84`).

> **Contrôle de méthode.** Une copie modifiée se pose **émulateur fermé**.
> Retirer le fichier pendant que le jeu tourne laisse LayeredFS servir un calque
> vide, et toutes les lectures de `yw1_a.fa` échouent — menu et Médallium
> compris, avec `layered_fs.cpp:ReadFile:531: Could not open replacement file`
> dans le log. Le fichier d'origine, lui, n'est jamais en cause.

## Sur les `flags` d'`IsDesireFriend` (15/11)

Le dépôt affirmait, sans adresse, que le refus des boss se fait sur
`flags & 0x10`, `(flags & 0xf) == 5` et `flags & 0x20`. Cinq recherches n'ont
rien trouvé qui ressemble à ce test.

**Les fichiers.** Aucun champ de `chara_base_0.02d` (20), de `chara_base_0.04j`
(24, sur 280 entrées jointes) ni de `CHARA_BASE_INFO` (11) ne sépare les boss par
ces bits. `chara_param` a été balayé **octet par octet** sur ses 224 octets : le
seul motif proche est `+0xA8`–`+0xB8`, cinq octets à `5` chez 96 des 97 boss —
mais 24 jouables les portent aussi et ils ne sortent jamais de `0..5` : ce sont
les champs de croissance.

**La mémoire.** Un dump de 3 Mo de FCRAM (stub GDB, `0x08500000`–`0x08800000`)
contient les **398 entrées d'espèce** : on les retrouve par la paire
`(+0x14, +0x18)` du fichier. Sur 97 boss et 301 jouables, aucun octet des 0xA0
premiers ne porte les bits décrits.

**Le code.** `AND #0x0F` n'existe **pas** dans le segment de texte (les sept
occurrences du motif sont dans `.data`, après `0x4C1000`). `TST #0x0F` existe
(31 occurrences) mais aucune ne voisine un `TST #0x10` et un `TST #0x20`. Les
trois fonctions qui testent `0x10` et `0x20` près d'un `cmp #5` sont un XOR
(`0x00123B48`), des maths flottantes (`0x00357A8C`) et une boucle de manette
(`0x0035AE3C`).

**Conclusion.** La description était une lecture erronée. Le refus des boss est
mesuré ailleurs : `+0x34 = 0` et les champs de `chara_base` tous nuls sur les 97
lignes concernées. La phrase est retirée de [03](03-tables.md) en tant que fait.

**La leçon.** Une affirmation sans adresse n'est pas une mesure. Celle-ci a coûté
quatre recherches négatives parce qu'elle n'avait jamais été rattachée à une
instruction.

## Le décalage d'un octet dans LZSS (21/11)

`tools/lzss.py` lisait `out[o + offset]` **après** avoir décrémenté `o`, donc un
cran trop bas dans la recopie arrière. Le `.code` produit était faux, et le
désassemblage qui en sortait était du bruit plausible : des prologues `push`,
des appels, des tables — assez pour qu'on y cherche des motifs pendant des
jours sans jamais les trouver.

Le correctif est d'une ligne, et c'est la **vérification contre la mémoire** qui
tranche, pas le test unitaire :

| Décompression | Octets différents du dump RAM (`0x00100000` + offset, 3 934 184 o) |
|---|---|
| ancienne | **2 882 372** — 73,26 % |
| corrigée | **0** |

Le fichier de travail `code_decompressed.bin`, lui, datait du 11/11, **avant**
l'introduction du bug : il est identique à la décompression corrigée, SHA-256
`a11cfda1…`. Les analyses statiques faites dessus restent donc valables — et
celles qui auraient été refaites après le bug auraient été fausses sans que rien
ne le signale.

**La leçon.** Un test unitaire écrit d'après l'implémentation prouve seulement
que l'implémentation est cohérente avec elle-même. Seule une comparaison avec la
mémoire de la console dit que le décodeur a raison — et cette comparaison doit
être faite **au moment où le décodeur est écrit**, pas trois semaines après.
