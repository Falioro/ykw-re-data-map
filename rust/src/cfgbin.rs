//! Level-5 CfgBin (T2b) reader and validator.
//!
//! Mirrors `tools/cfgbin.py`.

use std::path::Path;

pub const HEADER_SIZE: usize = 0x1C;
pub const DATA_BASE: usize = 0x30;
pub const FIRST_ENTRY: usize = 0x1C;
pub const COUNT_OFFSET: usize = 0x18;
pub const TREE_SEPARATOR: u32 = 0xFFFF_FF00;
pub const SEPARATOR_GAP: usize = 4;
pub const MAGIC_FLAGS: u32 = 0xFFFF_0101;
pub const DESCRIPTOR_AT: usize = 4;
pub const FOOTER_MAGIC: u32 = 0x6232_7401;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Header {
    pub nodes: u32,
    pub data_size: u32,
    pub format_hash: u32,
    pub flags: u32,
    pub first_tree_count: u32,
}

impl Header {
    pub fn data_end(&self) -> usize {
        DATA_BASE + self.data_size as usize
    }
}

/// Reads a little-endian `u32`, refusing to read past the buffer.
pub fn u32_le(buf: &[u8], offset: usize) -> Result<u32, String> {
    if offset + 4 > buf.len() {
        return Err(format!(
            "lecture de 4 octets à 0x{offset:X} hors d'un tampon de 0x{:X}",
            buf.len()
        ));
    }
    Ok(u32::from_le_bytes(
        buf[offset..offset + 4].try_into().unwrap(),
    ))
}

pub fn parse_header(buf: &[u8]) -> Result<Header, String> {
    if buf.len() < HEADER_SIZE {
        return Err(format!(
            "en-tête tronqué : 0x{:X} octets, il en faut 0x{HEADER_SIZE:X}",
            buf.len()
        ));
    }
    let header = Header {
        nodes: u32_le(buf, 0x00)?,
        data_size: u32_le(buf, 0x04)?,
        format_hash: u32_le(buf, 0x10)?,
        flags: u32_le(buf, 0x14)?,
        first_tree_count: u32_le(buf, COUNT_OFFSET)?,
    };
    if header.data_size == 0 {
        return Err("data_size nul : fichier vide ou en-têteillisible".to_string());
    }
    if header.data_end() > buf.len() {
        return Err(format!(
            "zone de données jusqu'à 0x{:X}, au-delà du fichier (0x{:X})",
            header.data_end(),
            buf.len()
        ));
    }
    Ok(header)
}

/// Classifies a `.cfg.bin` buffer without fully parsing it.
pub fn sniff(buf: &[u8]) -> &'static str {
    if buf.is_empty() {
        return "empty";
    }
    if buf.len() < HEADER_SIZE {
        return "truncated";
    }
    let data_size = u32::from_le_bytes(buf[4..8].try_into().unwrap()) as usize;
    let str_len = u32::from_le_bytes(buf[8..12].try_into().unwrap()) as usize;
    let str_cnt = u32::from_le_bytes(buf[12..16].try_into().unwrap()) as usize;
    let flags = u32::from_le_bytes(buf[20..24].try_into().unwrap());
    let count = u32::from_le_bytes(buf[24..28].try_into().unwrap());

    let strings_ok = (str_len == 0 && str_cnt == 0)
        || (str_len > 0 && str_cnt > 0 && DATA_BASE + data_size + str_len <= buf.len());
    let looks_right = strings_ok
        && flags == MAGIC_FLAGS
        && count > 0
        && data_size > 0
        && DATA_BASE + data_size <= buf.len();
    if looks_right {
        "cfgbin"
    } else {
        "unknown"
    }
}

pub fn entry_end(count: usize, stride: usize, base: usize) -> Result<usize, String> {
    if count == 0 {
        return Err(format!("nombre d'entrées invalide : {count}"));
    }
    if stride == 0 {
        return Err(format!("taille d'entrée invalide : {stride}"));
    }
    count
        .checked_mul(stride)
        .and_then(|n| base.checked_add(n))
        .ok_or_else(|| "débordement de calcul d'offset".to_string())
}

pub fn check_tree(buf: &[u8], count: usize, stride: usize, base: usize) -> Result<(), String> {
    let end = entry_end(count, stride, base)?;
    let marker_at = end + SEPARATOR_GAP;
    if marker_at + 4 > buf.len() {
        return Err(format!(
            "frontière d'arbre attendue à 0x{marker_at:X}, au-delà du fichier (0x{:X})",
            buf.len()
        ));
    }
    let marker = u32_le(buf, marker_at)?;
    if marker != TREE_SEPARATOR {
        return Err(format!(
            "marqueur de fin 0x{TREE_SEPARATOR:08X} attendu à 0x{marker_at:X}, lu 0x{marker:08X} — compte ou taille d'entrée faux"
        ));
    }
    Ok(())
}

pub fn check_within_data(
    buf: &[u8],
    count: usize,
    stride: usize,
    header: &Header,
    base: usize,
) -> Result<(), String> {
    let _ = buf;
    let end = entry_end(count, stride, base)?;
    let needed = end + SEPARATOR_GAP + 4;
    if needed > header.data_end() {
        return Err(format!(
            "{count} entrées de {stride} o depuis 0x{base:X} finissent à 0x{needed:X}, après la zone de données (0x{:X})",
            header.data_end()
        ));
    }
    Ok(())
}

pub fn entries(buf: &[u8], count: usize, stride: usize, base: usize) -> Result<Vec<usize>, String> {
    let end = entry_end(count, stride, base)?;
    if end > buf.len() {
        return Err(format!(
            "entrées jusqu'à 0x{end:X}, au-delà du fichier (0x{:X})",
            buf.len()
        ));
    }
    Ok((0..count).map(|idx| base + idx * stride).collect())
}

/// Computes the byte size of a CfgBin node with `fields` fields.
pub fn node_size(fields: usize) -> usize {
    let type_bytes = (1 + fields.div_ceil(4)).div_ceil(4) * 4;
    DESCRIPTOR_AT + type_bytes + 4 * fields
}

/// Walks all nodes declared in the header starting at `start` (default `0x10`).
/// Returns `(offset, tag, fields)`.
pub fn walk_nodes(buf: &[u8], start: usize) -> Result<Vec<(usize, u32, usize)>, String> {
    if buf.len() < HEADER_SIZE {
        return Err(format!("en-tête tronqué : 0x{:X} octets", buf.len()));
    }
    let total = u32_le(buf, 0x00)? as usize;
    let limit = u32_le(buf, 0x04)? as usize;
    if limit > buf.len() {
        return Err(format!(
            "table de chaînes annoncée à 0x{limit:X}, au-delà du fichier (0x{:X})",
            buf.len()
        ));
    }
    let mut out = Vec::with_capacity(total.min(buf.len() / 8));
    let mut offset = start;
    for idx in 0..total {
        if offset + DESCRIPTOR_AT >= limit {
            return Err(format!(
                "nœud {}/{total} à 0x{offset:X} : au-delà de la zone de données (0x{limit:X})",
                idx + 1
            ));
        }
        let tag = u32_le(buf, offset)?;
        let fields = buf[offset + 4] as usize;
        let size = node_size(fields);
        if offset + size > limit {
            return Err(format!(
                "nœud à 0x{offset:X} ({fields} champs, {size} octets) déborde de la zone de données (0x{limit:X})"
            ));
        }
        out.push((offset, tag, fields));
        offset += size;
    }
    Ok(out)
}

/// Returns `true` when the buffer ends with a valid T2b footer magic (`0x62327401`).
pub fn has_footer(buf: &[u8]) -> bool {
    if buf.len() < 0x20 {
        return false;
    }
    u32_le(buf, buf.len() - 0x10).ok() == Some(FOOTER_MAGIC)
}

/// CLI inspector for `ykw1 cfgbin <file>` (library module `tools/cfgbin.py`).
pub fn run_cli(path: &Path) -> i32 {
    let buf = match std::fs::read(path) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let kind = sniff(&buf);
    let footer = has_footer(&buf);
    println!("fichier  : {}", path.display());
    println!("taille   : {} octets", buf.len());
    println!("format   : {kind}");
    println!("pied T2b : {}", if footer { "oui" } else { "non" });
    if kind == "cfgbin" {
        match parse_header(&buf) {
            Ok(h) => {
                println!(
                    "en-tête  : {} nœuds, data_size=0x{:X}, fmt=0x{:08X}, flags=0x{:08X}, count={}",
                    h.nodes, h.data_size, h.format_hash, h.flags, h.first_tree_count
                );
            }
            Err(e) => {
                eprintln!("erreur : {e}");
                return 1;
            }
        }
        match walk_nodes(&buf, 0x10) {
            Ok(nodes) => println!("parcours : {} nœuds valides", nodes.len()),
            Err(e) => println!("parcours : {e}"),
        }
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn node_sizes_match_documented_values() {
        let got: Vec<usize> = [0, 1, 2, 3, 11, 50, 51]
            .into_iter()
            .map(node_size)
            .collect();
        assert_eq!(got, vec![8, 12, 16, 20, 52, 220, 224]);
    }

    #[test]
    fn sniff_states() {
        assert_eq!(sniff(&[]), "empty");
        assert_eq!(sniff(&[0u8; 8]), "truncated");
        assert_eq!(sniff(&[0u8; 0x40]), "unknown");
    }

    #[test]
    fn footer_detection() {
        assert!(!has_footer(&[0u8; 0x1F]));
        let mut buf = vec![0u8; 0x20];
        buf[0x10..0x14].copy_from_slice(&FOOTER_MAGIC.to_le_bytes());
        assert!(has_footer(&buf));
    }
}
