# 09 — Le sceau légendaire (`legend_config`)

> **État : 🟡** — la table et les cinq sceaux sont décodés et vérifiés à l'écran ;
> la sémantique des drapeaux par entrée reste `[à confirmer]`.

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

## Ce qui reste ouvert

**La sémantique des drapeaux `0/1`.** Leur répartition ne ressemble pas à un
simple « requis / facultatif » :

| Sceau | Drapeaux à 1 |
|---|---|
| 0 | les 8 |
| 1 | 2 (Komaous, Komajiro) |
| 2 | 3 (Corniot, Délujien, Misterbide) |
| 3 | 4 (Granpapéti, Nimpégase, Castelius Max, Hyprapillon) |
| 4 | aucun |

Deux hypothèses tiennent pour l'instant :

- **H1 — « cette exigence est réellement vérifiée »** : le sceau 0 demanderait
  les huit, le sceau 1 seulement les deux Komason, et le sceau 4 serait débloqué
  autrement. Cohérent avec le fait que le sceau 0 est celui que le joueur voit
  en premier, avec ses huit cases pleines.
- **H2 — « variante à exiger »** : le drapeau distinguerait, dans une paire
  d'évolutions, laquelle est demandée.

**Test qui tranche** : patcher `legend_config` pour mettre les huit drapeaux du
sceau 0 à `0`, puis regarder l'écran du sceau. Si les huit cases se vident ou
refusent la validation, H1 est bonne ; si rien ne change, les drapeaux ne sont
pas des exigences.
