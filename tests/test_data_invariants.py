"""Tests d'invariants sur les fichiers du jeu, sans émulateur.

Ces tests ne vérifient pas du code mais des **mesures** : ce que les pages
affirment sur `chara_param`, `chara_base`, `chara_ability` et le générateur
aléatoire. Ils s'ignorent quand les fichiers ne sont pas là.

    YKW_DATA=/chemin/vers/fichiers_extraits YKW_CODE=/chemin/code.bin \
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

from tools.cfgbin import node_size, u32, walk_nodes  # noqa: E402

BASE = 0x00100000
DATA = Path(os.environ["YKW_DATA"]) if os.environ.get("YKW_DATA") else None
CODE = Path(os.environ["YKW_CODE"]) if os.environ.get("YKW_CODE") else None
"""`None` plutôt que `Path("")` : `Path("")` vaut `.`, qui est toujours un
dossier, donc les gardes passaient et la suite échouait au lieu de s'ignorer
quand le dossier n'était simplement pas indiqué."""


def game_file(name: str) -> Path:
    """Le fichier, à la racine du dossier de données ou dans `extracted/`."""
    extracted = DATA / "extracted" / name
    return extracted if extracted.is_file() else DATA / name


def param(buf: bytes) -> list[list[int]]:
    """Les 50 champs des 394 entrées, plus le palier de chacune."""
    out = []
    for index in range(394):
        offset = 0x1C + index * 220
        out.append([buf[offset + 0x34]] + [u32(buf, offset + 0x14 + 4 * k) for k in range(50)])
    return out


def tree(buf: bytes, tag: int) -> list[tuple[int, int]]:
    """`(offset des valeurs, nombre de champs)` des nœuds d'un arbre."""
    found = []
    for offset, node_tag, fields in walk_nodes(buf):
        if node_tag == tag:
            found.append((offset + node_size(fields) - 4 * fields, fields))
    return found


@unittest.skipUnless(DATA and DATA.is_dir(), "YKW_DATA non défini")
class TestCharaParam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.buf = game_file("chara_param_0.01.cfg.bin").read_bytes()
        cls.rows = param(cls.buf)

    def test_forme(self):
        self.assertEqual(len(self.rows), 394)
        self.assertEqual(len(list(walk_nodes(self.buf))), 700)

    def test_param_hash_uniques(self):
        hashes = [row[1] for row in self.rows]
        self.assertEqual(len(set(hashes)), 394)

    def test_tribus(self):
        self.assertEqual({row[3] for row in self.rows}, {0, 1, 2, 3, 4, 5, 6, 7, 8})

    def test_descripteur_huit_echelles(self):
        ladders = {row[28] >> 8 for row in self.rows if row[28] >> 8}
        self.assertEqual(len(ladders), 7)
        for ladder in ladders:
            nibbles = [(ladder >> shift) & 0xF for shift in (16, 12, 8, 4, 0)]
            self.assertTrue(all(1 <= n <= 8 for n in nibbles), hex(ladder))

    def test_boss_sans_classe(self):
        boss = [row for row in self.rows if row[0] == 0]
        self.assertEqual(len(boss), 97)
        self.assertTrue(all(row[28] == 0 for row in boss))


@unittest.skipUnless(DATA and DATA.is_dir(), "YKW_DATA non défini")
class TestJoins(unittest.TestCase):
    def test_base(self):
        base = game_file("chara_base_0.02d.cfg.bin").read_bytes()
        keys = {u32(base, offset) for offset, _ in tree(base, 0x247BF9EA)}
        self.assertEqual(len(keys), 263)
        buf = game_file("chara_param_0.01.cfg.bin").read_bytes()
        joined = sum(1 for i in range(394) if u32(buf, 0x1C + i * 220 + 0x18) in keys)
        self.assertEqual(joined, 366)

    def test_ability(self):
        ability = game_file("chara_ability_0.02j.cfg.bin").read_bytes()
        keys = set()
        for tag in (0x2CB901EE, 0x2C7C6AE7):
            keys |= {u32(ability, offset) for offset, _ in tree(ability, tag)}
        self.assertEqual(len(keys), 212)
        buf = game_file("chara_param_0.01.cfg.bin").read_bytes()
        values = [u32(buf, 0x1C + i * 220 + 0x84) for i in range(394)]
        non_zero = [v for v in values if v]
        self.assertEqual(len(non_zero), 262)
        self.assertTrue(all(v in keys for v in non_zero))


@unittest.skipUnless(CODE and CODE.is_file(), "YKW_CODE non défini")
class TestGenerateur(unittest.TestCase):
    def test_constantes(self):
        code = CODE.read_bytes()
        # ldr r1, [pc] ; ldr r3, [pc] ; ldr r2, [pc] : etat, a, c
        self.assertEqual(u32(code, 0x303E88 - BASE), 0x005DD4A8)
        self.assertEqual(u32(code, 0x303E8C - BASE), 1664525)
        self.assertEqual(u32(code, 0x303E90 - BASE), 1013904223)

    def test_forme(self):
        code = CODE.read_bytes()
        # mla r2, r0, r3, r2  puis  str r2, [r1]  puis  lsr r0, r2, #16
        word = u32(code, 0x303E78 - BASE)
        self.assertEqual(word & 0xFFF000F0, 0xE0200293 & 0xFFF000F0)
        self.assertEqual(u32(code, 0x303E80 - BASE), 0xE1A00822)


if __name__ == "__main__":
    unittest.main()
