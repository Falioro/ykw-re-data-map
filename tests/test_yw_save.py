"""Tests de la sauvegarde Yo-kai Watch, sur des tampons construits à la main.

Aucun fichier du jeu n'est nécessaire : on chiffre un corps synthétique, on le
déchiffre, et on vérifie que le CRC valide la graine — c'est exactement le
contrôle que fait le jeu.

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.yw_save import (  # noqa: E402
    FOOTER,
    YWCipher,
    YWSaveError,
    decrypt,
    encrypt,
)

SEED = 0x12DB84E3
BODY = bytes(range(256)) * 3 + b"MATEO\x00"


class TestCipher(unittest.TestCase):
    def test_aller_retour(self):
        data = encrypt(BODY, SEED)
        plain, ok = decrypt(data)
        self.assertTrue(ok)
        self.assertEqual(plain[:-FOOTER], BODY)

    def test_pied(self):
        data = encrypt(BODY, SEED)
        crc, seed = struct.unpack_from("<II", data, len(data) - FOOTER)
        self.assertEqual(seed, SEED)
        import binascii
        self.assertEqual(crc, binascii.crc32(data[:-FOOTER]))

    def test_xor_symetrique(self):
        cipher = YWCipher(SEED)
        self.assertEqual(cipher.apply(cipher.apply(BODY)), BODY)

    def test_graine_differente_donne_un_autre_flux(self):
        a = YWCipher(SEED).apply(BODY)
        b = YWCipher(SEED ^ 1).apply(BODY)
        self.assertNotEqual(a, b)


class TestFormat(unittest.TestCase):
    def test_crc_invalide(self):
        data = bytearray(encrypt(BODY, SEED))
        data[3] ^= 0xFF
        plain, ok = decrypt(bytes(data))
        self.assertFalse(ok)

    def test_fichier_trop_court(self):
        with self.assertRaises(YWSaveError):
            decrypt(b"\x00" * 4)

    def test_queue_preservee(self):
        data = encrypt(BODY, SEED)
        plain, _ = decrypt(data)
        self.assertEqual(plain[-FOOTER:], data[-FOOTER:])


if __name__ == "__main__":
    unittest.main(verbosity=2)
