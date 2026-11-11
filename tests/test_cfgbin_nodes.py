"""Tests de la taille des nœuds et du parcours d'un CfgBin.

La formule est vérifiée sur les sept tailles réellement rencontrées dans le jeu,
puis sur un fichier synthétique à trois arbres. Un test facultatif la passe sur
`capsule_config` : 681 nœuds, qui doivent s'arrêter pile sur l'offset de table
de chaînes (`YKW_DATA=/chemin/vers/fichiers_extraits`).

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
    FOOTER_MAGIC,
    CfgBinError,
    has_footer,
    node_size,
    u32,
    walk_nodes,
)

# Tailles mesurées dans le jeu : (champs, octets).
KNOWN_SIZES = (
    (0, 8),      # marqueur de fin d'arbre
    (1, 12),     # nœud `_BEGIN`
    (2, 16),     # CAPSULE_RATE_DATA
    (3, 20),     # ENC_CHR_PRM_INFO
    (11, 52),    # CAPSULE_CONFIG_INFO
    (50, 220),   # CHARA_PARAM_INFO, révision 0.01
    (51, 224),   # CHARA_PARAM_INFO, révision 0.02
)


def node(tag: int, fields: list[int]) -> bytes:
    """Construit un nœud complet : tag, descripteur, puis les champs."""
    count = len(fields)
    type_bytes = (1 + (count + 3) // 4 + 3) // 4 * 4
    descriptor = bytearray(type_bytes)
    descriptor[0] = count
    for k in range(count):
        descriptor[1 + k // 4] |= 1 << ((k % 4) * 2)   # type `Int` partout
    body = struct.pack("<I", tag) + bytes(descriptor)
    return body + b"".join(struct.pack("<I", value) for value in fields)


def build(nodes: list[tuple[int, list[int]]], padding: int = 0) -> bytes:
    """Assemble un CfgBin : en-tête de 16 octets, nœuds, puis table de chaînes."""
    payload = b"".join(node(tag, fields) for tag, fields in nodes)
    strings_at = 0x10 + len(payload) + padding
    header = struct.pack("<IIII", len(nodes), strings_at, 0, 0)
    return header + payload + b"\x00" * (padding + 8)


class TestNodeSize(unittest.TestCase):
    def test_tailles_connues(self):
        for fields, size in KNOWN_SIZES:
            self.assertEqual(node_size(fields), size, f"{fields} champs")

    def test_monotone(self):
        sizes = [node_size(n) for n in range(0, 200)]
        self.assertEqual(sizes, sorted(sizes))
        self.assertTrue(all(b > a for a, b in zip(sizes, sizes[1:])))

    def test_alignement(self):
        for fields in range(0, 130):
            self.assertEqual(node_size(fields) % 4, 0)

    def test_champs_negatifs(self):
        with self.assertRaises(CfgBinError):
            node_size(-1)


class TestWalk(unittest.TestCase):
    def test_trois_arbres(self):
        buf = build([
            (0xAAAA0001, [3]),            # _BEGIN, 1 champ
            (0xAAAA0002, [10, 20]),       # 2 entrées de 2 champs
            (0xAAAA0002, [30, 40]),
            (0xAAAA0003, []),             # fin d'arbre, 0 champ
        ])
        found = list(walk_nodes(buf))
        self.assertEqual(
            [(tag, fields) for _, tag, fields in found],
            [(0xAAAA0001, 1), (0xAAAA0002, 2), (0xAAAA0002, 2), (0xAAAA0003, 0)],
        )
        self.assertEqual(found[0][0], 0x10)
        self.assertEqual(found[1][0] - found[0][0], 12)

    def test_arret_sur_la_table_des_chaines(self):
        buf = build([(0xBBBB0001, [1, 2, 3])])
        found = list(walk_nodes(buf))
        self.assertEqual(len(found), 1)
        last = found[-1][0] + node_size(found[-1][2])
        self.assertEqual(last, u32(buf, 0x04))

    def test_padding_ignore(self):
        for padding in (0, 4, 64):
            found = list(walk_nodes(build([(0xCCCC0001, [7])], padding=padding)))
            self.assertEqual(len(found), 1)

    def test_noeud_qui_deborde(self):
        buf = bytearray(build([(0xDDDD0001, [1, 2, 3])]))
        struct.pack_into("<I", buf, 4, 0x10 + 8)   # table annoncée trop tôt
        with self.assertRaises(CfgBinError):
            list(walk_nodes(bytes(buf)))

    def test_table_au_dela_du_fichier(self):
        buf = bytearray(build([(0xEEEE0001, [1])]))
        struct.pack_into("<I", buf, 4, len(buf) + 0x100)
        with self.assertRaises(CfgBinError):
            list(walk_nodes(bytes(buf)))

    def test_entete_tronque(self):
        with self.assertRaises(CfgBinError):
            list(walk_nodes(b"\x00" * 8))


class TestFooter(unittest.TestCase):
    """Le pied T2b : magie `01 74 32 62` à `len - 0x10`."""

    def test_present(self):
        buf = build([(0xAAAA0001, [1])])
        buf = buf[:-0x10] + struct.pack("<I", FOOTER_MAGIC) + b"\xff" * 12
        self.assertTrue(has_footer(buf))

    def test_absent(self):
        self.assertFalse(has_footer(build([(0xAAAA0001, [1])])))

    def test_trop_court(self):
        self.assertFalse(has_footer(b"\x00" * 0x10))


@unittest.skipUnless(
    os.environ.get("YKW_DATA"),
    "YKW_DATA non défini : test sur les fichiers du jeu ignoré",
)
class TestFichiersReels(unittest.TestCase):
    def test_capsule_config(self):
        path = Path(os.environ["YKW_DATA"]) / "capsule_config.cfg.bin"
        buf = path.read_bytes()
        nodes = list(walk_nodes(buf))
        self.assertEqual(len(nodes), 681)
        self.assertEqual(nodes[-1][0] + node_size(nodes[-1][2]), u32(buf, 0x04))

    def test_chara_param(self):
        path = Path(os.environ["YKW_DATA"]) / "chara_param_0.01.cfg.bin"
        nodes = list(walk_nodes(path.read_bytes()))
        self.assertEqual(len(nodes), 700)

    def test_les_trois_fichiers_ont_le_pied(self):
        for name in ("capsule_config.cfg.bin", "chara_param_0.01.cfg.bin",
                     "enc_chr_act_prm.cfg.bin"):
            buf = (Path(os.environ["YKW_DATA"]) / name).read_bytes()
            self.assertTrue(has_footer(buf), name)


if __name__ == "__main__":
    unittest.main()
