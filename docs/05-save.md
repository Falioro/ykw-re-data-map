# 05 — Sauvegarde (`game1.yw`)

**Statut : ✅ format et déchiffrement ; 🟡 carte des champs ; ❌ écriture validée
en jeu.**

## Les fichiers

| Fichier | Taille | Rôle |
|---|---|---|
| `game1.yw` | 38 624 o | sauvegarde de partie |
| `head.yw` | 10 176 o | en-tête (nom du joueur, carte courante) |
| `00000001.metadata` | 16 o | métadonnées du système de fichiers |

Sous émulateur :
`sdmc/Nintendo 3DS/<id>/<id>/title/00040000/00167800/data/00000001/`

## Format : XOR + CRC, pas d'AES

Le fichier se termine par **8 octets** :

```
0x00 .. n-8    corps chiffré
n-8  .. n-4    CRC32 du CORPS CHIFFRÉ   ← pas du clair
n-4  .. n      graine du flux
```

Le chiffrement est un **XOR** par un flux dérivé de la graine :

- un xorshift à quatre états, amorcé par la graine ;
- une table de 256 octets (identité) mélangée par 4 096 tirages ;
- pour chaque octet `i`, la clé vaut `table[(ka × (i+1)) & 0xFF]`, où `ka`
  vaut `premiers_impairs[table[i >> 8]]` et change tous les 256 octets.

C'est pourquoi le code du jeu ne contient **aucune S-box** : ce n'est pas de
l'AES, et chercher une table de substitution ne pouvait rien donner.

## Preuves

| Contrôle | Résultat |
|---|---|
| `crc32(fichier[:-8]) == u32(fichier[-8:-4])` | ✅ sur les deux fichiers |
| entropie du clair | 0,54 (`game1`) et 0,12 (`head`) — 95,8 % et 99,2 % de zéros |
| nom du joueur | « Matéo » en clair à `0x28` dans `game1`, `0x261C` dans `head` |
| identifiant de carte | `t101i02` à `0x48` |

Le CRC porte sur le chiffré : c'est lui qui valide la graine, et il rend le
déchiffrement auto-vérifiant. Un clair qui ne « ressemble à rien » signifie une
graine ou un algorithme faux, pas un format exotique.

## Usage

```bash
python tools/yw_save.py decrypt game1.yw game1.dec
python tools/yw_save.py encrypt game1.dec game1.yw --seed 0x12db84e3
```

Le chiffrement refait le CRC tout seul. **Sauvegarder le dossier avant toute
écriture**, et ne pas oublier que `head.yw` porte aussi le nom et la carte : une
modification de l'un sans l'autre peut être détectée.

## Carte des champs

Vérifiés ici :

| Offset | Contenu |
|---|---|
| `0x28` | nom du joueur, UTF-8 terminé par `00` |
| `0x48` | identifiant de carte |

D'après la référence [ykw-editors](https://github.com/nobodyF34R/ykw-editors)
(licence MIT), la suite se lirait ainsi — **[à confirmer]** sur notre version :

| Offset | Contenu |
|---|---|
| `0x05F0` | objets : `item_id` + quantité, 12 octets par entrée |
| `0x11FC` | seconde table d'objets, 16 octets par entrée |
| `0x1848` | identifiants d'objets, 8 octets |
| `0x1D08` | Yo-kai : 92 octets par entrée (paramètres, caractère, niveau) |
| `0x73CC` | non identifié |

## Ce qui reste

- **écrire** une valeur et la voir en jeu : c'est le seul critère qui valide
  vraiment la carte des champs ;
- l'argent et l'inventaire ne sont pas encore localisés sur notre version ;
- la signification de `0x73CC`.
