"""Tests du décodeur `.xq` (`XQ32` et `XSEQ`) sur images synthétiques.

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import struct
import sys
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.xq import (  # noqa: E402
    ARG_FLOAT,
    ARG_FUNC_NAME,
    ARG_HASH,
    ARG_INT,
    ARG_REF,
    ARG_STRING,
    XQError,
    decompress_l5,
    dump,
    parse,
)


def l5_raw(payload: bytes) -> bytes:
    return struct.pack("<I", (len(payload) << 3) | 0) + payload


def l5_rle(payload: bytes) -> bytes:
    """Compresse en L5CC méthode 4 (RLE) avec littéraux simples."""
    out = bytearray(struct.pack("<I", (len(payload) << 3) | 4))
    pos = 0
    while pos < len(payload):
        chunk = payload[pos : pos + 128]
        out.append(len(chunk) - 1)
        out.extend(chunk)
        pos += len(chunk)
    return bytes(out)


def pad4(buf: bytes) -> bytes:
    rem = len(buf) % 4
    return buf + (b"\x00" * (4 - rem) if rem else b"")


def build_xq(magic: bytes = b"XQ32", rle: bool = False) -> bytes:
    strings = b"TestFn\x00@000@\x00Bonjour\x00"
    crc_fn = zlib.crc32(b"TestFn")
    crc_lbl = zlib.crc32(b"@000@")
    if magic == b"XSEQ":
        # XSEQ : 20 octets par fonction (fin puis début) et 8 par symbole.
        funcs = struct.pack("<II6H", 0, crc_fn, 2, 0, 0, 1, 1, 0)
        syms = struct.pack("<II", 7, (1 << 16) | (crc_lbl & 0xFFFF))
    else:
        funcs = struct.pack("<II8H", 0, crc_fn, 0, 2, 0, 1, 0, 0, 1, 0)
        syms = struct.pack("<3I", 7, crc_lbl, 1)
    insts = (
        struct.pack("<4HI", 0, 2, 1000, 100, 0)
        + struct.pack("<4HI", 2, 1, 1001, 500, 0)
    )
    args = (
        struct.pack("<II", ARG_INT, 42)
        + struct.pack("<II", ARG_FLOAT, struct.unpack("<I", struct.pack("<f", 1.5))[0])
        + struct.pack("<II", ARG_STRING, 13)
    )

    enc = l5_rle if rle else l5_raw
    blocks = [enc(funcs), enc(syms), enc(insts), enc(args), l5_raw(strings)]
    cur = 32
    offs = []
    padded = []
    for blk in blocks:
        offs.append(cur // 4)
        p = pad4(blk)
        padded.append(p)
        cur += len(p)

    header = struct.pack(
        "<4s10H",
        magic,
        1,
        offs[0],
        offs[1],
        1,
        offs[2],
        2,
        offs[3],
        3,
        1,
        offs[4],
    ) + b"\x00" * 8
    return header + b"".join(padded)


class TestXQ(unittest.TestCase):
    def test_parse_et_dump_xq32(self):
        script = parse(build_xq(b"XQ32", rle=False))
        self.assertEqual(script.magic, b"XQ32")
        self.assertEqual(script.var_count, 1)
        self.assertEqual(script.functions[0].name, "TestFn")
        self.assertEqual(script.symbols[0].target_inst, 1)
        text = dump(script)
        self.assertIn("fn TestFn(1 args)", text)
        self.assertIn("r0 = mov(42, 1.5f)", text)
        self.assertIn("@000@:", text)
        self.assertIn("log('Bonjour')", text)

    def test_accepte_xseq_et_rle(self):
        script = parse(build_xq(b"XSEQ", rle=True))
        self.assertEqual(script.magic, b"XSEQ")
        self.assertEqual(len(script.instructions), 2)

    def test_l5_rle_repetition(self):
        compressed = struct.pack("<I", (5 << 3) | 4) + bytes([0x82, 0xAB])
        self.assertEqual(decompress_l5(compressed), b"\xAB" * 5)

    def test_magie_invalide_rejetee(self):
        bad = b"NOPE" + build_xq()[4:]
        with self.assertRaises(XQError):
            parse(bad)

    def test_format_hash_et_ref(self):
        raw = bytearray(build_xq())
        script = parse(bytes(raw))
        from tools.xq import XQArg, format_arg

        self.assertEqual(format_arg(XQArg(ARG_REF, 4002), script), "g2")
        self.assertEqual(format_arg(XQArg(ARG_FUNC_NAME, 0), script), "TestFn")
        self.assertEqual(
            format_arg(XQArg(ARG_HASH, 0x12345678), script, {0x12345678: "WaitFrame"}),
            "WaitFrame",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
