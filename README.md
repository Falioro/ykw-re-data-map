# ykw-re-data-map

[French](README.fr.md) | [English](README.md)

Data map of **Yo-kai Watch 1** (Nintendo 3DS): containers, `.cfg.bin` tables,
RAM addresses, save file — and the tools that let you re-check every line
yourself.

Every claim carries its **offset** (inside a file) or its **address** (in
memory). Anything unproven is marked `[to confirm]`.

## Target

| | |
|---|---|
| Game | Yo-kai Watch (Level-5, 2013) — **European** release |
| Medium | `.3ds` (CCI/NCSD), 1.24 GB, **unencrypted** |
| Product code | `CTR-P-AYWP` |
| Title ID | `0004000000167800` |
| Emulator | Azahar 2126.2, built-in GDB stub (`-g 4003`) |
| Debugger | `arm-none-eabi-gdb` 14.2 |

Everything published here was measured on **this** release. On US/JP the
logical structure still holds, but sizes and counters change — that is exactly
what `tools/validate.py` is for.

## The map

| # | Page | System | Status |
|---|---|---|---|
| 00 | [Container](docs/00-conteneur.md) | NCSD / NCCH / ExeFS | ✅ |
| 01 | [RomFS & ARC0](docs/01-romfs-arc0.md) | IVFC, `yw1_a.fa` archive, L5CC | ✅ |
| 02 | [CfgBin](docs/02-cfgbin.md) | the `.cfg.bin` format | ✅ |
| 03 | [Tables](docs/03-tables.md) | capsule, params, encounters | 🟡 |
| 04 | [RAM](docs/04-ram.md) | FCRAM address book | 🟡 |
| 05 | [Save](docs/05-save.md) | `game1.yw` | ✅ |
| 06 | [Randomness](docs/06-rng.md) | LCG, rolls, instrumenting | 🟡 |
| 07 | [Friend rate](docs/07-friend-rate.md) | the befriend table, nine classes | ✅ |
| 99 | [Dead ends](docs/99-impasses.md) | refuted hypotheses | — |

✅ proven · 🟡 partial · ❌ unknown

## What is in this repository

```
docs/     the map: one page per system, same template
data/     the map's data, machine-readable
  addresses.yml   RAM address book (hand-editable)
  tables.json     table description + verifiable invariants
tools/    the scripts
  validate.py     re-checks tables.json against extracted files
  friend_rate.py  reads the befriend table out of chara_param
  yw_sections.py  walks the save section tree
  capsule.py      lists the Crank-a-kai prize lists
  arc0_extract.py pulls a named file out of the archive
```

## Quick start

You need a dump of the game that **you** own, and the files extracted into a
folder (see [docs/01](docs/01-romfs-arc0.md) for the extraction):

```bash
# 1. check the extracted tables against what is documented
python tools/validate.py --dir /path/to/extracted_files

# 2. read the address book (plain text, no dependency)
cat data/addresses.yml
```

`validate.py` needs no third-party library.

`validate.py` changes nothing: it opens the files read-only and compares them
with the values in `data/tables.json`. Expected output (the validator prints in
French):

```
capsule_config.cfg.bin
  [ok]   taille = 24032
  [ok]   data_size @0x04 = 23744
  [ok]   nœuds @0x00 = 681
  [ok]   fin des données 0x5CF0, table des noms sur 240 o
  [ok]   CAPSULE_CONFIG_INFO : compte à 0x18 = 359
  [ok]   CAPSULE_CONFIG_INFO : 359 entrées x 52 o depuis 0x1C
  [ok]   CAPSULE_CONFIG_INFO : hash d'arbre 0x8E7C5F77 sur 359/359
  [ok]   CAPSULE_CONFIG_INFO : somme A..E == 100 sur 359/359
  [ok]   CAPSULE_CONFIG_INFO : séparateur 0xFFFFFF00 @0x490C
  ...
```

## Conventions

- **File offsets**: hexadecimal, relative to the start of the file.
- **Addresses**: hexadecimal, absolute in FCRAM (`0x08xxxxxx`). They change on
  every emulator restart — relocate them before use.
- **Status** of a claim: `proven` (measured, with the evidence),
  `[to confirm]` (work in progress), or listed in
  [99-impasses](docs/99-impasses.md) (refuted, with the test that refuted it).
- A count is always validated by `count × stride == section size`. A table whose
  product does not land exactly is parsed wrong.

## Tests

The CfgBin rules are covered by a dependency-free suite that builds its own
files in memory — no game file is required:

```bash
python -m unittest discover -s tests -v
```

There are 128 of them; the ones that need the game files skip themselves when
no extraction folder is given.

```bash
YKW_DATA=/path/to/extracted python -m unittest discover -s tests -v
```

## Contributing

Corrections are welcome, especially those that **contradict** a page: open an
issue with the offset, the value you read, and the command that produced it. A
refuted claim is worth as much as a confirmation — it belongs in
[99-impasses](docs/99-impasses.md).

## Licence

- `docs/` and `data/`: [CC BY-NC-SA 4.0](LICENSE-docs.md)
- `tools/`: [MIT](LICENSE)

## Disclaimer

Independent research project, not affiliated with, associated with, authorised
or endorsed by Nintendo, Level-5 or any of their subsidiaries. No game file is
hosted or distributed here: only notes, structures and scripts. You must supply
your own dump. See [LEGAL.md](LEGAL.md).
