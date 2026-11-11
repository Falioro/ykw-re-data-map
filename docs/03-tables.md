# 03 — Les tables de données

**Statut : 🟡** — comptes, tailles et invariants sont prouvés ; la signification
de certains champs ne l'est pas.

Les trois fichiers ci-dessous suivent le [format CfgBin](02-cfgbin.md). Les
chiffres sont ceux de la version **européenne** et sont revérifiés par
`tools/validate.py`.

---

## `capsule_config.cfg.bin` — machine à capsules

`data/res/capsule/capsule_config.cfg.bin` · 24 032 octets

- nombre annoncé à `+0x00` : **681** → nœuds au total, **pas** des capsules ;
- premier arbre `CAPSULE_ITEM_INFO`, hash **`0x8E7C5F77`**, compte à `0x18` :
  **359 entrées** de **52 octets**, à partir de `0x1C`.

```
+0x00  u32  hash d'arbre        0x8E7C5F77
+0x04  u32  flags               0x1555550B
+0x08  u32  RewardID
+0x0C  u32  IsItem              0 = Yo-kai, 1 = objet
+0x10  u32  ParamID \ ItemID
+0x14  u32  CapsuleBefriendID
+0x18  u32  1                   (constante)
+0x1C  u32  0                   (constante)
+0x20  u32  ColorPercentageA
+0x24  u32  ColorPercentageB
+0x28  u32  ColorPercentageC
+0x2C  u32  ColorPercentageD
+0x30  u32  ColorPercentageE
```

Première entrée : `RewardID 0x85BCF84D`, `IsItem 0`, `ParamID 0xAD283FB7`,
`CapsuleBefriendID 0x61925B18`, A..E = `0, 0, 100, 0, 0`.

**Invariant** : `A + B + C + D + E == 100`, vérifié sur **359/359**.
C'est le test le plus rapide pour savoir si un parseur est aligné.

Après le marqueur `0xFFFFFF00` de fin d'arbre (`0x4908`) vient
`CAPSULE_RATE_DATA` : entrées autour de `0x493C`, hash `0x6DE7D080`, 5 entrées
**[à confirmer]**.

---

## `chara_param_*.cfg.bin` — paramètres des Yo-kai

`data/res/character/chara_param_0.01.cfg.bin` · 105 488 octets (non compressé)
`data/res/character/chara_param_0.02.cfg.bin` · 107 968 octets

**Le jeu lit la version `0.02`** ; les deux fichiers existent, patcher les deux
en cas de doute.

- nombre annoncé à `+0x00` : **700** → nœuds de **tous** les arbres du fichier ;
- premier arbre `CHARA_PARAM_INFO`, hash **`0x4BC0A14A`**, compte à `0x18` :
  **394 entrées** de **220 octets**, à partir de `0x1C` (fin `0x152B4`) ;
- arbre suivant : `BOSS_CHARA_INFO` (nom lu dans la table des noms, à `0x19A00`).

```
+0x00  0x14 octets   descripteur de champs (masque de types, 0x5555…)
+0x14  u32          $keyParamID        (clé publiée par yo-docs)
+0x18  u32          hash secondaire
+0x1C  u32          tribu (1 = Vaillant … 8 = Insaisissable)
+0x20  u32          PV      (base)
+0x24  u32          Force
+0x28  u32          Esprit
+0x2C  u32          Défense
+0x30  u32          Vitesse
+0x34  u32          palier de taux d'amitié (0 = non recrutable, 1–8)
+0x38 … 0xDC        suites (courbes, compétence) [à confirmer]
```

Exemples vérifiés :

| Yo-kai | n° | tribu | palier | stats |
|---|---|---|---|---|
| Woko | 0 | 1 — Vaillant | 1 | 30, 25, 19, 18, 26 |
| Jibanyan | 90 | 4 — Mignon | 1 | 30, 19, 21, 23, 35 |
| Komasan | 103 | 4 — Mignon | 2 | 25, 22, 30, 23, 27 |
| Corniot | 121 | 7 — Sinistre | 5 | 24, 25, 23, 20, 25 |

### `+0x1C` est la tribu, pas une classe de rareté

Huit tribus, numérotées `1` à `8` : Vaillant, Mystérieux, Costaud, Mignon,
Bienveillant, Sombre, Sinistre, Insaisissable. Vérifié contre la liste du
Médallium : Jibanyan et Komasan sont Mignons (`4`), Corniot est Sinistre (`7`).

### `+0x34` est le palier de taux d'amitié

`0` = **non recrutable**, `1`–`8` = les huit classes du jeu (`1/8` à `1/1024`).
Distribution sur les 394 entrées :

| Valeur | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Entrées | 97 | 109 | 83 | 18 | 23 | 42 | 14 | 7 | 1 |

Les 97 entrées à `0` sont **toutes** des boss (Médallium 224–245 : Hydreux,
Crocho, Porcinator, Carpitaine, Styx VI…), et le seul `8` est Papilmitation.
C'est cette sentinelle qui valide le champ : une classe de rareté ne se viderait
pas exactement sur la liste des boss.

### Nom français d'un `ParamID`

`index = ParamID + 2407` dans `data/res/text/chara_text_fr.cfg.bin`. Vérifié :
`0 → Woko`, `1 → Pagno`, `90 → Jibanyan`, `121 → Corniot`, tous conformes au
Médallium.

> **Piège** : le numéro de Médallium **n'est pas** le `ParamID`, et l'écart n'est
> pas constant — Jibanyan 93 → 90, Komasan 99 → 103, Corniot 169 → 121. Ne
> jamais utiliser un numéro de Médallium comme index dans `chara_param`.

> **Piège** : le tableau ci-dessus commence à la clé (`+0x14`), pas au début de
> l'entrée. L'entrée *n* est à `0x1C + n*220` ; sa clé est à `+0x14`.
> L'ancienne formule `0x30 + n*220` tombe juste par coïncidence
> (`0x30 = 0x1C + 0x14`) mais décale tout le reste de 20 octets.

> **Piège 2** : les stats **affichées** dans le jeu ne sont pas ces valeurs :
> elles sont recalculées à partir du niveau et de la personnalité. À Niv. 2,
> Cigalopin affiche FOR 6 / ESP 3 / DÉF 3 / VIT 7 pour la table ci-dessus.

Les clés sont listées sur
[YW1 Param IDs](https://ykw-modding.github.io/yo-docs/modding-resources/param-ids/yw1-param-ids.html).

---

## `enc_chr_act_prm.cfg.bin` — paramètres d'action des rencontres

`data/res/battle/enc_chr_act_prm.cfg.bin` · 4 896 octets

- nombre annoncé à `+0x00` : **238** nœuds ;
- arbre, hash **`0x83FB3FA8`**, compte à `0x18` : **236 entrées** de **20 octets**.

```
+0x00  u32    hash d'entrée     0x83FB3FA8
+0x04  u32    flags             0xFFFF2903
+0x08  u32    clé               (236 clés distinctes)
+0x0C  f32    champ A
+0x10  f32    champ B
```

**Relation mesurée** : `B = 3·A + 0,3` sur **233 / 236** entrées.

| A | B |
|---|---|
| 0,3 | 1,2 |
| 0,4 | 1,5 |
| 0,5 | 1,8 |
| 0,6 | 2,1 |
| 0,7 | 2,4 |

Trois exceptions à `(A, B) = (0,5 ; 4,0)` — donc **deux champs corrélés, pas un
seul** : la relation est une régularité de données, pas une contrainte de format.

Distribution de A : 0,3 ×48 · 0,4 ×50 · 0,5 ×64 · 0,6 ×50 · 0,7 ×24.

**Signification : inconnue.** L'hypothèse « taux de recrutement » est à écarter :
un taux de recrutement varie finement par espèce, ces valeurs sont trop
grossières (six paliers) et la relation B ≈ 3A + 0,3 n'a pas de sens pour un
taux. Restent des multiplicateurs (PV, vitesse, portée d'aggro, échelle).
**[à confirmer]** — piste : corréler les 236 clés avec les `$keyParamID` de
`chara_param` pour nommer les entrées, puis modifier A en RAM et observer.
