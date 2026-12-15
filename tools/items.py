"""Liste les objets d'une sauvegarde Yo-kai Watch 1.

La section des objets commence a `0x05E8` par un en-tete `FE FF` puis la taille
d'un element (`12`). Les emplacements suivent, 12 octets chacun :

    u16 index      numero de l'emplacement
    u16 suivant    index + 1
    u32 hash       identifiant de l'objet
    u32 quantite

Un emplacement libre a un hash et une quantite nuls.

Mesure utile : la piece rouge porte le hash `0x9A89BF7C`, qui est aussi
l'identifiant de la liste 0 de `CAPSULE_RATE_DATA`. Les cles des listes de prix
sont donc des hashes d'objets, pas des identifiants abstraits.
"""

from __future__ import annotations

import struct
import sys

BASE = 0x5F0
STRIDE = 12


def read_items(save: bytes) -> list[tuple[int, int, int]]:
    """Rend (emplacement, hash, quantite) pour chaque case occupee.

    Le champ u16 de tete n'est pas l'index : c'est un identifiant stable, qui
    ne vaut l'index que dans une sauvegarde jamais amputee. Mesure sur une
    sauvegarde de 31 h : slot 36 -> id 37, slot 68 -> id 71, slot 70 -> id 76.
    On s'arrete donc sur une case dont le hash est nul, jamais sur l'identifiant.
    """
    items = []
    for slot in range(0x400):
        offset = BASE + slot * STRIDE
        if offset + STRIDE > len(save):
            break
        ident, quantity = struct.unpack_from("<II", save, offset + 4)
        if ident == 0:
            # une case sans hash marque la fin de la liste
            break
        items.append((slot, ident, quantity))
    return items


def main(argv: list[str]) -> int:
    if not argv:
        print("usage : python tools/items.py <save.yw>", file=sys.stderr)
        return 2

    repo = __file__.rsplit("tools", 1)[0]
    sys.path.insert(0, repo.rstrip("\\/"))
    from tools.yw_save import decrypt

    with open(argv[0], "rb") as fh:
        plain, ok = decrypt(fh.read())
    if not ok:
        print("CRC invalide", file=sys.stderr)
        return 1

    items = read_items(plain)
    print("%d objets" % len(items))
    for slot, ident, quantity in items:
        print("  [%2d]  0x%08X  x%d" % (slot, ident, quantity))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
