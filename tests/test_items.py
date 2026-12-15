"""Tests de lecture des objets d'une sauvegarde Yo-kai Watch 1 (`tools/items.py`).

Aucun fichier du jeu n'est nécessaire : les tampons et sauvegardes chiffrées
sont construits en mémoire ou dans un répertoire temporaire.

    python -m unittest tests/test_items.py -v
"""

from __future__ import annotations

import contextlib
import io
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.items import BASE, STRIDE, main, read_items  # noqa: E402
from tools.yw_save import encrypt  # noqa: E402


def _make_plain_save(entries: list[tuple[int, int, int, int]]) -> bytearray:
    """Construit un tampon déchiffré avec des slots objets à partir de BASE.

    Chaque entrée est (id_u16, next_u16, hash_u32, qty_u32).
    """
    buf = bytearray(BASE + (len(entries) + 2) * STRIDE)
    for idx, (slot_id, nxt, ident, qty) in enumerate(entries):
        off = BASE + idx * STRIDE
        struct.pack_into("<HHII", buf, off, slot_id, nxt, ident, qty)
    return buf


class TestReadItems(unittest.TestCase):
    def test_reads_occupied_slots_in_order(self):
        plain = _make_plain_save([
            (0, 1, 0x9A89BF7C, 3),
            (1, 2, 0x11223344, 15),
        ])
        self.assertEqual(
            read_items(bytes(plain)),
            [(0, 0x9A89BF7C, 3), (1, 0x11223344, 15)],
        )

    def test_ignores_divergent_slot_ids_and_stops_at_zero_hash(self):
        plain = _make_plain_save([
            (37, 38, 0xAABBCCDD, 1),
            (71, 72, 0x00000000, 9),  # hash nul = fin de liste
            (76, 77, 0xDEADBEEF, 4),  # ignoré car après un hash nul
        ])
        self.assertEqual(read_items(bytes(plain)), [(0, 0xAABBCCDD, 1)])

    def test_returns_empty_on_empty_or_short_buffer(self):
        self.assertEqual(read_items(b""), [])
        self.assertEqual(read_items(b"\x00" * BASE), [])
        self.assertEqual(read_items(b"\x00" * (BASE + STRIDE - 1)), [])

    def test_stops_cleanly_on_truncated_trailing_slot(self):
        plain = bytearray(BASE + STRIDE + 6)
        struct.pack_into("<HHII", plain, BASE, 0, 1, 0x9A89BF7C, 2)
        self.assertEqual(read_items(bytes(plain)), [(0, 0x9A89BF7C, 2)])


class TestItemsCli(unittest.TestCase):
    def test_returns_2_when_argument_missing(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = main([])
        self.assertEqual(rc, 2)
        self.assertIn("usage", err.getvalue())

    def test_returns_1_on_corrupted_crc(self):
        plain = _make_plain_save([(0, 1, 0x9A89BF7C, 1)])
        raw = bytearray(encrypt(bytes(plain), 0x12345678))
        raw[0] ^= 0xFF
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.yw"
            path.write_bytes(bytes(raw))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = main([str(path)])
        self.assertEqual(rc, 1)
        self.assertIn("CRC invalide", err.getvalue())

    def test_prints_items_for_valid_encrypted_save(self):
        plain = _make_plain_save([
            (0, 1, 0x9A89BF7C, 5),
            (1, 2, 0x01020304, 12),
        ])
        raw = encrypt(bytes(plain), 0x12DB84E3)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "game1.yw"
            path.write_bytes(raw)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = main([str(path)])
        self.assertEqual(rc, 0)
        text = out.getvalue()
        self.assertIn("2 objets", text)
        self.assertIn("0x9A89BF7C", text)
        self.assertIn("x5", text)
        self.assertIn("0x01020304", text)
        self.assertIn("x12", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
