# ykw-re-data-map

[![Tests](https://github.com/Falioro/ykw-re-data-map/actions/workflows/test.yml/badge.svg)](https://github.com/Falioro/ykw-re-data-map/actions/workflows/test.yml)
[![Release v1.3](https://img.shields.io/badge/release-v1.3-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B%20(stdlib%20only)-blue.svg)](https://www.python.org/)

[French](README.fr.md) | [English](README.md) | [Changelog](CHANGELOG.md)

> **Yo-kai Watch 3DS RE Ecosystem:** **[YKW1 Data Map](https://github.com/Falioro/ykw-re-data-map)** · [YKW2 Psychic Specters Data Map](https://github.com/Falioro/Yo-kai-Watch-2-Psychic-Specters-data-map) · [YKW3 Data Map](https://github.com/Falioro/ykw3-re-data-map) · [YKW1 Kaizo Mod](https://github.com/Falioro/ykw-kaizo)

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
| Emulator | Azahar 2126.2, built-in GDB stub (`-g 24689`) |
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
| 03 | [Tables](docs/03-tables.md) | capsule, params, `chara_base` revisions, encounters | ✅ |
| 04 | [RAM](docs/04-ram.md) | FCRAM address book & static `0x005C7xxx` roots | ✅ |
| 05 | [Save](docs/05-save.md) | `game1.yw` + `head.yw`: money, inventory, team | ✅ |
| 06 | [Randomness](docs/06-rng.md) | LCG, Xorshift128, Crank-a-kai & befriend RNG | ✅ |
| 07 | [Friend rate](docs/07-friend-rate.md) | the befriend table and the pool's hashes | ✅ |
| 08 | [Medallium](docs/08-medallium.md) | numbering, layout, save bitfield | ✅ |
| 09 | [Legend seal](docs/09-legende.md) | the five legendary seals and their lists | ✅ |
| 10 | [XQ32 scripts](docs/10-xq.md) | `XQ32`/`XSEQ` format, L5CC sections & bytecode | ✅ |
| 11 | [Combat & AI](docs/11-combat.md) | battle tables, skills, inspirits, damage/hit/crit/heal formulas | ✅ |
| 12 | [Stats & Yo-kai](docs/12-stats-et-yokai.md) | hidden stats (IVs), cubic stat formula (`1..99`), attitudes & evolutions | ✅ |
| 13 | [Weather & Time](docs/13-meteo-et-heure.md) | internal clock (`0x005C7A30`), day/night periods, weather & Oni Time | ✅ |
| 14 | [Bugs & Fishing](docs/14-insectes-et-peche.md) | `watchmap_common`, `ITEM_CREATURE`, capture wheel & Rare ★ logic | ✅ |
| 15 | [Daily & Manor](docs/15-quotidien-et-auberge.md) | 06:00 daily reset (`0x0098`), RTC check (`head.yw`), Wayfarer Manor & Pandanoko | ✅ |
| 16 | [Items, Fusions & Shops](docs/16-objets-fusions-boutiques.md) | `item_config_0.05d` (`381` items, `60` equipment), `combine_config` (`44` fusions), `30` shops | ✅ |
| 17 | [Quests, World & Codes](docs/17-quetes-monde-et-codes.md) | `quest_config_0.02` (`142` quests), `52` wanted Yo-kai, `common_enc_0.02m`, passwords & QR | ✅ |
| 18 | [RE Methodology](docs/18-methodologie-re.md) | end-to-end procedure: `lzss`/`arc0`/`cfgbin`/`xq`, Ghidra, Rizin, REA, Azahar + GDB | ✅ |
| 19 | [Yo-kai & Boss Catalog](docs/19-catalogue-yokai.md) | complete list of all `398` entries (`5` legendaries, `59` rares, `213` normals, `121` bosses) with offsets & hashes | ✅ |
| 20 | [Items Catalog](docs/20-catalogue-objets.md) | complete list of all `381` items (`60` equipment, `132` consumables, `129` key items, `60` creatures) with offsets, prices & stats | ✅ |
| 21 | [Shops Catalog](docs/21-catalogue-boutiques.md) | all `30` shops (`shop_shp*.cfg.bin`, `241` articles) with prices & unlock conditions | ✅ |
| 99 | [Dead ends](docs/99-impasses.md) | refuted hypotheses | — |

✅ proven · 🟡 partial · ❌ unknown

## What the tools answer

| Script | Question |
|---|---|
| `tools/cfgbin.py` | How is a `.cfg.bin` laid out? Header, node walking, `count × stride`, T2b footer — used by the other scripts as a library, no CLI |
| `tools/lzss.py` | Decompress the ExeFS `.code` (the backwards LZSS the loader applies); its output is checked against a RAM dump (**0 bytes off over 3,934,184**) |
| `tools/arc0_extract.py` | Pull one named file out of the `yw1_a.fa` archive |
| `tools/capsule.py` | What are the Crank-a-kai prize lists and their weights? |
| `tools/crank_predict.py` | Predict upcoming Crank-a-kai pulls for all 17 coins from `game1.yw` (section `0x0E`, Xorshift128) or a manual state |
| `tools/friend_rate.py` | What are the nine recruitment classes of `chara_param`? |
| `tools/yw_save.py` | Decrypt or re-encrypt `game1.yw` |
| `tools/yw_sections.py` | Walk the section tree of a decrypted save |
| `tools/items.py` | Which items are in this save? |
| `tools/medallium.py` | Enable Medallium entries in this save |
| `tools/live_session.py` | Read FCRAM through Azahar's GDB stub, refusing addresses the exheader does not map |
| `tools/xq.py` | Decompress and disassemble an `.xq` script (`XQ32` / `XSEQ`) |
| `tools/validate.py` | Re-check `data/tables.json` against files you extracted |

Data lives in `data/`: `addresses.yml` (the RAM address book, hand-editable) and
`tables.json` (table descriptions plus the invariants the validator checks).

## Rust CLI mirror (`rust/` — `ykw1`)

A standalone pure-Rust mirror of every Python tool lives in [`rust/`](rust/) with
zero Python runtime dependency and verified differential parity (`cargo test`).
The Python scripts in `tools/` remain completely untouched.

| Python tool | Rust subcommand | Notes |
|---|---|---|
| `tools/cfgbin.py` | `ykw1 cfgbin <file>` | Format/footer/node inspector |
| `tools/lzss.py` | `ykw1 lzss <rom> [-o <file>]` | Reverse-LZSS `.code` extractor |
| `tools/arc0_extract.py` | `ykw1 arc0 --archive <fa> [--list \| --name <path>]` | Exits `3` when extracted blob has no T2b footer |
| `tools/capsule.py` | `ykw1 capsule <capsule_config.cfg.bin>` | Crank-a-kai prize lists |
| `tools/crank_predict.py` | `ykw1 crank-predict --capsule <file> (--save \| --state)` | Xorshift128 predictor across all 17 coins |
| `tools/friend_rate.py` | `ykw1 friend-rate <chara_param_0.01.cfg.bin>` | 9 recruitment tiers |
| `tools/yw_save.py` | `ykw1 save {decrypt\|encrypt} <src> <dst> [--seed <n>]` | `game1.yw` / `head.yw` cipher |
| `tools/yw_sections.py` | `ykw1 sections <decrypted_save>` | TLV section tree walker |
| `tools/items.py` | `ykw1 items <save.yw>` | Save inventory reader |
| `tools/medallium.py` | `ykw1 medallium <save.yw> <medal>...` | In-place Medallium bitset editor |
| `tools/live_session.py` | `ykw1 live-session --rom <3ds> [--read <addr>] [--rsp]` | GDB stub launcher + native TCP `--rsp` reader |
| `tools/xq.py` | `ykw1 xq <script.xq> [--common <file>]` | `XQ32` / `XSEQ` disassembler |
| `tools/validate.py` | `ykw1 validate [--dir <dir>] [--spec <json>] [--quiet]` | `data/tables.json` invariant checker |

```bash
cd rust
cargo build --release
cargo test            # unit tests + Rust-vs-Python differential parity
cargo clippy --all-targets -- -D warnings
```

## Install

Python 3.10 or newer, standard library only — nothing to install:

```bash
git clone https://github.com/Falioro/ykw-re-data-map
cd ykw-re-data-map
```

You need a dump of the game that **you** own, and its files extracted into a
folder (see [docs/01](docs/01-romfs-arc0.md) for the extraction).

## Quick start

The test suite needs no game file — it builds its own CfgBin images in memory:

```bash
python -m unittest discover -s tests
# Ran 173 tests in 0.08s
# OK (skipped=21)
```

Then check the extracted tables against what is documented:

```bash
python tools/validate.py --dir /path/to/extracted_files
```

`validate.py` changes nothing: it opens the files read-only and compares them
with the values in `data/tables.json`. Expected output (the validator prints in
French):

```
capsule_config.cfg.bin
  [ok]   taille = 24032
  [ok]   data_size @0x04 = 23744
  [ok]   nœuds @0x00 = 681
  [ok]   CAPSULE_CONFIG_INFO : compte à 0x18 = 359
  [ok]   CAPSULE_CONFIG_INFO : 359 entrées x 52 o depuis 0x1C
  [ok]   CAPSULE_CONFIG_INFO : somme A..E == 100 sur 359/359
  ...
```

## Usage

**A save, from encrypted file to readable sections.** `items.py` and
`medallium.py` take the encrypted file and decrypt in memory; the other two
work on a decrypted copy:

```bash
python tools/yw_save.py decrypt game1.yw game1.clear.yw
python tools/yw_sections.py game1.clear.yw
python tools/items.py game1.yw
```

**One file out of the archive.** `tools/arc0_extract.py` decodes the ARC0
directory/entry/name tables autonomously (`--index` is optional); `--list` and
`--grep` search it:

```bash
python tools/arc0_extract.py --archive yw1_a.fa \
    --name data/res/character/chara_param_0.01.cfg.bin
```

**Memory while the game runs.** Start Azahar with `-g 24689` *and* enable
*Debugging → Enable GDB stub* (`-g` only sets the port):

```bash
python tools/live_session.py --rom game.3ds --read 0x0853A000 --words 16
```

## Configuration

| Variable | Used by | Meaning |
|---|---|---|
| `YKW_DATA` | `tests/` | Folder holding the extracted `.cfg.bin` files; tests that need them skip when it is unset |
| `YKW_CODE` | `tests/` | Path to the decompressed ExeFS `.code`; the three RNG tests skip when it is unset |

## FAQ

- **"I want to predict the Crank-a-kai RNG"**
  Yes — it is **100% deterministic** and verified live on Azahar: each coin has its own 16-byte Xorshift128 state in section `0x0E` of `game1.yw` (`0x8470..0x8670`, see [docs/06](docs/06-rng.md)). Run:
  ```bash
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --all --count 5
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --names-dir <extracted_dir> --find "Damona"
  ```
  Pass `--names-dir <extracted_dir>` (with `item_config_0.05d`, `item_text_fr`, `chara_param_0.02`, `chara_base_0.04j`, `chara_text_fr`) to print human-readable Yo-kai and item names.
- **"Can I also predict befriending or battle RNG from `game1.yw`?"**
  Not from the save file alone: battle rolls and befriending (`IsDesireFriend`, Xorshift128 channel 1 at `0x006297CC`) live only in RAM and are seeded from the system clock on boot (see [docs/06](docs/06-rng.md) and [docs/07](docs/07-friend-rate.md)).
- **"Where do I find the offset or hash of a Yo-kai, item, or shop?"**
  Everything is listed in the full catalogs: [19 — Yo-kai & Boss Catalog](docs/19-catalogue-yokai.md) (`398` entries), [20 — Items Catalog](docs/20-catalogue-objets.md) (`381` items), and [21 — Shops Catalog](docs/21-catalogue-boutiques.md) (`30` shops).
- **"How can I reproduce this reverse engineering myself?"**
  Follow the step-by-step workflow (ARC0 extraction, LZSS decompression, Rizin, Ghidra headless, REA, Azahar + GDB stub) in [docs/18-methodologie-re.md](docs/18-methodologie-re.md).

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `FileNotFoundError: chara_param_0.01.cfg.bin` | The folder was not given: set `YKW_DATA`, or run only the self-contained tests |
| `gdb: connection timed out` | The stub is disabled in the emulator, `-g` alone does not enable it: *Debugging → Enable GDB stub* |
| `CRC` mismatch in `yw_save.py` | The file is not a `game1.yw` of this release, or it is already decrypted |
| `validate.py` reports a wrong size | The extracted file comes from another region — the structure holds, the counters do not |
| An address no longer holds the value | FCRAM moves on every emulator restart: re-locate it, see [docs/04](docs/04-ram.md) |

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

```bash
python -m unittest discover -s tests -v          # 173 tests, 21 skip
YKW_DATA=/path/to/extracted YKW_CODE=/path/to/code.bin \
    YKW_ROM=/path/to/game.3ds YKW_SAVE=/path/to/game1_body.bin \
    python -m unittest discover -s tests -v      # everything runs (0 skip)
```

The 20 skipped ones are measurements, not code: they check the invariants the
pages claim (`chara_param`, `chara_base`, `chara_ability`, the LCG) against the
real files and need `YKW_DATA` / `YKW_CODE` to run.

## Repositories and tools used

See [docs/18-methodologie-re.md](docs/18-methodologie-re.md) for the full step-by-step workflow:

- **[Azahar](https://github.com/azahar-emu/azahar)** — Nintendo 3DS emulator and built-in GDB stub (`-g 24689`);
- **[Ghidra](https://github.com/NationalSecurityAgency/ghidra)** — headless ARM32 static analysis and decompilation;
- **[Rizin](https://github.com/rizinorg/rizin)** — fast ARM32 disassembly and binary table inspection;
- **[REA (Reverse Engineer Anything)](https://github.com/morluto/rea)** — MCP server for assisted reverse engineering;
- **[CfgBinEditor](https://github.com/onepiecefreak3/CfgBinEditor)** — reference implementation of the Level-5 T2b (`.cfg.bin`) format;
- **[Mt. Wildwood Wiki](https://mtwildwood.net/fr/yw1/)** — community reference used to cross-check Yo-kai Watch 1 mechanics coverage;
- **[ykw-kaizo](https://github.com/Falioro/ykw-kaizo)** — downstream Kaizo / Hardcore mod project built on top of this map.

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
