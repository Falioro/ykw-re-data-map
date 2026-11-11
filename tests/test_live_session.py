"""Tests de `tools/live_session.py`, sans émulateur.

Deux choses y méritent d'être verrouillées : la lecture des segments dans
l'exheader, et le filtre qui refuse une adresse non mappée — c'est lui qui
évite une lecture fautive, laquelle laissait la cible arrêtée et faisait mourir
l'émulateur. Le troisième test vérifie que `continue&` et `quit` restent les
deux derniers arguments : c'est ce qui garantit que la cible repart même si une
lecture échoue.

Un faux `.3ds` suffit : magie `NCSD`, pointeur de partition, magie `NCCH`, puis
l'exheader avec ses trois segments.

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

from tools.live_session import (  # noqa: E402
    DEFAULT_PORT,
    build_gdb_args,
    filter_addresses,
    read_segments,
)

NCSD_AT = 0x100
PARTITION_AT = 0x120
PARTITION = 0x200
EXHEADER = PARTITION + 0x200

TEXT = (0x00100000, 0x3C1)      # 0x00100000 .. 0x004C1000
READONLY = (0x00500000, 0x10)   # 0x00500000 .. 0x00510000
EMPTY = (0, 0)


def build_rom(*, signature: bytes = b"NCSD", ncch: bytes = b"NCCH",
              segments=(TEXT, READONLY, EMPTY)) -> bytes:
    """Assemble un NCSD minimal portant un exheader à la bonne place."""
    size = EXHEADER + 0x40
    buf = bytearray(size)
    buf[NCSD_AT:NCSD_AT + 4] = signature
    struct.pack_into("<II", buf, PARTITION_AT, PARTITION // 0x200, 0)
    buf[PARTITION + 0x100:PARTITION + 0x104] = ncch
    for offset, (address, pages) in zip((0x10, 0x20, 0x30), segments):
        struct.pack_into("<II", buf, EXHEADER + offset, address, pages)
    return bytes(buf)


class TestReadSegments(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def write(self, data: bytes) -> Path:
        path = Path(self.dir.name) / "jeu.3ds"
        path.write_bytes(data)
        return path

    def test_trois_segments_dont_un_vide(self):
        segments = read_segments(self.write(build_rom()))
        self.assertEqual([name for name, _, _ in segments], ["text", "read-only"])
        self.assertEqual(segments[0], ("text", 0x00100000, 0x004C1000))
        self.assertEqual(segments[1], ("read-only", 0x00500000, 0x00510000))

    def test_ce_que_le_jeu_declare_vraiment(self):
        rom = self.write(build_rom(segments=((0x00100000, 0x3C1), (0x00800000, 0), EMPTY)))
        self.assertEqual(len(read_segments(rom)), 1)

    def test_pas_un_ncsd(self):
        with self.assertRaises(ValueError):
            read_segments(self.write(build_rom(signature=b"NCCH")))

    def test_pas_de_ncch(self):
        with self.assertRaises(ValueError):
            read_segments(self.write(build_rom(ncch=b"XPCK")))


class TestFilterAddresses(unittest.TestCase):
    SEGMENTS = [("text", 0x00100000, 0x004C1000), ("read-only", 0x00500000, 0x00510000)]

    def test_dedans(self):
        kept, refused = filter_addresses(self.SEGMENTS, [0x00100050])
        self.assertEqual(kept, [(0x00100050, "text")])
        self.assertEqual(refused, [])

    def test_le_tas_lineaire_est_refuse(self):
        # l'adresse qui a fait tomber l'émulateur : lue avant que le tas existe
        kept, refused = filter_addresses(self.SEGMENTS, [0x08000000])
        self.assertEqual(kept, [])
        self.assertEqual(refused, [0x08000000])

    def test_bornes(self):
        kept, refused = filter_addresses(self.SEGMENTS, [0x00100000, 0x004C0FFF,
                                                         0x004C1000, 0x00510000])
        self.assertEqual([a for a, _ in kept], [0x00100000, 0x004C0FFF])
        self.assertEqual(refused, [0x004C1000, 0x00510000])

    def test_melange(self):
        kept, refused = filter_addresses(self.SEGMENTS, [0x00100050, 0x08000000, 0x00500000])
        self.assertEqual([name for _, name in kept], ["text", "read-only"])
        self.assertEqual(refused, [0x08000000])

    def test_aucun_segment(self):
        self.assertEqual(filter_addresses([], [0x00100000]), ([], [0x00100000]))


class TestBuildGdbArgs(unittest.TestCase):
    def test_la_cible_repart_toujours(self):
        args = build_gdb_args("gdb", DEFAULT_PORT, [(0x00100050, 8)])
        self.assertEqual(args[-4:], ["-ex", "continue&", "-ex", "quit"])

    def test_continue_reste_dernier_meme_sans_lecture(self):
        args = build_gdb_args("gdb", 4003, [])
        self.assertEqual(args[-4:], ["-ex", "continue&", "-ex", "quit"])

    def test_port_et_lectures(self):
        args = build_gdb_args("gdb", 4003, [(0x00100050, 8), (0x00200000, 4)])
        self.assertIn("target remote 127.0.0.1:4003", args)
        self.assertIn("x/8xw 0x00100050", args)
        self.assertIn("x/4xw 0x00200000", args)

    def test_lecture_en_dernier_avant_continue(self):
        args = build_gdb_args("gdb", DEFAULT_PORT, [(0x00100050, 8)])
        self.assertLess(args.index("x/8xw 0x00100050"), args.index("continue&"))


if __name__ == "__main__":
    unittest.main()
