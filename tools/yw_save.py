"""Déchiffrement des sauvegardes Yo-kai Watch (`game1.yw`, `head.yw`).

Le format est celui que documente le projet ykw-editors (togenyan, licence MIT) ;
cette implémentation est une réécriture, vérifiée par le CRC du fichier lui-même.

Disposition :

    0x00 .. n-8   corps chiffré
    n-8  .. n-4   CRC32 du CORPS CHIFFRÉ (pas du clair)
    n-4  .. n     graine du flux

Le chiffrement est un simple XOR par un flux dérivé de la graine :

- un xorshift à quatre états, amorcé par la graine ;
- une table de 256 octets (identité) mélangée par 4096 tirages ;
- pour chaque octet d'indice `i`, un octet de clé `table[(ka * (i+1)) & 0xFF]`,
  où `ka` vaut `premiers_impairs[table[i >> 8]]` et change tous les 256 octets.

Aucun AES là-dedans : c'est pourquoi le code du jeu ne contient aucune S-box.
Vérifié sur la version européenne — les deux fichiers passent le CRC et leur
clair est massivement nul (95,8 % pour `game1.yw`).
"""

from __future__ import annotations

import argparse
import binascii
import struct
import sys

#: les 256 premiers nombres premiers impairs
ODD_PRIMES = [
       3,    5,    7,   11,   13,   17,   19,   23,   29,   31,   37,   41,   43,   47,   53,   59,
      61,   67,   71,   73,   79,   83,   89,   97,  101,  103,  107,  109,  113,  127,  131,  137,
     139,  149,  151,  157,  163,  167,  173,  179,  181,  191,  193,  197,  199,  211,  223,  227,
     229,  233,  239,  241,  251,  257,  263,  269,  271,  277,  281,  283,  293,  307,  311,  313,
     317,  331,  337,  347,  349,  353,  359,  367,  373,  379,  383,  389,  397,  401,  409,  419,
     421,  431,  433,  439,  443,  449,  457,  461,  463,  467,  479,  487,  491,  499,  503,  509,
     521,  523,  541,  547,  557,  563,  569,  571,  577,  587,  593,  599,  601,  607,  613,  617,
     619,  631,  641,  643,  647,  653,  659,  661,  673,  677,  683,  691,  701,  709,  719,  727,
     733,  739,  743,  751,  757,  761,  769,  773,  787,  797,  809,  811,  821,  823,  827,  829,
     839,  853,  857,  859,  863,  877,  881,  883,  887,  907,  911,  919,  929,  937,  941,  947,
     953,  967,  971,  977,  983,  991,  997, 1009, 1013, 1019, 1021, 1031, 1033, 1039, 1049, 1051,
    1061, 1063, 1069, 1087, 1091, 1093, 1097, 1103, 1109, 1117, 1123, 1129, 1151, 1153, 1163, 1171,
    1181, 1187, 1193, 1201, 1213, 1217, 1223, 1229, 1231, 1237, 1249, 1259, 1277, 1279, 1283, 1289,
    1291, 1297, 1301, 1303, 1307, 1319, 1321, 1327, 1361, 1367, 1373, 1381, 1399, 1409, 1423, 1427,
    1429, 1433, 1439, 1447, 1451, 1453, 1459, 1471, 1481, 1483, 1487, 1489, 1493, 1499, 1511, 1523,
    1531, 1543, 1549, 1553, 1559, 1567, 1571, 1579, 1583, 1597, 1601, 1607, 1609, 1613, 1619, 1621,
]

M32 = 0xFFFFFFFF
FOOTER = 8
TABLE_ROUNDS = 0x1000


class YWSaveError(ValueError):
    """Fichier qui ne respecte pas le format."""


class Xorshift:
    """Générateur à quatre états amorcé par la graine du pied."""

    def __init__(self, seed: int) -> None:
        self.state = [0x6C078966, 0xDD5254A5, 0xB9523B81, 0x03DF95B3]
        if seed == 0:
            return
        for i in range(3):
            seed ^= seed >> 30
            seed = (seed * 0x6C078965) & M32
            seed = (seed + 1 + i) & M32
            self.state[i] = seed

    def next(self, modulus: int) -> int:
        x, y = self.state[0], self.state[3]
        self.state[0], self.state[1], self.state[2] = self.state[1], self.state[2], self.state[3]
        x ^= (x << 11) & M32
        x ^= x >> 8
        y ^= y >> 19
        self.state[3] = x ^ y
        return self.state[3] if modulus == 0 else self.state[3] % modulus


class YWCipher:
    """Flux de clé : table mélangée, relue par pas de nombre premier."""

    def __init__(self, seed: int, rounds: int = TABLE_ROUNDS) -> None:
        self.table = list(range(0x100))
        rng = Xorshift(seed)
        for _ in range(rounds):
            r = rng.next(0x10000)
            i, j = r & 0xFF, (r >> 8) & 0xFF
            if i != j:
                a, b = self.table[i], self.table[j]
                self.table[a], self.table[b] = self.table[b], self.table[a]

    def apply(self, data: bytes) -> bytes:
        out = bytearray(len(data))
        step = 0
        for i, byte in enumerate(data):
            if i & 0xFF == 0:
                step = ODD_PRIMES[self.table[i >> 8]]
            out[i] = byte ^ self.table[(step * (i + 1)) & 0xFF]
        return bytes(out)


def decrypt(data: bytes) -> tuple[bytes, bool]:
    """Déchiffre un `.yw` et dit si le CRC du fichier concorde.

    Le CRC porte sur le corps **chiffré** : c'est lui qui valide la graine.
    """
    if len(data) < FOOTER:
        raise YWSaveError(f"fichier trop court : {len(data)} octets")
    crc, seed = struct.unpack_from("<II", data, len(data) - FOOTER)
    body = YWCipher(seed).apply(data[:-FOOTER])
    return body + data[-FOOTER:], binascii.crc32(data[:-FOOTER]) == crc


def encrypt(plain: bytes, seed: int) -> bytes:
    """Chiffre un corps et reconstruit le pied (CRC sur le chiffré)."""
    body = YWCipher(seed).apply(plain)
    return body + struct.pack("<II", binascii.crc32(body), seed)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Déchiffre ou chiffre une sauvegarde Yo-kai Watch")
    parser.add_argument("action", choices=("decrypt", "encrypt"))
    parser.add_argument("source")
    parser.add_argument("destination")
    parser.add_argument("--seed", type=lambda s: int(s, 0), default=None,
                        help="graine (chiffrement seulement ; défaut : lue dans la source)")
    args = parser.parse_args(argv)

    data = open(args.source, "rb").read()

    if args.action == "decrypt":
        plain, ok = decrypt(data)
        print(f"{args.source} : {len(data)} octets, CRC32 {'valide' if ok else 'INVALIDE'}")
        if not ok:
            print("le fichier ne suit pas le format attendu", file=sys.stderr)
            return 1
        open(args.destination, "wb").write(plain)
        return 0

    seed = args.seed
    if seed is None:
        seed = struct.unpack_from("<I", data, len(data) - 4)[0]
    open(args.destination, "wb").write(encrypt(data, seed))
    print(f"{args.destination} : {len(data)} octets chiffrés (graine {seed:#010x})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
