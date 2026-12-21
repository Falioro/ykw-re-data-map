//! Differential parity tests comparing the pure-Rust `ykw1` CLI against
//! the original `tools/*.py` scripts on synthetic temporary fixtures.
//!
//! Zero ROMs, saves, or game assets are required.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use std::sync::atomic::{AtomicUsize, Ordering};

static COUNTER: AtomicUsize = AtomicUsize::new(0);

struct TempDir(PathBuf);

impl TempDir {
    fn new(prefix: &str) -> Self {
        let id = COUNTER.fetch_add(1, Ordering::Relaxed);
        let dir =
            std::env::temp_dir().join(format!("ykw1_parity_{prefix}_{}_{id}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        Self(dir)
    }

    fn path(&self) -> &Path {
        &self.0
    }
}

impl Drop for TempDir {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn repo_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .to_path_buf()
}

fn rust_bin() -> &'static str {
    env!("CARGO_BIN_EXE_ykw1")
}

fn python_exe() -> String {
    for cand in ["python", "python3"] {
        if Command::new(cand).arg("--version").output().is_ok() {
            return cand.to_string();
        }
    }
    panic!("python interpreter not found in PATH for differential parity tests");
}

fn run_rust(args: &[&str]) -> Output {
    Command::new(rust_bin()).args(args).output().unwrap()
}

fn run_py(script: &str, args: &[&str]) -> Output {
    let py = python_exe();
    let script_path = repo_root().join("tools").join(script);
    Command::new(py)
        .env("PYTHONUTF8", "1")
        .env("PYTHONIOENCODING", "utf-8")
        .arg(script_path)
        .args(args)
        .output()
        .unwrap()
}

fn norm(bytes: &[u8]) -> String {
    String::from_utf8_lossy(bytes).replace("\r\n", "\n")
}

fn assert_parity(name: &str, py: &Output, rs: &Output) {
    assert_eq!(
        rs.status.code(),
        py.status.code(),
        "[{name}] exit code mismatch\npy stdout:\n{}\nrs stdout:\n{}\npy stderr:\n{}\nrs stderr:\n{}",
        norm(&py.stdout),
        norm(&rs.stdout),
        norm(&py.stderr),
        norm(&rs.stderr)
    );
    assert_eq!(
        norm(&rs.stdout),
        norm(&py.stdout),
        "[{name}] stdout mismatch\n--- PYTHON ---\n{}\n--- RUST ---\n{}",
        norm(&py.stdout),
        norm(&rs.stdout)
    );
}

fn l5_raw(data: &[u8]) -> Vec<u8> {
    let mut out = ((data.len() as u32) << 3).to_le_bytes().to_vec();
    out.extend_from_slice(data);
    out
}

fn make_synth_rom(code_payload: &[u8], segments: &[(&str, u32, u32)]) -> Vec<u8> {
    // Layout: NCSD @ 0x0, partition 0 @ 0x2000 (sector 0x10), NCCH @ 0x2000,
    // ExHeader @ 0x2200, ExeFS @ 0x2A00 (offset 0xA00 = sector 5 from NCCH).
    let exefs_off = 0x2A00usize;
    let code_start = exefs_off + 0x200;
    let total = code_start + code_payload.len() + 0x100;
    let mut rom = vec![0u8; total];
    rom[0x100..0x104].copy_from_slice(b"NCSD");
    rom[0x120..0x124].copy_from_slice(&0x10u32.to_le_bytes());
    let p0 = 0x2000usize;
    rom[p0 + 0x100..p0 + 0x104].copy_from_slice(b"NCCH");
    rom[p0 + 0x1A0..p0 + 0x1A4].copy_from_slice(&5u32.to_le_bytes());
    // ExHeader segments
    let exh = p0 + 0x200;
    for (seg_name, addr, pages) in segments {
        let base = match *seg_name {
            "text" => 0x10,
            "read-only" => 0x20,
            "data" => 0x30,
            _ => continue,
        };
        rom[exh + base..exh + base + 4].copy_from_slice(&addr.to_le_bytes());
        rom[exh + base + 4..exh + base + 8].copy_from_slice(&pages.to_le_bytes());
    }
    // ExeFS header entry 0 = ".code"
    rom[exefs_off..exefs_off + 5].copy_from_slice(b".code");
    rom[exefs_off + 8..exefs_off + 12].copy_from_slice(&0u32.to_le_bytes());
    rom[exefs_off + 12..exefs_off + 16].copy_from_slice(&(code_payload.len() as u32).to_le_bytes());
    rom[code_start..code_start + code_payload.len()].copy_from_slice(code_payload);
    rom
}

fn push_node(buf: &mut Vec<u8>, tag: u32, fields: &[u32]) {
    buf.extend_from_slice(&tag.to_le_bytes());
    let n = fields.len();
    let type_bytes = (1 + n.div_ceil(4)).div_ceil(4) * 4;
    let mut desc = vec![0xFFu8; type_bytes];
    desc[0] = n as u8;
    for i in 0..n {
        let byte_idx = 1 + i / 4;
        let shift = (i % 4) * 2;
        desc[byte_idx] &= !(3 << shift);
        desc[byte_idx] |= 1 << shift; // Int type = 0b01
    }
    buf.extend_from_slice(&desc);
    for &f in fields {
        buf.extend_from_slice(&f.to_le_bytes());
    }
}

fn make_synth_capsule() -> Vec<u8> {
    let mut body = Vec::new();
    // 2 CAPSULE_CONFIG_INFO rows (11 fields each) + 1 drawable list (2 lots) + 1 forced list (1 lot)
    push_node(
        &mut body,
        ykw1::crank_predict::TAG_CAPSULE_CONFIG_INFO,
        &[1, 0, 0x1111_2222, 0, 1, 0, 20, 20, 20, 20, 20],
    );
    push_node(
        &mut body,
        ykw1::crank_predict::TAG_CAPSULE_CONFIG_INFO,
        &[2, 1, 0x3333_4444, 0, 3, 0, 10, 20, 30, 20, 20],
    );
    push_node(&mut body, ykw1::capsule::TAG_BEGIN, &[0x9A89_BF7C]); // Pièce rouge
    push_node(&mut body, ykw1::capsule::TAG_ROW, &[1, 60]);
    push_node(&mut body, ykw1::capsule::TAG_ROW, &[2, 40]);
    push_node(&mut body, ykw1::capsule::TAG_END, &[]);
    push_node(&mut body, ykw1::capsule::TAG_BEGIN, &[0x0380_EEC6]); // Pièce jaune (forced)
    push_node(&mut body, ykw1::capsule::TAG_ROW, &[1, 1]);
    push_node(&mut body, ykw1::capsule::TAG_END, &[]);

    let node_count = 2 + 4 + 3;
    let data_size = 0x10 + body.len();
    let mut buf = Vec::new();
    buf.extend_from_slice(&(node_count as u32).to_le_bytes());
    buf.extend_from_slice(&(data_size as u32).to_le_bytes());
    buf.extend_from_slice(&0u32.to_le_bytes());
    buf.extend_from_slice(&0u32.to_le_bytes());
    buf.extend_from_slice(&body);
    // Pad to >= 0x20 and add T2b footer magic at len - 0x10
    let mut footer = vec![0u8; 0x10];
    footer[0..4].copy_from_slice(&ykw1::cfgbin::FOOTER_MAGIC.to_le_bytes());
    buf.extend_from_slice(&footer);
    buf
}

fn make_synth_save_body() -> Vec<u8> {
    let mut body = vec![0u8; 0x8700];
    // Daily counter @ 0x020C
    body[0x020C] = 2;
    // Two inventory items at BASE = 0x5F0
    let b0 = ykw1::items::BASE;
    body[b0 + 4..b0 + 8].copy_from_slice(&0x9A89_BF7Cu32.to_le_bytes());
    body[b0 + 8..b0 + 12].copy_from_slice(&3u32.to_le_bytes());
    let b1 = b0 + ykw1::items::STRIDE;
    body[b1 + 4..b1 + 8].copy_from_slice(&0xDEAD_BEEFu32.to_le_bytes());
    body[b1 + 8..b1 + 12].copy_from_slice(&7u32.to_le_bytes());
    // RNG states at SEC0E_BASE = 0x8470
    let s0 = ykw1::crank_predict::SEC0E_BASE;
    for (i, v) in [0x90D7_9B96u32, 0xC35B_4A19, 0x784B_EEE9, 0x5A22_73BC]
        .iter()
        .enumerate()
    {
        body[s0 + i * 4..s0 + i * 4 + 4].copy_from_slice(&v.to_le_bytes());
    }
    let s1 = s0 + 16;
    for (i, v) in [1u32, 2, 3, 4].iter().enumerate() {
        body[s1 + i * 4..s1 + i * 4 + 4].copy_from_slice(&v.to_le_bytes());
    }
    body
}

#[test]
fn parity_lzss() {
    let td = TempDir::new("lzss");
    let mut payload = vec![0x03, 0x30, b'A', b'B', b'C', b'D', b'E', b'F', 0x02];
    let total_len = payload.len() + 8;
    payload.extend_from_slice(&((8u32 << 24) | total_len as u32).to_le_bytes());
    payload.extend_from_slice(&3u32.to_le_bytes());

    let rom_path = td.path().join("test.3ds");
    let py_out = td.path().join("py_code.bin");
    let rs_out = td.path().join("rs_code.bin");
    fs::write(&rom_path, make_synth_rom(&payload, &[])).unwrap();

    let py = run_py(
        "lzss.py",
        &[rom_path.to_str().unwrap(), "-o", py_out.to_str().unwrap()],
    );
    let rs = run_rust(&[
        "lzss",
        rom_path.to_str().unwrap(),
        "-o",
        rs_out.to_str().unwrap(),
    ]);
    assert_eq!(rs.status.code(), Some(0));
    assert_eq!(py.status.code(), Some(0));
    assert_eq!(fs::read(&rs_out).unwrap(), fs::read(&py_out).unwrap());
}

#[test]
fn parity_save_encrypt_decrypt() {
    let td = TempDir::new("save");
    let plain_in = td.path().join("plain.bin");
    let py_enc = td.path().join("py.yw");
    let rs_enc = td.path().join("rs.yw");
    let py_dec = td.path().join("py_dec.bin");
    let rs_dec = td.path().join("rs_dec.bin");

    let data: Vec<u8> = (0..512).map(|i| (i * 19) as u8).collect();
    fs::write(&plain_in, &data).unwrap();

    let py = run_py(
        "yw_save.py",
        &[
            "encrypt",
            plain_in.to_str().unwrap(),
            py_enc.to_str().unwrap(),
            "--seed",
            "0x13579BDF",
        ],
    );
    let rs = run_rust(&[
        "save",
        "encrypt",
        plain_in.to_str().unwrap(),
        rs_enc.to_str().unwrap(),
        "--seed",
        "0x13579BDF",
    ]);
    assert_eq!(rs.status.code(), Some(0));
    assert_eq!(py.status.code(), Some(0));
    assert_eq!(fs::read(&rs_enc).unwrap(), fs::read(&py_enc).unwrap());

    let py_d = run_py(
        "yw_save.py",
        &[
            "decrypt",
            py_enc.to_str().unwrap(),
            py_dec.to_str().unwrap(),
        ],
    );
    let rs_d = run_rust(&[
        "save",
        "decrypt",
        rs_enc.to_str().unwrap(),
        rs_dec.to_str().unwrap(),
    ]);
    assert_eq!(rs_d.status.code(), Some(0));
    assert_eq!(py_d.status.code(), Some(0));
    assert_eq!(fs::read(&rs_dec).unwrap(), fs::read(&py_dec).unwrap());
}

#[test]
fn parity_sections() {
    let td = TempDir::new("sections");
    let save_path = td.path().join("dec.bin");
    let mut child = Vec::new();
    child.extend_from_slice(&0xFFFEu32.to_le_bytes());
    child.extend_from_slice(&(0x0Eu32 | (4u32 << 8)).to_le_bytes());
    child.extend_from_slice(&[1, 2, 3, 4]);
    child.extend_from_slice(&0xFEFFu32.to_le_bytes());
    let mut root = Vec::new();
    root.extend_from_slice(&0xFFFEu32.to_le_bytes());
    root.extend_from_slice(&(0xF1u32 | ((child.len() as u32) << 8)).to_le_bytes());
    root.extend_from_slice(&child);
    root.extend_from_slice(&0xFEFFu32.to_le_bytes());
    fs::write(&save_path, root).unwrap();

    let py = run_py("yw_sections.py", &[save_path.to_str().unwrap()]);
    let rs = run_rust(&["sections", save_path.to_str().unwrap()]);
    assert_parity("sections", &py, &rs);
}

#[test]
fn parity_xq_and_xseq() {
    let td = TempDir::new("xq");
    let build_xq = |magic: &[u8; 4]| {
        let strs = b"main\0lbl\0hi\0".to_vec();
        let xseq = magic == b"XSEQ";
        let mut funcs = Vec::new();
        funcs.extend_from_slice(&0u32.to_le_bytes()); // name_off = "main"
        funcs.extend_from_slice(&0x1234_5678u32.to_le_bytes()); // crc32
        if xseq {
            funcs.extend_from_slice(&2u16.to_le_bytes()); // inst_end
            funcs.extend_from_slice(&0u16.to_le_bytes()); // inst_start
            funcs.extend_from_slice(&0u16.to_le_bytes()); // sym_start
            funcs.extend_from_slice(&1u16.to_le_bytes()); // sym_count
            funcs.extend_from_slice(&1u16.to_le_bytes()); // nargs
            funcs.extend_from_slice(&0u16.to_le_bytes());
        } else {
            funcs.extend_from_slice(&0u16.to_le_bytes()); // inst_start
            funcs.extend_from_slice(&2u16.to_le_bytes()); // inst_end
            funcs.extend_from_slice(&0u16.to_le_bytes()); // sym_start
            funcs.extend_from_slice(&1u16.to_le_bytes()); // sym_count
            funcs.extend_from_slice(&0u16.to_le_bytes());
            funcs.extend_from_slice(&0u16.to_le_bytes());
            funcs.extend_from_slice(&1u16.to_le_bytes()); // nargs
            funcs.extend_from_slice(&0u16.to_le_bytes());
        }
        let mut syms = Vec::new();
        if xseq {
            syms.extend_from_slice(&5u32.to_le_bytes()); // "lbl"
            syms.extend_from_slice(&((1u32 << 16) | 0xABCDu32).to_le_bytes());
        } else {
            syms.extend_from_slice(&5u32.to_le_bytes());
            syms.extend_from_slice(&0xABCD_1234u32.to_le_bytes());
            syms.extend_from_slice(&1u32.to_le_bytes());
        }
        let mut insts = Vec::new();
        // 0: s0 = mov(42)
        insts.extend_from_slice(&0u16.to_le_bytes());
        insts.extend_from_slice(&1u16.to_le_bytes());
        insts.extend_from_slice(&0u16.to_le_bytes());
        insts.extend_from_slice(&100u16.to_le_bytes());
        insts.extend_from_slice(&0u32.to_le_bytes());
        // 1: ret('hi')
        insts.extend_from_slice(&1u16.to_le_bytes());
        insts.extend_from_slice(&1u16.to_le_bytes());
        insts.extend_from_slice(&0u16.to_le_bytes());
        insts.extend_from_slice(&10u16.to_le_bytes());
        insts.extend_from_slice(&0u32.to_le_bytes());

        let mut args = Vec::new();
        args.extend_from_slice(&1u32.to_le_bytes()); // ARG_INT
        args.extend_from_slice(&42u32.to_le_bytes());
        args.extend_from_slice(&24u32.to_le_bytes()); // ARG_STRING
        args.extend_from_slice(&9u32.to_le_bytes()); // "hi"

        let mut blob = vec![0u8; 32];
        let push_sec = |b: &mut Vec<u8>, raw: &[u8]| -> u16 {
            while !b.len().is_multiple_of(4) {
                b.push(0);
            }
            let woff = (b.len() / 4) as u16;
            b.extend_from_slice(&l5_raw(raw));
            woff
        };
        let f_off = push_sec(&mut blob, &funcs);
        let s_off = push_sec(&mut blob, &syms);
        let i_off = push_sec(&mut blob, &insts);
        let a_off = push_sec(&mut blob, &args);
        let str_off = push_sec(&mut blob, &strs);

        blob[0..4].copy_from_slice(magic);
        let fields: [u16; 10] = [1, f_off, s_off, 1, i_off, 2, a_off, 2, 3, str_off];
        for (idx, val) in fields.iter().enumerate() {
            blob[4 + idx * 2..6 + idx * 2].copy_from_slice(&val.to_le_bytes());
        }
        blob
    };

    for (name, magic) in [("xq32", b"XQ32"), ("xseq", b"XSEQ")] {
        let p = td.path().join(format!("{name}.xq"));
        fs::write(&p, build_xq(magic)).unwrap();
        let py = run_py("xq.py", &[p.to_str().unwrap()]);
        let rs = run_rust(&["xq", p.to_str().unwrap()]);
        assert_parity(name, &py, &rs);
    }
}

#[test]
fn parity_arc0_list_and_extract_exit_codes() {
    let td = TempDir::new("arc0");
    let dname = b"data/";
    let f1 = b"cfg.bin";
    let f2 = b"raw.bin";
    let mut names = Vec::new();
    names.extend_from_slice(dname);
    names.push(0);
    let f1_off = names.len();
    names.extend_from_slice(f1);
    names.push(0);
    let f2_off = names.len();
    names.extend_from_slice(f2);
    names.push(0);

    let mut dirs = Vec::new();
    dirs.extend_from_slice(&crc32fast::hash(dname).to_le_bytes());
    dirs.extend_from_slice(&0u16.to_le_bytes());
    dirs.extend_from_slice(&0u16.to_le_bytes());
    dirs.extend_from_slice(&0u16.to_le_bytes()); // first_file
    dirs.extend_from_slice(&2u16.to_le_bytes()); // fcnt
    dirs.extend_from_slice(&0u32.to_le_bytes()); // fnames_off
    dirs.extend_from_slice(&0u32.to_le_bytes()); // dname_off

    let blob1 = make_synth_capsule(); // has T2b footer -> exit 0
    let blob2 = b"not a t2b file".to_vec(); // no footer -> exit 3

    let mut entries = Vec::new();
    entries.extend_from_slice(&crc32fast::hash(f1).to_le_bytes());
    entries.extend_from_slice(&(f1_off as u32).to_le_bytes());
    entries.extend_from_slice(&0u32.to_le_bytes());
    entries.extend_from_slice(&(blob1.len() as u32).to_le_bytes());
    entries.extend_from_slice(&crc32fast::hash(f2).to_le_bytes());
    entries.extend_from_slice(&(f2_off as u32).to_le_bytes());
    entries.extend_from_slice(&(blob1.len() as u32).to_le_bytes());
    entries.extend_from_slice(&(blob2.len() as u32).to_le_bytes());

    let ldirs = l5_raw(&dirs);
    let lentries = l5_raw(&entries);
    let lnames = l5_raw(&names);
    let dirs_off = 0x48usize;
    let dir_hashes_off = dirs_off + ldirs.len();
    let entries_off = dir_hashes_off;
    let names_off = entries_off + lentries.len();
    let data_off = names_off + lnames.len();

    let mut arc = vec![0u8; 0x48];
    arc[0..4].copy_from_slice(b"ARC0");
    let hdr_vals = [
        dirs_off as u32,
        dir_hashes_off as u32,
        entries_off as u32,
        names_off as u32,
        data_off as u32,
        0,
        2,
    ];
    for (i, v) in hdr_vals.iter().enumerate() {
        arc[4 + i * 4..8 + i * 4].copy_from_slice(&v.to_le_bytes());
    }
    arc.extend_from_slice(&ldirs);
    arc.extend_from_slice(&lentries);
    arc.extend_from_slice(&lnames);
    arc.extend_from_slice(&blob1);
    arc.extend_from_slice(&blob2);

    let arc_path = td.path().join("test.fa");
    fs::write(&arc_path, &arc).unwrap();

    // --list
    let py = run_py(
        "arc0_extract.py",
        &["--archive", arc_path.to_str().unwrap(), "--list"],
    );
    let rs = run_rust(&["arc0", "--archive", arc_path.to_str().unwrap(), "--list"]);
    assert_parity("arc0_list", &py, &rs);

    // extract with footer -> exit 0
    let py_out = td.path().join("py_out");
    let rs_out = td.path().join("rs_out");
    let py_e0 = run_py(
        "arc0_extract.py",
        &[
            "--archive",
            arc_path.to_str().unwrap(),
            "--name",
            "data/cfg.bin",
            "--out",
            py_out.to_str().unwrap(),
        ],
    );
    let rs_e0 = run_rust(&[
        "arc0",
        "--archive",
        arc_path.to_str().unwrap(),
        "--name",
        "data/cfg.bin",
        "--out",
        rs_out.to_str().unwrap(),
    ]);
    assert_eq!(rs_e0.status.code(), Some(0));
    assert_eq!(py_e0.status.code(), Some(0));
    assert_eq!(
        fs::read(rs_out.join("cfg.bin")).unwrap(),
        fs::read(py_out.join("cfg.bin")).unwrap()
    );

    // extract without footer -> exit 3
    let py_e3 = run_py(
        "arc0_extract.py",
        &[
            "--archive",
            arc_path.to_str().unwrap(),
            "--name",
            "data/raw.bin",
            "--out",
            py_out.to_str().unwrap(),
        ],
    );
    let rs_e3 = run_rust(&[
        "arc0",
        "--archive",
        arc_path.to_str().unwrap(),
        "--name",
        "data/raw.bin",
        "--out",
        rs_out.to_str().unwrap(),
    ]);
    assert_eq!(rs_e3.status.code(), Some(3));
    assert_eq!(py_e3.status.code(), Some(3));
}

#[test]
fn parity_capsule_items_medallium_crank() {
    let td = TempDir::new("systems");
    let cap_path = td.path().join("capsule_config.cfg.bin");
    fs::write(&cap_path, make_synth_capsule()).unwrap();

    // cfgbin inspector smoke check
    let rs_cfg = run_rust(&["cfgbin", cap_path.to_str().unwrap()]);
    assert_eq!(rs_cfg.status.code(), Some(0));

    // capsule
    let py = run_py("capsule.py", &[cap_path.to_str().unwrap()]);
    let rs = run_rust(&["capsule", cap_path.to_str().unwrap()]);
    assert_parity("capsule", &py, &rs);

    // encrypted save
    let body = make_synth_save_body();
    let enc = ykw1::yw_save::encrypt(&body, 0xCAFE_BABE);
    let py_save = td.path().join("py.yw");
    let rs_save = td.path().join("rs.yw");
    fs::write(&py_save, &enc).unwrap();
    fs::write(&rs_save, &enc).unwrap();

    // items
    let py = run_py("items.py", &[py_save.to_str().unwrap()]);
    let rs = run_rust(&["items", rs_save.to_str().unwrap()]);
    assert_parity("items", &py, &rs);

    // crank-predict --save --all --count 4
    let py = run_py(
        "crank_predict.py",
        &[
            "--capsule",
            cap_path.to_str().unwrap(),
            "--save",
            py_save.to_str().unwrap(),
            "--all",
            "--count",
            "4",
        ],
    );
    let rs = run_rust(&[
        "crank-predict",
        "--capsule",
        cap_path.to_str().unwrap(),
        "--save",
        rs_save.to_str().unwrap(),
        "--all",
        "--count",
        "4",
    ]);
    assert_parity("crank_predict_save", &py, &rs);

    // crank-predict --find by hex
    let py = run_py(
        "crank_predict.py",
        &[
            "--capsule",
            cap_path.to_str().unwrap(),
            "--state",
            "0x90d79b96,0xc35b4a19,0x784beee9,0x5a2273bc",
            "--find",
            "0x33334444",
            "--max-search",
            "20",
        ],
    );
    let rs = run_rust(&[
        "crank-predict",
        "--capsule",
        cap_path.to_str().unwrap(),
        "--state",
        "0x90d79b96,0xc35b4a19,0x784beee9,0x5a2273bc",
        "--find",
        "0x33334444",
        "--max-search",
        "20",
    ]);
    assert_parity("crank_predict_find", &py, &rs);

    // medallium (mutates in place)
    let py = run_py(
        "medallium.py",
        &[py_save.to_str().unwrap(), "7", "0x10", "7"],
    );
    let rs = run_rust(&["medallium", rs_save.to_str().unwrap(), "7", "0x10", "7"]);
    assert_parity("medallium", &py, &rs);
    assert_eq!(fs::read(&rs_save).unwrap(), fs::read(&py_save).unwrap());
}

#[test]
fn parity_friend_rate() {
    let td = TempDir::new("fr");
    let mut buf = vec![0u8; 0x20];
    buf.extend_from_slice(&ykw1::friend_rate::TAG_BEGIN.to_le_bytes());
    buf.extend_from_slice(&0xFFFF_0101u32.to_le_bytes());
    buf.extend_from_slice(&9u32.to_le_bytes());
    for (i, &denom) in ykw1::friend_rate::DENOMINATORS.iter().enumerate() {
        buf.extend_from_slice(&ykw1::friend_rate::TAG_ROW.to_le_bytes());
        buf.extend_from_slice(&ykw1::friend_rate::ROW_DESCRIPTOR.to_le_bytes());
        let row = [denom, 10, 20, 30, 40, i as i32, -(i as i32), 5, 10];
        for v in row {
            buf.extend_from_slice(&v.to_le_bytes());
        }
    }
    buf.extend_from_slice(&ykw1::friend_rate::TAG_END.to_le_bytes());
    buf.extend_from_slice(&ykw1::friend_rate::END_DESCRIPTOR.to_le_bytes());

    let p = td.path().join("chara_param.cfg.bin");
    fs::write(&p, buf).unwrap();
    let py = run_py("friend_rate.py", &[p.to_str().unwrap()]);
    let rs = run_rust(&["friend-rate", p.to_str().unwrap()]);
    assert_parity("friend_rate", &py, &rs);
}

#[test]
fn parity_validate() {
    let td = TempDir::new("validate");
    let mut data = vec![0u8; 0x80];
    data[0x00..0x04].copy_from_slice(&10u32.to_le_bytes()); // nodes
    data[0x04..0x08].copy_from_slice(&0x40u32.to_le_bytes()); // data_size
    data[0x18..0x1C].copy_from_slice(&2u32.to_le_bytes()); // count
                                                           // 2 entries of stride 16 starting at 0x1C
    for k in 0..2 {
        let base = 0x1C + k * 16;
        data[base..base + 4].copy_from_slice(&0x8E7C_5F77u32.to_le_bytes());
        data[base + 4..base + 8].copy_from_slice(&60u32.to_le_bytes());
        data[base + 8..base + 12].copy_from_slice(&40u32.to_le_bytes());
    }
    // separator at 0x1C + 32 + 4 = 0x40
    data[0x40..0x44].copy_from_slice(&0xFFFF_FF00u32.to_le_bytes());

    let spec = r#"{
      "target": {"game": "YKW1", "region": "EU", "product_code": "CTR-P-AYWP", "title_id": "0004000000167800"},
      "files": [{
        "path": "sample.cfg.bin",
        "size": 128,
        "nodes": 10,
        "data_size": 64,
        "trees": [{
          "name": "SAMPLE",
          "hash": "0x8E7C5F77",
          "count": 2,
          "entry_base": "0x1C",
          "stride": 16,
          "checks": [
            {"kind": "sum", "offset": "0x04", "count": 2, "expect": 100, "label": "somme == 100"},
            {"kind": "separator", "expect": "0xFFFFFF00"}
          ]
        }]
      }]
    }"#;
    let spec_path = td.path().join("tables.json");
    fs::write(&spec_path, spec).unwrap();
    fs::write(td.path().join("sample.cfg.bin"), &data).unwrap();

    // OK case (exit 0)
    let py = run_py(
        "validate.py",
        &[
            "--dir",
            td.path().to_str().unwrap(),
            "--spec",
            spec_path.to_str().unwrap(),
        ],
    );
    let rs = run_rust(&[
        "validate",
        "--dir",
        td.path().to_str().unwrap(),
        "--spec",
        spec_path.to_str().unwrap(),
    ]);
    assert_parity("validate_ok", &py, &rs);
    assert_eq!(rs.status.code(), Some(0));

    // KO case (exit 1)
    data[0x20..0x24].copy_from_slice(&59u32.to_le_bytes());
    fs::write(td.path().join("sample.cfg.bin"), &data).unwrap();
    let py = run_py(
        "validate.py",
        &[
            "--dir",
            td.path().to_str().unwrap(),
            "--spec",
            spec_path.to_str().unwrap(),
        ],
    );
    let rs = run_rust(&[
        "validate",
        "--dir",
        td.path().to_str().unwrap(),
        "--spec",
        spec_path.to_str().unwrap(),
    ]);
    assert_parity("validate_ko", &py, &rs);
    assert_eq!(rs.status.code(), Some(1));

    // Missing spec (exit 2)
    let missing = td.path().join("nope.json");
    let py = run_py("validate.py", &["--spec", missing.to_str().unwrap()]);
    let rs = run_rust(&["validate", "--spec", missing.to_str().unwrap()]);
    assert_eq!(rs.status.code(), Some(2));
    assert_eq!(py.status.code(), Some(2));
}

#[test]
fn parity_live_session_print_only() {
    let td = TempDir::new("live");
    let rom = make_synth_rom(
        &[0u8; 16],
        &[
            ("text", 0x0010_0000, 16),
            ("read-only", 0x0020_0000, 4),
            ("data", 0x0030_0000, 8),
        ],
    );
    let rom_path = td.path().join("synth.3ds");
    fs::write(&rom_path, rom).unwrap();

    let py = run_py(
        "live_session.py",
        &[
            "--rom",
            rom_path.to_str().unwrap(),
            "--read",
            "0x00100050",
            "--read",
            "0x08000000",
            "--words",
            "4",
            "--gdb",
            "arm-none-eabi-gdb",
            "--print-only",
        ],
    );
    let rs = run_rust(&[
        "live-session",
        "--rom",
        rom_path.to_str().unwrap(),
        "--read",
        "0x00100050",
        "--read",
        "0x08000000",
        "--words",
        "4",
        "--gdb",
        "arm-none-eabi-gdb",
        "--print-only",
    ]);
    assert_eq!(rs.status.code(), Some(0));
    assert_eq!(py.status.code(), Some(0));
    // Verify segment header and filtering lines match (gdb resolved path may differ if installed)
    let py_out = norm(&py.stdout);
    let rs_out = norm(&rs.stdout);
    let py_lines: Vec<&str> = py_out.lines().collect();
    let rs_lines: Vec<&str> = rs_out.lines().collect();
    assert_eq!(&rs_lines[..6], &py_lines[..6]);
}
