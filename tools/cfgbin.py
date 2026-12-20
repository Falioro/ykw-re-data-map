"""Lecture des fichiers CfgBin de Yo-kai Watch 1 (Level-5).

Chaque règle implémentée ici est mesurée sur la version européenne et
documentée dans `docs/02-cfgbin.md`, avec son offset de preuve :

- en-tête de 0x1C octets ; `nodes` à +0x00, `data_size` à +0x04,
  `first_tree_count` à +0x18 ;
- les entrées du premier arbre commencent à 0x1C, à taille fixe (`stride`) ;
- la zone de données s'arrête à `0x30 + data_size`, suivie de la table des noms ;
- juste après la dernière entrée vient un mot de nom d'arbre, puis le marqueur
  `0xFFFFFF00` à `entry_end + 4` — c'est la frontière de l'arbre.

Le module ne lit que les octets qu'on lui donne : aucune dépendance, aucun
accès disque. Les erreurs de format lèvent `CfgBinError`.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass
from typing import Iterator

HEADER_SIZE = 0x1C
"""Taille de l'en-tête : les entrées du premier arbre commencent ici."""

DATA_BASE = 0x30
"""Origine de `data_size` : `0x30 + data_size` = début de la table des noms."""

FIRST_ENTRY = 0x1C
COUNT_OFFSET = 0x18
TREE_SEPARATOR = 0xFFFFFF00
"""Marqueur de fin d'arbre, lu à `entry_end + 4`."""

SEPARATOR_GAP = 4
"""Octets entre la dernière entrée et le marqueur : le nom de l'arbre suivant."""


class CfgBinError(ValueError):
    """Le fichier ne respecte pas le format documenté."""


@dataclass(frozen=True)
class Header:
    nodes: int
    data_size: int
    format_hash: int
    """`crc32` du nom du nœud d'ouverture, `<ARBRE>_BEGIN`.

    Le nom est historique : ce n'est pas une empreinte de format, mais le tag
    CRC32 de l'arbre que le fichier ouvre (`0xEEEFA832` =
    `CHARA_PARAM_INFO_BEGIN`).
    """

    flags: int
    first_tree_count: int

    @property
    def data_end(self) -> int:
        """Offset où commencent les noms d'arbres (premier octet hors données)."""
        return DATA_BASE + self.data_size


def u32(buf: bytes, offset: int) -> int:
    """Lit un u32 little-endian, en refusant de sortir du tampon."""
    if offset < 0 or offset + 4 > len(buf):
        raise CfgBinError(
            f"lecture de 4 octets à 0x{offset:X} hors d'un tampon de 0x{len(buf):X}"
        )
    return struct.unpack_from("<I", buf, offset)[0]


def parse_header(buf: bytes) -> Header:
    """Lit et valide l'en-tête.

    Valide seulement ce qui est prouvé : taille minimale, `data_size` non nul et
    zone de données contenue dans le fichier. La sémantique de `nodes` n'est pas
    utilisée, faute d'être établie.
    """
    if len(buf) < HEADER_SIZE:
        raise CfgBinError(
            f"en-tête tronqué : 0x{len(buf):X} octets, il en faut 0x{HEADER_SIZE:X}"
        )

    header = Header(
        nodes=u32(buf, 0x00),
        data_size=u32(buf, 0x04),
        format_hash=u32(buf, 0x10),
        flags=u32(buf, 0x14),
        first_tree_count=u32(buf, COUNT_OFFSET),
    )

    if header.data_size == 0:
        raise CfgBinError("data_size nul : fichier vide ou en-têteillisible")
    if header.data_end > len(buf):
        raise CfgBinError(
            f"zone de données jusqu'à 0x{header.data_end:X}, "
            f"au-delà du fichier (0x{len(buf):X})"
        )
    return header


MAGIC_FLAGS = 0xFFFF0101
"""Descripteur de type du nœud d'ouverture : 1 champ, de type `Int`.

Ce n'est pas une version de parseur : le même schéma de 2 bits par champ décrit
les 50 champs de `CHARA_PARAM_INFO` (`0x32` en tête, puis `55 55 55 …`)."""


def sniff(buf: bytes) -> str:
    """Classe un fichier `.cfg.bin` sans le parser.

    Mesuré sur le dossier `data/res/` : tous les `.cfg.bin` ne sont pas des
    CfgBin bruts. Certains sont des flux compressés (aucun en-tête
    reconnaissable) et un au moins suit une autre disposition.

    Retourne :

    - `"cfgbin"` : en-tête conforme aux règles de ce module ;
    - `"empty"` : fichier vide ;
    - `"truncated"` : plus court que l'en-tête ;
    - `"unknown"` : autre chose — compressé, autre version, ou extraction cassée.
    """
    if not buf:
        return "empty"
    if len(buf) < HEADER_SIZE:
        return "truncated"

    nodes, data_size, str_len, str_cnt, fmt, flags, count = struct.unpack_from("<7I", buf, 0)
    strings_ok = (str_len == 0 and str_cnt == 0) or (
        str_len > 0 and str_cnt > 0 and DATA_BASE + data_size + str_len <= len(buf)
    )
    looks_right = (
        strings_ok
        and flags == MAGIC_FLAGS
        and count > 0
        and data_size > 0
        and DATA_BASE + data_size <= len(buf)
    )
    return "cfgbin" if looks_right else "unknown"


def entry_end(count: int, stride: int, base: int = FIRST_ENTRY) -> int:
    """Offset de fin des entrées : `base + count * stride`."""
    if count <= 0:
        raise CfgBinError(f"nombre d'entrées invalide : {count}")
    if stride <= 0:
        raise CfgBinError(f"taille d'entrée invalide : {stride}")
    return base + count * stride


def check_tree(buf: bytes, count: int, stride: int, base: int = FIRST_ENTRY) -> None:
    """Vérifie que l'arbre se termine bien par le marqueur `0xFFFFFF00`.

    C'est le contrôle qui attrape les deux erreurs classiques : un compte trop
    grand d'une entrée (on avale le nœud de fin) et un décalage de quelques
    octets dans la taille des entrées. Lève `CfgBinError` sinon.
    """
    end = entry_end(count, stride, base)
    marker_at = end + SEPARATOR_GAP
    if marker_at + 4 > len(buf):
        raise CfgBinError(
            f"frontière d'arbre attendue à 0x{marker_at:X}, au-delà du fichier "
            f"(0x{len(buf):X})"
        )
    marker = u32(buf, marker_at)
    if marker != TREE_SEPARATOR:
        raise CfgBinError(
            f"marqueur de fin 0x{TREE_SEPARATOR:08X} attendu à 0x{marker_at:X}, "
            f"lu 0x{marker:08X} — compte ou taille d'entrée faux"
        )


def check_within_data(buf: bytes, count: int, stride: int,
                      header: Header, base: int = FIRST_ENTRY) -> None:
    """Vérifie que les entrées tiennent dans la zone de données déclarée."""
    end = entry_end(count, stride, base)
    needed = end + SEPARATOR_GAP + 4
    if needed > header.data_end:
        raise CfgBinError(
            f"{count} entrées de {stride} o depuis 0x{base:X} finissent à "
            f"0x{needed:X}, après la zone de données (0x{header.data_end:X})"
        )


def iter_entries(buf: bytes, count: int, stride: int,
                 base: int = FIRST_ENTRY) -> Iterator[int]:
    """Énumère l'offset de chaque entrée, sans jamais dépasser `count`.

    Le nombre d'entrées vient du fichier, jamais d'un parcours : c'est
    précisément ce qui évite la 360ᵉ entrée fantôme.
    """
    end = entry_end(count, stride, base)
    if end > len(buf):
        raise CfgBinError(
            f"entrées jusqu'à 0x{end:X}, au-delà du fichier (0x{len(buf):X})"
        )
    for index in range(count):
        yield base + index * stride


def entries(buf: bytes, count: int, stride: int, base: int = FIRST_ENTRY) -> list[int]:
    """Comme `iter_entries`, en matérialisant la liste."""
    return list(iter_entries(buf, count, stride, base))


DESCRIPTOR_AT = 4
"""Le descripteur de type commence ici : un octet de compte, puis 2 bits par champ."""


def node_size(fields: int) -> int:
    """Taille d'un nœud CfgBin, en octets, pour `fields` champs.

    Mesurée sur les sept tailles rencontrées dans le jeu — 8, 12, 16, 20, 52,
    220 et 224 octets pour 0, 1, 2, 3, 11, 50 et 51 champs — puis vérifiée en
    parcourant les 681 nœuds de `capsule_config`, qui s'arrête exactement sur
    l'offset de table de chaînes annoncé en `+0x04`.

    Le descripteur fait un octet de compte plus deux bits par champ, complétés
    à un mot de quatre octets.

        >>> [node_size(n) for n in (0, 1, 2, 3, 11, 50, 51)]
        [8, 12, 16, 20, 52, 220, 224]
    """
    if fields < 0:
        raise CfgBinError(f"nombre de champs négatif : {fields}")
    type_bytes = (1 + (fields + 3) // 4 + 3) // 4 * 4
    return DESCRIPTOR_AT + type_bytes + 4 * fields


def walk_nodes(buf: bytes, start: int = 0x10) -> Iterator[tuple[int, int, int]]:
    """Énumère `(offset, tag, champs)` des nœuds annoncés par l'en-tête.

    Part du premier nœud (0x10 : l'en-tête fait seize octets) et s'arrête après
    `u32 @0x00` nœuds — le compte du fichier, qui couvre tous ses arbres. C'est
    ce parcours qui a montré que `CAPSULE_RATE_DATA` est répété dix-sept fois
    plutôt que d'être une seule table, et il vaut pour tout `.cfg.bin`.

    S'arrêter au compte plutôt qu'à la table de chaînes évite de lire le
    bourrage final comme une suite de nœuds vides.

    Lève `CfgBinError` si un nœud déborderait de la zone de données : le
    fichier n'est alors pas un CfgBin, ou l'en-tête est faux.
    """
    if len(buf) < HEADER_SIZE:
        raise CfgBinError(f"en-tête tronqué : 0x{len(buf):X} octets")
    total = u32(buf, 0x00)
    limit = u32(buf, 0x04)
    if limit > len(buf):
        raise CfgBinError(
            f"table de chaînes annoncée à 0x{limit:X}, au-delà du fichier "
            f"(0x{len(buf):X})"
        )

    offset = start
    for _ in range(total):
        if offset + DESCRIPTOR_AT >= limit:
            raise CfgBinError(
                f"nœud {_ + 1}/{total} à 0x{offset:X} : au-delà de la zone de "
                f"données (0x{limit:X})"
            )
        tag = u32(buf, offset)
        fields = buf[offset + 4]
        size = node_size(fields)
        if offset + size > limit:
            raise CfgBinError(
                f"nœud à 0x{offset:X} ({fields} champs, {size} octets) déborde "
                f"de la zone de données (0x{limit:X})"
            )
        yield offset, tag, fields
        offset += size


FOOTER_MAGIC = 0x62327401
"""Magie du pied T2b : les octets `01 74 32 62`, lus à `len(buf) - 0x10`.

C'est ce que vérifie CfgBinEditor (`T2bReader.cs`) avant tout le reste, et le
pied porte aussi l'encodage du texte. Un fichier qui ne l'a pas n'est pas un
T2b valide, même s'il commence comme un CfgBin.
"""


def has_footer(buf: bytes) -> bool:
    """Vrai si le tampon se termine par un pied T2b."""
    if len(buf) < 0x20:
        return False
    return u32(buf, len(buf) - 0x10) == FOOTER_MAGIC
