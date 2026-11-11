"""Extraction d'un fichier de l'archive ARC0 (`yw1_a.fa`).

L'index de l'archive donne, pour chaque fichier, sa taille et son offset. Cet
offset est **relatif au début de la zone de données**, pas au fichier :

    absolu = offset_index + 0x7CB78

C'est la correction qui a débloqué les extractions cassées — un `chara_param`
de 3 octets, un autre vide, et un `yokaispot_common` qui contenait en fait un
fragment de la révision `0.02`.

Le format de l'index est une ligne par fichier, séparée par des tabulations :

    taille <TAB> offset <TAB> chemin

    python tools/arc0_extract.py --archive yw1_a.fa --index arc0_index.txt \
        --name data/res/ability/chara_ability_0.02j.cfg.bin --out extrait/
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.cfgbin import has_footer  # noqa: E402

DATA_BASE = 0x7CB78
"""Début de la zone de données dans `yw1_a.fa`."""


class ArchiveError(ValueError):
    """L'index ou l'archive ne permet pas l'extraction demandée."""


@dataclass(frozen=True)
class Entry:
    """Une entrée d'index : un fichier, sa taille, son offset relatif."""

    name: str
    size: int
    offset: int

    @property
    def absolute(self) -> int:
        """Offset réel dans `yw1_a.fa`."""
        return self.offset + DATA_BASE


def read_index(path: str | Path) -> dict[str, Entry]:
    """Lit l'index et retourne les entrées, indexées par nom."""
    entries: dict[str, Entry] = {}
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) != 3:
            raise ArchiveError(f"ligne {number} : 3 champs attendus, {len(parts)} lus")
        size, offset, name = parts
        try:
            entry = Entry(name=name.strip(), size=int(size), offset=int(offset))
        except ValueError as exc:
            raise ArchiveError(f"ligne {number} : {exc}") from exc
        if entry.size <= 0:
            raise ArchiveError(f"ligne {number} : taille {entry.size}")
        entries[entry.name] = entry
    if not entries:
        raise ArchiveError(f"index vide : {path}")
    return entries


def read_entry(archive: str | Path, entry: Entry) -> bytes:
    """Lit les octets d'une entrée dans l'archive."""
    with Path(archive).open("rb") as handle:
        handle.seek(0, 2)
        total = handle.tell()
        if entry.absolute + entry.size > total:
            raise ArchiveError(
                f"{entry.name} : 0x{entry.absolute:X} + {entry.size} dépasse "
                f"l'archive (0x{total:X})"
            )
        handle.seek(entry.absolute)
        return handle.read(entry.size)


def extract(archive: str | Path, index: str | Path, name: str,
            out_dir: str | Path) -> tuple[Path, bytes]:
    """Extrait un fichier nommé et l'écrit dans `out_dir`."""
    entries = read_index(index)
    if name not in entries:
        raise ArchiveError(f"{name} absent de l'index")
    entry = entries[name]
    blob = read_entry(archive, entry)
    out = Path(out_dir) / Path(name).name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(blob)
    return out, blob


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--name", help="chemin complet dans l'archive")
    parser.add_argument("--out", type=Path, default=Path("extrait"))
    parser.add_argument("--list", action="store_true", help="lister les entrées et sortir")
    parser.add_argument("--grep", help="filtrer la liste sur une sous-chaîne")
    args = parser.parse_args(argv)

    try:
        entries = read_index(args.index)
    except (OSError, ArchiveError) as exc:
        print(f"erreur : {exc}", file=sys.stderr)
        return 1

    if args.list:
        for entry in sorted(entries.values(), key=lambda e: e.name):
            if args.grep and args.grep not in entry.name:
                continue
            print(f"{entry.size:>9}  0x{entry.absolute:08X}  {entry.name}")
        return 0

    if not args.name:
        parser.error("--name est requis sans --list")

    try:
        out, blob = extract(args.archive, args.index, args.name, args.out)
    except (OSError, ArchiveError) as exc:
        print(f"erreur : {exc}", file=sys.stderr)
        return 1

    print(f"{out} : {len(blob)} octets")
    print(f"pied T2b : {'oui' if has_footer(blob) else 'non'}")
    return 0 if has_footer(blob) else 3


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
