#!/usr/bin/env python3
"""Session de lecture mémoire sur Azahar via son stub GDB.

Remplace les scripts .gdb jetables par une commande unique qui :

1. lit l'exheader du dump pour connaître les segments réellement mappés ;
2. refuse les adresses qui n'y sont pas — c'est exactement l'erreur qui a
   laissé une cible arrêtée et fait tomber l'émulateur ;
3. n'envoie que des `-ex`, jamais un fichier `-x` : une lecture qui échoue
   n'interrompt alors pas la suite, donc `continue&` et `quit` passent toujours.

Prérequis : Azahar lancé avec le stub actif (case « Enable GDB stub », ou
`use_gdbstub=true` dans qt-config.ini), port par défaut 24689.

    python tools/live_session.py --rom jeu.3ds --read 0x00100050 --read 0x08000000
    python tools/live_session.py --rom jeu.3ds --print-only
"""

from __future__ import annotations

import argparse
import shutil
import struct
import subprocess
import sys
from pathlib import Path

DEFAULT_PORT = 24689


def u32(buf: bytes, off: int) -> int:
    return struct.unpack_from("<I", buf, off)[0]


def read_segments(rom_path: Path) -> list[tuple[str, int, int]]:
    """Retourne (nom, début, fin) des segments déclarés par l'exheader."""
    with rom_path.open("rb") as f:
        f.seek(0x100)
        if f.read(4) != b"NCSD":
            raise ValueError("ce fichier n'est pas un NCSD (.3ds)")
        f.seek(0x120)
        partition = struct.unpack("<II", f.read(8))[0] * 0x200

        f.seek(partition + 0x100)
        if f.read(4) != b"NCCH":
            raise ValueError("pas de NCCH dans la partition 0")

        exheader = partition + 0x200
        segments = []
        for name, base in (("text", 0x10), ("read-only", 0x20), ("data", 0x30)):
            f.seek(exheader + base)
            addr, pages = struct.unpack("<II", f.read(8))
            if pages == 0:
                continue
            segments.append((name, addr, addr + pages * 0x1000))
        return segments


def build_gdb_args(gdb: str, port: int, reads: list[tuple[int, int]]) -> list[str]:
    args = [
        gdb, "-q", "-batch",
        "-ex", "set confirm off",
        "-ex", "set pagination off",
        "-ex", f"target remote 127.0.0.1:{port}",
        "-ex", "info registers pc",
    ]
    for addr, words in reads:
        args += ["-ex", f"x/{words}xw {addr:#010x}"]
    # Toujours en dernier : la cible doit repartir, même si une lecture a échoué.
    args += ["-ex", "continue&", "-ex", "quit"]
    return args


def filter_addresses(
    segments: list[tuple[str, int, int]], addresses: list[int]
) -> tuple[list[tuple[int, str]], list[int]]:
    """Sépare les adresses lisibles de celles qui feraient tomber la cible.

    Une adresse est lisible si elle tombe dans un segment que l'exheader
    déclare chargé. La borne haute est exclue. C'est ce filtre qui évite de
    demander `0x08000000` avant que le tas linéaire existe — la lecture fautive
    qui laissait la cible arrêtée et faisait mourir l'émulateur.
    """
    kept: list[tuple[int, str]] = []
    refused: list[int] = []
    for address in addresses:
        name = next((n for n, start, end in segments if start <= address < end), None)
        if name is None:
            refused.append(address)
        else:
            kept.append((address, name))
    return kept, refused


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rom", type=Path, required=True, help="dump .3ds (non chiffré)")
    parser.add_argument("--read", action="append", default=[],
                        help="adresse à lire, ex. 0x00100050 (répétable)")
    parser.add_argument("--words", type=int, default=8, help="mots de 32 bits par adresse (défaut 8)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--gdb", default="arm-none-eabi-gdb")
    parser.add_argument("--print-only", action="store_true", help="afficher la commande sans l'exécuter")
    args = parser.parse_args(argv)

    segments = read_segments(args.rom)
    print("segments déclarés par l'exheader :")
    for name, start, end in segments:
        print(f"  {name:<10} {start:#010x} .. {end:#010x}")

    kept, refused_addresses = filter_addresses(segments, [int(raw, 0) for raw in args.read])
    for address in refused_addresses:
        print(f"  refusé : {address:#010x} hors des segments mappés au chargement")
    for address, name in kept:
        print(f"  lecture {address:#010x} ({args.words} mots, segment {name})")
    reads: list[tuple[int, int]] = [(address, args.words) for address, _ in kept]
    refused = len(refused_addresses)

    if not reads and args.read:
        print("aucune adresse valide : rien à lire", file=sys.stderr)
        return 2

    gdb = args.gdb if Path(args.gdb).is_file() else (shutil.which(args.gdb) or args.gdb)
    command = build_gdb_args(gdb, args.port, reads)

    if args.print_only or not reads:
        print("\ncommande :")
        print("  " + " ".join(f'"{a}"' if " " in a else a for a in command))
        return 0

    print()
    result = subprocess.run(command, capture_output=True, text=True)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if refused:
        print(f"\n{refused} adresse(s) écartée(s) avant connexion.", file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
