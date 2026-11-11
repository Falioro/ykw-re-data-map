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
