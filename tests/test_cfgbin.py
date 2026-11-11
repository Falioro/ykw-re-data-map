"""Tests du format CfgBin, sur des fichiers synthétiques.

Les tests n'ont besoin d'aucun fichier du jeu : chaque tampon est construit
octet par octet ici, à partir des règles de `docs/02-cfgbin.md`. Un test
supplémentaire, désactivé par défaut, vérifie les vrais fichiers quand ils sont
présents (`YKW_DATA=/chemin/vers/fichiers_extraits`).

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

from tools.cfgbin import (  # noqa: E402
    DATA_BASE,
    FIRST_ENTRY,
    MAGIC_FLAGS,
    TREE_SEPARATOR,
    CfgBinError,
    check_tree,
    check_within_data,
    entry_end,
    entries,
    iter_entries,
    parse_header,
    sniff,
    u32,
)

STRIDE = 16
HEADER_FLAGS = 0xFFFF0101
FORMAT_HASH = 0x61CFF7F4
NEXT_TREE_HASH = 0xC3B201B4


def build(count=3, stride=STRIDE, *, nodes=1, data_size=None,
          separator=True, padding=0, fmt=FORMAT_HASH, flags=HEADER_FLAGS):
    """Construit un CfgBin minimal mais conforme.

    Disposition : en-tête (0x30) · `count` entrées de `stride` · mot de nom de
    l'arbre suivant · marqueur `0xFFFFFF00` · reste de la zone de données.
    """
    end = FIRST_ENTRY + count * stride
    needed = end + 8
    if data_size is None:
        data_size = needed - DATA_BASE + padding
    if data_size < needed - DATA_BASE:
        raise AssertionError("data_size trop petit pour les entrées demandées")

    buf = bytearray(DATA_BASE + data_size)
    struct.pack_into("<I", buf, 0x00, nodes)
    struct.pack_into("<I", buf, 0x04, data_size)
    struct.pack_into("<I", buf, 0x10, fmt)
    struct.pack_into("<I", buf, 0x14, flags)
    struct.pack_into("<I", buf, 0x18, count)
    for i in range(count):
        struct.pack_into("<I", buf, FIRST_ENTRY + i * stride, 0x11110000 + i)
    struct.pack_into("<I", buf, end, NEXT_TREE_HASH)
    if separator:
        struct.pack_into("<I", buf, end + 4, TREE_SEPARATOR)
    return bytes(buf)


class TestHeader(unittest.TestCase):
    def test_champs(self):
        buf = build(count=4, stride=20, nodes=7)
        header = parse_header(buf)
        self.assertEqual(header.nodes, 7)
        self.assertEqual(header.first_tree_count, 4)
        self.assertEqual(header.flags, HEADER_FLAGS)
        self.assertEqual(header.format_hash, FORMAT_HASH)

    def test_data_end(self):
        header = parse_header(build(count=2))
        self.assertEqual(header.data_end, DATA_BASE + header.data_size)

    def test_entete_tronque(self):
        for size in (0, 8, 0x18, 0x1B):
            with self.subTest(taille=size), self.assertRaises(CfgBinError):
                parse_header(b"\x00" * size)

    def test_data_size_nul(self):
        buf = bytearray(build(count=1))
        struct.pack_into("<I", buf, 0x04, 0)
        with self.assertRaises(CfgBinError):
            parse_header(bytes(buf))

    def test_zone_de_donnees_hors_fichier(self):
        buf = bytearray(build(count=1))
        struct.pack_into("<I", buf, 0x04, 0x10000)
        with self.assertRaises(CfgBinError):
            parse_header(bytes(buf))


class TestTreeBoundary(unittest.TestCase):
    def test_marqueur_present(self):
        check_tree(build(count=3), 3, STRIDE)  # ne lève pas

    def test_marqueur_absent(self):
        with self.assertRaises(CfgBinError) as ctx:
            check_tree(build(count=3, separator=False), 3, STRIDE)
        self.assertIn("marqueur de fin", str(ctx.exception))

    def test_un_element_de_trop(self):
        """Le bug historique : 360 entrées au lieu de 359.

        Avec un compte trop grand d'une unité, le marqueur attendu tombe
        après la vraie frontière et le contrôle doit refuser.
        """
        buf = build(count=3, padding=64)
        check_tree(buf, 3, STRIDE)
        with self.assertRaises(CfgBinError) as ctx:
            check_tree(buf, 4, STRIDE)
        self.assertIn("0xFFFFFF00", str(ctx.exception))

    def test_stride_faux(self):
        buf = build(count=3, padding=64)
        for stride in (STRIDE - 1, STRIDE + 4):
            with self.subTest(stride=stride), self.assertRaises(CfgBinError):
                check_tree(buf, 3, stride)

    def test_frontiere_hors_fichier(self):
        buf = build(count=3)
        with self.assertRaises(CfgBinError):
            check_tree(buf, 3, STRIDE * 10)

    def test_entrees_hors_zone_de_donnees(self):
        header = parse_header(build(count=3, padding=0))
        check_within_data(build(count=3, padding=0), 3, STRIDE, header)
        with self.assertRaises(CfgBinError):
            check_within_data(build(count=3, padding=0), 5, STRIDE, header)


class TestEntries(unittest.TestCase):
    def test_offsets(self):
        buf = build(count=4, stride=20)
        self.assertEqual(entries(buf, 4, 20), [FIRST_ENTRY + i * 20 for i in range(4)])

    def test_le_compte_fait_foi(self):
        """Une entrée plausible après la frontière ne doit pas être énumérée."""
        buf = build(count=3, padding=64)
        got = list(iter_entries(buf, 3, STRIDE))
        self.assertEqual(len(got), 3)
        self.assertEqual(got[-1], entry_end(3, STRIDE) - STRIDE)

    def test_compte_nul(self):
        with self.assertRaises(CfgBinError):
            list(iter_entries(build(count=1), 0, STRIDE))

    def test_stride_nul(self):
        with self.assertRaises(CfgBinError):
            list(iter_entries(build(count=1), 1, 0))

    def test_u32_hors_tampon(self):
        with self.assertRaises(CfgBinError):
            u32(b"\x00\x00", 0)


class TestSniff(unittest.TestCase):
    """Le module ne doit accepter que ce qu'il comprend."""

    def test_reconnait_un_cfgbin(self):
        self.assertEqual(sniff(build(count=3)), "cfgbin")

    def test_fichier_vide(self):
        self.assertEqual(sniff(b""), "empty")

    def test_fichier_tronque(self):
        self.assertEqual(sniff(b"\x00" * 8), "truncated")

    def test_bruit(self):
        self.assertEqual(sniff(bytes(range(64))), "unknown")

    def test_flags_absents(self):
        self.assertEqual(sniff(build(count=3, flags=0)), "unknown")

    def test_data_size_absurde(self):
        """Le cas réel d'un flux compressé : taille annoncée hors fichier."""
        buf = bytearray(build(count=3))
        struct.pack_into("<I", buf, 0x04, 0xBFA2282F)
        self.assertEqual(sniff(bytes(buf)), "unknown")


class TestRealFiles(unittest.TestCase):
    """Contrôles sur les fichiers extraits, s'ils sont fournis.

    Sur un dossier réel, tout `.cfg.bin` n'est pas un CfgBin brut : on vérifie
    donc deux propriétés — les fichiers reconnus se parsent, et les autres sont
    refusés plutôt que lus de travers.
    """

    data_dir = os.environ.get("YKW_DATA")

    def setUp(self):
        if not self.data_dir or not Path(self.data_dir).is_dir():
            self.skipTest("définir YKW_DATA vers un dossier de fichiers extraits")

    def test_classification_et_refus(self):
        paths = sorted(Path(self.data_dir).glob("*.cfg.bin"))
        if not paths:
            self.skipTest("aucun .cfg.bin dans le dossier")

        reconnus = []
        for path in paths:
            with self.subTest(fichier=path.name):
                buf = path.read_bytes()
                kind = sniff(buf)
                if kind == "cfgbin":
                    reconnus.append(path.name)
                    header = parse_header(buf)
                    self.assertGreater(header.first_tree_count, 0)
                    self.assertLessEqual(header.data_end, len(buf))
                else:
                    self.assertNotEqual(kind, "cfgbin")
                    with self.assertRaises(CfgBinError):
                        parse_header(buf)
        self.assertTrue(reconnus, "aucun CfgBin brut reconnu dans le dossier")

    def test_capsule_contrat(self):
        """Le fichier européen de référence : 359 entrées de 52 octets."""
        path = Path(self.data_dir) / "capsule_config.cfg.bin"
        if not path.is_file():
            self.skipTest("capsule_config.cfg.bin absent")
        if path.stat().st_size != 24032:
            self.skipTest("autre version du fichier : contrat non applicable")
        buf = path.read_bytes()
        header = parse_header(buf)
        self.assertEqual(header.first_tree_count, 359)
        check_tree(buf, 359, 52)
        for offset in iter_entries(buf, 359, 52):
            total = sum(u32(buf, offset + 0x20 + 4 * i) for i in range(5))
            self.assertEqual(total, 100, f"somme A..E != 100 @0x{offset:X}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
