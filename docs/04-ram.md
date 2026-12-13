# 04 — Mémoire vive : carnet d'adresses

**Statut : ✅** — pointeurs racines fixes en `.data`/`.bss` (`0x005C7xxx`) prouvés
par décompilation (`FUN_0033a3b4`, `FUN_00288a68`, `FUN_00291164`, `FUN_002acc18`),
adresses de tas confirmées par écriture/watchpoint, et disposition de
l'inventaire en RAM résolue. *(Les champs transitoires de combat dans la zone
`0x0874xxxx` restent hors périmètre ici.)*

## Où chercher

La FCRAM commence à **`0x08000000`**. Un dump de 8 Mo est sûr ; la mémoire
mappée s'arrête vers `0x08BD0000`, un dump trop long échoue.

> **Les adresses du tas (`0x08xxxxxx`) changent à chaque redémarrage.** En
> revanche, les **pointeurs racines (`0x005C7xxx`)** vivent dans le segment
> statique `.data`/`.bss` du binaire : leur adresse est fixe entre sessions.
> Suivre `*(*adresse + 0x10)` donne l'objet vivant en FCRAM sans refaire de diff.

## Pointeurs racines fixes (`.data`/`.bss`, `0x005C7xxx`)

### Gestionnaires de sauvegarde (dispatcheur `FUN_0033a3b4`, section `0xF3`)

Tous suivent la même indirection : `mgr = *(*adresse + 0x10)`.

| Adresse fixe | Section save | Rôle | Preuve |
|---|---|---|---|
| `0x005C7A18` | `0x07` | Yo-kai possédés | `FUN_0033a3b4` (`case 0x07`, pool `0x0033A784`) |
| `0x005C7A20` | `0x08` | Conteneur équipe / argent (`0x09` argent + `0x0A` roue) | `FUN_0033a3b4` (`case 0x08`, pool `0x0033A780`) |
| `0x005C7A28` | `0x03` | Inventaire (`0x04` objets, `0x05` équipements, `0x06` objets clés) | `FUN_0033a3b4` (`case 0x03`, pool `0x0033A77C`) ; passé à `FUN_00288a68` par `FUN_0029f15c` |
| `0x005C7A30` | `0x02` | Heure, météo et compteur Terreur (Oni Time) | `FUN_0033a3b4` (`case 0x02`, pool `0x0033A778`) ; voir [13](13-meteo-et-heure.md) |
| `0x005C7A38` | `0x01` | Général, Médallium (bitfields Vu / Obtenu / `NOUV.`) | `FUN_0033a3b4` (`case 0x01`, pool `0x0033A770`) ; voir [05](05-save.md), [08](08-medallium.md) |
| `0x005C7A40` | `0xF2` | En-tête joueur (`@0x0098` horodatage reset quotidien `06:00`) | `0x00372000` (`*(0x005C7A40+0x10)+0x8C`) ; voir [15](15-quotidien-et-auberge.md) |
| `0x005C7A48` | `head.yw` | En-tête `head.yw` (`0xF8`, slot 0 `@0x261C` anti-triche RTC) | `0x0034FFD0`, `FUN_0034faf8` (`*(0x005C7A48+0x10)+0x2618`) ; voir [15](15-quotidien-et-auberge.md) |
| `0x005C7A50` | `0x0B` | Manoir des Voyageurs / StreetPass (`9 × 324 o`) | `FUN_0033a3b4` (`case 0x0B`, pool `0x0033A788`) ; voir [05](05-save.md), [15](15-quotidien-et-auberge.md) |
| `0x005C7A60` | `0x0D` | Compteurs de partie | `FUN_0033a3b4` (`case 0x0D`, pool `0x0033A790`) |
| `0x005C7A68` | `0x0C` | Progression secondaire | `FUN_0033a3b4` (`case 0x0C`, pool `0x0033A78C`) |
| `0x005C7A70` | `0x0E` | 32 états Xorshift128 (Bingo-kai) | `FUN_0033a3b4` (`case 0x0E`, pool `0x0033A794`) ; `*(*0x005C7A70 + 0x10) + 4 + idx × 16`, voir [06](06-rng.md) |
| `0x005C7A78` | `0x0F` | Historique des QR codes scannés | `FUN_0033a3b4` (`case 0x0F`, pool `0x0033A798`) ; voir [05](05-save.md) |
| `0x005C7A80` | `0x10` | Réglages, StreetPass | `FUN_0033a3b4` (`case 0x10`, pool `0x0033A79C`) |

### Tables de données et structures runtime

| Adresse fixe | Rôle | Disposition prouvée | Preuve |
|---|---|---|---|
| `0x005C7A90` | Table `chara_param_0.02.cfg.bin` en RAM | entrées de **`0x84` octets** (`Attitude` à `+0x18`, `ScoutableHash` à `+0x1C`) | `FUN_00442ac0` → `FUN_00392e98` → `FUN_003b7c80` ; lu par `FUN_0029f028` / `FUN_00486468` (voir [03](03-tables.md), [07](07-friend-rate.md)) |
| `0x005C7AB0` | Table `item_config` en RAM (`*0x005C7AB0 + 0x10`) | recherche par `item_id` (`FUN_00291164`) : sous-tables `+0x14` (pas `0x3C`, type `0x28`), `+0x38` (pas `0x3C`, types `0x0A`/`0x14`), `+0x5C` (pas `0x2C`, types `0x32`/`0x3C`), `+0x80` (pas `0x30`, type `0x1E`) | `FUN_00288a68` (pool `0x00288C68`) → `FUN_00291164` |
| `0x005C7BB8` | Table d'instances / records de combat | entrées de **`0xE4` octets** à `*(mgr + 0x14)`, compte `*(i16 *)(mgr + 0x0E)` ; recherche linéaire ou binaire par clé `u32` (`FUN_002acc18`) | `FUN_00442ac0`, `FUN_002acc18`, `FUN_002af20c` (`0x002AF240`, voir [07](07-friend-rate.md)) |

## Disposition de l'inventaire en RAM (`0x005C7A28` / `FUN_00288a68`)

`FUN_0029f15c` déréférence `mgr = *(*0x005C7A28 + 0x10)` et appelle
`FUN_00288a68(mgr, handle, qty)` pour consommer un objet :

- `handle` est empaqueté sur 16 bits : `cat = (handle & 0xFFFF) >> 12` (`0..3`),
  `slot = handle & 0xFFF`.
- `mgr` commence par **4 descripteurs de catégorie de `0x2C` octets**
  (`desc = mgr + cat * 0x2C`) :
  - `+0x08` : pointeur vers le tableau de slots de la catégorie ;
  - `+0x10` : **nombre de slots occupés** (`u32`) — décrémenté à `0x00288C3C`
    (`ldr/sub/str [r4, #0xC]` avec `r4 = desc + 4`) lorsqu'un slot tombe à 0 et
    est libéré par `FUN_00438844(desc + 0x1C)` ;
  - `+0x18` : capacité (`u16`) ;
  - `+0x1A` : pas d'un slot (`u16`) ;
  - `+0x1C` : gestionnaire de liste libre passé à `FUN_00438844`.
- Dans l'enregistrement renvoyé par la vtable du slot (`vtable + 0x14`),
  `+0x04` est l'`item_id` (`u32`) et `+0x08` est la **quantité** (`i8`). Si la
  quantité atteint 0, `FUN_00288a68` consulte `item_config` (`0x005C7AB0`) via
  `FUN_00291164` : si `*(u8 *)(cfg + 0x18) == 0x1E` (objet clé), le slot n'est
  pas libéré.

Cela clôt l'ambiguïté de la zone `0x0868D880..0x0868D8B0` : `0x0868D880` est le
champ `desc + 0x10` (nombre de slots occupés d'une catégorie), et ses voisins
`0x0868D890` / `0x0868D8A0` (à `+0x10` / `+0x20` de ce champ, donc à l'intérieur
des descripteurs de catégorie de pas `0x2C`) ne sont **pas** des quantités
d'objets.

## Adresses du tas (session de référence)

| Adresse | Contenu | Preuve |
|---|---|---|
| `0x0868D118` | **argent**, en centimes | 63 → 179 après un combat ; écriture de 9999 → « 99,99 € » affiché (porté par `0x005C7A20`) |
| `0x0868D8B0` | **quantité d'un objet** (Riz à la prune) | 5 achetés → 4 → 3 sur deux usages concordants (`*(i8 *)(record + 8)` dans `FUN_00288a68`) |
| `0x0868D880` | **compteur de slots occupés** d'une catégorie (`desc + 0x10`) — pas la quantité | valait 1 inventaire vide ; décrémenté par `0x00288C3C` (`FUN_00288a68`) à la libération d'un slot |
| `0x0868D890`, `0x0868D8A0` | champs internes des descripteurs de catégorie (`pas 0x2C`) | réfuté comme quantités d'objets par la structure de `FUN_00288a68` |
| `0x0853xxxx` | tables de paramètres / instances en RAM (`0x005C7A90` et `0x005C7BB8`) | clés Yo-kai et accès `0x002AF240` sur `0x0853E860` (voir [07](07-friend-rate.md)) |
| `0x0874xxxx` | zone transitoire de combat | diff avant/après combat (état de combat dynamique ; instances statiques via `0x005C7BB8`) |

## Adresses de code

| Adresse | Rôle | Preuve |
|---|---|---|
| `0x00288A68` | `FUN_00288a68` — consommation d'un objet (vtable `blx` à `0x00288AFC`, décrément quantité, libération de slot) | point d'arrêt atteint à `0x00288B00` ; décompilation Ghidra + désassemblage Rizin ; appelé par `FUN_0029f15c` (`0x005C7A28`) |
| `0x00288C3C` | décrément du nombre de slots occupés (`ldr/sub/str [r4,#0xC]` = `desc + 0x10`) | observé au watchpoint sur `0x0868D880` ; confirmé dans `FUN_00288a68` juste après `bl 0x438844` |
| `0x00291164` | `FUN_00291164` — recherche d'un objet dans `item_config` (`0x005C7AB0`) par `item_id` | appelé par `FUN_00288a68` ; décompilation Ghidra |
| `0x002ACC18` | `FUN_002acc18` — recherche d'une entrée de `0xE4` octets dans `0x005C7BB8` | décompilation Ghidra ; référencé par `FUN_002af20c` (`0x002AF240`) |
| `0x0033A3B4` | `FUN_0033a3b4` — dispatcheur de chargement des sections `0x01..0x10` de la sauvegarde (`0xF3`) | décompilation Ghidra ; table de pointeurs `0x005C7A18..0x005C7A80` à `0x0033A770..0x0033A79C` |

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
