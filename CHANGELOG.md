# Changelog

Notable changes to **ykw1-re-data-map** (Yo-kai Watch 1, Nintendo 3DS, Europe).
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions are the Git tags.

## [1.4] - 2026-12-22

### Added
- **Pure-Rust CLI mirror `ykw1` (`rust/`)**: standalone binary mirroring all 13 Python tools (`lzss`, `cfgbin`, `save`, `sections`, `xq`, `arc0`, `capsule`, `items`, `medallium`, `friend-rate`, `crank-predict`, `validate`, `live-session` with native TCP `--rsp` GDB reader), zero Python runtime dependency.
- Automated Rust-vs-Python differential parity tests (`rust/tests/parity.rs`) and `rust` CI job on Ubuntu + Windows (`cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`).
- `.github/dependabot.yml` for weekly `github-actions` and `cargo` (`rust/`) dependency updates.
- `ADR-008` in `rust/DECISIONS.md` documenting parser duplication across YKW1/YKW2/YKW3 and the future shared `ykw-core` crate evolution path.

### Changed
- Repository renamed from `ykw-re-data-map` to **`ykw1-re-data-map`**; badges, URLs, clone snippet, docs, and Cargo metadata updated (GitHub redirects the old URL).
- Dual-license metadata harmonized: MIT badge/section explicitly covers `tools/`, `tests/`, and `rust/`; added `Docs: CC BY-NC-SA 4.0` badge linking to `LICENSE-docs.md`.
- Removed broken links to the private `ykw-kaizo` repository from public READMEs and updated ecosystem links to `ykw2-re-data-map`.
- Bumped `rust/Cargo.toml` version to `1.4.0`.

### Fixed
- `LICENSE-docs.md`: fixed broken link `[LICENSE-tools.md](LICENSE-tools.md)` → `[LICENSE](LICENSE)` and explicitly included `tests/` and `rust/`.

## [1.3] - 2026-12-20

### Added
- GitHub Actions workflow `Tests` running `python -m unittest discover -s tests -v`.
- `data/tables.json` extended to **14 files** validated by `tools/validate.py`.

### Fixed
- `tools/cfgbin.py`: the `.cfg.bin` sniff now handles string tables correctly.
- `docs/14-insectes-et-peche.md`: corrections.

### Note
- A few `[à confirmer]` / `[to confirm]` markers remain on purpose in
  `docs/03-tables.md` (column names of one table) and `docs/99-impasses.md`
  (a documented working hypothesis). They are not claimed as proven.

## [1.2] - 2026-12-15

### Added
- Complete catalogs: **398 Yo-kai & bosses**, **381 items**, **30 shops**
  (`docs/19`, `docs/20`, `docs/21`).
- Crank-a-kai predictor `tools/crank_predict.py`, with `--find` to locate upcoming
  Yo-kai/item pulls across coins.
- Hidden Terror Time countdown (`0x05D4`, 36 s – 90 min, ×4 in rain) and a README FAQ.

## [1.1] - 2026-12-15

### Added
- Pages 16–18: items/fusions/shops, quests/world/codes, RE methodology.
- Unit/CLI tests for `tools/items.py` and `tools/medallium.py`.

### Changed
- Remaining `[to confirm]` markers closed at the time of this release.

## [1.0] - 2026-12-15

### Added
- First complete data map of Yo-kai Watch 1 (EU): containers, `.cfg.bin` tables,
  RAM addresses, save format, RNG, combat/stats, weather and clock, Medallium,
  Legendary, `XQ32` scripts, and the Python tools that re-check every claim.

## Legal

No ROM, `.code`, archive, `.cfg.bin`, save or key is distributed. See [LEGAL.md](LEGAL.md).
