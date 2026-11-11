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

**« L'écart 7 → 1 en mémoire vient de la révision `0.02`. »**
Faux : `chara_param_raw.bin` (107 968 octets), présenté comme la `0.02`, ne
contient **aucun** tag d'arbre (`0x4BC0A14A`, `0x9DC1AD51`, `0x73B6998C` :
zéro occurrence) et commence par `1, 0, 0, 0`. Ce n'est pas un CfgBin. Le
fichier réellement lisible est `chara_param_0.01.cfg.bin`. L'écart 7 → 1 reste
inexpliqué, mais l'hypothèse « deux révisions » n'a plus de support.

**« `yokaispot_common_0.08h.cfg.bin` est un fragment de `chara_param` décalé de
`0x14`. »**
Le symptôme est réel — l'extraction ARC0 produit des fichiers tronqués
(`chara_param_0.01.cfg.bin` fait 3 octets, `chara_param_0.02.cfg.bin` en fait
0) — mais l'explication est fausse. Ce tampon contient bien des
`CHARA_PARAM_INFO`, à **pas de 224 octets**, pas 220 : c'est une autre table,
pas un fragment de la nôtre. Conclusion : l'appariement nom ↔ contenu est
cassé dans l'extraction, ce qui reste à corriger, mais aucune conclusion ne
doit être tirée de ces trois fichiers tant que l'extraction n'est pas refaite
avec la table des répertoires.

**« Les huit hashes du recrutement sont dans le binaire. »**
Six sur huit. `0xABCB4EE6`, `0xD854C36D`, `0x0EEE0DA5`, `0x1DD878BF`,
`0xFFE7D897` et `0xD73492CD` sont présents ; `0xB69495A4` (antipathie) et
`0x8B049510` (cloche) sont **absents**. Le pool littéral à `0x388804` contient
deux hashes que personne n'a documentés — `0xFB93BD3A` et `0x8C948DAC` — qui
sont les remplaçants probables dans la version européenne. C'est la piste
ouverte la plus courte pour retrouver le recrutement.

**« Le tirage peut passer par le wrapper 16 bits `0x00270268`. »**
Non : les bonus sont en dix-millièmes, donc le seuil vaut `n × 10 000`, soit une
borne haute entre `79 999` et `10 239 999`. Le wrapper
`((max - min + 1) × rand16) >> 16` déborde bien au-delà de 65 535. C'est
pourquoi la surveillance du consommateur par frame n'a jamais vu le jet : ce
n'est pas le bon appelant du générateur.
