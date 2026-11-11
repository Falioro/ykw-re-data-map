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
