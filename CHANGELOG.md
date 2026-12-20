# Changelog

Notable changes to **ykw-re-data-map** (Yo-kai Watch 1, Nintendo 3DS, Europe).
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions are the Git tags.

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
