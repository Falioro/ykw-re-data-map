"""Tests du Medallium Yo-kai Watch 1 (`tools/medallium.py`).

Aucun fichier du jeu n'est nécessaire : les tampons, tables `chara_param` et
sauvegardes chiffrées sont synthétisés à la main.

    python -m unittest tests/test_medallium.py -v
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

from tools.medallium import (  # noqa: E402
    MEDAL_BASE,
    MEDALLIUM_FIELD,
    START,
    STRIDE,
    activate,
    has,
    main,
    medals_from_params,
)
from tools.yw_save import FOOTER, decrypt, encrypt  # noqa: E402


class TestMedalliumBitfield(unittest.TestCase):
    def test_activates_sumochi_bit_and_preserves_other_bits(self):
        buf = bytearray(MEDAL_BASE + 32)
        buf[MEDAL_BASE] = 0x42
        self.assertFalse(has(bytes(buf), 7))
        self.assertTrue(activate(buf, 7))
        self.assertEqual(buf[MEDAL_BASE], 0xC2)
        self.assertTrue(has(bytes(buf), 7))

    def test_activate_is_idempotent(self):
        buf = bytearray(MEDAL_BASE + 32)
        self.assertTrue(activate(buf, 0))
        self.assertFalse(activate(buf, 0))
        self.assertEqual(buf[MEDAL_BASE], 0x01)

    def test_handles_byte_boundary_between_medal_7_and_8(self):
        buf = bytearray(MEDAL_BASE + 32)
        activate(buf, 8)
        self.assertEqual(buf[MEDAL_BASE], 0x00)
        self.assertEqual(buf[MEDAL_BASE + 1], 0x01)
        self.assertTrue(has(bytes(buf), 8))
        self.assertFalse(has(bytes(buf), 7))


class TestMedalsFromParams(unittest.TestCase):
    def test_extracts_medallium_offsets_from_records(self):
        buf = bytearray(START + 3 * STRIDE + 17)  # 17 octets de queue ignorés
        for idx, val in enumerate([0, 7, 223]):
            struct.pack_into("<I", buf, START + idx * STRIDE + MEDALLIUM_FIELD, val)
        self.assertEqual(medals_from_params(bytes(buf)), [0, 7, 223])

    def test_returns_empty_when_buffer_shorter_than_one_record(self):
        self.assertEqual(medals_from_params(b""), [])
        self.assertEqual(medals_from_params(b"\x00" * (START + STRIDE - 1)), [])


class TestMedalliumCli(unittest.TestCase):
    def test_returns_2_when_arguments_missing(self):
        for argv in ([], ["game1.yw"]):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = main(argv)
            self.assertEqual(rc, 2)
            self.assertIn("usage", err.getvalue())

    def test_returns_1_on_corrupted_crc_without_modifying_file(self):
        body = bytearray(MEDAL_BASE + 64)
        raw = bytearray(encrypt(bytes(body), 0xCAFEBABE))
        raw[10] ^= 0xFF
        original = bytes(raw)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.yw"
            path.write_bytes(original)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = main([str(path), "7"])
            self.assertEqual(rc, 1)
            self.assertIn("CRC invalide", err.getvalue())
            self.assertEqual(path.read_bytes(), original)

    def test_activates_decimal_and_hex_medals_and_reencrypts_with_same_seed(self):
        seed = 0x12DB84E3
        body = bytearray(MEDAL_BASE + 64)
        body[MEDAL_BASE] = 0x42
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "game1.yw"
            path.write_bytes(encrypt(bytes(body), seed))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = main([str(path), "7", "0x10", "7"])
            self.assertEqual(rc, 0)
            lines = out.getvalue().splitlines()
            self.assertIn("activee", lines[0])
            self.assertIn("activee", lines[1])
            self.assertIn("deja active", lines[2])

            plain, ok = decrypt(path.read_bytes())
            self.assertTrue(ok)
            new_seed = struct.unpack_from("<I", plain, len(plain) - 4)[0]
            self.assertEqual(new_seed, seed)
            self.assertTrue(has(plain[:-FOOTER], 7))
            self.assertTrue(has(plain[:-FOOTER], 16))


if __name__ == "__main__":
    unittest.main(verbosity=2)
