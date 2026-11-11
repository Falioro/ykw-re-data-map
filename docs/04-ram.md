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

Le stub d'Azahar accepte `watch` (écriture), **`rwatch`** (lecture) et `awatch`
(les deux) : `AddBreakpoint()` mappe les types 2, 3 et 4 de GDB. La précision
dépend du backend — sans JIT désactivé, le stub avertit
(`HasSingleInstructionBreakAccuracy`).

```bash
-ex "watch *(unsigned int*)0x0868D8B0" \
-ex "continue" \
-ex "info registers pc lr"
```

Après le hit, rester minimal : `pc`, `lr`, puis `continue&` et `quit`. Lire une
large zone de pile (`x/32xw $sp`) précipite la déconnexion.

## Pièges de session

- **Une seule connexion GDB à la fois.** Lancer une seconde session pendant
  qu'un watchpoint attend casse la session et renvoie des lectures vides.
- La connexion peut lâcher au moment du hit (`Remote communication error`) ;
  prévoir un script court qui n'exige qu'une seule lecture.

## Session live

Lancer l'émulateur avec le stub actif :

```
azahar.exe -g 24689 "jeu.3ds"
```

- `-g` ne fait que **choisir le port** (défaut `24689`). Le stub doit être
  activé — case *Debugging → Enable GDB stub*, ou `use_gdbstub=true` dans
  `qt-config.ini`. Sans ça aucun port n'écoute et le débogueur expire.
- **Ne pas sonder le port** avec un client TCP jetable avant de connecter : le
  stub n'accepte qu'un client, et un aller-retour sans protocole le laisse dans
  un état où la connexion suivante expire.

Lecture d'adresses, avec la garantie de rendre la main :

```bash
python tools/live_session.py --rom jeu.3ds --read 0x00100050 --read 0x004c1000
```

L'outil lit l'exheader pour connaître les segments mappés et **refuse une
adresse hors segment** — par exemple `0x08000000` avant que le tas linéaire
n'existe. Les lectures partent ensuite en `-ex` et non en fichier `-x` : une
lecture qui échoue n'interrompt pas la séquence, donc `continue&` et `quit`
passent toujours. C'est exactement l'erreur qui a laissé une cible arrêtée et
fait tomber l'émulateur lors de la session du 11/11.
