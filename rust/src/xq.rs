//! Level-5 L5CC decompressor and `.xq` (`XQ32` / `XSEQ`) bytecode decoder.
//!
//! Mirrors `tools/xq.py`.

use std::collections::HashMap;
use std::path::Path;

use encoding_rs::SHIFT_JIS;

pub const HEADER_SIZE: usize = 32;

pub const ARG_INT: u32 = 1;
pub const ARG_HASH: u32 = 2;
pub const ARG_FLOAT: u32 = 3;
pub const ARG_REF: u32 = 4;
pub const ARG_STRING: u32 = 24;
pub const ARG_FUNC_NAME: u32 = 25;

pub fn core_op(cmd: u16) -> Option<&'static str> {
    match cmd {
        10 | 11 => Some("ret"),
        20 => Some("call"),
        30 => Some("jmp_if"),
        31 => Some("jmp"),
        33 => Some("jmp_if_not"),
        100 => Some("mov"),
        120 => Some("not"),
        121 => Some("and"),
        122 => Some("or"),
        152 => Some("fadd"),
        153 => Some("fsub"),
        500 => Some("log"),
        _ => None,
    }
}

/// Decompresses an L5CC chunk (methods 0=raw, 1=LZ10, 2=Huff4, 3=Huff8, 4=RLE).
pub fn decompress_l5(data: &[u8]) -> Result<Vec<u8>, String> {
    if data.len() < 4 {
        return Err(format!("en-tête L5CC trop court : {} octets", data.len()));
    }
    let header = u32::from_le_bytes(data[0..4].try_into().unwrap());
    let method = header & 7;
    let size = (header >> 3) as usize;
    if size == 0 {
        return Ok(Vec::new());
    }

    match method {
        0 => {
            if data.len() < 4 + size {
                return Err(format!("bloc brut tronqué : {} < {size}", data.len() - 4));
            }
            Ok(data[4..4 + size].to_vec())
        }
        1 => {
            let mut out = Vec::with_capacity(size);
            let mut i = 4usize;
            while out.len() < size {
                if i >= data.len() {
                    return Err("flux LZ10 tronqué".to_string());
                }
                let flags = data[i];
                i += 1;
                for bit in (0..8).rev() {
                    if out.len() >= size {
                        break;
                    }
                    if ((flags >> bit) & 1) != 0 {
                        if i + 1 >= data.len() {
                            return Err("paire LZ10 tronquée".to_string());
                        }
                        let pair = ((data[i] as usize) << 8) | (data[i + 1] as usize);
                        i += 2;
                        let length = (pair >> 12) + 3;
                        let disp = (pair & 0x0FFF) + 1;
                        if disp > out.len() {
                            return Err(format!(
                                "déplacement LZ10 invalide : {disp} > {}",
                                out.len()
                            ));
                        }
                        for _ in 0..length {
                            let b = out[out.len() - disp];
                            out.push(b);
                        }
                    } else {
                        if i >= data.len() {
                            return Err("littéral LZ10 tronqué".to_string());
                        }
                        out.push(data[i]);
                        i += 1;
                    }
                }
            }
            Ok(out)
        }
        2 | 3 => {
            if data.len() < 5 {
                return Err("arbre Huffman absent".to_string());
            }
            let tree_size = (data[4] as usize + 1) * 2;
            if data.len() < 4 + tree_size {
                return Err("arbre Huffman tronqué".to_string());
            }
            let tree = &data[4..4 + tree_size];
            let mut pos = 4 + tree_size;
            let mut out = Vec::with_capacity(size);
            let mut nibbles = if method == 2 {
                Vec::with_capacity(size * 2)
            } else {
                Vec::new()
            };
            let mut node = 1usize;
            let target = if method == 3 { size } else { size * 2 };

            while (if method == 3 {
                out.len()
            } else {
                nibbles.len()
            }) < target
            {
                if pos + 4 > data.len() {
                    return Err("flux Huffman tronqué".to_string());
                }
                let bits = u32::from_le_bytes(data[pos..pos + 4].try_into().unwrap());
                pos += 4;
                for bit in (0..32).rev() {
                    let cur = if method == 3 {
                        out.len()
                    } else {
                        nibbles.len()
                    };
                    if cur >= target {
                        break;
                    }
                    let bt = ((bits >> bit) & 1) as usize;
                    let val = tree[node];
                    let is_leaf = (val & if bt != 0 { 0x40 } else { 0x80 }) != 0;
                    let nxt = (node & !1) + ((val & 0x3F) as usize + 1) * 2 + bt;
                    if nxt >= tree.len() {
                        return Err("nœud Huffman hors table".to_string());
                    }
                    if is_leaf {
                        if method == 3 {
                            out.push(tree[nxt]);
                        } else {
                            nibbles.push(tree[nxt]);
                        }
                        node = 1;
                    } else {
                        node = nxt;
                    }
                }
            }
            if method == 2 {
                for pair in nibbles.as_chunks::<2>().0 {
                    out.push(pair[0] | (pair[1] << 4));
                }
            }
            Ok(out)
        }
        4 => {
            let mut out = Vec::with_capacity(size);
            let mut i = 4usize;
            while out.len() < size {
                if i >= data.len() {
                    return Err("flux RLE tronqué".to_string());
                }
                let flag = data[i];
                i += 1;
                if (flag & 0x80) != 0 {
                    if i >= data.len() {
                        return Err("répétition RLE tronquée".to_string());
                    }
                    let val = data[i];
                    i += 1;
                    let count = (flag & 0x7F) as usize + 3;
                    out.resize(out.len() + count, val);
                } else {
                    let count = (flag & 0x7F) as usize + 1;
                    if i + count > data.len() {
                        return Err("littéraux RLE tronqués".to_string());
                    }
                    out.extend_from_slice(&data[i..i + count]);
                    i += count;
                }
            }
            out.truncate(size);
            Ok(out)
        }
        _ => Err(format!("méthode L5CC inconnue : {method}")),
    }
}

/// Decodes a CP932 / Shift-JIS slice with replacement on invalid sequences.
pub fn decode_cp932(bytes: &[u8]) -> String {
    let (decoded, _, _) = SHIFT_JIS.decode(bytes);
    decoded.into_owned()
}

fn read_cstr(buf: &[u8], offset: usize) -> String {
    if offset >= buf.len() {
        return format!("<str@0x{offset:x}>");
    }
    let end = buf[offset..]
        .iter()
        .position(|&b| b == 0)
        .map_or(buf.len(), |rel| offset + rel);
    decode_cp932(&buf[offset..end])
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct XQFunction {
    pub name: String,
    pub crc32: u32,
    pub inst_start: u16,
    pub inst_end: u16,
    pub sym_start: u16,
    pub sym_count: u16,
    pub nargs: u16,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct XQSymbol {
    pub name: String,
    pub crc32: u32,
    pub target_inst: u32,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct XQArg {
    pub kind: u32,
    pub value: u32,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct XQInst {
    pub arg_offset: u16,
    pub arg_count: u16,
    pub dst: u16,
    pub cmd: u16,
    pub extra: u32,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct XQScript {
    pub magic: [u8; 4],
    pub var_count: u16,
    pub functions: Vec<XQFunction>,
    pub symbols: Vec<XQSymbol>,
    pub instructions: Vec<XQInst>,
    pub args: Vec<XQArg>,
    pub strings_raw: Vec<u8>,
}

impl XQScript {
    pub fn read_string(&self, offset: usize) -> String {
        read_cstr(&self.strings_raw, offset)
    }

    pub fn function_hashes(&self) -> HashMap<u32, String> {
        self.functions
            .iter()
            .map(|f| (f.crc32, f.name.clone()))
            .collect()
    }
}

fn read_u16(buf: &[u8], off: usize) -> u16 {
    u16::from_le_bytes(buf[off..off + 2].try_into().unwrap())
}

fn read_u32(buf: &[u8], off: usize) -> u32 {
    u32::from_le_bytes(buf[off..off + 4].try_into().unwrap())
}

pub fn parse(blob: &[u8]) -> Result<XQScript, String> {
    if blob.len() < HEADER_SIZE {
        return Err(format!("fichier trop court ({} octets)", blob.len()));
    }
    let magic: [u8; 4] = blob[0..4].try_into().unwrap();
    if &magic != b"XQ32" && &magic != b"XSEQ" {
        return Err(format!(
            "magie attendue (b'XQ32', b'XSEQ'), lu {:?}",
            String::from_utf8_lossy(&magic)
        ));
    }

    let nfunc = read_u16(blob, 4) as usize;
    let f_off = read_u16(blob, 6) as usize;
    let s_off = read_u16(blob, 8) as usize;
    let nsym = read_u16(blob, 10) as usize;
    let i_off = read_u16(blob, 12) as usize;
    let ninst = read_u16(blob, 14) as usize;
    let a_off = read_u16(blob, 16) as usize;
    let narg = read_u16(blob, 18) as usize;
    let nvar = read_u16(blob, 20);
    let str_off = read_u16(blob, 22) as usize;

    let read_section = |word_off: usize, expected: Option<usize>, label: &str| {
        let byte_off = word_off * 4;
        if byte_off == 0 || byte_off >= blob.len() {
            if expected == Some(0) {
                return Ok(Vec::new());
            }
            return Err(format!("section {label} hors fichier (0x{byte_off:X})"));
        }
        let dec = decompress_l5(&blob[byte_off..])?;
        if let Some(exp) = expected {
            if dec.len() != exp {
                return Err(format!(
                    "section {label} : {} octets décompressés, {exp} attendus",
                    dec.len()
                ));
            }
        }
        Ok(dec)
    };

    let xseq = &magic == b"XSEQ";
    let func_stride = if xseq { 20 } else { 24 };
    let sym_stride = if xseq { 8 } else { 12 };

    let funcs_raw = read_section(f_off, Some(nfunc * func_stride), "fonctions")?;
    let syms_raw = read_section(s_off, Some(nsym * sym_stride), "symboles")?;
    let insts_raw = read_section(i_off, Some(ninst * 12), "instructions")?;
    let args_raw = read_section(a_off, Some(narg * 8), "arguments")?;
    let strs_raw = read_section(str_off, None, "chaînes")?;

    let mut functions = Vec::with_capacity(nfunc);
    for k in 0..nfunc {
        let base = k * func_stride;
        let noff = read_u32(&funcs_raw, base) as usize;
        let crc = read_u32(&funcs_raw, base + 4);
        let (inst_start, inst_end, sym_start, sym_count, nargs) = if xseq {
            (
                read_u16(&funcs_raw, base + 10),
                read_u16(&funcs_raw, base + 8),
                read_u16(&funcs_raw, base + 12),
                read_u16(&funcs_raw, base + 14),
                read_u16(&funcs_raw, base + 16),
            )
        } else {
            (
                read_u16(&funcs_raw, base + 8),
                read_u16(&funcs_raw, base + 10),
                read_u16(&funcs_raw, base + 12),
                read_u16(&funcs_raw, base + 14),
                read_u16(&funcs_raw, base + 20),
            )
        };
        functions.push(XQFunction {
            name: read_cstr(&strs_raw, noff),
            crc32: crc,
            inst_start,
            inst_end,
            sym_start,
            sym_count,
            nargs,
        });
    }

    let mut symbols = Vec::with_capacity(nsym);
    if xseq {
        for k in 0..nsym {
            let base = k * 8;
            let raw = read_u32(&syms_raw, base) as usize;
            let packed = read_u32(&syms_raw, base + 4);
            symbols.push(XQSymbol {
                name: read_cstr(&strs_raw, raw),
                crc32: packed & 0xFFFF,
                target_inst: packed >> 16,
            });
        }
    } else {
        for k in 0..nsym {
            let base = k * 12;
            let soff = read_u32(&syms_raw, base) as usize;
            let crc = read_u32(&syms_raw, base + 4);
            let target = read_u32(&syms_raw, base + 8);
            symbols.push(XQSymbol {
                name: read_cstr(&strs_raw, soff),
                crc32: crc,
                target_inst: target,
            });
        }
    }

    let mut instructions = Vec::with_capacity(ninst);
    for k in 0..ninst {
        let base = k * 12;
        instructions.push(XQInst {
            arg_offset: read_u16(&insts_raw, base),
            arg_count: read_u16(&insts_raw, base + 2),
            dst: read_u16(&insts_raw, base + 4),
            cmd: read_u16(&insts_raw, base + 6),
            extra: read_u32(&insts_raw, base + 8),
        });
    }

    let mut args = Vec::with_capacity(narg);
    for k in 0..narg {
        let base = k * 8;
        args.push(XQArg {
            kind: read_u32(&args_raw, base),
            value: read_u32(&args_raw, base + 4),
        });
    }

    Ok(XQScript {
        magic,
        var_count: nvar,
        functions,
        symbols,
        instructions,
        args,
        strings_raw: strs_raw,
    })
}

pub fn format_slot(slot: u32) -> String {
    if slot < 1000 {
        format!("s{slot}")
    } else if slot < 2000 {
        format!("r{}", slot - 1000)
    } else if slot < 3000 {
        format!("v{}", slot - 2000)
    } else if slot < 4000 {
        format!("p{}", slot - 3000)
    } else {
        format!("g{}", slot - 4000)
    }
}

/// Formats a Python-style `repr()` for a string literal (single quotes unless
/// the string contains `'` and not `"`).
fn py_repr_str(s: &str) -> String {
    let use_double = s.contains('\'') && !s.contains('"');
    let quote = if use_double { '"' } else { '\'' };
    let mut out = String::with_capacity(s.len() + 2);
    out.push(quote);
    for ch in s.chars() {
        match ch {
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if c == quote => {
                out.push('\\');
                out.push(c);
            }
            c if c.is_control() => out.push_str(&format!("\\x{:02x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push(quote);
    out
}

/// Formats a float closely matching Python's `f"{val:g}f"`.
fn format_float_g(val: f32) -> String {
    if val == 0.0 {
        return if val.is_sign_negative() {
            "-0f".to_string()
        } else {
            "0f".to_string()
        };
    }
    if !val.is_finite() {
        return format!("{val}f");
    }
    let abs = val.abs();
    if !(1e-4..1e6).contains(&abs) {
        let s = format!("{val:.5e}");
        if let Some((mant, exp)) = s.split_once('e') {
            let mant = mant.trim_end_matches('0').trim_end_matches('.');
            let exp_val: i32 = exp.parse().unwrap_or(0);
            return format!("{mant}e{exp_val:+03}f");
        }
    }
    let s = format!("{val:.6}");
    let trimmed = if s.contains('.') {
        s.trim_end_matches('0').trim_end_matches('.')
    } else {
        s.as_str()
    };
    format!("{trimmed}f")
}

pub fn format_arg(arg: XQArg, script: &XQScript, names: Option<&HashMap<u32, String>>) -> String {
    match arg.kind {
        ARG_INT => (arg.value as i32).to_string(),
        ARG_FLOAT => format_float_g(f32::from_bits(arg.value)),
        ARG_REF => format_slot(arg.value),
        ARG_STRING => py_repr_str(&script.read_string(arg.value as usize)),
        ARG_FUNC_NAME => script.read_string(arg.value as usize),
        ARG_HASH => {
            if let Some(map) = names {
                if let Some(name) = map.get(&arg.value) {
                    return name.clone();
                }
            }
            format!("0x{:08X}", arg.value)
        }
        _ => format!("t{}(0x{:X})", arg.kind, arg.value),
    }
}

pub fn dump(script: &XQScript, external_names: Option<&HashMap<u32, String>>) -> String {
    let mut names = HashMap::new();
    if let Some(ext) = external_names {
        for (&k, v) in ext {
            names.insert(k, v.clone());
        }
    }
    for (k, v) in script.function_hashes() {
        names.insert(k, v);
    }
    for sym in &script.symbols {
        names.insert(sym.crc32, sym.name.clone());
    }

    let mut labels: HashMap<usize, Vec<&str>> = HashMap::new();
    for sym in &script.symbols {
        labels
            .entry(sym.target_inst as usize)
            .or_default()
            .push(sym.name.as_str());
    }

    let magic = std::str::from_utf8(&script.magic).unwrap_or("????");
    let mut lines = vec![format!(
        "{magic} : {} fonctions, {} instructions, {} args, {} globales",
        script.functions.len(),
        script.instructions.len(),
        script.args.len(),
        script.var_count
    )];

    for fn_info in &script.functions {
        lines.push(format!(
            "\nfn {}({} args) [{:#x}..{:#x})",
            fn_info.name, fn_info.nargs, fn_info.inst_start, fn_info.inst_end
        ));
        let start = fn_info.inst_start as usize;
        let end = (fn_info.inst_end as usize).min(script.instructions.len());
        for idx in start..end {
            if let Some(lbls) = labels.get(&idx) {
                lines.push(format!("  {}:", lbls.join(", ")));
            }
            let inst = script.instructions[idx];
            let mut arglist = Vec::with_capacity(inst.arg_count as usize);
            for j in 0..inst.arg_count as usize {
                let aidx = inst.arg_offset as usize + j;
                if aidx < script.args.len() {
                    arglist.push(format_arg(script.args[aidx], script, Some(&names)));
                }
            }
            let opname = core_op(inst.cmd)
                .map(str::to_string)
                .unwrap_or_else(|| format!("cmd_{}", inst.cmd));
            let call = format!("{opname}({})", arglist.join(", "));
            if matches!(inst.cmd, 10 | 11 | 30 | 31 | 33 | 500) {
                lines.push(format!("  {idx:03x}: {call}"));
            } else {
                lines.push(format!(
                    "  {idx:03x}: {} = {call}",
                    format_slot(inst.dst as u32)
                ));
            }
        }
    }

    lines.join("\n")
}

/// CLI handler for `ykw1 xq <script.xq> [--common <common.xq>]`.
pub fn run_cli(script_path: &Path, common_path: Option<&Path>) -> i32 {
    let mut ext = HashMap::new();
    if let Some(common) = common_path {
        let blob = match std::fs::read(common) {
            Ok(b) => b,
            Err(e) => {
                eprintln!("erreur : {e}");
                return 1;
            }
        };
        let parsed = match parse(&blob) {
            Ok(s) => s,
            Err(e) => {
                eprintln!("erreur : {e}");
                return 1;
            }
        };
        ext.extend(parsed.function_hashes());
    }
    let blob = match std::fs::read(script_path) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let script = match parse(&blob) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    println!("{}", dump(&script, Some(&ext)));
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn l5cc_raw_and_rle() {
        let mut raw = (6u32 << 3).to_le_bytes().to_vec();
        raw.extend_from_slice(b"hello!");
        assert_eq!(decompress_l5(&raw).unwrap(), b"hello!");

        let mut rle = ((8u32 << 3) | 4).to_le_bytes().to_vec();
        rle.push(0x80 | 5); // 5 + 3 = 8 copies
        rle.push(b'Z');
        assert_eq!(decompress_l5(&rle).unwrap(), b"ZZZZZZZZ");
    }

    #[test]
    fn l5cc_lz10() {
        // Encode "ABCABC" (6 bytes): flag=0b00010000 (3 lits then backref len=3, disp=3)
        let mut buf = ((6u32 << 3) | 1).to_le_bytes().to_vec();
        buf.push(0x10);
        buf.extend_from_slice(b"ABC");
        buf.push(0x00); // len = 0 + 3 = 3, disp hi = 0
        buf.push(0x02); // disp = 2 + 1 = 3
        assert_eq!(decompress_l5(&buf).unwrap(), b"ABCABC");
    }

    #[test]
    fn format_slot_ranges() {
        assert_eq!(format_slot(0), "s0");
        assert_eq!(format_slot(1005), "r5");
        assert_eq!(format_slot(2002), "v2");
        assert_eq!(format_slot(3001), "p1");
        assert_eq!(format_slot(4010), "g10");
    }
}
