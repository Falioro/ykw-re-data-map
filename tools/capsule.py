"""Les listes de lots du Bingo-kai (`capsule_config.cfg.bin`).

Le fichier ne contient pas une table de taux mais **dix-sept listes**, une par
type de pièce. Chacune s'ouvre sur `CAPSULE_RATE_DATA_BEGIN`, énumère des nœuds
`CAPSULE_RATE_DATA` (un `RewardID` puis un poids), et se ferme sur un marqueur.

Les poids des listes tirables somment à 100, donc ils sont directement des
probabilités. Les cinq listes à un seul lot pèsent `1` : ce sont des
récompenses forcées, pas des tirages.

    python tools/capsule.py capsule_config.cfg.bin
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.cfgbin import CfgBinError, u32, walk_nodes  # noqa: E402

TAG_BEGIN = 0x9B0BF14A
"""`crc32("CAPSULE_RATE_DATA_BEGIN")`."""

TAG_ROW = 0x6DE7D080
"""`crc32("CAPSULE_RATE_DATA")` : un lot, `RewardID` puis poids."""

TAG_END = 0x99DC9304
"""Marqueur de fin de liste."""

LIST_COUNT = 17
"""Nombre de listes mesuré sur la version européenne."""


@dataclass(frozen=True)
class PrizeList:
    """Une liste : la pièce qui l'ouvre et ses lots `(reward, poids)`."""

    coin: int
    offset: int
    lots: tuple[tuple[int, int], ...]

    @property
    def total(self) -> int:
        """Somme des poids : 100 pour une liste tirable, 1 pour un lot forcé."""
        return sum(weight for _, weight in self.lots)

    @property
    def drawable(self) -> bool:
        return self.total == 100


def prize_lists(buf: bytes) -> list[PrizeList]:
    """Lit les dix-sept listes, dans l'ordre du fichier.

    Lève `CfgBinError` si une liste s'ouvre sans se fermer, ou si un lot
    apparaît hors liste : dans les deux cas le parcours est désaligné.
    """
    lists: list[PrizeList] = []
    coin = None
    offset = 0
    lots: list[tuple[int, int]] = []

    for node_offset, tag, fields in walk_nodes(buf):
        if tag == TAG_BEGIN:
            if coin is not None:
                raise CfgBinError(f"liste ouverte à 0x{offset:X} jamais fermée")
            coin = u32(buf, node_offset + 8)
            offset = node_offset
            lots = []
        elif tag == TAG_ROW:
            if coin is None:
                raise CfgBinError(f"lot à 0x{node_offset:X} hors de toute liste")
            if fields != 2:
                raise CfgBinError(
                    f"lot à 0x{node_offset:X} : {fields} champs, 2 attendus"
                )
            lots.append((u32(buf, node_offset + 8), u32(buf, node_offset + 12)))
        elif tag == TAG_END:
            if coin is None:
                raise CfgBinError(f"fin de liste à 0x{node_offset:X} sans ouverture")
            lists.append(PrizeList(coin=coin, offset=offset, lots=tuple(lots)))
            coin = None

    if coin is not None:
        raise CfgBinError("dernière liste non fermée")
    return lists


def read(path: str | Path) -> list[PrizeList]:
    return prize_lists(Path(path).read_bytes())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage : python tools/capsule.py capsule_config.cfg.bin", file=sys.stderr)
        return 2
    try:
        lists = read(argv[1])
    except (OSError, CfgBinError) as exc:
        print(f"erreur : {exc}", file=sys.stderr)
        return 1

    print("  #   offset   pièce        lots  somme")
    for index, prize in enumerate(lists):
        print(
            f"{index:>3}  0x{prize.offset:05X}  {prize.coin:08x}  "
            f"{len(prize.lots):>4}  {prize.total:>5}"
        )
    forced = sum(1 for prize in lists if not prize.drawable)
    print(f"{len(lists)} listes, {sum(len(p.lots) for p in lists)} lots, {forced} forcée(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
