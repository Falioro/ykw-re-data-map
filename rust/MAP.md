# Migration Map — `ykw1-re-data-map` → `ykw1`

| Wave | Python Tool | Rust Module | Subcommand | Status | Parity & Tests |
|---|---|---|---|---|---|
| 1 | `tools/lzss.py` | `src/lzss.rs` | `ykw1 lzss` | done | 3 unit + `parity_lzss` (bit-identical) |
| 1 | `tools/cfgbin.py` | `src/cfgbin.rs` | `ykw1 cfgbin` | done | 3 unit + smoke check in `parity_capsule_items_medallium_crank` |
| 1 | `tools/yw_save.py` | `src/yw_save.rs` | `ykw1 save` | done | 3 unit + `parity_save_encrypt_decrypt` (bit-identical) |
| 1 | `tools/yw_sections.py` | `src/yw_sections.rs` | `ykw1 sections` | done | 1 unit + `parity_sections` (exact stdout + exit) |
| 1 | `tools/xq.py` | `src/xq.rs` | `ykw1 xq` | done | 3 unit + `parity_xq_and_xseq` (exact stdout + exit) |
| 1 | `tools/arc0_extract.py` | `src/arc0.rs` | `ykw1 arc0` | done | `parity_arc0_list_and_extract_exit_codes` (exit `0` / `3`) |
| 2 | `tools/capsule.py` | `src/capsule.rs` | `ykw1 capsule` | done | `parity_capsule_items_medallium_crank` (exact stdout + exit) |
| 2 | `tools/items.py` | `src/items.rs` | `ykw1 items` | done | `parity_capsule_items_medallium_crank` (exact stdout + exit) |
| 2 | `tools/medallium.py` | `src/medallium.rs` | `ykw1 medallium` | done | `parity_capsule_items_medallium_crank` (bit-identical `.yw` + stdout) |
| 2 | `tools/friend_rate.py` | `src/friend_rate.rs` | `ykw1 friend-rate` | done | `parity_friend_rate` (exact stdout + exit) |
| 2 | `tools/crank_predict.py` | `src/crank_predict.rs` | `ykw1 crank-predict` | done | 2 unit + `parity_capsule_items_medallium_crank` (exact stdout + `--find`) |
| 2 | `tools/validate.py` | `src/validate.rs` | `ykw1 validate` | done | `parity_validate` (exit `0`, `1`, `2` + exact stdout) |
| 3 | `tools/live_session.py` | `src/live_session.rs` | `ykw1 live-session` | done | 2 unit (incl. TCP loopback `--rsp`) + `parity_live_session_print_only` |

**Verification summary:**
- `cargo fmt --check` — pass
- `cargo clippy --all-targets -- -D warnings` — pass (0 warnings)
- `cargo test` — `17` unit tests passed + `9` Rust-vs-Python differential parity tests passed (`0` failed, `0` ignored)
- `python -W error::ResourceWarning -m unittest discover -s tests` — `173` tests OK (`21` skipped, `tools/` and `tests/` untouched)
