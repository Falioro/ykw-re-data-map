"""Extraction d'un fichier de l'archive ARC0 (`yw1_a.fa`).

L'archive porte un en-tête `ARC0` de 0x48 octets suivi de quatre tables
(dont trois compressées en L5CC) : dossiers, hachages des dossiers, entrées
de fichiers et table de chaînes CP932. Chaque offset d'entrée est **relatif au
début de la zone de données** (`data_offset`, `0x7CB78` pour `yw1_a.fa`) :

    absolu = offset_entrée + 0x7CB78

Le décodeur autonome lit ces tables directement depuis `--archive` sans fichier
d'index externe. L'option `--index` reste acceptée pour relire un fichier texte
existant (`taille <TAB> offset <TAB> chemin`) :

    python tools/arc0_extract.py --archive yw1_a.fa \\
        --name data/res/ability/chara_ability_0.02j.cfg.bin --out extrait/
"""

from __future__ import annotations

import argparse
import struct
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.cfgbin import has_footer  # noqa: E402
from tools.xq import XQError, decompress_l5  # noqa: E402

DATA_BASE = 0x7CB78
"""Début de la zone de données dans `yw1_a.fa`."""

ARC0_MAGIC = b"ARC0"
ARC0_HEADER_SIZE = 0x48
ARC0_DIR_SIZE = 20
ARC0_ENTRY_SIZE = 16


class ArchiveError(ValueError):
    """L'index ou l'archive ne permet pas l'extraction demandée."""


@dataclass(frozen=True)
class Entry:
    """Une entrée d'index : un fichier, sa taille, son offset relatif."""

    name: str
    size: int
    offset: int
    data_base: int = DATA_BASE

    @property
    def absolute(self) -> int:
        """Offset réel dans l'archive."""
        return self.offset + self.data_base


def _read_cstr(names: bytes, off: int) -> bytes:
    """Extrait la tranche d'octets terminée par NUL à partir de `off`."""
    if off < 0 or off >= len(names):
        raise ArchiveError(f"offset de nom hors table : 0x{off:X} >= 0x{len(names):X}")
    end = names.find(b"\x00", off)
    if end == -1:
        raise ArchiveError(f"chaîne non terminée à 0x{off:X}")
    return names[off:end]


def _read_l5_table(handle, start: int, end: int, label: str) -> bytes:
    """Lit et décompresse une table ARC0 comprise entre `start` et `end`."""
    if end <= start:
        raise ArchiveError(f"table ARC0 {label} vide : 0x{start:X}..0x{end:X}")
    handle.seek(start)
    blob = handle.read(end - start)
    if len(blob) != end - start:
        raise ArchiveError(f"table ARC0 {label} tronquée ({len(blob)} / {end - start} o)")
    try:
        return decompress_l5(blob)
    except XQError as exc:
        raise ArchiveError(f"décompression L5CC de la table {label} : {exc}") from exc


def read_arc0_index(archive: str | Path, *, verify_crc: bool = True) -> dict[str, Entry]:
    """Décode les tables ARC0 directement depuis `archive`."""
    path = Path(archive)
    with path.open("rb") as handle:
        handle.seek(0, 2)
        total = handle.tell()
        if total < ARC0_HEADER_SIZE:
            raise ArchiveError(f"en-tête ARC0 tronqué : {total} octets")
        handle.seek(0)
        hdr = handle.read(ARC0_HEADER_SIZE)
        if hdr[:4] != ARC0_MAGIC:
            raise ArchiveError(f"magie ARC0 absente : {hdr[:4]!r}")

        dirs_off, dir_hashes_off, entries_off, names_off, data_off, _, file_count = (
            struct.unpack_from("<7I", hdr, 4)
        )
        if not (
            ARC0_HEADER_SIZE <= dirs_off < dir_hashes_off <= entries_off < names_off < data_off <= total
        ):
            raise ArchiveError("offsets d'en-tête ARC0 incohérents")

        dirs = _read_l5_table(handle, dirs_off, dir_hashes_off, "dirs")
        entries_buf = _read_l5_table(handle, entries_off, names_off, "entries")
        names = _read_l5_table(handle, names_off, data_off, "names")

    if len(dirs) % ARC0_DIR_SIZE != 0:
        raise ArchiveError(f"table dirs de taille {len(dirs)} non multiple de {ARC0_DIR_SIZE}")
    if len(entries_buf) < file_count * ARC0_ENTRY_SIZE:
        raise ArchiveError(
            f"table entries trop courte : {len(entries_buf)} < {file_count * ARC0_ENTRY_SIZE}"
        )

    out: dict[str, Entry] = {}
    ndirs = len(dirs) // ARC0_DIR_SIZE
    for d in range(ndirs):
        dir_crc, _, _, first_file, fcnt, fnames_off, dname_off = struct.unpack_from(
            "<IHHHHII", dirs, d * ARC0_DIR_SIZE
        )
        if dir_crc == 0xFFFFFFFF:
            dname_raw = _read_cstr(names, dname_off)
            if dname_raw:
                continue
        else:
            dname_raw = _read_cstr(names, dname_off)
            if verify_crc and (zlib.crc32(dname_raw) & 0xFFFFFFFF) != dir_crc:
                raise ArchiveError(
                    f"CRC32 dossier invalide pour {dname_raw!r} : "
                    f"0x{zlib.crc32(dname_raw) & 0xFFFFFFFF:08X} != 0x{dir_crc:08X}"
                )
        dname = dname_raw.decode("cp932", errors="replace")
        if first_file + fcnt > file_count:
            raise ArchiveError(
                f"dossier {dname} : plage fichiers {first_file}+{fcnt} > {file_count}"
            )
        for idx in range(first_file, first_file + fcnt):
            fcrc, name_off, rel_off, size = struct.unpack_from(
                "<4I", entries_buf, idx * ARC0_ENTRY_SIZE
            )
            fname_raw = _read_cstr(names, fnames_off + name_off)
            if verify_crc and (zlib.crc32(fname_raw) & 0xFFFFFFFF) != fcrc:
                raise ArchiveError(
                    f"CRC32 fichier invalide dans {dname} pour {fname_raw!r} : "
                    f"0x{zlib.crc32(fname_raw) & 0xFFFFFFFF:08X} != 0x{fcrc:08X}"
                )
            full_name = dname + fname_raw.decode("cp932", errors="replace")
            out[full_name] = Entry(
                name=full_name, size=size, offset=rel_off, data_base=data_off
            )

    if len(out) != file_count:
        raise ArchiveError(f"{len(out)} entrées reconstruites, {file_count} attendues")
    return out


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


def extract(archive: str | Path, index: str | Path | None, name: str,
            out_dir: str | Path) -> tuple[Path, bytes]:
    """Extrait un fichier nommé et l'écrit dans `out_dir`."""
    entries = read_index(index) if index is not None else read_arc0_index(archive)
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
    parser.add_argument(
        "--index",
        type=Path,
        default=None,
        help="index texte optionnel (sinon décodage ARC0 autonome)",
    )
    parser.add_argument("--name", help="chemin complet dans l'archive")
    parser.add_argument("--out", type=Path, default=Path("extrait"))
    parser.add_argument("--list", action="store_true", help="lister les entrées et sortir")
    parser.add_argument("--grep", help="filtrer la liste sur une sous-chaîne")
    args = parser.parse_args(argv)

    try:
        entries = read_index(args.index) if args.index is not None else read_arc0_index(args.archive)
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
