"""Tests de l'arborescence des sections, sur des tampons construits à la main.

Aucun fichier du jeu n'est nécessaire : une sauvegarde minimale est écrite
octet par octet, avec ses marqueurs `0xFFFE` / `0xFEFF`. Un test supplémentaire,
désactivé par défaut, vérifie une vraie sauvegarde (`YKW_SAVE=/chemin/game1.dec`).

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

from tools.yw_sections import (  # noqa: E402
    CLOSE,
    CONTAINERS,
    FOOTER,
    HEADER,
    OPEN,
    SaveError,
    parse,
    read,
)


def section(section_id: int, payload: bytes, flags: int = 0) -> bytes:
    """Construit une section complète : ouverture, données, fermeture."""
    head = struct.pack("<I", OPEN | (flags << 16))
    body = struct.pack("<I", section_id | (len(payload) << 8))
    return head + body + payload + struct.pack("<H", CLOSE) + b"\x00\x00"


def build() -> bytes:
    """Une sauvegarde jouet : racine 0xF1 → 0xF2 (feuille) + 0x03 (conteneur)."""
    inner = section(0x04, b"\xAA" * 16)
    container = section(0x03, inner)
    header = section(0xF2, b"\xBB" * 8)
    return section(0xF1, header + container)


class TestParse(unittest.TestCase):
    def test_deux_niveaux(self):
        sections = parse(build())
        self.assertEqual(len(sections), 1)
        root = sections[0]
        self.assertEqual(root.section_id, 0xF1)
        self.assertEqual([c.section_id for c in root.children], [0xF2, 0x03])

    def test_imbrication(self):
        root = parse(build())[0]
        container = root.children[1]
        self.assertEqual(len(container.children), 1)
        self.assertEqual(container.children[0].section_id, 0x04)
        self.assertEqual(container.children[0].data_offset, container.data_offset + HEADER)

    def test_offsets(self):
        root = parse(build())[0]
        self.assertEqual(root.offset, 0)
        self.assertEqual(root.data_offset, HEADER)
        self.assertEqual(root.end, HEADER + root.size)
        self.assertEqual(root.children[0].offset, HEADER)

    def test_walk(self):
        root = parse(build())[0]
        self.assertEqual([s.section_id for s in root.walk()], [0xF1, 0xF2, 0x03, 0x04])

    def test_conteneurs(self):
        self.assertEqual(CONTAINERS, {0xF1, 0xF3, 0x03, 0x08})


class TestRefus(unittest.TestCase):
    def test_mauvais_marqueur(self):
        bad = bytearray(build())
        struct.pack_into("<H", bad, 0, 0x1234)
        with self.assertRaises(SaveError):
            parse(bytes(bad))

    def test_fermeture_absente(self):
        bad = bytearray(build())
        struct.pack_into("<H", bad, HEADER + (struct.unpack_from("<I", bad, 4)[0] >> 8), 0)
        with self.assertRaises(SaveError):
            parse(bytes(bad))

    def test_taille_trop_grande(self):
        bad = bytearray(build())
        word = struct.unpack_from("<I", bad, 4)[0]
        struct.pack_into("<I", bad, 4, (word & 0xFF) | ((len(bad) + 64) << 8))
        with self.assertRaises(SaveError):
            parse(bytes(bad))

    def test_tampon_vide(self):
        with self.assertRaises(SaveError):
            parse(b"")

    def test_tampon_tronque(self):
        with self.assertRaises(SaveError):
            parse(build()[:HEADER + 2])


@unittest.skipUnless(
    os.environ.get("YKW_SAVE"),
    "YKW_SAVE non défini : test sur une vraie sauvegarde ignoré",
)
class TestSauvegardeReelle(unittest.TestCase):
    def test_arbre(self):
        sections = read(os.environ["YKW_SAVE"])
        self.assertEqual([s.section_id for s in sections], [0xF1])
        flat = list(sections[0].walk())
        self.assertEqual(len(flat), 19)
        self.assertEqual(min(s.section_id for s in flat), 0x01)
        self.assertIn(0xF3, [s.section_id for s in flat])


if __name__ == "__main__":
    unittest.main()
