# 04 — Mémoire vive : carnet d'adresses

**Statut : 🟡** — quelques adresses sont prouvées par écriture et observation ;
les structures de combat ne sont que localisées.

## Où chercher

La FCRAM commence à **`0x08000000`**. Un dump de 8 Mo est sûr ; la mémoire
mappée s'arrête vers `0x08BD0000`, un dump trop long échoue.

> **Les adresses de cette page changent à chaque redémarrage** (allocation du
> tas). Elles sont valables pour une session donnée : re-localiser avant usage.
> Le carnet donne la *méthode* autant que l'adresse.

## Adresses prouvées

| Adresse | Contenu | Preuve |
|---|---|---|
| `0x0868D118` | **argent**, en centimes | 63 → 179 après un combat ; écriture de 9999 → « 99,99 € » affiché |
| `0x0868D8B0` | **quantité d'un objet** (Riz à la prune) | 5 achetés → 4 → 3 sur deux usages concordants |
| `0x0868D880` | compteur voisin — **ce n'est pas** la quantité | valait 1 alors que l'inventaire était vide |
| `0x0868D890`, `0x0868D8A0` | autres compteurs d'objets | voisinage du précédent **[à confirmer]** |
| `0x0853xxxx` | copie de la table des paramètres en RAM | clés Yo-kai retrouvées |
| `0x0874xxxx` | structures de combat | diff avant/après combat |

## Adresses de code

| Adresse | Rôle | Preuve |
|---|---|---|
| `0x288B00` | méthode appelée à la consommation d'un objet | point d'arrêt atteint ; dispatch par vtable (`blx`) depuis `0x288AFC` |
| `0x288C3C` | décrément d'un compteur (`ldr/sub/str [r4,#0xC]`) | observé au watchpoint sur `0x0868D880` — concerne **ce** compteur, pas la quantité |

## Écrire une valeur

```bash
arm-none-eabi-gdb -q -batch \
  -ex "set confirm off" -ex "target remote 127.0.0.1:4003" \
  -ex "set {unsigned int}0x0868D118 = 9999" \
  -ex "detach"
```

Écriture en RAM seulement : sauvegarder en jeu rend le changement définitif,
redémarrer sans sauvegarder l'annule.

## Méthode : le diff à une seule action

1. Sauvegarder l'état, faire **une** action, comparer les deux dumps.
2. Chercher une valeur qui passe de `5` à `4` — **pas** « qui baisse de 1 » :
   les booléens `1 → 0` polluent le résultat.
3. Confirmer en écrivant une valeur impossible (99, 999), vérifier à l'écran,
   puis restaurer.

**Ne pas différencier un combat entier** : 82 entiers et 24 flottants changent
sur une fin de combat. Si diff il y a, deux snapshots rapprochés dans le même
combat.

## Watchpoints

Le stub GDB d'Azahar accepte `watch` (écriture) et **refuse `rwatch`** (lecture).

```bash
-ex "watch *(unsigned int*)0x0868D8B0" \
-ex "continue" \
-ex "info registers pc lr"
```

Après le hit, rester minimal : `pc`, `lr`, puis `detach` immédiatement. Lire une
large zone de pile (`x/32xw $sp`) semble précipiter la déconnexion.

## Pièges de session

- **Une seule connexion GDB à la fois.** Lancer une seconde session pendant
  qu'un watchpoint attend casse la session et renvoie des lectures vides.
- La connexion peut lâcher au moment du hit (`Remote communication error`) ;
  prévoir un script court qui n'exige qu'une seule lecture.
