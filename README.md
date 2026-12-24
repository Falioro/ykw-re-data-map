# ykw1-re-data-map

[![Tests](https://github.com/Falioro/ykw1-re-data-map/actions/workflows/test.yml/badge.svg)](https://github.com/Falioro/ykw1-re-data-map/actions/workflows/test.yml)
[![Release v1.4](https://img.shields.io/badge/release-v1.4-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/code-MIT-green.svg)](LICENSE)
[![Docs: CC BY-NC-SA 4.0](https://img.shields.io/badge/docs%20%26%20data-CC%20BY--NC--SA%204.0-lightgrey.svg)](LICENSE-docs.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B%20(stdlib%20only)-blue.svg)](https://www.python.org/)

[Français](README.fr.md) | [English](README.md) | [Changelog](CHANGELOG.md) | [License](LICENSE)

> **Yo-kai Watch 3DS RE Ecosystem:** **[YKW1 Data Map](https://github.com/Falioro/ykw1-re-data-map)** · [YKW2 Psychic Specters Data Map](https://github.com/Falioro/ykw2-re-data-map) · [YKW3 Data Map](https://github.com/Falioro/ykw3-re-data-map)

Technical reverse-engineering data map of **Yo-kai Watch 1** (Nintendo 3DS,
Europe): NCSD/NCCH/ExeFS/RomFS containers, `ARC0` archives, `.cfg.bin` T2b
tables, `.xq` event scripts, PRNGs, save format, combat/stat formulas, and
verified RAM/`.code` addresses — accompanied by standalone Python tools
(standard library only) so every claim can be independently re-verified.

**Evidence discipline:** every claim cites its exact **file offset** or
**memory address**. Anything unproven is marked `[to confirm]`. No ROMs,
`.code` binaries, extracted game assets, saves, or encryption keys are stored in
this repository (see [LEGAL.md](LEGAL.md)).

## Measured Target

| Field | Value |
|---|---|
| Game | Yo-kai Watch (Level-5, 2013) — **Europe** |
| Media | `.3ds` (CCI/NCSD), `1.24 GB`, **decrypted** |
| Product Code | `CTR-P-AYWP` |
| Title ID | `0004000000167800` |
| Emulator | Azahar 2126.2, built-in GDB stub (`-g 24689`) |
| Debugger | `arm-none-eabi-gdb` 14.2 |

## Systems Map

*(Detailed technical notes in `docs/` are written in French with exact hex offsets, RAM/`.code` addresses, and Ghidra/Rizin proofs.)*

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
| 99 | [Dead Ends](docs/99-impasses.md) | refuted hypotheses | — |

✅ proven · 🟡 partial · ❌ unknown

## Tools (`tools/` — Python stdlib only)

| Script | Purpose |
|---|---|
| `tools/cfgbin.py` | `.cfg.bin` library (header, node walking, `count × stride`, T2b footer) — no CLI |
| `tools/lzss.py` | Decompress ExeFS `.code` (reverse LZSS; checked against a RAM dump: **0 bytes off over 3,934,184**) |
| `tools/arc0_extract.py` | List, search (`--grep`), and extract named files from `yw1_a.fa` |
| `tools/capsule.py` | Inspect Crank-a-kai prize lists and their weights |
| `tools/crank_predict.py` | Predict upcoming Crank-a-kai pulls for all 17 coins from `game1.yw` (section `0x0E`, Xorshift128) or a manual state |
| `tools/friend_rate.py` | List the nine recruitment classes of `chara_param` |
| `tools/yw_save.py` | Decrypt or re-encrypt `game1.yw` / `head.yw` |
| `tools/yw_sections.py` | Walk the TLV section tree of a decrypted save |
| `tools/items.py` | Read inventory items from an encrypted `game1.yw` |
| `tools/medallium.py` | Enable Medallium entries in a save |
| `tools/live_session.py` | Read FCRAM through Azahar's GDB stub (`-g 24689`), refusing unmapped addresses |
| `tools/xq.py` | Decompress and disassemble `.xq` scripts (`XQ32` / `XSEQ`) |
| `tools/validate.py` | Read-only validator checking extracted tables against [`data/tables.json`](data/tables.json) |

Data lives in `data/`: [`data/addresses.yml`](data/addresses.yml) (hand-editable
RAM address book) and [`data/tables.json`](data/tables.json) (table specs and
invariants).

## Rust CLI mirror (`rust/` — `ykw1`)

A standalone pure-Rust mirror of every Python tool lives in [`rust/`](rust/) with
zero Python runtime dependency (including a native TCP GDB RSP client for
`live-session`) and verified differential parity (`cargo test`). `tools/`
remains completely untouched.

| Python tool | Rust subcommand |
|---|---|
| `tools/cfgbin.py` | `ykw1 cfgbin <file>` |
| `tools/lzss.py` | `ykw1 lzss <rom> [-o <file>]` |
| `tools/arc0_extract.py` | `ykw1 arc0 --archive <fa> [--list \| --name <path>]` |
| `tools/capsule.py` | `ykw1 capsule <capsule_config.cfg.bin>` |
| `tools/crank_predict.py` | `ykw1 crank-predict --capsule <file> (--save \| --state)` |
| `tools/friend_rate.py` | `ykw1 friend-rate <chara_param_0.01.cfg.bin>` |
| `tools/yw_save.py` | `ykw1 save {decrypt\|encrypt} <src> <dst> [--seed <n>]` |
| `tools/yw_sections.py` | `ykw1 sections <decrypted_save>` |
| `tools/items.py` | `ykw1 items <save.yw>` |
| `tools/medallium.py` | `ykw1 medallium <save.yw> <medal>...` |
| `tools/live_session.py` | `ykw1 live-session --rom <3ds> [--read <addr>] [--rsp]` |
| `tools/xq.py` | `ykw1 xq <script.xq> [--common <file>]` |
| `tools/validate.py` | `ykw1 validate [--dir <dir>] [--spec <json>] [--quiet]` |

```powershell
cd rust
cargo build --release
cargo test            # unit tests + Rust-vs-Python differential parity
cargo clippy --all-targets -- -D warnings
```

## Quick Start

```powershell
# 1. Autonomous unit tests (no ROM required, 173 tests / 21 skipped)
python -W error::ResourceWarning -m unittest discover -s tests -v

# 2. Read-only validation of extracted .cfg.bin tables from your own dump
python tools/validate.py --dir C:\path\to\extracted_files

# 3. Full test suite with local artifacts (kept outside the Git repo)
$env:YKW_DATA = "C:\path\to\extracted"
$env:YKW_CODE = "C:\path\to\code.bin"
$env:YKW_ROM  = "C:\path\to\game.3ds"
$env:YKW_SAVE = "C:\path\to\game1_body.bin"
python -W error::ResourceWarning -m unittest discover -s tests -v
```

## Practical FAQ

- **Can I predict the Crank-a-kai RNG from `game1.yw`?**
  Yes — it is **100% deterministic** and verified live on Azahar. Each coin has its own 16-byte Xorshift128 state in section `0x0E` of `game1.yw` (`0x8470..0x8670`, see [docs/06](docs/06-rng.md)):
  ```bash
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --all --count 5
  python tools/crank_predict.py --capsule capsule_config.cfg.bin --save game1.yw --names-dir <extracted_dir> --find "Damona"
  ```
- **Can I also predict befriending or battle RNG from `game1.yw`?**
  No: battle rolls and befriending (`IsDesireFriend`, Xorshift128 channel 1 at `0x006297CC`) live only in RAM and are seeded from the system clock on boot (see [docs/06](docs/06-rng.md) and [docs/07](docs/07-friend-rate.md)).
- **Where do I find the offset or hash of a Yo-kai, item, or shop?**
  In the full catalogs: [19 — Yo-kai & Boss Catalog](docs/19-catalogue-yokai.md) (`398` entries), [20 — Items Catalog](docs/20-catalogue-objets.md) (`381` items), and [21 — Shops Catalog](docs/21-catalogue-boutiques.md) (`30` shops).
- **How do I check another region (US / JP) or reproduce this RE workflow?**
  Extract files with `tools/arc0_extract.py` and run `tools/validate.py` to spot count/size differences. The full toolchain workflow ([Azahar](https://github.com/azahar-emu/azahar), [Ghidra](https://github.com/NationalSecurityAgency/ghidra), [Rizin](https://github.com/rizinorg/rizin), [REA](https://github.com/morluto/rea), [CfgBinEditor](https://github.com/onepiecefreak3/CfgBinEditor)) is documented in [docs/18-methodologie-re.md](docs/18-methodologie-re.md).
- **Why are no ROMs or `.cfg.bin` files included?**
  For legality and hygiene ([LEGAL.md](LEGAL.md)). Every unit test runs offline using synthetic in-memory binary fixtures.

## License

- `docs/` and `data/`: [CC BY-NC-SA 4.0](LICENSE-docs.md)
- `tools/`, `tests/`, and `rust/`: [MIT](LICENSE)

## Disclaimer

Independent research project, not affiliated with, associated with, authorised
or endorsed by Nintendo, Level-5, or any of their subsidiaries. No game file is
hosted or distributed here: only notes, structures, measurements, and scripts.
You must supply your own dump. See [LEGAL.md](LEGAL.md).
