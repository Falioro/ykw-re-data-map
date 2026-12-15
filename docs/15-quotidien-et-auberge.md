# 15 — Combats quotidiens, horloge RTC et Auberge des voyageurs

**Statut : ✅** — mécanisme de réinitialisation quotidienne à `06:00`
(`FUN_0029e3e4`, `0x00372000`, `game1.yw @0x0098`), contrôle anti-triche RTC
(`FUN_0034faf8`, `head.yw @0x261C`, `ev50_0080.xq`), pièces de jeu
(`FUN_0011c224`), Yo-kai recherchés (`FUN_00376088`), structure interne des 9
chambres de la section `0x0B` (`0x77B0..0x831B`) et tirage à `10 %` de Pandanoko
(`FUN_00372cf4`, `FUN_00401f68`) prouvés sur fichiers et dans `.code`.

## Combats quotidiens et réinitialisation à `06:00`

### 1. Frontière quotidienne `06:00 AM` (`FUN_0029e3e4` & `0x00372000`)

Appelé à `0x0042E700`, `0x00372000` lit l'horodatage sauvegardé dans
l'en-tête joueur `0xF2` (`*(0x005C7A40 + 0x10) + 0x8C`, soit **`game1.yw @0x0098`** :
`u16 year, u8 month, u8 day, u8 hour`) :

- Calcule la dernière frontière `06:00` (`+6h` si `heure ≥ 6`, `-18h` si `heure < 6`).
- Si `saved < boundary` : met à jour `game1.yw @0x0098` via `FUN_00339df0` et
  retourne `1`, déclenchant **`common_trigger` `0x2B`** (`RunCmdRpd_Common66`).
- Si l'horloge a été reculée (`saved > cur_time`) : met à jour silencieusement
  `@0x0098` et retourne `0`.

### 2. Flags réinitialisés par `RunCmdRpd_Common66` (`seq/sys/common_trigger_0.01.xq[161..177]`)

- **Block 6 idx `16` (`0xA45A65EC`) `= 0` :** compteur quotidien du Bingo-kai
  (`< 3` vérifié par `CheckGachaView` dans `prog_common_001e.xq[6138..6141]`,
  incrémenté par `GachaCountUpdata[6132..6137]` sous condition `cmd_15591()` =
  `0x003CEEF4`).
- **15 flags Block 0 remis à `0` (`cmd_14000`) + `cmd_13920()` :**

| Hash Block 0 | Script / événement concerné |
|---|---|
| `0x328E7666` | `t102g00.xq` (`RunCmd_Map26..28` → `ev51_0300` / `ev50_0210` / `ev51_btl0010`) |
| `0xB014508D` | `t100d00.xq` (`edy_y712_01`) |
| `0x7E1ED58F` | `t103d36.xq` (`edy_y053_01`) |
| `0x0BD34378` | `t103i53.xq` (`edy_y323_01`) |
| `0x522B60ED` | `t102g00.xq` (`edy_y338_01`) |
| `0x02C765D9` | `t104g00.xq` (`edy_y337_01`) |
| `0x6732307B` | `t101i53.xq` (`edy_y339_01`) |
| `0x883F4037` | `t103g00.xq` (`edy_y340_01`) |
| `0xAA9F87CE` | `t106d32.xq` (`edy_y336_01`) |
| `0x7F140761` | `t106d45.xq` (`edy_y413_01`) |
| `0xF6206CB3`, `0x96B0D4F1`, `0x44F6BBD6`, `0x923DA843`, `0x9772BEC6` | `t104g00`, `t102g00`, `t103g00`, `t106d11`, `t102i21` |

### 3. Contrôle anti-triche RTC (`FUN_0034faf8`, `head.yw @0x261C`)

Appelé à `0x004358EC`, `FUN_0034faf8` lit le slot `0` de `head.yw`
(`*(0x005C7A48 + 0x10) + 0x2618`, soit **`head.yw @0x261C`**, écrit par
`0x0034FF30..0x0034FF58`) :

- `+0x60` (`head.yw @0x267C`, `u64`) : identifiant console comparé à `FUN_002aedec()` ;
- `+0x68` (`head.yw @0x2684`, `s64`) : secondes RTC de référence ;
- `+0x80` (`head.yw @0x269C`, `7 B`) : timestamp calendaire.

Si l'ID console concorde et que **`|FUN_002a8d5c() - *(s64 *)(slot + 0x68)| >= 3600`**
(`+0xE10` à `0x0034FB8C`, `-0xE10` à `0x0034FB98`), `FUN_0034faf8` retourne `1`
et `0x00435910` déclenche `common_trigger` `0x65` (`RunCmd_Common65[158..160]` →
`t100b52` + `ev50_0080.xq`, avertissement de Gargaros), puis **retourne
immédiatement à `0x00435934` en sautant `bl 0x003776B0`** (`0x00435944`).
`FUN_003776b0` lit `[0x005C7A40]` (`secF2`, l'horodatage quotidien) et exécute
la réinitialisation journalière : c'est ce court-circuit (et non un flag écrit
par `ev50_0080.xq`) qui empêche les événements quotidiens / Bingo-kai de se
réinitialiser après un changement d'horloge.

### 4. Pièces de jeu et Yo-kai recherchés

- **Pièces de jeu (`FUN_0011c224`) :** `pas / 100`, plafonné à **`10/jour`**
  (`0x0011C2F0`) et **`300`** au total (`0x0011C2D4`).
- **Yo-kai recherchés (`FUN_00376088`) :** époque `2016/05/02`
  (`0x00376120..0x00376130`), cycle de **`7` jours** (`0x0037614C`,
  `* 0x92492493`), suivi en Block 6.

## Auberge des voyageurs (Wayfarer Manor, section `0x0B`)

Dans `game1.yw` déchiffré, la section `0x0B` s'ouvre à `0x77A8..0x77AF`
(`0xFFFE`, `0x084B`, `0x0B`, `size = 0x0B6C = 2 924` octets), porte ses données
en **`0x77B0..0x831B`** et se ferme à `0x831C..0x831F`. En RAM, `FUN_003b8298`
(`0x005C7A50`) alloue `0xB74` octets (`4` o vtable `0x005B46BC` + `9 × 0x144` o +
`8` o fin + `u16` à `+0xB70` initialisé à `0xFFFF`).

### 1. Découpage d'une chambre (`324` octets = `0x144`)

Prouvé par `FUN_0037bd64`, `FUN_003a4464` et `FUN_00393e50` :

| Plage | Taille | Contenu | Preuve |
|---|---|---|---|
| `+0x00..+0x23` | `36` o | `+0x00 u16` ID/statut, `+0x02 u16` drapeaux (bit 6 = `0x40` posé à `0x003C0CD4`, bit 7 = `0x80` déjà parlé/combattu à `0x003C0BB0`), `+0x04..+0x23` (`32` o) **chaîne unique du nom du visiteur** (copiée sur `0x20` o et passée à `FUN_002af2b0(buf, 0x20, 1)` à `0x003C0A60..0x003C0AA0`) | `FUN_0037bd64`, `FUN_003c0980` |
| `+0x24..+0x83` | `96` o (`0x60`) | Slot Yo-kai 0 (`77` o `+0x00..+0x4C` de stats/données + `ParamHash` à `+0x30`, soit `+0x54`) | `FUN_003a4464`, `FUN_00401f68` |
| `+0x84..+0xE3` | `96` o (`0x60`) | Slot Yo-kai 1 (`ParamHash` à `+0x30`, soit **`+0xB4`** = Yo-kai leader affiché dans la chambre par `FUN_003bc74c` à `0x003BC8D4`) | `FUN_003bc74c`, `FUN_00401f68` |
| `+0xE4..+0x143` | `96` o (`0x60`) | Slot Yo-kai 2 (`ParamHash` à `+0x30`, soit `+0x114`) | `FUN_00401f68` |

### 2. Traitement StreetPass, chambre VIP et Pandanoko (`FUN_00372cf4`, `FUN_00401f68`)

Lorsque `FUN_002aec94(head, 0xF, 0) != 0`, `FUN_00372cf4` :

1. Active Block 0 `0x3CDB0D89` (`1095`) `= 1`, réinitialise `0x251DF837` (`1107`)
   `= 0` et `0x3E33D45E` (`1108`) `= 0`.
2. Tire **`FUN_00318a38(1.0f) <= 0.1f`** (`0x3DCCCCCD` à `0x00372DEC`, soit
   **`10 %`**) : en cas de succès, active `0x3E33D45E = 1`, débloquant la
   chambre VIP **`t103i69`** (`sasurai.npcbin` @ `0x20C1257C`) et **Pandanoko**
   (`0x44F7F678` dans `t103i69_npc_set_0.02`).
3. Met les flags Block 7 `0x3D12F75F` (`93`) et `0x3EFD209C` (`94`) à `1`
   (`0x002CBA20`, également appelés par `FUN_00393e50` à `0x00394128..0x0039414C`),
   remplit les 9 chambres (`FUN_00393e50` / `FUN_0039422c`), incrémente le
   compteur StreetPass (`0xF2 + 0x52`, max `9999 = 0x270F` à `0x00372EF4`), et
   met à jour `0x5CAB924C` (Block 6 `14`).
4. **En combat (`FUN_00401f68`, `0x00402140..0x004022A4`) :** si le bit `0x8000`
   de `*(param_1 + 0x325C)` est actif, remappe l'index ennemi (`6→1, 7→0`),
   copie les `77` octets (`+0x00..+0x4C`) du slot `0x60` vers `param_2 + 0x144..+0x190`,
   et force `param_2 + 0x164 = 0` — autorisant le recrutement classique, y compris
   pour Pandanoko.
