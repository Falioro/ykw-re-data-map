"""Tests de `tools/validate.py`, sur des fichiers synthétiques.

Le validateur est l'outil que le README dit de lancer : il mérite d'être
vérifié comme les autres. Chaque contrôle est testé dans les deux sens — celui
qui passe et celui qui doit échouer — parce qu'un contrôle qui passe toujours
ne contrôle rien.

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.validate import Report, check_tree, num  # noqa: E402

TAG = 0xAAAA0001
BEGIN_TAG = 0xAAAA0000
END_TAG = 0xAAAA0002
COUNT = 3
STRIDE = 16


def descriptor(fields: int, count_word: int | None = None) -> bytes:
    """Octet de compte, puis 2 bits par champ, complétés à un mot."""
    size = (1 + (fields + 3) // 4 + 3) // 4 * 4
    raw = bytearray(size)
    raw[0] = fields if count_word is None else count_word
    for k in range(fields):
        raw[1 + k // 4] |= 1 << ((k % 4) * 2)
    return bytes(raw)


def node(tag: int, fields: list[int], *, count_word: int | None = None) -> bytes:
    return (
        struct.pack("<I", tag)
        + descriptor(len(fields), count_word)
        + b"".join(struct.pack("<I", value) for value in fields)
    )


def build(values: list[tuple[int, int]], *, end_word: int = 0xFFFFFF00,
          begin_count: int | None = None) -> bytes:
    """Un arbre : `_BEGIN`, une entrée de deux champs par valeur, puis la fin."""
    payload = node(BEGIN_TAG, [begin_count if begin_count is not None else len(values)])
    for first, second in values:
        payload += node(TAG, [first, second])
    payload += struct.pack("<II", END_TAG, end_word)

    total = len(values)
    strings_at = 0x10 + len(payload)
    return struct.pack("<IIII", total, strings_at, 0, 0) + payload + b"\x00" * 8


def spec(**overrides) -> dict:
    base = {
        "name": "TEST_TREE",
        "hash": f"0x{TAG:08X}",
        "count": COUNT,
        "entry_base": "0x1C",
        "stride": STRIDE,
        "hash_offset": 0,
        "checks": [],
    }
    base.update(overrides)
    return base


class TestReport(unittest.TestCase):
    def test_ok_et_ko(self):
        report = Report(quiet=True)
        report.expect(3, 3, "compte")
        report.expect(3, 4, "autre")
        self.assertEqual((report.ok, report.ko), (1, 1))

    def test_skip_n_est_pas_ko(self):
        report = Report(quiet=True)
        report.skipped("absent")
        self.assertEqual((report.ok, report.ko, report.skip), (0, 0, 1))


class TestCheckTree(unittest.TestCase):
    def test_arbre_conforme(self):
        report = Report(quiet=True)
        check_tree(build([(30, 70), (50, 50), (98, 2)]), spec(), report)
        self.assertEqual(report.ko, 0)
        self.assertGreaterEqual(report.ok, 3)

    def test_hash_absent(self):
        report = Report(quiet=True)
        check_tree(build([(30, 70)]), spec(hash="0xDEADBEEF"), report)
        self.assertGreaterEqual(report.ko, 1)

    def test_compte_faux(self):
        report = Report(quiet=True)
        check_tree(build([(30, 70)]), spec(count=4), report)
        self.assertGreaterEqual(report.ko, 1)

    def test_count_at(self):
        buf = build([(30, 70)])
        report = Report(quiet=True)
        check_tree(buf, spec(count=1, count_at="0x18"), report)
        self.assertEqual(report.ko, 0)

        report = Report(quiet=True)
        check_tree(buf, spec(count=1, count_at=None), report)
        self.assertEqual(report.ko, 0)

    def test_count_at_faux(self):
        buf = build([(30, 70)], begin_count=99)
        report = Report(quiet=True)
        check_tree(buf, spec(count=1, count_at="0x18"), report)
        self.assertGreaterEqual(report.ko, 1)


class TestChecks(unittest.TestCase):
    def test_sum_ok(self):
        report = Report(quiet=True)
        check_tree(
            build([(30, 70), (60, 40)]),
            spec(count=2, checks=[{"kind": "sum", "offset": "0x08", "count": 2, "expect": 100}]),
            report,
        )
        self.assertEqual(report.ko, 0)

    def test_sum_ko(self):
        report = Report(quiet=True)
        check_tree(
            build([(30, 60)]),
            spec(count=1, checks=[{"kind": "sum", "offset": "0x08", "count": 2, "expect": 100}]),
            report,
        )
        self.assertGreaterEqual(report.ko, 1)

    def test_separator_ok(self):
        report = Report(quiet=True)
        check_tree(
            build([(1, 2)]),
            spec(count=1, checks=[{"kind": "separator", "expect": "0xFFFFFF00"}]),
            report,
        )
        self.assertEqual(report.ko, 0)

    def test_separator_ko(self):
        report = Report(quiet=True)
        check_tree(
            build([(1, 2)], end_word=0x00000000),
            spec(count=1, checks=[{"kind": "separator", "expect": "0xFFFFFF00"}]),
            report,
        )
        self.assertGreaterEqual(report.ko, 1)

    def test_linear_ok(self):
        rows = [(1.0, 3.3), (2.0, 6.3)]
        buf = build([(0, 0)])
        # on remplace les deux entrées par des flottants A et B
        payload = node(BEGIN_TAG, [len(rows)])
        for a, b in rows:
            payload += (
                struct.pack("<I", TAG) + descriptor(2)
                + struct.pack("<ff", a, b)
            )
        payload += struct.pack("<II", END_TAG, 0xFFFFFF00)
        buf = struct.pack("<IIII", 2, 0x10 + len(payload), 0, 0) + payload + b"\x00" * 8

        report = Report(quiet=True)
        check_tree(
            buf,
            spec(count=2, checks=[{
                "kind": "linear", "a": "0x08", "b": "0x0C",
                "factor": 3.0, "offset": 0.3, "tolerance": 0.001, "min_matches": 2,
            }]),
            report,
        )
        self.assertEqual(report.ko, 0)

    def test_controle_inconnu(self):
        report = Report(quiet=True)
        check_tree(build([(1, 2)]), spec(count=1, checks=[{"kind": "magie"}]), report)
        self.assertGreaterEqual(report.ko, 1)


class TestNum(unittest.TestCase):
    def test_formes(self):
        self.assertEqual(num(359), 359)
        self.assertEqual(num("359"), 359)
        self.assertEqual(num("0x167"), 359)
        self.assertEqual(num("0X167"), 359)


if __name__ == "__main__":
    unittest.main()
