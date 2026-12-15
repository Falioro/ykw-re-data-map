"""Prédit les prochains tirages du Bingo-kai (Crank-a-kai) de Yo-kai Watch 1 (EU).

Algorithme exact prouvé en `.code` (`0x0036F86C..0x0036F9DC`, `docs/06-rng.md`) :

- La section `0x0E` de `game1.yw` (`0x8470..0x8670`, 512 octets) stocke 32 états
  Xorshift128 de 16 octets `(x, y, z, w)` — un par liste de `capsule_config.cfg.bin`
  (`slot = 0..16`, à `0x8470 + 16 * slot`).
- Pour chaque tirage :
    1. `total = sum(poids)` (`100` pour une liste tirable, `1` pour un lot forcé)
    2. `roll = (w % total) + 1` (`0x0029F504`)
    3. Sélection du premier lot dont le poids cumulé est `>= roll`
    4. Avancement d'un pas Xorshift128 (`0x0029FC20`) :
       `t = x ^ (x << 11); t ^= t >> 8; nw = w ^ (w >> 19) ^ t; (y, z, w, nw)`

Exemples :

    python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --coin 0 --count 10
    python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --all --count 5
    python tools/crank_predict.py --capsule capsule_config.cfg.bin \\
        --state 0x90d79b96,0xc35b4a19,0x784beee9,0x5a2273bc --coin 0 --count 3
"""

from __future__ import annotations

import argparse
import struct
import sys
import unicodedata
import zlib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.capsule import PrizeList, prize_lists  # noqa: E402
from tools.cfgbin import CfgBinError, walk_nodes  # noqa: E402
from tools.items import read_items  # noqa: E402
from tools.yw_save import YWSaveError, decrypt  # noqa: E402

TAG_CAPSULE_CONFIG_INFO = 0x8E7C5F77
SEC0E_BASE = 0x8470
SEC0E_SLOTS = 32
DAILY_COUNTER_OFFSET = 0x020C

COIN_NAMES: dict[int, str] = {
    0x9A89BF7C: "Pièce rouge",
    0x0380EEC6: "Pièce jaune",
    0x7487DE50: "Pièce orange",
    0xEAE34BF3: "Pièce rose",
    0x9DE47B65: "Pièce verte",
    0x04ED2ADF: "Pièce bleue",
    0x73EA1A49: "Pièce mauve",
    0xE35507D8: "Pièce bleu ciel",
    0xBC514DBA: "Pièce d'euphorie",
    0xCB567D2C: "Pièce 5 étoiles",
    0x5BE960BD: "Pièce spéciale",
    0xBB3C89A3: "Pièce saphir",
    0xCC3BB935: "Pièce émeraude",
    0x525F2C96: "Pièce rubis",
    0x25581C00: "Pièce topaze",
    0x2235D819: "Pièce diamant",
    0x00000000: "Pièces de jeu 3DS",
}

State = tuple[int, int, int, int]


@dataclass(frozen=True)
class CapsuleReward:
    """Entrée `CAPSULE_CONFIG_INFO` (`52` o)."""

    reward_id: int
    is_item: bool
    target_hash: int
    quantity: int
    color_weights: tuple[int, int, int, int, int]


@dataclass(frozen=True)
class PredictedDraw:
    """Un tirage prédit et l'état Xorshift128 avant/après."""

    step: int
    roll: int
    total_weight: int
    reward_id: int
    weight: int
    reward: CapsuleReward | None
    state_before: State
    state_after: State


def xorshift128_step(state: State) -> State:
    """Avance un état Xorshift128 d'un cran (`0x0029FC20`)."""
    x, y, z, w = state
    t = (x ^ ((x << 11) & 0xFFFFFFFF)) & 0xFFFFFFFF
    t ^= t >> 8
    nw = (w ^ (w >> 19) ^ t) & 0xFFFFFFFF
    return (y & 0xFFFFFFFF, z & 0xFFFFFFFF, w & 0xFFFFFFFF, nw)


def parse_capsule_rewards(buf: bytes) -> dict[int, CapsuleReward]:
    """Parse les `359` entrées `CAPSULE_CONFIG_INFO` de `capsule_config.cfg.bin`."""
    rewards: dict[int, CapsuleReward] = {}
    for off, tag, pc in walk_nodes(buf):
        if tag == TAG_CAPSULE_CONFIG_INFO:
            if pc < 11:
                raise CfgBinError(f"CAPSULE_CONFIG_INFO à 0x{off:X} : {pc} champs (< 11)")
            hdr = (4 + 1 + ((pc + 3) // 4) + 3) & ~3
            vals = struct.unpack_from(f"<{pc}I", buf, off + hdr)
            rewards[vals[0]] = CapsuleReward(
                reward_id=vals[0],
                is_item=bool(vals[1]),
                target_hash=vals[2],
                quantity=vals[4],
                color_weights=(vals[6], vals[7], vals[8], vals[9], vals[10]),
            )
    return rewards


def read_crank_states(plain_save: bytes) -> list[State]:
    """Lit les `32` états Xorshift128 (section `0x0E`, `0x8470..0x8670`)."""
    needed = SEC0E_BASE + SEC0E_SLOTS * 16
    if len(plain_save) < needed:
        raise ValueError(
            f"sauvegarde trop courte pour la section 0x0E : {len(plain_save)} < {needed}"
        )
    return [
        struct.unpack_from("<4I", plain_save, SEC0E_BASE + slot * 16)
        for slot in range(SEC0E_SLOTS)
    ]


def load_plain_save(raw: bytes) -> bytes:
    """Accepte une sauvegarde `game1.yw` chiffrée ou déjà déchiffrée."""
    if len(raw) >= 2 and struct.unpack_from("<H", raw, 0)[0] == 0xFFFE:
        return raw
    plain, ok = decrypt(raw)
    if not ok:
        raise YWSaveError("CRC invalide (fichier corrompu ou format inattendu)")
    return plain


def predict_draws(
    prize_list: PrizeList,
    rewards: dict[int, CapsuleReward],
    state: State,
    count: int = 10,
) -> list[PredictedDraw]:
    """Prédit les `count` prochains tirages pour une liste de pièces donnée."""
    if count < 0:
        raise ValueError("count doit être >= 0")
    total = prize_list.total
    if total <= 0 or not prize_list.lots:
        raise ValueError("liste de lots vide ou de poids nul")

    draws: list[PredictedDraw] = []
    cur = state
    for step in range(1, count + 1):
        roll = (cur[3] % total) + 1
        acc = 0
        picked_id, picked_wt = prize_list.lots[-1]
        for rid, wt in prize_list.lots:
            acc += wt
            if acc >= roll:
                picked_id, picked_wt = rid, wt
                break
        nxt = xorshift128_step(cur)
        draws.append(
            PredictedDraw(
                step=step,
                roll=roll,
                total_weight=total,
                reward_id=picked_id,
                weight=picked_wt,
                reward=rewards.get(picked_id),
                state_before=cur,
                state_after=nxt,
            )
        )
        cur = nxt
    return draws


def _load_noun_table(path: Path) -> dict[int, str]:
    buf = path.read_bytes()
    str_off = struct.unpack_from("<I", buf, 4)[0]
    tag_noun = zlib.crc32(b"NOUN_INFO") & 0xFFFFFFFF
    out: dict[int, str] = {}
    for off, tag, pc in walk_nodes(buf):
        if tag == tag_noun and pc >= 6:
            hdr = (4 + 1 + ((pc + 3) // 4) + 3) & ~3
            vals = struct.unpack_from(f"<{pc}I", buf, off + hdr)
            so = vals[5]
            if so != 0xFFFFFFFF:
                end = buf.find(b"\x00", str_off + so)
                if end != -1:
                    out[vals[0]] = buf[str_off + so : end].decode("utf-8", "replace")
    return out


def _find_file(dirs: list[Path], filename: str) -> Path | None:
    for d in dirs:
        direct = d / filename
        if direct.is_file():
            return direct
        nested = d / filename / filename
        if nested.is_file():
            return nested
    return None


def load_names(dirs: list[Path]) -> tuple[dict[int, str], dict[int, str]]:
    """Résout optionnellement les noms FR d'objets et de Yo-kai depuis des `.cfg.bin`."""
    item_names: dict[int, str] = {}
    yokai_names: dict[int, str] = {}

    icfg_p = _find_file(dirs, "item_config_0.05d.cfg.bin")
    itxt_p = _find_file(dirs, "item_text_fr.cfg.bin")
    if icfg_p and itxt_p:
        nouns = _load_noun_table(itxt_p)
        icfg = icfg_p.read_bytes()
        for tname in ("ITEM_EQUIPMENT", "ITEM_CONSUME", "ITEM_IMPORTANT", "ITEM_CREATURE"):
            t = zlib.crc32(tname.encode()) & 0xFFFFFFFF
            for off, tag, pc in walk_nodes(icfg):
                if tag == t and pc >= 2:
                    hdr = (4 + 1 + ((pc + 3) // 4) + 3) & ~3
                    ih, nh = struct.unpack_from("<2I", icfg, off + hdr)
                    if nh in nouns:
                        item_names[ih] = nouns[nh]

    cp_p = _find_file(dirs, "chara_param_0.02.cfg.bin")
    cb_p = _find_file(dirs, "chara_base_0.04j.cfg.bin")
    ct_p = _find_file(dirs, "chara_text_fr.cfg.bin")
    if cp_p and cb_p and ct_p:
        nouns = _load_noun_table(ct_p)
        cb = cb_p.read_bytes()
        tag_yk = zlib.crc32(b"CHARA_BASE_YOKAI_INFO") & 0xFFFFFFFF
        tag_bs = zlib.crc32(b"CHARA_BASE_INFO") & 0xFFFFFFFF
        base_to_name: dict[int, str] = {}
        for off, tag, pc in walk_nodes(cb):
            if tag in (tag_yk, tag_bs) and pc >= 5:
                hdr = (4 + 1 + ((pc + 3) // 4) + 3) & ~3
                vals = struct.unpack_from(f"<{pc}I", cb, off + hdr)
                if vals[4] in nouns:
                    base_to_name[vals[0]] = nouns[vals[4]]
        cp = cp_p.read_bytes()
        for off, tag, pc in walk_nodes(cp):
            if tag == 0x4BC0A14A and pc >= 2:
                hdr = (4 + 1 + ((pc + 3) // 4) + 3) & ~3
                ph, bh = struct.unpack_from("<2I", cp, off + hdr)
                if bh in base_to_name:
                    yokai_names[ph] = base_to_name[bh]

    return item_names, yokai_names


def parse_state_arg(text: str) -> State:
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != 4:
        raise ValueError("--state attend 4 entiers séparés par des virgules (x,y,z,w)")
    vals = tuple(int(p, 0) & 0xFFFFFFFF for p in parts)
    return (vals[0], vals[1], vals[2], vals[3])


def _normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).casefold()


def find_draws(
    prize_list: PrizeList,
    rewards: dict[int, CapsuleReward],
    state: State,
    query: str,
    item_names: dict[int, str],
    yokai_names: dict[int, str],
    max_search: int = 200,
    max_hits: int = 3,
) -> list[PredictedDraw]:
    """Cherche les prochains tirages correspondant à `query` (nom FR ou hash hex)."""
    if max_search < 0 or max_hits < 0:
        raise ValueError("max_search et max_hits doivent être >= 0")
    q_norm = _normalize(query.strip())
    if not q_norm or max_hits == 0:
        return []
    q_hash: int | None = None
    if q_norm.startswith("0x"):
        try:
            q_hash = int(q_norm, 16) & 0xFFFFFFFF
        except ValueError:
            q_hash = None

    hits: list[PredictedDraw] = []
    for draw in predict_draws(prize_list, rewards, state, count=max_search):
        rew = draw.reward
        if q_hash is not None:
            if draw.reward_id == q_hash or (rew is not None and rew.target_hash == q_hash):
                hits.append(draw)
        elif rew is not None:
            lookup = item_names if rew.is_item else yokai_names
            label = lookup.get(rew.target_hash, "")
            if label and q_norm in _normalize(label):
                hits.append(draw)
        if len(hits) >= max_hits:
            break
    return hits


def _format_reward(
    draw: PredictedDraw,
    item_names: dict[int, str],
    yokai_names: dict[int, str],
) -> str:
    rew = draw.reward
    if rew is None:
        return f"Reward 0x{draw.reward_id:08X}"
    kind = "Objet" if rew.is_item else "Yo-kai"
    lookup = item_names if rew.is_item else yokai_names
    label = lookup.get(rew.target_hash, f"0x{rew.target_hash:08X}")
    qty = f" x{rew.quantity}" if rew.is_item and rew.quantity > 1 else ""
    return f"[{kind:6s}] {label}{qty} (0x{rew.target_hash:08X})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python tools/crank_predict.py",
        description="Prédit les prochains tirages du Bingo-kai (Crank-a-kai) de Yo-kai Watch 1 (EU).",
    )
    parser.add_argument("--capsule", required=True, type=Path, help="Chemin vers capsule_config.cfg.bin")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--save", type=Path, help="Sauvegarde game1.yw (chiffrée ou déchiffrée)")
    src.add_argument("--state", type=str, help="État Xorshift128 manuel : x,y,z,w")
    parser.add_argument("--coin", type=int, default=None, help="Index de la pièce (0..16, voir --all)")
    parser.add_argument("--all", action="store_true", help="Prédire pour les 17 pièces")
    parser.add_argument("--count", type=int, default=10, help="Nombre de tirages à prédire (défaut : 10)")
    parser.add_argument(
        "--find",
        type=str,
        default=None,
        help="Chercher un Yo-kai ou objet (nom FR insensible à la casse/accents, ou hash 0x...)",
    )
    parser.add_argument(
        "--max-search",
        type=int,
        default=200,
        help="Horizon maximal de recherche pour --find (défaut : 200 tirages par pièce)",
    )
    parser.add_argument(
        "--names-dir",
        type=Path,
        action="append",
        default=[],
        help="Dossier(s) contenant item_config/chara_param/text_fr pour afficher les noms FR",
    )
    args = parser.parse_args(argv)

    try:
        cap_buf = args.capsule.read_bytes()
        lists = prize_lists(cap_buf)
        rewards = parse_capsule_rewards(cap_buf)
    except (OSError, CfgBinError) as exc:
        print(f"erreur capsule : {exc}", file=sys.stderr)
        return 1

    owned_coins: dict[int, int] = {}
    daily_used: int | None = None
    states: list[State] | None = None
    manual_state: State | None = None

    try:
        if args.save is not None:
            plain = load_plain_save(args.save.read_bytes())
            states = read_crank_states(plain)
            if len(plain) > DAILY_COUNTER_OFFSET:
                daily_used = plain[DAILY_COUNTER_OFFSET]
            owned_coins = {ident: qty for _, ident, qty in read_items(plain)}
        else:
            manual_state = parse_state_arg(args.state)
    except (OSError, ValueError, YWSaveError) as exc:
        print(f"erreur état/sauvegarde : {exc}", file=sys.stderr)
        return 1

    if args.all or (args.find is not None and args.coin is None):
        indices = list(range(len(lists)))
    else:
        idx = 0 if args.coin is None else args.coin
        if not (0 <= idx < len(lists)):
            print(f"erreur : --coin doit être entre 0 et {len(lists) - 1}", file=sys.stderr)
            return 2
        indices = [idx]

    search_dirs = list(args.names_dir)
    if args.capsule.parent not in search_dirs:
        search_dirs.append(args.capsule.parent)
    item_names, yokai_names = load_names(search_dirs)

    if daily_used is not None:
        print(f"Bingo-kai · tirages du jour (0x020C) : {daily_used}/3")

    if args.find is not None:
        found_any = False
        for idx in indices:
            plist = lists[idx]
            st = states[idx] if states is not None else manual_state
            assert st is not None
            hits = find_draws(
                plist,
                rewards,
                st,
                args.find,
                item_names,
                yokai_names,
                max_search=args.max_search,
                max_hits=min(args.count, 5),
            )
            if not hits:
                continue
            found_any = True
            coin_label = item_names.get(plist.coin, COIN_NAMES.get(plist.coin, f"0x{plist.coin:08X}"))
            owned_str = f" · en sac : x{owned_coins.get(plist.coin, 0)}" if states is not None and plist.coin != 0 else ""
            print(f"\n[{idx:2d}] {coin_label} (0x{plist.coin:08X}){owned_str}")
            for d in hits:
                desc = _format_reward(d, item_names, yokai_names)
                print(f"  -> tirage #{d.step:3d}  roll={d.roll:3d}/{d.total_weight:<3d} ({d.weight:3d}%)  {desc}")
        if not found_any:
            print(f"Aucun résultat pour {args.find!r} dans les {args.max_search} prochains tirages.")
        return 0

    for idx in indices:
        plist = lists[idx]
        st = states[idx] if states is not None else manual_state
        assert st is not None
        coin_label = item_names.get(plist.coin, COIN_NAMES.get(plist.coin, f"0x{plist.coin:08X}"))
        owned_str = f" · en sac : x{owned_coins.get(plist.coin, 0)}" if states is not None and plist.coin != 0 else ""
        forced_str = " [lot forcé]" if not plist.drawable else ""
        print(f"\n[{idx:2d}] {coin_label} (0x{plist.coin:08X}){owned_str}{forced_str}")
        print(f"     état 0x{SEC0E_BASE + idx * 16:04X} = ({st[0]:08x}, {st[1]:08x}, {st[2]:08x}, {st[3]:08x})")
        draws = predict_draws(plist, rewards, st, count=args.count)
        for d in draws:
            desc = _format_reward(d, item_names, yokai_names)
            print(f"  #{d.step:2d}  roll={d.roll:3d}/{d.total_weight:<3d} ({d.weight:3d}%)  {desc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
