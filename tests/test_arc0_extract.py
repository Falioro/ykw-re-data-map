"""Tests de l'extraction ARC0, sans l'archive du jeu.

Le point qui a coûté une session est l'arithmétique de `DATA_BASE` : l'offset
de l'index est relatif au début des données. Deux fichiers déjà localisés à la
main la figent, et c'est le test le plus utile du fichier.

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.arc0_extract import (  # noqa: E402
    DATA_BASE,
    ArchiveError,
    Entry,
    extract,
    read_entry,
    read_index,
)

T2B_FOOTER = struct.pack("<I", 0x62327401) + b"\xff" * 12


class TestDataBase(unittest.TestCase):
    """Les deux fichiers chara_param, repérés sans index, tombent pile."""

    def test_chara_param_001(self):
        self.assertEqual(539343876 + DATA_BASE, 0x202D877C)

    def test_chara_param_002(self):
        self.assertEqual(539449368 + DATA_BASE, 0x202F2390)


class TestIndex(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def write(self, text: str) -> Path:
        path = Path(self.dir.name) / "index.txt"
        path.write_text(text, encoding="utf-8")
        return path

    def test_trois_champs(self):
        index = read_index(self.write("4496\t557813056\tdata/res/shop/shop_shpT001.cfg.bin\n"))
        entry = index["data/res/shop/shop_shpT001.cfg.bin"]
        self.assertEqual((entry.size, entry.offset), (4496, 557813056))

    def test_plusieurs_lignes(self):
        index = read_index(self.write(
            "10\t100\ta.bin\n"
            "20\t200\tb.bin\n"
        ))
        self.assertEqual(sorted(index), ["a.bin", "b.bin"])

    def test_ligne_incomplete(self):
        with self.assertRaises(ArchiveError):
            read_index(self.write("10\t100\n"))

    def test_taille_non_numerique(self):
        with self.assertRaises(ArchiveError):
            read_index(self.write("abc\t100\ta.bin\n"))

    def test_taille_nulle(self):
        with self.assertRaises(ArchiveError):
            read_index(self.write("0\t100\ta.bin\n"))

    def test_index_vide(self):
        with self.assertRaises(ArchiveError):
            read_index(self.write("\n\n"))


class TestExtract(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)

    def build(self, payload: bytes, relative: int) -> tuple[Path, Path]:
        archive = self.root / "yw1_a.fa"
        blob = bytearray(DATA_BASE + relative + len(payload) + 0x10)
        blob[DATA_BASE + relative:DATA_BASE + relative + len(payload)] = payload
        archive.write_bytes(bytes(blob))
        index = self.root / "index.txt"
        index.write_text(f"{len(payload)}\t{relative}\tdir/test.bin\n", encoding="utf-8")
        return archive, index

    def test_extrait_au_bon_endroit(self):
        archive, index = self.build(b"CONTENU" + T2B_FOOTER, relative=0x1000)
        out, blob = extract(archive, index, "dir/test.bin", self.root / "out")
        self.assertEqual(blob, b"CONTENU" + T2B_FOOTER)
        self.assertTrue(out.is_file())
        self.assertEqual(out.name, "test.bin")

    def test_decale_par_data_base(self):
        archive, index = self.build(b"X", relative=0)
        entry = Entry(name="dir/test.bin", size=1, offset=0)
        self.assertEqual(read_entry(archive, entry), b"X")

    def test_nom_absent(self):
        archive, index = self.build(b"X", relative=0)
        with self.assertRaises(ArchiveError):
            extract(archive, index, "dir/autre.bin", self.root / "out")

    def test_hors_archive(self):
        archive, index = self.build(b"X", relative=0)
        with self.assertRaises(ArchiveError):
            read_entry(archive, Entry(name="a", size=0x1000, offset=0x100000))


if __name__ == "__main__":
    unittest.main()
