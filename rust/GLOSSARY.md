# Glossary — Yo-kai Watch 1 Domain & Rust Mapping

| Domain Term / Python Module | Rust Module / Entry | Description |
|---|---|---|
| NCSD / NCCH / ExeFS / reverse-LZSS (`tools/lzss.py`) | `src/lzss.rs` (`ykw1 lzss`) | Reverse-direction LZSS decompressor for `.code` extracted from ExeFS inside a decrypted `.3ds` NCSD/NCCH image. |
| Level-5 T2b CfgBin (`tools/cfgbin.py`) | `src/cfgbin.rs` (`ykw1 cfgbin`) | Binary configuration tree format (`0x62327401` footer magic, node descriptors, 4-byte aligned fields, string table). |
| `game1.yw` / `YWCipher` (`tools/yw_save.py`) | `src/yw_save.rs` (`ykw1 save`) | Save cipher driven by Xorshift128 PRNG, indirect S-box swap shuffle, 256 odd primes, and trailing `<crc32, seed>` footer. |
| Save TLV sections (`tools/yw_sections.py`) | `src/yw_sections.rs` (`ykw1 sections`) | Recursive `0xFFFE`..`0xFEFF` tagged section tree inside a decrypted `game1.yw`. |
| `L5CC` + `XQ32` / `XSEQ` (`tools/xq.py`) | `src/xq.rs` (`ykw1 xq`) | Level-5 compressed chunks (raw, LZ10, Huffman 4/8-bit, RLE) and script bytecode disassembler. |
| `ARC0` archive (`tools/arc0_extract.py`) | `src/arc0.rs` (`ykw1 arc0`) | `yw1_a.fa` archive reader with L5CC-compressed directory/entry/name tables and CRC-32 validation. |
| Bingo-kai pools (`tools/capsule.py`) | `src/capsule.rs` (`ykw1 capsule`) | Capsule prize lists and weights parsed from `capsule_config.cfg.bin`. |
| Save inventory (`tools/items.py`) | `src/items.rs` (`ykw1 items`) | Item slot table at offset `0x5F0` (`12`-byte stride) inside a decrypted save. |
| Medallium bitset (`tools/medallium.py`) | `src/medallium.rs` (`ykw1 medallium`) | Bitfield at offset `0x4DC` tracking unlocked Yo-kai entries in `game1.yw`. |
| Friend-rate tiers (`tools/friend_rate.py`) | `src/friend_rate.rs` (`ykw1 friend-rate`) | Nine `CHARA_FRIEND_RATE_INFO` classes (`0x9DC1AD51`) inside `chara_param_0.01.cfg.bin`. |
| Crank-a-kai predictor (`tools/crank_predict.py`) | `src/crank_predict.rs` (`ykw1 crank-predict`) | Deterministic Xorshift128 (`0x0029FC20`) predictor across 17 coins using section `0x0E` (`0x8470..0x8670`). |
| Table validator (`tools/validate.py`) | `src/validate.rs` (`ykw1 validate`) | Read-only checker verifying extracted `.cfg.bin` files against `data/tables.json`. |
| Azahar ExHeader & GDB (`tools/live_session.py`) | `src/live_session.rs` (`ykw1 live-session`) | ExHeader segment mapper, `arm-none-eabi-gdb` launcher, and native `--rsp` TCP memory reader. |
