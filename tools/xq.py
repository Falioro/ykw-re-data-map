"""Décodeur des scripts `.xq` (`XQ32` et `XSEQ`) de Yo-kai Watch 1.

Chaque fichier `.xq` contient un en-tête de 32 octets (`XQ32`, ou `XSEQ` sur
`seq/view/view_sound.xq`) suivi de cinq sections compressées individuellement en
L5CC (méthodes `0` brut, `1` LZ10, `2` Huffman 4 bits, `3` Huffman 8 bits,
`4` RLE) :

- table des fonctions (`nfunc × 24` octets) ;
- table des étiquettes locales (`nsym × 12` octets, index d'instruction cible) ;
- instructions (`ninst × 12` octets) ;
- arguments (`narg × 8` octets : entier, CRC32, float32, référence, chaîne) ;
- table des chaînes (Shift-JIS terminées par `00`).

    python tools/xq.py capsule.xq
    python tools/xq.py capsule.xq --common prog_common_001e.xq
"""

from __future__ import annotations

import argparse
import struct
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path

MAGICS = (b"XQ32", b"XSEQ")
HEADER_SIZE = 32

ARG_INT = 1
ARG_HASH = 2
ARG_FLOAT = 3
ARG_REF = 4
ARG_STRING = 24
ARG_FUNC_NAME = 25

CORE_OPS = {
    10: "ret",
    11: "ret",
    20: "call",
    30: "jmp_if",
    31: "jmp",
    33: "jmp_if_not",
    100: "mov",
    120: "not",
    121: "and",
    122: "or",
    152: "fadd",
    153: "fsub",
    500: "log",
}


class XQError(ValueError):
    """Fichier `.xq` tronqué, magie inconnue ou section L5CC invalide."""


def decompress_l5(data: bytes) -> bytes:
    """Décompresse un bloc L5CC (méthodes 0 à 4) depuis `data`."""
    if len(data) < 4:
        raise XQError(f"en-tête L5CC trop court : {len(data)} octets")
    header = struct.unpack_from("<I", data, 0)[0]
    method, size = header & 7, header >> 3
    if size == 0:
        return b""

    if method == 0:
        if len(data) < 4 + size:
            raise XQError(f"bloc brut tronqué : {len(data) - 4} < {size}")
        return data[4 : 4 + size]

    if method == 1:
        out = bytearray()
        i = 4
        while len(out) < size:
            if i >= len(data):
                raise XQError("flux LZ10 tronqué")
            flags = data[i]
            i += 1
            for bit in range(7, -1, -1):
                if len(out) >= size:
                    break
                if (flags >> bit) & 1:
                    if i + 1 >= len(data):
                        raise XQError("paire LZ10 tronquée")
                    pair = (data[i] << 8) | data[i + 1]
                    i += 2
                    length = (pair >> 12) + 3
                    disp = (pair & 0x0FFF) + 1
                    if disp > len(out):
                        raise XQError(f"déplacement LZ10 invalide : {disp} > {len(out)}")
                    for _ in range(length):
                        out.append(out[-disp])
                else:
                    if i >= len(data):
                        raise XQError("littéral LZ10 tronqué")
                    out.append(data[i])
                    i += 1
        return bytes(out)

    if method in (2, 3):
        if len(data) < 5:
            raise XQError("arbre Huffman absent")
        tree_size = (data[4] + 1) * 2
        if len(data) < 4 + tree_size:
            raise XQError("arbre Huffman tronqué")
        tree = data[4 : 4 + tree_size]
        pos = 4 + tree_size
        out = bytearray()
        nibbles: list[int] = []
        node = 1
        target = size if method == 3 else size * 2
        while (len(out) if method == 3 else len(nibbles)) < target:
            if pos + 4 > len(data):
                raise XQError("flux Huffman tronqué")
            bits = struct.unpack_from("<I", data, pos)[0]
            pos += 4
            for bit in range(31, -1, -1):
                if (len(out) if method == 3 else len(nibbles)) >= target:
                    break
                bt = (bits >> bit) & 1
                val = tree[node]
                is_leaf = (val & (0x40 if bt else 0x80)) != 0
                nxt = (node & ~1) + ((val & 0x3F) + 1) * 2 + bt
                if nxt >= len(tree):
                    raise XQError("nœud Huffman hors table")
                if is_leaf:
                    if method == 3:
                        out.append(tree[nxt])
                    else:
                        nibbles.append(tree[nxt])
                    node = 1
                else:
                    node = nxt
        if method == 2:
            for j in range(0, len(nibbles), 2):
                out.append(nibbles[j] | (nibbles[j + 1] << 4))
        return bytes(out)

    if method == 4:
        out = bytearray()
        i = 4
        while len(out) < size:
            if i >= len(data):
                raise XQError("flux RLE tronqué")
            flag = data[i]
            i += 1
            if flag & 0x80:
                if i >= len(data):
                    raise XQError("répétition RLE tronquée")
                out.extend([data[i]] * ((flag & 0x7F) + 3))
                i += 1
            else:
                count = (flag & 0x7F) + 1
                if i + count > len(data):
                    raise XQError("littéraux RLE tronqués")
                out.extend(data[i : i + count])
                i += count
        return bytes(out[:size])

    raise XQError(f"méthode L5CC inconnue : {method}")


@dataclass(frozen=True)
class XQFunction:
    name: str
    crc32: int
    inst_start: int
    inst_end: int
    sym_start: int
    sym_count: int
    nargs: int


@dataclass(frozen=True)
class XQSymbol:
    name: str
    crc32: int
    target_inst: int


@dataclass(frozen=True)
class XQArg:
    kind: int
    value: int


@dataclass(frozen=True)
class XQInst:
    arg_offset: int
    arg_count: int
    dst: int
    cmd: int
    extra: int


@dataclass(frozen=True)
class XQScript:
    magic: bytes
    var_count: int
    functions: tuple[XQFunction, ...]
    symbols: tuple[XQSymbol, ...]
    instructions: tuple[XQInst, ...]
    args: tuple[XQArg, ...]
    strings_raw: bytes

    def read_string(self, offset: int) -> str:
        if offset >= len(self.strings_raw):
            return f"<str@0x{offset:x}>"
        end = self.strings_raw.find(b"\x00", offset)
        if end == -1:
            end = len(self.strings_raw)
        return self.strings_raw[offset:end].decode("cp932", errors="replace")

    def function_hashes(self) -> dict[int, str]:
        return {fn.crc32: fn.name for fn in self.functions}


def _read_cstr(buf: bytes, offset: int) -> str:
    if offset >= len(buf):
        return f"<str@0x{offset:x}>"
    end = buf.find(b"\x00", offset)
    if end == -1:
        end = len(buf)
    return buf[offset:end].decode("cp932", errors="replace")


def parse(blob: bytes) -> XQScript:
    """Parse un fichier `.xq` (`XQ32` ou `XSEQ`) déjà extrait de l'ARC0."""
    if len(blob) < HEADER_SIZE:
        raise XQError(f"fichier trop court ({len(blob)} octets)")
    (
        magic,
        nfunc,
        f_off,
        s_off,
        nsym,
        i_off,
        ninst,
        a_off,
        narg,
        nvar,
        str_off,
    ) = struct.unpack_from("<4s10H", blob, 0)
    if magic not in MAGICS:
        raise XQError(f"magie attendue {MAGICS!r}, lu {magic!r}")

    def section(word_off: int, expected_size: int, label: str) -> bytes:
        byte_off = word_off * 4
        if byte_off == 0 or byte_off >= len(blob):
            if expected_size == 0:
                return b""
            raise XQError(f"section {label} hors fichier (0x{byte_off:X})")
        dec = decompress_l5(blob[byte_off:])
        if expected_size >= 0 and len(dec) != expected_size:
            raise XQError(
                f"section {label} : {len(dec)} octets décompressés, {expected_size} attendus"
            )
        return dec

    # Le pas des enregistrements de fonction dépend de la magie : `XQ32` en a
    # 24 (deux u16 de plus), `XSEQ` 20. Mesuré sur le seul fichier XSEQ de la
    # version européenne (`seq/view/view_sound.xq`, 1 340 o) : 5 fonctions pour
    # 100 octets décompressés. Avec un pas de 24, la section ne tombe pas juste
    # et les enregistrements sont du bruit.
    xseq = magic == b"XSEQ"
    func_stride = 20 if xseq else 24
    sym_stride = 8 if xseq else 12
    n_u16 = (func_stride - 8) // 2

    funcs_raw = section(f_off, nfunc * func_stride, "fonctions")
    syms_raw = section(s_off, nsym * sym_stride, "symboles")
    insts_raw = section(i_off, ninst * 12, "instructions")
    args_raw = section(a_off, narg * 8, "arguments")
    strs_raw = section(str_off, -1, "chaînes")

    def lire_fonction(k: int) -> XQFunction:
        base = k * func_stride
        noff, crc = struct.unpack_from("<II", funcs_raw, base)
        u = struct.unpack_from("<%dH" % n_u16, funcs_raw, base + 8)
        if xseq:
            # XSEQ : la paire d'instructions est inversée (fin puis début), les
            # deux u16 de remplissage de XQ32 n'existent pas.
            inst_end, inst_start, sym_start, sym_count, nargs = u[0], u[1], u[2], u[3], u[4]
        else:
            inst_start, inst_end, sym_start, sym_count, _u3, _u4, nargs = u[:7]
        return XQFunction(
            name=_read_cstr(strs_raw, noff),
            crc32=crc,
            inst_start=inst_start,
            inst_end=inst_end,
            sym_start=sym_start,
            sym_count=sym_count,
            nargs=nargs,
        )

    functions = tuple(lire_fonction(k) for k in range(nfunc))
    symbols = tuple(
        XQSymbol(name=_read_cstr(strs_raw, soff), crc32=crc, target_inst=target)
        for soff, crc, target in (
            struct.unpack_from("<3I", syms_raw, k * 12) for k in range(nsym)
        )
    ) if not xseq else tuple(
        # XSEQ : 8 octets par symbole, `u32 name_off` puis un `u32` empaqueté
        # dont les 16 bits hauts portent la cible et les 16 bas un condensé du
        # nom (mesuré sur view_sound.xq : même bas pour « @002@ », cibles 15 et
        # 39 pour deux occurrences). Le détail reste [à confirmer].
        XQSymbol(
            name=_read_cstr(strs_raw, raw & 0xFFFFFFFF),
            crc32=packed & 0xFFFF,
            target_inst=packed >> 16,
        )
        for raw, packed in (
            struct.unpack_from("<II", syms_raw, k * 8) for k in range(nsym)
        )
    )
    instructions = tuple(
        XQInst(*struct.unpack_from("<4HI", insts_raw, k * 12))
        for k in range(ninst)
    )
    args = tuple(
        XQArg(*struct.unpack_from("<II", args_raw, k * 8))
        for k in range(narg)
    )
    return XQScript(
        magic=magic,
        var_count=nvar,
        functions=functions,
        symbols=symbols,
        instructions=instructions,
        args=args,
        strings_raw=strs_raw,
    )


def format_slot(slot: int) -> str:
    if slot < 1000:
        return f"s{slot}"
    if slot < 2000:
        return f"r{slot - 1000}"
    if slot < 3000:
        return f"v{slot - 2000}"
    if slot < 4000:
        return f"p{slot - 3000}"
    return f"g{slot - 4000}"


def format_arg(arg: XQArg, script: XQScript, names: dict[int, str] | None = None) -> str:
    if arg.kind == ARG_INT:
        signed = struct.unpack("<i", struct.pack("<I", arg.value))[0]
        return str(signed)
    if arg.kind == ARG_FLOAT:
        val = struct.unpack("<f", struct.pack("<I", arg.value))[0]
        return f"{val:g}f"
    if arg.kind == ARG_REF:
        return format_slot(arg.value)
    if arg.kind == ARG_STRING:
        return repr(script.read_string(arg.value))
    if arg.kind == ARG_FUNC_NAME:
        return script.read_string(arg.value)
    if arg.kind == ARG_HASH:
        if names and arg.value in names:
            return names[arg.value]
        return f"0x{arg.value:08X}"
    return f"t{arg.kind}(0x{arg.value:X})"


def dump(script: XQScript, external_names: dict[int, str] | None = None) -> str:
    """Formate les fonctions et instructions d'un script `.xq` de manière lisible."""
    names: dict[int, str] = {}
    if external_names:
        names.update(external_names)
    names.update(script.function_hashes())
    for sym in script.symbols:
        names[sym.crc32] = sym.name

    labels: dict[int, list[str]] = {}
    for sym in script.symbols:
        labels.setdefault(sym.target_inst, []).append(sym.name)

    lines = [
        f"{script.magic.decode('ascii')} : {len(script.functions)} fonctions, "
        f"{len(script.instructions)} instructions, {len(script.args)} args, "
        f"{script.var_count} globales"
    ]
    for fn in script.functions:
        lines.append(
            f"\nfn {fn.name}({fn.nargs} args) [{fn.inst_start:#x}..{fn.inst_end:#x})"
        )
        for idx in range(fn.inst_start, min(fn.inst_end, len(script.instructions))):
            if idx in labels:
                lines.append("  " + ", ".join(labels[idx]) + ":")
            inst = script.instructions[idx]
            arglist = [
                format_arg(script.args[inst.arg_offset + j], script, names)
                for j in range(inst.arg_count)
                if inst.arg_offset + j < len(script.args)
            ]
            opname = CORE_OPS.get(inst.cmd, f"cmd_{inst.cmd}")
            call = f"{opname}({', '.join(arglist)})"
            if inst.cmd in (10, 11, 30, 31, 33, 500):
                lines.append(f"  {idx:03x}: {call}")
            else:
                lines.append(f"  {idx:03x}: {format_slot(inst.dst)} = {call}")
    return "\n".join(lines)


def read(path: str | Path) -> XQScript:
    return parse(Path(path).read_bytes())


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Décode un script .xq (XQ32/XSEQ)")
    parser.add_argument("script", type=Path, help="fichier .xq extrait")
    parser.add_argument("--common", type=Path, help="script commun pour résoudre les hashes")
    args = parser.parse_args(argv)

    ext: dict[int, str] = {}
    if args.common:
        ext.update(read(args.common).function_hashes())
    script = read(args.script)
    print(dump(script, ext))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
