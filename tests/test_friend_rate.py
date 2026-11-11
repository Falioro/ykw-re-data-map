"""Tests de la table d'amitié, sur des tampons construits à la main.

Aucun fichier du jeu n'est nécessaire : la table est écrite octet par octet ici,
selon la disposition mesurée dans `docs/07-friend-rate.md`. Un test
supplémentaire, désactivé par défaut, vérifie le vrai fichier quand il est
présent (`YKW_DATA=/chemin/vers/fichiers_extraits`).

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

from tools.cfgbin import CfgBinError  # noqa: E402
from tools.friend_rate import (  # noqa: E402
    BEGIN_SIZE,
    CLASS_COUNT,
    DENOMINATORS,
    END_DESCRIPTOR,
    END_SIZE,
    ROW_DESCRIPTOR,
    ROW_SIZE,
    TAG_BEGIN,
    TAG_END,
    TAG_ROW,
    parse,
)

HEADER_SIZE = 0x10
BEGIN_OFFSET = HEADER_SIZE

# Les neuf lignes de la version européenne, valeurs mesurées sur le fichier.
ROWS = [
    (0, 0, 0, 0, 0, 0, 0, 0, 0),
    (8, 1000, 1500, 2000, 2500, 1000, -1000, 1000, 10000),
    (16, 500, 800, 1100, 1400, 500, -500, 1000, 10000),
    (32, 400, 600, 800, 1000, 400, -300, 1000, 10000),
    (64, 400, 500, 600, 700, 400, -100, 1000, 10000),
    (128, 300, 400, 500, 600, 300, -70, 1000, 10000),
    (256, 200, 300, 400, 500, 200, -30, 1000, 10000),
    (512, 150, 200, 300, 400, 100, -18, 1000, 10000),
    (1024, 100, 100, 200, 300, 100, -8, 1000, 10000),
]


def build(rows=ROWS, *, declared=CLASS_COUNT, descriptor=ROW_DESCRIPTOR,
          end=TAG_END, end_descriptor=END_DESCRIPTOR, begin=TAG_BEGIN):
    """Construit un CfgBin contenant la seule table d'amitié.

    Disposition : en-tête de 0x10 octets · nœud d'ouverture · les lignes ·
    nœud de fermeture. Les offsets sont ceux du vrai fichier, à quelques octets
    près.
    """
    size = (
        HEADER_SIZE
        + BEGIN_SIZE
        + len(rows) * ROW_SIZE
        + END_SIZE
        + 0x40
    )
    buf = bytearray(size)
    struct.pack_into("<IIII", buf, 0, 700, size, 0, 0)

    struct.pack_into("<III", buf, BEGIN_OFFSET, begin, 0xFFFF0101, declared)

    offset = BEGIN_OFFSET + BEGIN_SIZE
    for row in rows:
        struct.pack_into("<II", buf, offset, TAG_ROW, descriptor)
        struct.pack_into("<9i", buf, offset + 8, *row)
        offset += ROW_SIZE

    struct.pack_into("<II", buf, offset, end, end_descriptor)
    return bytes(buf)


class TestParse(unittest.TestCase):
    def test_table_complete(self):
        rows = parse(build())
        self.assertEqual(len(rows), CLASS_COUNT)
        self.assertEqual([row.tier for row in rows], list(range(CLASS_COUNT)))
        self.assertEqual(tuple(row.denominator for row in rows), DENOMINATORS)

    def test_valeurs(self):
        rows = parse(build())
        self.assertEqual(rows[1].denominator, 8)
        self.assertEqual(rows[1].food, (1000, 1500, 2000, 2500))
        self.assertEqual(rows[1].popularity, 1000)
        self.assertEqual(rows[1].unpopularity, -1000)

    def test_classe_zero_non_recrutable(self):
        rows = parse(build())
        self.assertFalse(rows[0].recruitable)
        self.assertEqual(rows[0].base_rate, "non recrutable")
        self.assertTrue(all(row.recruitable for row in rows[1:]))

    def test_taux(self):
        rows = parse(build())
        self.assertEqual(rows[1].base_rate, "1/8")
        self.assertEqual(rows[8].base_rate, "1/1024")

    def test_offsets_relatifs(self):
        rows = parse(build())
        self.assertEqual(rows[0].offset, BEGIN_OFFSET + BEGIN_SIZE)
        self.assertEqual(rows[1].offset - rows[0].offset, ROW_SIZE)


class TestRefus(unittest.TestCase):
    def test_arbre_absent(self):
        with self.assertRaises(CfgBinError):
            parse(b"\x00" * 256)

    def test_nombre_de_classes_faux(self):
        with self.assertRaises(CfgBinError):
            parse(build(declared=8))

    def test_descripteur_de_ligne_faux(self):
        with self.assertRaises(CfgBinError):
            parse(build(descriptor=0x00000000))

    def test_marqueur_de_fermeture_absent(self):
        with self.assertRaises(CfgBinError):
            parse(build(end=0xDEADBEEF))

    def test_marqueur_de_fermeture_incomplet(self):
        with self.assertRaises(CfgBinError):
            parse(build(end_descriptor=0x00000000))

    def test_denominateur_hors_reference(self):
        rows = list(ROWS)
        rows[3] = (33,) + rows[3][1:]
        with self.assertRaises(CfgBinError):
            parse(build(rows=rows))

    def test_ligne_manquante(self):
        with self.assertRaises(CfgBinError):
            parse(build(rows=ROWS[:8]))

    def test_tampon_tronque(self):
        with self.assertRaises(CfgBinError):
            parse(build()[:BEGIN_OFFSET + BEGIN_SIZE + ROW_SIZE * 2])


@unittest.skipUnless(
    os.environ.get("YKW_DATA"),
    "YKW_DATA non défini : test sur le fichier du jeu ignoré",
)
class TestFichierReel(unittest.TestCase):
    def test_chara_param(self):
        path = Path(os.environ["YKW_DATA"]) / "chara_param_0.01.cfg.bin"
        rows = parse(path.read_bytes())
        self.assertEqual(tuple(row.denominator for row in rows), DENOMINATORS)


if __name__ == "__main__":
    unittest.main()
