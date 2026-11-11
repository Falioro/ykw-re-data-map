"""Arborescence de sections d'une sauvegarde Yo-kai Watch 1.

`game1.yw` déchiffré n'est pas une suite d'offsets magiques : c'est un arbre de
sections, chacune encadrée par deux marqueurs.

    ouverture (8 octets) : u16 0xFFFE, u16 flags, u8 id, u24 taille
    données              : `taille` octets à partir de +8
    fermeture (4 octets) : u16 0xFEFF, juste après les données

Les sections `0xF1`, `0xF3`, `0x03` et `0x08` contiennent d'autres sections ;
les autres portent des données.

La fermeture tombe exactement à `offset + 8 + taille`. C'est le contrôle qui
attrape un décalage d'un seul octet, et il vaut mieux que n'importe quel
offset recopié : il se vérifie tout seul.

    python tools/yw_sections.py game1.dec.bin
"""

from __future__ import annotations

import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

OPEN = 0xFFFE
CLOSE = 0xFEFF
HEADER = 8
"""Ouverture : marqueur, flags, id, taille."""
FOOTER = 4
"""Fermeture : marqueur et flags."""

CONTAINERS = frozenset({0xF1, 0xF3, 0x03, 0x08})
"""Sections dont les données sont elles-mêmes des sections. Mesuré sur `game1`."""

MAX_DEPTH = 8


class SaveError(ValueError):
    """Le tampon ne respecte pas la structure attendue."""


@dataclass(frozen=True)
class Section:
    """Une section et, le cas échéant, celles qu'elle contient."""

    offset: int
    section_id: int
    flags: int
    size: int
    children: tuple["Section", ...] = field(default_factory=tuple)

    @property
    def data_offset(self) -> int:
        return self.offset + HEADER

    @property
    def end(self) -> int:
        """Offset de la fermeture."""
        return self.offset + HEADER + self.size

    @property
    def next_offset(self) -> int:
        """Offset de la section suivante, au même niveau."""
        return self.end + FOOTER

    def walk(self) -> Iterator["Section"]:
        """Parcourt la section et toutes ses descendantes."""
        yield self
        for child in self.children:
            yield from child.walk()


def u16(buf: bytes, offset: int) -> int:
    if offset < 0 or offset + 2 > len(buf):
        raise SaveError(f"lecture de 2 octets à 0x{offset:X} hors du tampon")
    return struct.unpack_from("<H", buf, offset)[0]


def u32(buf: bytes, offset: int) -> int:
    if offset < 0 or offset + 4 > len(buf):
        raise SaveError(f"lecture de 4 octets à 0x{offset:X} hors du tampon")
    return struct.unpack_from("<I", buf, offset)[0]


def _parse_level(buf: bytes, start: int, stop: int, depth: int) -> list[Section]:
    """Lit les sections d'un niveau, de `start` à `stop`."""
    if depth > MAX_DEPTH:
        raise SaveError(f"profondeur {depth} : structure récursive inattendue")

    sections: list[Section] = []
    offset = start
    while offset + HEADER <= stop:
        head = u32(buf, offset)
        if (head & 0xFFFF) != OPEN:
            raise SaveError(
                f"marqueur d'ouverture 0x{OPEN:04X} attendu à 0x{offset:X}, "
                f"lu 0x{head & 0xFFFF:04X}"
            )
        flags = head >> 16
        body = u32(buf, offset + 4)
        section_id = body & 0xFF
        size = body >> 8

        section = Section(offset=offset, section_id=section_id, flags=flags, size=size)
        if section.end + FOOTER > stop:
            raise SaveError(
                f"section 0x{section_id:02X} à 0x{offset:X} : données jusqu'à "
                f"0x{section.end:X}, au-delà de la fin (0x{stop:X})"
            )
        marker = u16(buf, section.end)
        if marker != CLOSE:
            raise SaveError(
                f"fermeture 0x{CLOSE:04X} attendue à 0x{section.end:X}, "
                f"lu 0x{marker:04X} — taille ou offset faux"
            )

        if section_id in CONTAINERS:
            children = _parse_level(buf, section.data_offset, section.end, depth + 1)
            section = Section(
                offset=offset,
                section_id=section_id,
                flags=flags,
                size=size,
                children=tuple(children),
            )
        sections.append(section)
        offset = section.next_offset
    return sections


def parse(buf: bytes) -> list[Section]:
    """Lit les sections de premier niveau d'une sauvegarde déchiffrée."""
    if not buf:
        raise SaveError("tampon vide")
    return _parse_level(buf, 0, len(buf), 0)


def read(path: str | Path) -> list[Section]:
    """Comme `parse`, depuis un fichier."""
    return parse(Path(path).read_bytes())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage : python tools/yw_sections.py <sauvegarde déchiffrée>", file=sys.stderr)
        return 2
    try:
        sections = read(argv[1])
    except (OSError, SaveError) as exc:
        print(f"erreur : {exc}", file=sys.stderr)
        return 1

    print("offset    id    taille      fin       imbrique")
    total = 0
    for section in sections:
        for depth, node in _depth_walk(section, 0):
            total += 1
            indent = "  " * depth
            print(
                f"{indent}0x{node.offset:06X}  0x{node.section_id:02X} "
                f"{node.size:>9}  0x{node.end:06X}"
            )
    print(f"{total} sections, toutes refermées sur 0x{CLOSE:04X}")
    return 0


def _depth_walk(section: Section, depth: int) -> Iterator[tuple[int, Section]]:
    yield depth, section
    for child in section.children:
        yield from _depth_walk(child, depth + 1)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
