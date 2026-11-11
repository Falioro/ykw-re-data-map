"""Tests des listes de lots du Bingo-kai.

Deux listes sont construites à la main pour la lecture, puis la vraie structure
est vérifiée quand le fichier est présent (`YKW_DATA=/chemin/vers/fichiers_extraits`) :
**17 listes**, dont huit de 25 lots, une de 24, une de 21, deux de 17 et cinq
d'un seul lot.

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

from tools.capsule import (  # noqa: E402
    LIST_COUNT,
    TAG_BEGIN,
    TAG_END,
    TAG_ROW,
    prize_lists,
    read,
)
from tools.cfgbin import CfgBinError  # noqa: E402


def node(tag: int, fields: list[int]) -> bytes:
    size = (1 + (len(fields) + 3) // 4 + 3) // 4 * 4
    raw = bytearray(size)
    raw[0] = len(fields)
    for k in range(len(fields)):
        raw[1 + k // 4] |= 1 << ((k % 4) * 2)
    return (
        struct.pack("<I", tag)
        + bytes(raw)
        + b"".join(struct.pack("<I", value) for value in fields)
    )


def end_node() -> bytes:
    return struct.pack("<II", TAG_END, 0xFFFFFF00)


def build(payload: bytes, nodes: int) -> bytes:
    strings_at = 0x10 + len(payload)
    return struct.pack("<IIII", nodes, strings_at, 0, 0) + payload + b"\x00" * 8


def two_lists() -> bytes:
    payload = node(TAG_BEGIN, [0x11111111, 0, 2])
    payload += node(TAG_ROW, [0xAAAA0001, 60])
    payload += node(TAG_ROW, [0xAAAA0002, 40])
    payload += end_node()
    payload += node(TAG_BEGIN, [0x22222222, 0, 1])
    payload += node(TAG_ROW, [0xBBBB0001, 1])
    payload += end_node()
    return build(payload, nodes=7)


class TestPrizeLists(unittest.TestCase):
    def test_deux_listes(self):
        lists = prize_lists(two_lists())
        self.assertEqual(len(lists), 2)
        self.assertEqual(lists[0].coin, 0x11111111)
        self.assertEqual(lists[0].lots, ((0xAAAA0001, 60), (0xAAAA0002, 40)))
        self.assertEqual(lists[1].coin, 0x22222222)
        self.assertEqual(lists[1].lots, ((0xBBBB0001, 1),))

    def test_totaux(self):
        first, second = prize_lists(two_lists())
        self.assertEqual(first.total, 100)
        self.assertTrue(first.drawable)
        self.assertEqual(second.total, 1)
        self.assertFalse(second.drawable)

    def test_offsets_croissants(self):
        lists = prize_lists(two_lists())
        self.assertEqual(lists[0].offset, 0x10)
        self.assertGreater(lists[1].offset, lists[0].offset)


class TestRefus(unittest.TestCase):
    def test_lot_hors_liste(self):
        payload = node(TAG_ROW, [0xAAAA0001, 10]) + end_node()
        with self.assertRaises(CfgBinError):
            prize_lists(build(payload, nodes=2))

    def test_liste_non_fermee(self):
        payload = node(TAG_BEGIN, [1, 0, 1]) + node(TAG_ROW, [0xAAAA0001, 10])
        with self.assertRaises(CfgBinError):
            prize_lists(build(payload, nodes=2))

    def test_fin_sans_ouverture(self):
        payload = end_node()
        with self.assertRaises(CfgBinError):
            prize_lists(build(payload, nodes=1))

    def test_lot_sans_deux_champs(self):
        payload = node(TAG_BEGIN, [1, 0, 1]) + node(TAG_ROW, [7, 8, 9]) + end_node()
        with self.assertRaises(CfgBinError):
            prize_lists(build(payload, nodes=3))


@unittest.skipUnless(
    os.environ.get("YKW_DATA"),
    "YKW_DATA non défini : test sur le fichier du jeu ignoré",
)
class TestFichierReel(unittest.TestCase):
    def test_structure(self):
        lists = read(Path(os.environ["YKW_DATA"]) / "capsule_config.cfg.bin")
        self.assertEqual(len(lists), LIST_COUNT)
        self.assertEqual(
            [len(prize.lots) for prize in lists],
            [25] * 8 + [21] + [17] * 2 + [1] * 5 + [24],
        )
        self.assertEqual(sum(len(prize.lots) for prize in lists), 284)

    def test_sommes(self):
        lists = read(Path(os.environ["YKW_DATA"]) / "capsule_config.cfg.bin")
        for prize in lists:
            if len(prize.lots) == 1:
                self.assertEqual(prize.total, 1)
            else:
                self.assertEqual(prize.total, 100, f"liste à 0x{prize.offset:X}")

    def test_pieces_distinctes(self):
        lists = read(Path(os.environ["YKW_DATA"]) / "capsule_config.cfg.bin")
        coins = [prize.coin for prize in lists]
        self.assertEqual(len(set(coins)), len(coins))   # une liste par pièce


if __name__ == "__main__":
    unittest.main()
