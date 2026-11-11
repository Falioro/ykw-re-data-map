"""Table `CHARA_FRIEND_RATE_INFO` de Yo-kai Watch 1.

La table est un arbre CfgBin secondaire de `chara_param_0.01.cfg.bin`
(105 488 octets sur la version européenne). Elle est encadrée par deux nœuds
marqueurs et contient neuf lignes, une par classe de recrutement :

    CHARA_FRIEND_RATE_INFO_BEGIN   0x1982C   1 champ (valeur 9)
    CHARA_FRIEND_RATE_INFO[0..8]   0x19838   9 nœuds de 44 octets
    CHARA_FRIEND_RATE_INFO_END     0x199C4   marqueur, sans champ

Un nœud fait 8 + 9 x 4 = 44 octets : tag CRC32, descripteur de type, puis neuf
int32 signés. Le descripteur `0x01555509` se lit `param_count = 9` et neuf
paramètres `Int` — c'est un contrôle gratuit contre un décalage de quelques
octets.

La ligne 0 a un dénominateur nul. C'est la classe des Yo-kai non recrutables,
et c'est la donnée qui les exclut : `IsDesireFriend` refuse un taux dont le
dénominateur est zéro, il n'a pas de liste d'exceptions.

Les noms de champs viennent de `MyTags` et ne sont pas tous vérifiés ; les six
premiers sont confirmés par les valeurs (voir `docs/07-friend-rate.md`).

    python tools/friend_rate.py chara_param_0.01.cfg.bin
"""

from __future__ import annotations

import struct
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.cfgbin import CfgBinError, u32  # noqa: E402

TAG_BEGIN = 0x73B6998C
"""`zlib.crc32(b"CHARA_FRIEND_RATE_INFO_BEGIN")`."""

TAG_ROW = 0x9DC1AD51
"""`zlib.crc32(b"CHARA_FRIEND_RATE_INFO")`."""

TAG_END = 0x257EC7C3
"""`zlib.crc32(b"CHARA_FRIEND_RATE_INFO_END")`."""

BEGIN_SIZE = 12
"""Nœud d'ouverture : tag, descripteur, valeur (`9`, le nombre de classes)."""

ROW_SIZE = 44
"""Nœud de classe : tag, descripteur, neuf int32."""

END_SIZE = 8
"""Nœud de fermeture : tag et marqueur `0xFFFFFF00`, sans champ."""

ROW_DESCRIPTOR = 0x01555509
"""`param_count = 9`, neuf paramètres `Int` (2 bits chacun, complétés à 0xFF)."""

END_DESCRIPTOR = 0xFFFFFF00
"""Marqueur de fin d'arbre, le même que celui décrit dans `tools/cfgbin.py`."""

CLASS_COUNT = 9

DENOMINATORS = (0, 8, 16, 32, 64, 128, 256, 512, 1024)
"""Dénominateurs attendus, ligne par ligne. `0` = classe non recrutable."""


@dataclass(frozen=True)
class FriendRate:
    """Une ligne de la table.

    `tier` est l'index de la ligne, qui est aussi la valeur lue à `+0x34` dans
    un enregistrement de `CHARA_PARAM_INFO`.
    """

    tier: int
    denominator: int
    food: tuple[int, int, int, int]
    popularity: int
    unpopularity: int
    blue_wisp: int
    golden_wisp: int
    offset: int

    @property
    def recruitable(self) -> bool:
        return self.denominator != 0

    @property
    def base_rate(self) -> str:
        return f"1/{self.denominator}" if self.recruitable else "non recrutable"


def find_u32(buf: bytes, value: int, start: int = 0) -> int:
    """Premier offset de `value` en little-endian, ou -1."""
    return buf.find(struct.pack("<I", value), start)


def _marker(buf: bytes, value: int, what: str) -> int:
    offset = find_u32(buf, value)
    if offset < 0:
        raise CfgBinError(
            f"{what} (0x{value:08X}) absent : ce n'est pas chara_param, "
            "ou l'arbre a été extrait à un autre offset"
        )
    return offset


def parse(buf: bytes) -> list[FriendRate]:
    """Lit la table entière et vérifie sa structure.

    Les trois contrôles — nombre de lignes, descripteurs, dénominateurs — sont
    ceux qui distinguent une lecture correcte d'un décalage d'un octet.
    """
    begin = _marker(buf, TAG_BEGIN, "marqueur d'ouverture")
    declared = u32(buf, begin + 8)
    if declared != CLASS_COUNT:
        raise CfgBinError(
            f"l'arbre annonce {declared} classes, {CLASS_COUNT} attendues"
        )

    rows: list[FriendRate] = []
    offset = begin + BEGIN_SIZE
    while offset + ROW_SIZE <= len(buf) and u32(buf, offset) == TAG_ROW:
        if u32(buf, offset + 4) != ROW_DESCRIPTOR:
            raise CfgBinError(
                f"descripteur 0x{u32(buf, offset + 4):08X} à 0x{offset:X}, "
                f"0x{ROW_DESCRIPTOR:08X} attendu — décalage probable"
            )
        values = struct.unpack_from("<9i", buf, offset + 8)
        rows.append(
            FriendRate(
                tier=len(rows),
                denominator=values[0],
                food=values[1:5],
                popularity=values[5],
                unpopularity=values[6],
                blue_wisp=values[7],
                golden_wisp=values[8],
                offset=offset,
            )
        )
        offset += ROW_SIZE

    if len(rows) != CLASS_COUNT:
        raise CfgBinError(f"{len(rows)} lignes lues, {CLASS_COUNT} attendues")

    end = offset
    if end + END_SIZE > len(buf) or u32(buf, end) != TAG_END:
        raise CfgBinError(
            f"marqueur de fermeture attendu à 0x{end:X}, "
            f"lu 0x{u32(buf, end):08X}"
        )
    if u32(buf, end + 4) != END_DESCRIPTOR:
        raise CfgBinError(
            f"fin d'arbre 0x{u32(buf, end + 4):08X} à 0x{end + 4:X}, "
            f"0x{END_DESCRIPTOR:08X} attendu"
        )

    observed = tuple(row.denominator for row in rows)
    if observed != DENOMINATORS:
        raise CfgBinError(
            f"dénominateurs {observed}, {DENOMINATORS} attendus — "
            "les lignes ne sont pas celles de la version européenne"
        )
    return rows


def read(path: str | Path) -> list[FriendRate]:
    """Comme `parse`, depuis un fichier."""
    return parse(Path(path).read_bytes())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2

    try:
        rows = read(argv[1])
    except (OSError, CfgBinError) as exc:
        print(f"erreur : {exc}", file=sys.stderr)
        return 1

    print("classe  dénom.  taux            nourriture 1..4          symp.  antip.  off")
    for row in rows:
        food = "/".join(f"{value:>4}" for value in row.food)
        print(
            f"{row.tier:>6}  {row.denominator:>6}  {row.base_rate:<14} {food:<22} "
            f"{row.popularity:>5}  {row.unpopularity:>6}  0x{row.offset:X}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
