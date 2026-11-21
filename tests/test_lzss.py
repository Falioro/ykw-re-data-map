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

    def test_recopie_arriere(self):
        """La recopie lit `out[o + offset]` avant de décrémenter `o`."""
        # Tampon initial de 15 octets (delta=2) : les 3 derniers octets initiaux
        # sont à [12..14], précédés de b"XYZ" en [9..11]? Non : on place b"XYZ"
        # en queue du pied via delta=0? Plus simple : deux littéraux puis recopie.
        # Ordre inversé du flux : dernier élément lu en premier = bit 7 (littéraux
        # 'Z', 'Y', 'X'), puis bit 6.. = recopie de longueur 3 (0<<12) et
        # segment.offset = 0 (offset effectif = 2) -> relit [o+2] avant o -= 1.
        # Pour control=0x08 (0b0000_1000) : bits 7..4 = 0 (4 littéraux), bit 3 = 1.
        # Payload lu de droite à gauche : 4 littéraux ('W','X','Y','Z' écrits en
        # out[14]='W', out[13]='X', out[12]='Y', out[11]='Z'), puis 2 octets de
        # segment (0x0000 -> len=3, offset=2). À o=11, o+offset=13 ('X'), puis
        # o+offset=12 ('Y'), puis o+offset=11 ('Z') -> écrit 'X','Y','Z' à rebours
        # aux indices 10, 9, 8 -> b"ZYXZYXW".
        payload = struct.pack("<H", 0x0000) + b"ZYXW"
        data = build(payload, 0x08, top=8, bottom=8 + len(payload) + 1, delta=3)
        out = decompress(data)
        self.assertEqual(out[-7:], b"ZYXZYXW")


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
