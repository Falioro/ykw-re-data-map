"""Active des entrees du Medallium dans une sauvegarde Yo-kai Watch 1.

Le Medallium est un champ de bits dans la section generale de la sauvegarde,
a partir de `0x004DC` : l'entree de numero `n` occupe le bit `n % 8` de l'octet
`0x004DC + n // 8`.

Mesure : Sumochi porte `MedaliumOffset` = 7, et son arrivee a fait passer
l'octet 0 de `0x42` a `0xC2`.

Le numero de Medallium se lit a `+0xD8` de chaque enregistrement de
`chara_param` (220 octets pour la revision 0.01).
"""

from __future__ import annotations

import struct
import sys

MEDAL_BASE = 0x4DC
STRIDE = 220
START = 0x1C
MEDALLIUM_FIELD = 0xD8


def has(save: bytes, medal: int) -> bool:
    return bool((save[MEDAL_BASE + medal // 8] >> (medal % 8)) & 1)


def activate(save: bytearray, medal: int) -> bool:
    index = MEDAL_BASE + medal // 8
    before = save[index]
    save[index] = before | (1 << (medal % 8))
    return save[index] != before


def medals_from_params(params: bytes) -> list[int]:
    count = (len(params) - START) // STRIDE
    return [
        struct.unpack_from("<I", params, START + i * STRIDE + MEDALLIUM_FIELD)[0]
        for i in range(count)
    ]


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage : python tools/medallium.py <save.yw> <medaille>...", file=sys.stderr)
        return 2
    path, medals = argv[0], [int(x, 0) for x in argv[1:]]

    repo = __file__.rsplit("tools", 1)[0]
    sys.path.insert(0, repo.rstrip("\\/"))
    from tools.yw_save import decrypt, encrypt, FOOTER

    with open(path, "rb") as fh:
        raw = fh.read()
    plain, ok = decrypt(raw)
    if not ok:
        print("CRC invalide", file=sys.stderr)
        return 1

    body = bytearray(plain[:-FOOTER])
    seed = struct.unpack_from("<I", plain, len(plain) - 4)[0]
    for medal in medals:
        changed = activate(body, medal)
        print("  medaille %3d : %s" % (medal, "activee" if changed else "deja active"))
    with open(path, "wb") as fh:
        fh.write(encrypt(bytes(body), seed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
