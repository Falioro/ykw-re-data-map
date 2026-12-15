"""Tests unitaires et CLI du prédicteur Bingo-kai (`tools/crank_predict.py`).

Inclut la régression exacte bit-à-bit mesurée sur `before.bin -> after.bin`
(`docs/06-rng.md`) ainsi que des tests autonomes sur tables synthétiques.

    python -m unittest tests/test_crank_predict.py -v
"""

from __future__ import annotations

import contextlib
import io
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.capsule import PrizeList, TAG_BEGIN, TAG_END, TAG_ROW, prize_lists  # noqa: E402
from tools.crank_predict import (  # noqa: E402
    DAILY_COUNTER_OFFSET,
    SEC0E_BASE,
    TAG_CAPSULE_CONFIG_INFO,
    CapsuleReward,
    find_draws,
    load_plain_save,
    main,
    parse_capsule_rewards,
    parse_state_arg,
    predict_draws,
    read_crank_states,
    xorshift128_step,
)
from tools.yw_save import YWSaveError, encrypt  # noqa: E402


def _make_node(tag: int, fields: list[int]) -> bytes:
    pc = len(fields)
    nbytes = (pc + 3) // 4
    types = bytes([0x55] * nbytes)
    hdr = struct.pack("<IB", tag, pc) + types
    pad = (-len(hdr)) % 4
    return hdr + b"\x00" * pad + struct.pack(f"<{pc}I", *fields)


def _build_synthetic_capsule() -> bytes:
    nodes = bytearray()
    # Two CAPSULE_CONFIG_INFO entries
    nodes += _make_node(TAG_CAPSULE_CONFIG_INFO, [0x11111111, 0, 0xAAAA0001, 0, 1, 0, 0, 50, 30, 15, 5])
    nodes += _make_node(TAG_CAPSULE_CONFIG_INFO, [0x22222222, 1, 0xBBBB0002, 0, 3, 0, 40, 30, 20, 10, 0])
    # List 0 (drawable, total=100)
    nodes += _make_node(TAG_BEGIN, [0x9A89BF7C])
    nodes += _make_node(TAG_ROW, [0x11111111, 30])
    nodes += _make_node(TAG_ROW, [0x22222222, 70])
    nodes += _make_node(TAG_END, [])
    # List 1 (forced, total=1)
    nodes += _make_node(TAG_BEGIN, [0xBB3C89A3])
    nodes += _make_node(TAG_ROW, [0x11111111, 1])
    nodes += _make_node(TAG_END, [])

    header = struct.pack("<4I", 9, 0x10 + len(nodes), 0, 0)
    return header + bytes(nodes)


class TestXorshift128AndPredict(unittest.TestCase):
    def test_xorshift128_matches_measured_game_transition(self):
        # Preuve mesurée dans docs/06-rng.md : before.bin -> after.bin (slot 0)
        before = (0x90D79B96, 0xC35B4A19, 0x784BEEE9, 0x5A2273BC)
        after = xorshift128_step(before)
        self.assertEqual(after, (0xC35B4A19, 0x784BEEE9, 0x5A2273BC, 0x76055845))

    def test_predict_selects_cumulative_boundary_and_advances_state(self):
        plist = PrizeList(coin=0x9A89BF7C, offset=0, lots=((0x11, 30), (0x22, 70)))
        rewards = {
            0x11: CapsuleReward(0x11, False, 0xAA, 1, (0, 50, 30, 15, 5)),
            0x22: CapsuleReward(0x22, True, 0xBB, 2, (40, 30, 20, 10, 0)),
        }
        # w=29 -> roll = (29 % 100) + 1 = 30 -> exactement la frontière du lot 0x11
        draws = predict_draws(plist, rewards, (1, 2, 3, 29), count=2)
        self.assertEqual(len(draws), 2)
        self.assertEqual(draws[0].roll, 30)
        self.assertEqual(draws[0].reward_id, 0x11)
        self.assertEqual(draws[1].state_before, draws[0].state_after)

        # w=30 -> roll = 31 -> bascule sur le lot 0x22
        draws2 = predict_draws(plist, rewards, (1, 2, 3, 30), count=1)
        self.assertEqual(draws2[0].roll, 31)
        self.assertEqual(draws2[0].reward_id, 0x22)

    def test_predict_handles_forced_single_lot_and_zero_count(self):
        plist = PrizeList(coin=0xBB3C89A3, offset=0, lots=((0x99, 1),))
        draws = predict_draws(plist, {}, (1, 2, 3, 12345), count=2)
        self.assertEqual([d.roll for d in draws], [1, 1])
        self.assertEqual([d.reward_id for d in draws], [0x99, 0x99])
        self.assertEqual(predict_draws(plist, {}, (1, 2, 3, 4), count=0), [])

    def test_rejects_negative_count_or_empty_prize_list(self):
        plist = PrizeList(coin=0, offset=0, lots=((0x11, 100),))
        with self.assertRaises(ValueError):
            predict_draws(plist, {}, (1, 2, 3, 4), count=-1)
        with self.assertRaises(ValueError):
            predict_draws(PrizeList(coin=0, offset=0, lots=()), {}, (1, 2, 3, 4), count=1)


class TestSaveAndStateParsing(unittest.TestCase):
    def test_reads_32_states_from_encrypted_and_decrypted_save(self):
        body = bytearray(SEC0E_BASE + 32 * 16 + 16)
        struct.pack_into("<H", body, 0, 0xFFFE)
        expected = (0x90D79B96, 0xC35B4A19, 0x784BEEE9, 0x5A2273BC)
        struct.pack_into("<4I", body, SEC0E_BASE, *expected)

        # Déchiffré
        self.assertEqual(read_crank_states(load_plain_save(bytes(body)))[0], expected)
        # Chiffré
        enc = encrypt(bytes(body), 0x12DB84E3)
        self.assertEqual(read_crank_states(load_plain_save(enc))[0], expected)

    def test_rejects_corrupted_crc_and_short_save(self):
        body = bytearray(SEC0E_BASE + 32 * 16)
        enc = bytearray(encrypt(bytes(body), 0x12345678))
        enc[5] ^= 0xFF
        with self.assertRaises(YWSaveError):
            load_plain_save(bytes(enc))
        with self.assertRaises(ValueError):
            read_crank_states(b"\x00" * 100)

    def test_parse_state_arg(self):
        self.assertEqual(
            parse_state_arg("0x1, 2, 0x03, 4"),
            (1, 2, 3, 4),
        )
        with self.assertRaises(ValueError):
            parse_state_arg("1,2,3")


class TestCrankPredictCli(unittest.TestCase):
    def test_cli_predicts_from_encrypted_save_and_manual_state(self):
        cap = _build_synthetic_capsule()
        body = bytearray(SEC0E_BASE + 32 * 16 + 16)
        struct.pack_into("<H", body, 0, 0xFFFE)
        body[DAILY_COUNTER_OFFSET] = 2
        struct.pack_into("<4I", body, SEC0E_BASE, 1, 2, 3, 29)  # roll=30 -> 0x11111111
        enc = encrypt(bytes(body), 0x12DB84E3)

        with tempfile.TemporaryDirectory() as tmp:
            cap_p = Path(tmp) / "capsule_config.cfg.bin"
            save_p = Path(tmp) / "game1.yw"
            cap_p.write_bytes(cap)
            save_p.write_bytes(enc)

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = main(["--capsule", str(cap_p), "--save", str(save_p), "--all", "--count", "2"])
            self.assertEqual(rc, 0)
            text = out.getvalue()
            self.assertIn("tirages du jour (0x020C) : 2/3", text)
            self.assertIn("Pièce rouge", text)
            self.assertIn("0xAAAA0001", text)
            self.assertIn("Pièce saphir", text)

            out2 = io.StringIO()
            with contextlib.redirect_stdout(out2):
                rc2 = main(["--capsule", str(cap_p), "--state", "1,2,3,30", "--coin", "0", "--count", "1"])
            self.assertEqual(rc2, 0)
            self.assertIn("0xBBBB0002", out2.getvalue())

    def test_cli_returns_2_for_out_of_range_coin(self):
        cap = _build_synthetic_capsule()
        with tempfile.TemporaryDirectory() as tmp:
            cap_p = Path(tmp) / "capsule_config.cfg.bin"
            cap_p.write_bytes(cap)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = main(["--capsule", str(cap_p), "--state", "1,2,3,4", "--coin", "99"])
            self.assertEqual(rc, 2)

    def test_find_draws_matches_accent_insensitive_name_and_hex_hash(self):
        plist = PrizeList(coin=0x9A89BF7C, offset=0, lots=((0x11, 30), (0x22, 70)))
        rewards = {
            0x11: CapsuleReward(0x11, False, 0xAAAA0001, 1, (0, 50, 30, 15, 5)),
            0x22: CapsuleReward(0x22, True, 0xBBBB0002, 1, (40, 30, 20, 10, 0)),
        }
        yokai_names = {0xAAAA0001: "Camaïeul"}
        item_names = {0xBBBB0002: "Poupée d'or"}

        hits = find_draws(plist, rewards, (1, 2, 3, 29), "camaieul", item_names, yokai_names, max_search=10)
        self.assertTrue(hits)
        self.assertEqual(hits[0].step, 1)
        self.assertEqual(hits[0].reward_id, 0x11)

        hits_hex = find_draws(plist, rewards, (1, 2, 3, 30), "0xBBBB0002", item_names, yokai_names, max_search=5)
        self.assertTrue(hits_hex)
        self.assertEqual(hits_hex[0].step, 1)

        self.assertEqual(
            find_draws(plist, rewards, (1, 2, 3, 29), "introuvable", item_names, yokai_names, max_search=5),
            [],
        )

    def test_cli_find_searches_all_coins_by_default(self):
        cap = _build_synthetic_capsule()
        with tempfile.TemporaryDirectory() as tmp:
            cap_p = Path(tmp) / "capsule_config.cfg.bin"
            cap_p.write_bytes(cap)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = main([
                    "--capsule", str(cap_p),
                    "--state", "1,2,3,29",
                    "--find", "0xAAAA0001",
                    "--max-search", "5",
                ])
            self.assertEqual(rc, 0)
            self.assertIn("tirage #  1", out.getvalue())
            self.assertIn("Pièce rouge", out.getvalue())
            self.assertIn("Pièce saphir", out.getvalue())


@unittest.skipUnless(
    os.environ.get("YKW_DATA"),
    "YKW_DATA non défini : vérification sur le vrai capsule_config.cfg.bin ignorée",
)
class TestRealCapsuleRegression(unittest.TestCase):
    def test_measured_red_coin_draw_on_real_table(self):
        cap_path = Path(os.environ["YKW_DATA"]) / "capsule_config.cfg.bin"
        buf = cap_path.read_bytes()
        lists = prize_lists(buf)
        rewards = parse_capsule_rewards(buf)
        draws = predict_draws(
            lists[0],
            rewards,
            (0x90D79B96, 0xC35B4A19, 0x784BEEE9, 0x5A2273BC),
            count=1,
        )
        self.assertEqual(draws[0].roll, 93)
        self.assertEqual(draws[0].reward_id, 0x78357682)
        self.assertIsNotNone(draws[0].reward)
        self.assertEqual(draws[0].reward.target_hash, 0x144D2ED9)
        self.assertEqual(draws[0].state_after[3], 0x76055845)


if __name__ == "__main__":
    unittest.main(verbosity=2)
