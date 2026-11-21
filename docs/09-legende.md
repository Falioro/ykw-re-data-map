# 09 — Le sceau légendaire (`legend_config`)

> **État : ✅** — la table, les cinq sceaux et la sémantique des drapeaux sont
> décodés et vérifiés à l'écran.

## Le fichier

`data/res/legend/legend_config.cfg.bin` — **624 octets**, T2b ordinaire (pied
`0x62327401` à `0x260`), un seul arbre :

| | |
|---|---|
| Racine | tag `0xEA858825`, 1 champ, à `0x10` |
| Arbre | **`LEGEND_DATA_CONFIG`**, tag `0x66C81CEA`, **5 entrées** de 19 champs |
| Entrées | `0x1C`, pas de **88 octets** (`4 + 8 + 19×4`), fin `0x1D4`, marqueur `0xFFFFFF00` à `0x1D8` |

## Disposition d'une entrée

```
[ hash du sceau ][ hash du légendaire ] (hash d'espèce, drapeau) × 8  [ 8 ]
      champ 0          champ 1            champs 2..17                champ 18
```

- **champ 18 = 8** : le nombre d'exigences (constant sur les cinq sceaux).
- Les **hashs d'espèce ne sont pas des `ParamHash`** (`chara_param` `+0x18`) mais
  les valeurs du **champ 0 (`+0x14`)** — le seul champ de `chara_param` qui
  restait anonyme. C'est sa première identification : il sert d'identifiant
  d'espèce aux systèmes qui ne passent pas par la table de personnages.
- Le **champ 1** est un `+0x14` lui aussi, et pointe une espèce du bloc
  « boss/légendaire » (numéros 214 à 218).

## Les cinq sceaux

| Sceau | Légendaire reçu | Exigences (hash `+0x14` → n° Médallium) |
|---|---|---|
| 0 | **Shogunyan** (214) | Sumochi 7, Toutouïe 37, Castelius III 76, Jibanyan 93, Jojojoyeux 125, Égaroni 136, Lulugubre 179, Dracounet 198 |
| 1 | **Komashura** (215) | Komaous 100, Feulion 12, Kyubi 55, Lama Laya 68, Etna Magma 69, Donjouant 41, Vibrilion 13, Komajiro 101 |
| 2 | **Cabotin** (216) | Corniot 169, Méphito 181, Délujien 173, Jouvencia 185, Insomnelle 187, Volatriste 168, Misterbide 182, Umilie 178 |
| 3 | **Camaïeul** (217) | Granpapéti 116, Nénunoko 190, Nimpégase 155, Castelius Max 79, Hyprapillon 123, Anghihihille 192, Timidémon 157, Misterre 82 |
| 4 | **Gorgouille** (218) | Scarnage 25, Barakabo 56, Oronyan 81, Damona 110, Tata Câlin 135, Éterna 186, Dente 159, Octorgombre 213 |

Le sceau 0 est **vérifié à l'écran** : ses huit noms sont exactement ceux que la
console affiche, un par tribu (Vaillant → Insaisissable), avec le badge `RARE`
sur certains d'entre eux.

## Remonter d'un hash à un nom

Trois jointures, toutes mesurées :

1. `legend_config` → **`chara_param` champ 0 (`+0x14`)** → la ligne, donc le
   numéro de Médallium (`+0xD8`) ;
2. la même ligne → **`chara_param` `+0x18`** (`ParamHash`) → l'entrée
   **`CHARA_BASE_YOKAI_INFO`** de `chara_base_0.04j` ;
3. cette entrée → son **champ 4** = hash de nom → la **table des noms** de
   `chara_text_<lang>.cfg.bin` : arbre de **527 entrées de 68 octets** à
   `0x1728`, champ 0 = hash, champ 5 = offset du texte, **relatif à `0xA330`**.

Les noms ne sont pas dans l'arbre des biographies (245 entrées à `0x1C`) : ce
sont deux arbres différents du même fichier, et une bio peut contenir un nom sans
que ce soit une entrée de la table.

## Côté code

- Le chargeur est **`FUN_003a8d7c`** : il compare un identifiant de ressource à
  **`0x8d4`** et, s'il correspond, construit le chemin par
  `add r1, pc, #0x40` → `"data/res/legend/legend_config.cfg.bin"` (chaîne en
  `0x3A8DE4`, dans le segment de code), puis appelle le chargeur générique
  `FUN_002b2310` avec la table de callbacks en `0x3A8E10`.
- Aucun `movw`/`movt` ni pointeur en `.data` ne vise les tags `0xEA858825` /
  `0x66C81CEA` : le parseur CfgBin est générique et retrouve l'arbre autrement.
  Le consommateur des drapeaux n'est donc pas atteint par simple référence de
  chaîne — c'est la limite de cette passe.

## Confirmé en jeu : le sceau 0 donne bien le N° 214

Déblocage réel, deux sauvegardes encadrant l'opération (CRC valides de part et
d'autre) :

| Avant | Après |
|---|---|
| Médallium : **49** entrées | **50** entrées |
| N° 214 absent | **N° 214 présent** (bit 6 de l'octet `0x4F6`) |
| hash `0xBA205F4E` absent | présent à **`0x2B6C`** |

Le hash `0xBA205F4E` est exactement le `champ 1` de l'entrée 0 de
`LEGEND_DATA_CONFIG` — celle que la table désigne comme Shogunyan. Il apparaît
dans une **nouvelle entrée de la liste des Yo-kai** de la sauvegarde (index 40,
base `0x2B68`, 92 octets), avec :

| Champ de l'entrée | Valeur |
|---|---|
| `+0x00` | `(0x28, 0x2D)` — les deux numéros d'emplacement |
| `+0x04` | `0xBA205F4E` — identifiant d'espèce (`+0x14`) |
| `+0x2C`, `+0x30`, `+0x34` | attaques : `50`, `60`, `15` usages |
| `+0x3C` | PV `91` |
| `+0x54` | niveau `11` |

Et la **roue d'équipe** (`0x73DC`) reçoit le couple `(40, 45)` : le nouveau venu
est référencé par ses deux numéros d'emplacement, pas par son hash.

C'est la validation croisée de trois choses à la fois : la table des sceaux, le
format des entrées de sauvegarde, et l'identifiant `+0x14` comme clé d'espèce.

## Confirmé en jeu : les drapeaux révèlent ou masquent l'indice (`???`)

Le drapeau `0/1` par exigence commande la **visibilité sur la page du sceau**
avant obtention du Yo-kai :

- **`1`** : l'exigence est **révélée d'avance** — le nom et l'icône de tribu
  s'affichent sur le bouton violet (écran du haut) et le médaillon de tribu
  s'allume sur le sceau (écran tactile), même si le Yo-kai n'a jamais été
  rencontré ;
- **`0`** : l'exigence reste **cachée (`???`)** et son cercle reste noir sur
  l'écran tactile tant que le Yo-kai n'est pas obtenu/vu.

Répartition d'origine dans `legend_config.cfg.bin` :

| Sceau | Drapeaux à 1 |
|---|---|
| 0 | les 8 (`[1, 1, 1, 1, 1, 1, 1, 1]`) |
| 1 | 2 (`[1, 0, 0, 0, 0, 0, 0, 1]` : Komaous, Komajiro) |
| 2 | 3 (`[1, 0, 1, 0, 0, 0, 1, 0]` : Corniot, Délujien, Misterbide) |
| 3 | 5 (`[1, 0, 1, 1, 1, 0, 1, 0]` : Granpapéti, Nimpégase, Castelius Max, Hyprapillon, Timidémon) |
| 4 | aucun (`[0, 0, 0, 0, 0, 0, 0, 0]`) |

### Preuve par patch LayeredFS (21/11)

Patch posé sur `yw1_a.fa` en LayeredFS (`legend_config.cfg.bin` à
`0x20363674`), vérifié en jeu dans la même session sur `game1.yw` (Shogunyan
déjà débloqué, Komajiro et Corniot possédés) :

| Sceau | Modification | Résultat observé à l'écran |
|---|---|---|
| **0 (Shogunyan)** | 8 drapeaux `1 → 0` | Aucun changement : le sceau déjà débloqué reste complet et actif |
| **1 (Komashura)** | 8 drapeaux passés à `1` | Les 6 Yo-kai non possédés auparavant à `0` (`Feulion`, `Kyubi`, `Lama Laya`, `Etna Magma`, `Donjouant`, `Vibrilion`) affichent désormais leur nom sur les boutons violets ; `Komajiro` reste jaune |
| **2 (Cabotin)** | non modifié (`[1, 0, 1, 0, 0, 0, 1, 0]`, témoin) | `Corniot` (jaune, possédé), `Délujien` et `Misterbide` (violets, `flag=1`) affichent leur nom et leur icône ; les 5 entrées à `0` restent `???` avec des cercles noirs sur l'écran tactile |

Les deux hypothèses précédentes — **H1** (« exigence vérifiée au déblocage ») et
**H2** (« variante d'évolution à exiger ») — sont donc **réfutées** : le
drapeau pilote uniquement l'affichage en clair ou en `???` des indices du
Médallium légendaire.
