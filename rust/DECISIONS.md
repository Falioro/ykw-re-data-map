# Architecture Decisions — `ykw1` (Pure Rust Mirror)

These ADRs govern the pure-Rust CLI mirror of `ykw-re-data-map/tools/*.py`,
agreed before implementation (ADR-001 through ADR-007).

## ADR-001 — Unified Binary Shape
Build a single unified CLI binary `ykw1` inside `rust/` with one subcommand per
Python tool (`ykw1 <subcmd>`), plus an inspector subcommand `ykw1 cfgbin` for
the library-only `tools/cfgbin.py`.

## ADR-002 — Python Coexistence (Zero Changes to `tools/` or `tests/`)
Leave `tools/*.py` and `tests/*.py` 100% untouched. `rust/` compiles into a
standalone pure-Rust binary with zero Python runtime dependency.

## ADR-003 — Full Scope (100% of Tools + Native GDB RSP)
Port all 13 Python modules, including `tools/live_session.py`. Preserve the
existing `arm-none-eabi-gdb` launcher behavior and add an optional `--rsp` flag
implemented natively via `std::net::TcpStream` for direct GDB Remote Serial
Protocol memory reads.

## ADR-004 — Exact Functional & Output Parity
Match produced file bytes, computations, stdout formatting, and exit codes
1-for-1 (float tolerance `1e-6` only if floating-point rounding ever differs).
Error messages on stderr are idiomatic Rust. Parity is verified by automated
Rust-vs-Python differential tests on synthetic fixtures (no ROMs required).

## ADR-005 — Minimal Dependencies & CI
Use lightweight standard crates only:
- `clap` (derive CLI parsing)
- `crc32fast` (CRC-32)
- `encoding_rs` (CP932 / Shift-JIS string decoding)
- `serde` / `serde_json` (`data/tables.json` parsing)
- `unicode-normalization` (NFKD accent-insensitive matching in `crank-predict`)

Add a `rust` CI job (Ubuntu + Windows) running `cargo fmt --check`,
`cargo clippy --all-targets -- -D warnings`, and `cargo test`.

## ADR-006 — Cross-Repo Order & Checkpoints
Sequence across the Yo-kai Watch data-map ecosystem is YKW1 → YKW2 → YKW3, with
a mandatory user review checkpoint after each repository completes.

## ADR-007 — Docs, Legal Hygiene & Git
Update `.gitignore` (`rust/target/`), `.github/workflows/test.yml`, `README.md`,
and `README.fr.md`. Never store ROMs, `.code` binaries, extracted game assets,
saves, or encryption keys (`LEGAL.md`). Do not commit or push before user review.
