#!/usr/bin/env python3
"""Vérifie les invariants de data/tables.json sur des fichiers extraits du jeu.

Le script est en lecture seule : il ouvre les fichiers, compare, et n'écrit
jamais rien. Aucun fichier du jeu n'est fourni dans le dépôt.

Usage :
    python tools/validate.py --dir /chemin/vers/fichiers_extraits
    python tools/validate.py --dir . --quiet

Sortie : un bilan par fichier, puis un résumé. Code de sortie 1 si un contrôle
échoue, 0 sinon (un fichier absent est signalé « skip », pas « ko »).
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "data" / "tables.json"


def u32(buf: bytes, off: int) -> int:
    return struct.unpack_from("<I", buf, off)[0]


def f32(buf: bytes, off: int) -> float:
    return struct.unpack_from("<f", buf, off)[0]


def num(value) -> int:
    """Accepte 359, "359", "0x167"."""
    return int(value, 0) if isinstance(value, str) else int(value)


class Report:
    def __init__(self, quiet: bool = False) -> None:
        self.ok = 0
        self.ko = 0
        self.skip = 0
        self.quiet = quiet

    def _say(self, line: str) -> None:
        if not self.quiet:
            print(line)

    def good(self, msg: str) -> None:
        self.ok += 1
        self._say(f"  [ok]   {msg}")

    def bad(self, msg: str) -> None:
        self.ko += 1
        self._say(f"  [ko]   {msg}")

    def skipped(self, msg: str) -> None:
        self.skip += 1
        self._say(f"  [skip] {msg}")

    def expect(self, got, want, label: str) -> None:
        if got == want:
            self.good(f"{label} = {want}")
        else:
            self.bad(f"{label} : lu {got!r}, attendu {want!r}")


def find_file(directory: Path, spec: dict) -> Path | None:
    """Le premier candidat existe ; à défaut, celui dont la taille est celle
    attendue (un fichier tronqué par une extraction incomplète porte souvent le
    bon nom)."""
    candidates = [
        directory / name
        for name in [spec["path"], *spec.get("aliases", [])]
        if (directory / name).is_file()
    ]
    if not candidates:
        return None
    for candidate in candidates:
        if candidate.stat().st_size == num(spec["size"]):
            return candidate
    return candidates[0]


def check_tree(buf: bytes, tree: dict, rep: Report) -> None:
    base = num(tree["entry_base"])
    stride = num(tree["stride"])
    count = num(tree["count"])
    hoff = num(tree.get("hash_offset", 0))
    want_hash = num(tree["hash"])
    name = tree.get("name", "arbre")

    # Un fichier tronqué, ou un spec trop ambitieux, doit être signalé — pas
    # provoquer une lecture hors tampon.
    needed = base + count * stride + 8
    if needed > len(buf):
        rep.bad(
            f"{name} : entrées jusqu'à 0x{needed:X}, au-delà du fichier "
            f"(0x{len(buf):X})"
        )
        return

    # Le compte du premier arbre est à 0x18 ; ceux des arbres suivants sont
    # dans la valeur de leur nœud `_BEGIN`, à `entry_base - 4`. Un arbre sans
    # `count_at` n'est pas contrôlé de ce côté.
    count_at = tree.get("count_at", "0x18")
    if count_at:
        rep.expect(u32(buf, num(count_at)), count, f"{name} : compte à {count_at}")
    rep.good(f"{name} : {count} entrées x {stride} o depuis {tree['entry_base']}")

    bad_hashes = [
        k for k in range(count) if u32(buf, base + k * stride + hoff) != want_hash
    ]
    if bad_hashes:
        rep.bad(
            f"{name} : hash {tree['hash']} absent sur {len(bad_hashes)}/{count} entrées "
            f"(première à {hex(base + bad_hashes[0] * stride)})"
        )
    else:
        rep.good(f"{name} : hash d'arbre {tree['hash']} sur {count}/{count}")

    for check in tree.get("checks", []):
        kind = check["kind"]
        if kind == "sum":
            off = num(check["offset"])
            n = num(check["count"])
            want = num(check["expect"])
            bad = sum(
                1
                for k in range(count)
                if sum(u32(buf, base + k * stride + off + 4 * j) for j in range(n)) != want
            )
            label = check.get("label", f"somme de {n} champs == {want}")
            if bad:
                rep.bad(f"{name} : {label} — {bad}/{count} entrées hors norme")
            else:
                rep.good(f"{name} : {label} sur {count}/{count}")

        elif kind == "linear":
            ao, bo = num(check["a"]), num(check["b"])
            factor = float(check["factor"])
            offset = float(check.get("offset", 0.0))
            tol = float(check.get("tolerance", 1e-4))
            mini = num(check.get("min_matches", count))
            hits = sum(
                1
                for k in range(count)
                if abs(f32(buf, base + k * stride + bo) - (factor * f32(buf, base + k * stride + ao) + offset)) <= tol
            )
            label = check.get("label", "relation linéaire")
            if hits >= mini:
                rep.good(f"{name} : {label} — {hits}/{count} (min {mini})")
            else:
                rep.bad(f"{name} : {label} — seulement {hits}/{count} (min {mini})")

        elif kind == "separator":
            want = num(check["expect"])
            pos = base + count * stride + 4
            if pos + 4 > len(buf):
                rep.bad(f"{name} : séparateur hors fichier (0x{pos:X})")
            elif u32(buf, pos) == want:
                rep.good(f"{name} : séparateur 0x{want:08X} @0x{pos:X}")
            else:
                rep.bad(f"{name} : séparateur @0x{pos:X} = 0x{u32(buf, pos):08X}, "
                        f"attendu 0x{want:08X}")

        else:
            rep.bad(f"{name} : contrôle inconnu « {kind} »")


def check_file(path: Path, spec: dict, rep: Report) -> None:
    print(f"\n{path.name}")
    buf = path.read_bytes()

    rep.expect(len(buf), num(spec["size"]), "taille")
    if len(buf) < 0x20:
        rep.bad(f"fichier tronqué ({len(buf)} o) — extraction incomplète ?")
        return
    rep.expect(u32(buf, 0x04), num(spec["data_size"]), "data_size @0x04")
    rep.expect(u32(buf, 0x00), num(spec["nodes"]), "nœuds @0x00")

    data_end = num(spec["data_size"]) + 0x30
    if data_end > len(buf):
        rep.bad(f"data_size dépasse le fichier (0x{data_end:X} > 0x{len(buf):X})")
    else:
        rep.good(f"fin des données 0x{data_end:X}, table des noms sur {len(buf) - data_end} o")

    for tree in spec["trees"]:
        check_tree(buf, tree, rep)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Vérifie data/tables.json sur des fichiers extraits.")
    parser.add_argument("--dir", default=".", help="dossier contenant les .cfg.bin extraits")
    parser.add_argument("--spec", default=str(SPEC_PATH), help="chemin du tables.json")
    parser.add_argument("--quiet", action="store_true", help="n'afficher que les échecs")
    args = parser.parse_args(argv)

    spec_file = Path(args.spec)
    if not spec_file.is_file():
        print(f"spécification introuvable : {spec_file}", file=sys.stderr)
        return 2

    spec = json.loads(spec_file.read_text(encoding="utf-8"))
    directory = Path(args.dir)
    rep = Report(quiet=args.quiet)

    print(f"Cible : {spec['target']['game']} ({spec['target']['region']}) — "
          f"{spec['target']['product_code']} / {spec['target']['title_id']}")

    for file_spec in spec["files"]:
        path = find_file(directory, file_spec)
        if path is None:
            print(f"\n{file_spec['path']}")
            tried = ", ".join(dict.fromkeys([file_spec["path"], *file_spec.get("aliases", [])]))
            rep.skipped(f"absent de {directory} — essayé : {tried}")
            continue
        check_file(path, file_spec, rep)

    print("\n" + "-" * 60)
    print(f"{rep.ok} ok · {rep.ko} ko · {rep.skip} skip")
    if rep.ko:
        print("ÉCHEC : un invariant ne tient pas. Voir docs/02-cfgbin.md.")
        return 1
    if rep.skip and rep.ok == 0:
        print("Rien à vérifier : indiquer le dossier des fichiers extraits avec --dir.")
        return 0
    print("Tous les invariants tiennent.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
