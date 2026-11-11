"""Tests du décodeur LZSS inverse, sur des flux construits à la main.

Aucun fichier du jeu n'est nécessaire : les tampons sont assemblés octet par
octet. Un test supplémentaire, désactivé par défaut, vérifie un vrai `.3ds`
quand on indique son chemin (`YKW_ROM=...`).

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import os
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.lzss import (  # noqa: E402
    FOOTER_SIZE,
    LZSSError,
    decompress,
    decompressed_size,
    read_code,
)


def build(payload: bytes, control: int, top: int, bottom: int, delta: int = 0) -> bytes:
    """Assemble un flux minimal : charge utile, octet de contrôle, pied."""
    body = payload + bytes([control])
    data = bytearray(body + b"\x00" * FOOTER_SIZE)
    struct.pack_into("<I", data, len(data) - FOOTER_SIZE, (top << 24) | bottom)
    struct.pack_into("<I", data, len(data) - 4, delta)
    return bytes(data)


class TestFooter(unittest.TestCase):
    def test_taille_decompressee(self):
        data = build(b"AB", 0, top=8, bottom=11, delta=5)
        self.assertEqual(decompressed_size(data), len(data) + 5)

    def test_flux_trop_court(self):
        for size in (0, 4, 7):
            with self.subTest(taille=size), self.assertRaises(LZSSError):
                decompressed_size(b"\x00" * size)

    def test_pied_incoherent(self):
        data = bytearray(build(b"AB", 0, top=8, bottom=11))
        struct.pack_into("<I", data, len(data) - FOOTER_SIZE, (0xFF << 24) | 11)
        with self.assertRaises(LZSSError):
            decompress(bytes(data))


class TestDecode(unittest.TestCase):
    def test_litteraux(self):
        """Deux littéraux : l'écriture se fait à rebours dans le tampon.

        Le tampon de sortie commence comme une copie du flux — pied compris —
        et chaque littéral écrase une position déjà occupée. Seules les deux
        dernières positions changent ici, et c'est le comportement du loader.
        """
        data = build(b"AB", 0x00, top=8, bottom=11)
        attendu = data[:9] + b"AB"
        self.assertEqual(decompress(data), attendu)

    def test_longueur_du_resultat(self):
        data = build(b"AB", 0x00, top=8, bottom=11, delta=4)
        self.assertEqual(len(decompress(data)), len(data) + 4)

    def test_recopie_incomplete(self):
        """Un bit de recopie sans les deux octets de segment doit échouer."""
        data = build(b"A", 0x80, top=8, bottom=11)
        with self.assertRaises(LZSSError):
            decompress(data)


class TestRealRom(unittest.TestCase):
    """Décompression d'un vrai dump, si l'utilisateur en fournit un."""

    rom = os.environ.get("YKW_ROM")

    def setUp(self):
        if not self.rom or not Path(self.rom).is_file():
            self.skipTest("définir YKW_ROM vers un .3ds non chiffré")

    def test_code(self):
        compressed = read_code(self.rom)
        raw = decompress(compressed)
        # segments texte + read-only + data de la version européenne
        self.assertEqual(len(raw), 0x500000)
        # l'en-tête de saut survit tel quel...
        self.assertEqual(raw[:8], compressed[:8])
        # ...mais le corps du fichier n'est pas le code exécuté
        self.assertNotEqual(raw[0x50:0x60], compressed[0x50:0x60])


if __name__ == "__main__":
    unittest.main(verbosity=2)
