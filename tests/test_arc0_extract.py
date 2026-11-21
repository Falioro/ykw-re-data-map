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
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.arc0_extract import (  # noqa: E402
    DATA_BASE,
    ArchiveError,
    Entry,
    extract,
    read_arc0_index,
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


def _l5_raw(payload: bytes) -> bytes:
    return struct.pack("<I", len(payload) << 3) + payload


def _build_synthetic_arc0(files: dict[str, bytes]) -> bytes:
    """Construit une mini-archive ARC0 valide (blocs L5CC bruts, méthode 0)."""
    by_dir: dict[str, list[tuple[str, bytes]]] = {}
    for full, data in files.items():
        if "/" in full:
            dname, fname = full.rsplit("/", 1)
            dname += "/"
        else:
            dname, fname = "", full
        by_dir.setdefault(dname, []).append((fname, data))

    names = bytearray(b"\x00")
    dir_rows = bytearray()
    dir_hashes = bytearray()
    entry_rows = bytearray()
    data_zone = bytearray()

    file_idx = 0
    # Sous-dossiers d'abord, puis racine (dir_crc = 0xFFFFFFFF) en dernier
    ordered_dirs = [d for d in by_dir if d != ""]
    if "" in by_dir:
        ordered_dirs.append("")

    for dname in ordered_dirs:
        items = by_dir[dname]
        if dname == "":
            dname_off = 0
            dcrc = 0xFFFFFFFF
        else:
            dname_off = len(names)
            d_raw = dname.encode("cp932")
            names += d_raw + b"\x00"
            dcrc = zlib.crc32(d_raw) & 0xFFFFFFFF
            dir_hashes += struct.pack("<I", dcrc)

        fnames_off = len(names)
        first_file = file_idx
        for fname, blob in items:
            noff = len(names) - fnames_off
            f_raw = fname.encode("cp932")
            names += f_raw + b"\x00"
            fcrc = zlib.crc32(f_raw) & 0xFFFFFFFF
            rel_off = len(data_zone)
            data_zone += blob
            entry_rows += struct.pack("<4I", fcrc, noff, rel_off, len(blob))
            file_idx += 1

        dir_rows += struct.pack(
            "<IHHHHII", dcrc, 0, 0, first_file, len(items), fnames_off, dname_off
        )

    t_dirs = _l5_raw(bytes(dir_rows))
    t_hashes = _l5_raw(bytes(dir_hashes))
    t_entries = _l5_raw(bytes(entry_rows))
    t_names = _l5_raw(bytes(names))

    dirs_off = 0x48
    hashes_off = dirs_off + len(t_dirs)
    entries_off = hashes_off + len(t_hashes)
    names_off = entries_off + len(t_entries)
    data_off = names_off + len(t_names)

    hdr = bytearray(0x48)
    hdr[0:4] = b"ARC0"
    struct.pack_into(
        "<7I",
        hdr,
        4,
        dirs_off,
        hashes_off,
        entries_off,
        names_off,
        data_off,
        0,
        file_idx,
    )
    return bytes(hdr) + t_dirs + t_hashes + t_entries + t_names + bytes(data_zone)


class TestArc0Autonome(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)

    def test_reconstruction_racine_et_sous_dossier(self):
        arc_path = self.root / "mini.fa"
        arc_path.write_bytes(
            _build_synthetic_arc0(
                {
                    "fix.xr": b"ROOT",
                    "data/res/test.cfg.bin": b"PAYLOAD" + T2B_FOOTER,
                }
            )
        )
        entries = read_arc0_index(arc_path)
        self.assertEqual(sorted(entries), ["data/res/test.cfg.bin", "fix.xr"])
        self.assertEqual(read_entry(arc_path, entries["fix.xr"]), b"ROOT")
        out, blob = extract(arc_path, None, "data/res/test.cfg.bin", self.root / "out")
        self.assertEqual(blob, b"PAYLOAD" + T2B_FOOTER)
        self.assertTrue(out.is_file())

    def test_magie_absente(self):
        bad = self.root / "bad.fa"
        bad.write_bytes(b"NOPE" + b"\x00" * 0x50)
        with self.assertRaises(ArchiveError):
            read_arc0_index(bad)

    def test_crc_fichier_invalide(self):
        blob = bytearray(
            _build_synthetic_arc0({"data/a.bin": b"1234"})
        )
        # L'en-tête pointe entries_off à +0x0C; corrompt le premier CRC d'entrée (+4 après L5)
        entries_off = struct.unpack_from("<I", blob, 0x0C)[0]
        blob[entries_off + 4] ^= 0xFF
        arc_path = self.root / "bad_crc.fa"
        arc_path.write_bytes(bytes(blob))
        with self.assertRaises(ArchiveError):
            read_arc0_index(arc_path)


if __name__ == "__main__":
    unittest.main()
