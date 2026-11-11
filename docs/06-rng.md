# 06 — Aléa : le LCG du jeu

**Statut : ✅ pour le générateur ; ❌ pour le tirage de recrutement.**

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
| `0x0047FC30` | jamais déclenché en combat **[à confirmer]** |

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
