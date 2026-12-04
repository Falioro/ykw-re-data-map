# 07 — La table d'amitié (`CHARA_FRIEND_RATE_INFO`)

**Statut : ✅ prouvé pour la table, l'effet du nombre d'exemplaires (`func_6`) et les sources de bonus.**

Pendant longtemps, le taux de recrutement d'un Yo-kai n'était qu'une valeur
statistique : on savait que `+0x34` valait 0 à 8 et que 0 signifiait « jamais »,
sans savoir d'où venaient les valeurs. La table est maintenant localisée,
lue et vérifiée octet par octet. Elle ne contient pas de probabilité : elle
contient des **dénominateurs**.

## Où elle est

Dans `chara_param_0.01.cfg.bin` (105 488 octets, version européenne), en fin de
fichier, comme sixième et dernier arbre du CfgBin :

| Nœud | Offset | Taille | Contenu |
|---|---|---|---|
| `CHARA_FRIEND_RATE_INFO_BEGIN` | `0x1982C` | 12 | tag, descripteur, valeur `9` |
| `CHARA_FRIEND_RATE_INFO[0]` | `0x19838` | 44 | classe 0 |
| `CHARA_FRIEND_RATE_INFO[1..8]` | `+0x2C` chaque | 44 | classes 1 à 8 |
| `CHARA_FRIEND_RATE_INFO_END` | `0x199C4` | 8 | tag et `0xFFFFFF00` |

`0x19838 + 9 × 44 = 0x199C4` : la table fait exactement neuf lignes, et la
fermeture tombe à l'octet. Un décalage d'un seul octet casse cette égalité,
ce qui en fait un contrôle gratuit.

Les tags sont des CRC32, et ils se recalculent :

```python
zlib.crc32(b"CHARA_FRIEND_RATE_INFO")        # 0x9DC1AD51
zlib.crc32(b"CHARA_FRIEND_RATE_INFO_BEGIN")  # 0x73B6998C
zlib.crc32(b"CHARA_FRIEND_RATE_INFO_END")    # 0x257EC7C3
```

## Comment se lit une ligne

Un nœud CfgBin fait `8 + 4 × n` octets : tag CRC32, descripteur de type, puis
les champs. Ici le descripteur vaut `0x01555509`, soit `param_count = 9` et neuf
paramètres `Int` — neuf champs de quatre octets, donc 44 octets par ligne.

## Les neuf lignes

Mesurées sur le fichier, pas recopiées :

| Classe | Dénominateur | Taux | Nourriture 1→4 | Sympathie | Antipathie |
|---|---|---|---|---|---|
| 0 | 0 | — | 0, 0, 0, 0 | 0 | 0 |
| 1 | 8 | 1/8 | 1000, 1500, 2000, 2500 | +1000 | −1000 |
| 2 | 16 | 1/16 | 500, 800, 1100, 1400 | +500 | −500 |
| 3 | 32 | 1/32 | 400, 600, 800, 1000 | +400 | −300 |
| 4 | 64 | 1/64 | 400, 500, 600, 700 | +400 | −100 |
| 5 | 128 | 1/128 | 300, 400, 500, 600 | +300 | −70 |
| 6 | 256 | 1/256 | 200, 300, 400, 500 | +200 | −30 |
| 7 | 512 | 1/512 | 150, 200, 300, 400 | +100 | −18 |
| 8 | 1024 | 1/1024 | 100, 100, 200, 300 | +100 | −8 |

Ces valeurs sont celles de la **`0.01`**. La **`0.02`**, que le jeu charge,
diffère sur un seul point : la classe 7 commence sa nourriture à `100` au lieu
de `150`. Les huit dénominateurs sont identiques dans les deux révisions.

Les bonus sont en dix-millièmes : `1000` vaut `+10 %`. Les deux derniers champs
du nœud valent `1000` et `10000` sur les huit classes recrutables ; `MyTags`
les nomme `BlueWisp` et `GoldenWisp`, ce qui n'est pas vérifié ici.

## Ce que la table explique

**Les 97 Yo-kai non recrutables.** Ils ont `+0x34 = 0`, et la ligne 0 a un
dénominateur nul. Il n'y a donc pas de liste d'exceptions dans le code : le
recrutement refuse un taux dont le dénominateur est zéro. Ces 97 entrées
occupent les index 256 à 383 et portent les numéros de Médallium 224 à 242.

**La forme du tirage.** Le dénominateur est une puissance de deux, et il est
multiplié par 10 000 dans le calcul final. C'est ce qui explique pourquoi la
recherche d'une table de flottants `0.125`, `0.0625`… dans le code n'a rien
donné : le jeu ne stocke jamais une probabilité, seulement `n`, puis compare
des entiers.

## Le code : `func_6` est à `0x00486468`

Le pool littéral de `IsDesireFriend` (`0x00488804`) donne le point d'entrée :
la fonction qui lit la table est appelée juste après, en `bl 0x00486468`. Son
désassemblage tient en dix instructions et dit tout :

```asm
0x00486468  cmp   r2, #5          ; r2 = nombre d'exemplaires possédés
0x0048646c  bhi   0x004864ac      ; > 5  ->  NULL
0x00486470  cmp   r1, #0          ; r1 = param
0x00486474  beq   0x004864ac      ; nul  ->  NULL
0x00486478  rsb   r2, r2, #0
0x0048647c  ldr   r1, [r1, #0x1c] ; le descripteur
0x00486480  mov   r3, #0x1c
0x00486484  add   r2, r3, r2, lsl #2   ; 28 - 4*owned
0x00486488  lsr   r1, r1, r2
0x00486490  and   r1, r1, #0xf    ; (desc >> (28-4*owned)) & 0xF
0x004864a0  addhi r0, r1, r1, lsl #3
0x004864a4  addhi r0, r2, r0, lsl #1   ; base + 18*classe
```

Trois choses en sortent.

**La formule des nibbles est réelle.** `(descripteur >> (28 - 4 x exemplaires))
& 0xF` est exactement ce que décrivait la documentation publique, et exactement
ce que ce dépôt avait cru réfuter. Le binaire l'applique, mot pour mot.

**Six niveaux, pas plus.** `cmp r2, #5` : au-delà de cinq exemplaires, la
fonction renvoie `NULL`, donc pas de recrutement. C'est la règle « 0 à 5 copies »
observée sur les wikis, et elle est ici en une instruction.

**Les enregistrements runtime font 18 octets.** Le retour vaut
`base + 18 x classe`, alors que les lignes du fichier font 44 octets : le
chargeur convertit neuf `int32` en une structure plus compacte où le
dénominateur est un `int16` (`ldrh r7, [r5]` dans l'appelant).

## Le descripteur est au champ 27 (`+0x80`)

`func_6` lit le descripteur à `param + 0x1C`. Ce n'est pas là que le fichier le
range : c'est le champ **#27**, à `+0x80`, qui porte six nibbles — exactement la
forme que la fonction consomme.

| Valeur | Entrées | Nibbles, de 0 à 5 exemplaires |
|---|---|---|
| `0x555678..` | 51 | 5, 5, 5, 6, 7, 8 |
| `0x666678..` | 42 | 6, 6, 6, 6, 7, 8 |
| `0x444567..` | 39 | 4, 4, 4, 5, 6, 7 |
| `0x223456..` | 32 | 2, 2, 3, 4, 5, 6 |
| `0x334567..` | 27 | 3, 3, 4, 5, 6, 7 |
| `0x123456..` | 26 | 1, 2, 3, 4, 5, 6 |
| `0x777788..` | 6 | 7, 7, 7, 8, 8, 8 |
| `0` | 164 | — |

**Huit échelles** : sept non nulles et le zéro. C'est la classe de recrutement,
et les **97 boss** ont tous `0` — donc `NULL`, donc jamais recrutables, la même
exclusion que celle observée sur `+0x34`.

L'octet bas du champ prend sept valeurs (`0, 5, 10, 20, 30, 40, 50`) : il ne
fait pas partie de l'échelle.

**Conséquence** : `+0x34`, que ce dépôt appelait « index d'amitié », n'est pas la
classe de recrutement — il ne concorde avec le premier nibble que sur 136
entrées sur 394. La décompilation ([03](03-tables.md)) montre qu'il s'agit de
l'**attitude initiale** de l'espèce (`sys_personal_ai_%02d`, valeurs `1..8`,
rangée à `+0x18` dans la table `0x005c7a90` de pas `0x84` par `FUN_003c6900`, et
copiée dans `unit + 0x59` = sauvegarde `0x07` `+0x55` à l'acquisition
`FUN_002af018` et à l'évolution `FUN_00361dc4`).

## Ce que la mémoire dit, et que le fichier ne dit pas

Lecture en direct, stub GDB sur le jeu en cours, record de Woko à
`0x0853E844` — retrouvé en cherchant la paire `ParamHash, BaseHash`
(`0xAD283FB7`, `0x849BD212`) dans le tas.

**Le runtime ne garde pas le layout du fichier.** Les statistiques y sont
compactées en `u16` (`+0x1C` = 29 PV, `+0x1E` = 27 FOR), là où le fichier les
range en `u32` à `+0x20` et `+0x24`. 46 des 50 champs ont donc un offset
différent en mémoire.

**Et le descripteur n'est pas le même** :

| | valeur | nibbles |
|---|---|---|
| fichier, `+0x80` | `0x12345632` | 1, 2, 3, 4, 5, 6 |
| mémoire, `+0x30` | `0x13345632` | **1, 3, 3, 4, 5, 6** |

Le second est exactement l'échelle que la documentation publique attribuait à
la classe 1 — celle qu'on avait crue fausse parce que le fichier disait autre
chose. Le fichier ne stocke donc pas la table finale : **le chargeur la
recalcule**, et c'est sa version que `func_6` consomme.

Ce que cela laisse ouvert, et qui est maintenant bien cadré : la transformation
exacte (de `123456` à `133456`) et le fait que `func_6` lise `param + 0x1C`,
qui n'est pas l'endroit du descripteur dans ce record — donc `param` est un
objet différent de l'enregistrement, ou un décalage reste à établir.

### Ce que les points d'arrêt en lecture ont donné

Trois sessions de surveillance sur le record de Woko, avec `Z3` (arrêt en
lecture) posé par le stub :

| Adresse | Durée | Résultat |
|---|---|---|
| `+0x1C` (première statistique) | 5,8 s | **lu**, `PC = 0x002AF240` (`ldr r1, [r0, #0xdc]`) |
| `+0x30` (descripteur) | 300 s, deux fois | jamais lu |
| `+0x34` (début des six coups) | 11,1 s | **lu au recrutement** |

Donc le record est bien vivant et consommé — les statistiques sont lues en jeu
normal — mais le descripteur n'est pas lu pendant l'exploration ni pendant les
combats ordinaires. Soit le tirage d'amitié ne s'est pas déclenché dans la
fenêtre, soit `param` dans `func_6` est un **autre objet**, une copie compacte
construite à la volée, et c'est elle qu'il faut surveiller.

C'est un négatif mesuré, pas une impasse : il élimine « le jeu relit le
descripteur du record à chaque combat ».

## Les tirages sont-ils décidés au chargement ?

Le négatif le plus parlant n'est pas une découverte mais une absence : le
descripteur de classe est en mémoire, à `+0x30` du record, et **rien ne le lit**
pendant le jeu. Ni en exploration, ni pendant deux combats avec recrutement.

Or les tirages de ce jeu ont une réputation : d'après l'expérience de jeu qui a
motivé ces mesures, les lots du Bingo-kai comme les recrutements seraient
**décidés au chargement de la partie**, pas au moment du KO. L'observation colle
exactement à ce que le matériel montre — un mot jamais lu en combat ne peut pas
être le tirage.

Si l'hypothèse tient, la conséquence est nette : la graine et les résultats sont
fixés au boot, et c'est **le chargement** qu'il faut surveiller, pas la bataille.

**Test** : armer le même `Z3` sur `0x0853E874` avant la première image — donc au
lancement de la partie — et laisser tourner pendant le chargement. Une lecture à
ce moment-là vaudrait confirmation, et donnerait l'instruction qui prépare la
séquence.

Ce paragraphe est une hypothèse de terrain, pas une mesure. Elle est enregistrée
parce qu'elle est cohérente avec trois négatifs indépendants, ce qui est déjà
plus qu'une intuition.

## Ce que la table n'explique pas

**L'effet du nombre d'exemplaires possédés.** La documentation publique décrit
une progression du taux à mesure qu'on possède des copies (`1/8`, puis `1/32`,
`1/32`, `1/64`…). Cette progression n'est pas dans la table : elle n'a qu'une
ligne par classe. Elle est donc calculée par le code, dans l'appel
`func_6(table, param, owned)` — reste à localiser.

**L'écart 7 → 1 en mémoire.** Résolu — et ce n'était pas un écart. Les entrées
238 à 241 valent `7` dans la `0.01` et `1` dans la **`0.02`**, le fichier que
le jeu charge réellement. L'hypothèse « deux révisions » avait été écartée à
tort, sur un tampon extrait du mauvais offset : la vraie `0.02` est à
`0x202F2390` dans l'archive, avec des enregistrements de 224 octets. Voir la
correction dans [99](99-impasses.md) et [03](03-tables.md).

## Le code

La formule publiée par 101Leafy (Mt. Wildwood), non rejouée ici :

```c
int n = rate->denominator;
/* nourriture, sympathie, antipathie, cloche… -> bonus, en dix-millièmes */
return func_13(1, n * 10000 - 1) < bonus * n + base_chance * 10000;
```

(`func_13` est à `0x0028F714` : `bl 0x28F714` depuis `0x004887D8`, et tire sur
le **canal `1` (`0x006297CC`)** du Xorshift128 — voir [06](06-rng.md).)

Six des huit constantes de cette fonction sont présentes dans le code
décompressé. Le pool littéral à `0x388804` les aligne :

| Offset | Valeur | Rôle publié |
|---|---|---|
| `0x388804` | `0xABCB4EE6` | recrutement garanti |
| `0x38880C` | `0xD854C36D` | nourriture préférée, ×1.5 |
| `0x388810` | `0x0EEE0DA5` | nourriture détestée, ×0.4 |
| `0x388814` | `0xFB93BD3A` | clé d'effet de `chara_ability` (CONFIG 55, champ 3) |
| `0x388818` | `0x8C948DAC` | clé d'effet de `chara_ability` (CONFIG 56, champ 3) |
| `0x38881C` | `0x1DD878BF` | premier exemplaire |
| `0x388820` | `0xFFE7D897` | constante `4` |

Les deux hashes qui restaient inconnus sont **des clés de `chara_ability`**, pas
des remplaçants : chacun est le champ 3 d'une entrée de
`CHARA_ABILITY_CONFIG_INFO` (117 × 28 depuis `0x1C`, entrées 55 et 56) et le
champ 0 de l'entrée correspondante de `CHARA_ABILITY_EFFECT_INFO` (95 × 36
depuis `0xCFC`) — le lien configuration → effet se fait par hash. Détail et
balayage complet de l'archive dans [99](99-impasses.md).

Les deux hashes de la littérature restent absents : `0xB69495A4` (antipathie) et
`0x8B049510` (cloche) n'existent **nulle part** dans cette version européenne.

## Vérifier soi-même

```bash
python tools/friend_rate.py chara_param_0.01.cfg.bin
YKW_DATA=/chemin/vers/fichiers_extraits python -m unittest discover -s tests -v
```

Le lecteur refuse un fichier dont les dénominateurs ne sont pas
`0, 8, 16, 32, 64, 128, 256, 512, 1024` : un fichier d'une autre révision est
signalé au lieu d'être lu de travers.

## Écarts avec les sources publiées

Trois lignes diffèrent de la table de Mt. Wildwood : la classe 4
(`400, 500` et non `300, 450`), la classe 5 (`300, 400, 500` et non
`250, 350, 450`) et la classe 8 (`100` et non `150` au deuxième rang de
nourriture). Dans les trois cas, c'est le fichier qui fait foi — et c'est
précisément l'intérêt d'avoir la table locale plutôt qu'une capture de wiki.


## Validation externe des taux

Le wiki Mt. Wildwood publie, pour chaque Yo-kai, quatre taux de recrutement.
Pour Woko :

| Situation | Taux publie | Notre lecture |
|---|---|---|
| base | **12,5 %** | 1/8, denominateur 8 de la classe 1 |
| nourriture 4 etoiles | **50 %** | 12,5 x 4 |
| popularite seule | **22,5 %** | 12,5 + 10 points |
| nourriture + popularite | **60 %** | 50 + 10 points |

Pagno est donne a **1,6 %**, soit 1/64 : un cran plus bas dans la meme echelle
des denominateurs, ce qui correspond a sa classe.

La base confirme donc exactement le denominateur mesure dans `func_6`, et les
trois autres colonnes donnent les multiplicateurs que la table ne contenait pas :
nourriture 4 etoiles x4, popularite x1,8, et leur combinaison additive avec
recouvrement.

Ces taux sont une source externe, verifiee en jeu par l'auteur du site ; ils ne
remplacent pas nos mesures, ils les recoupent.


### Le bonus de popularite est plat, pas multiplicatif

La popularite vient de la competence **Sympathie** de Pitou. Le wiki donne le
bareme complet, et il est additif :

| Denominateur | Bonus |
|---|---|
| 1/8 | **+10 %** |
| 1/16 | +5 % |
| 1/32 et 1/64 | +4 % |
| 1/128 | +3 % |
| 1/256 | +2 % |
| 1/512 et 1/1024 | +1 % |

Trois regles qui vont avec : **un seul porteur compte** (pas de cumul), le
Yo-kai doit etre sur la roue et non mis KO, et **la nourriture ne multiplie pas
ce bonus** — elle s'applique de son cote.

C'est ce qui explique les 22,5 % et 60 % releves plus haut : 12,5 + 10, puis
50 + 10. Un multiplicateur aurait donne 62,5 %, le jeu donne 60.

Et cela donne la liste complete des denominateurs du jeu : **8, 16, 32, 64, 128,
256, 512, 1024** — huit crans, ce qui correspond aux huit echelles relevees sur
les enregistrements de `chara_param`.
