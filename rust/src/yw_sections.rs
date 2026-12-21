//! Recursive TLV section parser for decrypted `game1.yw` saves.
//!
//! Mirrors `tools/yw_sections.py`.

use std::path::Path;

pub const OPEN: u16 = 0xFFFE;
pub const CLOSE: u16 = 0xFEFF;
pub const HEADER: usize = 8;
pub const FOOTER: usize = 4;
pub const MAX_DEPTH: usize = 8;

pub fn is_container(section_id: u8) -> bool {
    matches!(section_id, 0xF1 | 0xF3 | 0x03 | 0x08)
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Section {
    pub offset: usize,
    pub section_id: u8,
    pub flags: u16,
    pub size: usize,
    pub children: Vec<Section>,
}

impl Section {
    pub fn data_offset(&self) -> usize {
        self.offset + HEADER
    }

    pub fn end(&self) -> usize {
        self.offset + HEADER + self.size
    }

    pub fn next_offset(&self) -> usize {
        self.end() + FOOTER
    }

    pub fn walk(&self) -> Vec<&Section> {
        let mut out = vec![self];
        for child in &self.children {
            out.extend(child.walk());
        }
        out
    }
}

fn read_u16(buf: &[u8], offset: usize) -> Result<u16, String> {
    if offset + 2 > buf.len() {
        return Err(format!("lecture de 2 octets à 0x{offset:X} hors du tampon"));
    }
    Ok(u16::from_le_bytes(
        buf[offset..offset + 2].try_into().unwrap(),
    ))
}

fn read_u32(buf: &[u8], offset: usize) -> Result<u32, String> {
    if offset + 4 > buf.len() {
        return Err(format!("lecture de 4 octets à 0x{offset:X} hors du tampon"));
    }
    Ok(u32::from_le_bytes(
        buf[offset..offset + 4].try_into().unwrap(),
    ))
}

fn parse_level(
    buf: &[u8],
    start: usize,
    stop: usize,
    depth: usize,
) -> Result<Vec<Section>, String> {
    if depth > MAX_DEPTH {
        return Err(format!(
            "profondeur {depth} : structure récursive inattendue"
        ));
    }
    let mut sections = Vec::new();
    let mut offset = start;
    while offset + HEADER <= stop {
        let head = read_u32(buf, offset)?;
        let marker_open = (head & 0xFFFF) as u16;
        if marker_open != OPEN {
            return Err(format!(
                "marqueur d'ouverture 0x{OPEN:04X} attendu à 0x{offset:X}, lu 0x{marker_open:04X}"
            ));
        }
        let flags = (head >> 16) as u16;
        let body = read_u32(buf, offset + 4)?;
        let section_id = (body & 0xFF) as u8;
        let size = (body >> 8) as usize;

        let end = offset + HEADER + size;
        if end + FOOTER > stop {
            return Err(format!(
                "section 0x{section_id:02X} à 0x{offset:X} : données jusqu'à 0x{end:X}, au-delà de la fin (0x{stop:X})"
            ));
        }
        let close = read_u16(buf, end)?;
        if close != CLOSE {
            return Err(format!(
                "fermeture 0x{CLOSE:04X} attendue à 0x{end:X}, lu 0x{close:04X} — taille ou offset faux"
            ));
        }

        let children = if is_container(section_id) {
            parse_level(buf, offset + HEADER, end, depth + 1)?
        } else {
            Vec::new()
        };
        let sec = Section {
            offset,
            section_id,
            flags,
            size,
            children,
        };
        offset = sec.next_offset();
        sections.push(sec);
    }
    Ok(sections)
}

pub fn parse(buf: &[u8]) -> Result<Vec<Section>, String> {
    if buf.is_empty() {
        return Err("tampon vide".to_string());
    }
    parse_level(buf, 0, buf.len(), 0)
}

fn print_tree(section: &Section, depth: usize, total: &mut usize) {
    *total += 1;
    let indent = "  ".repeat(depth);
    println!(
        "{indent}0x{:06X}  0x{:02X} {:>9}  0x{:06X}",
        section.offset,
        section.section_id,
        section.size,
        section.end()
    );
    for child in &section.children {
        print_tree(child, depth + 1, total);
    }
}

/// CLI handler for `ykw1 sections <decrypted_save>`.
pub fn run_cli(path: &Path) -> i32 {
    let buf = match std::fs::read(path) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let sections = match parse(&buf) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    println!("offset    id    taille      fin       imbrique");
    let mut total = 0usize;
    for section in &sections {
        print_tree(section, 0, &mut total);
    }
    println!("{total} sections, toutes refermées sur 0x{CLOSE:04X}");
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    fn make_section(id: u8, payload: &[u8]) -> Vec<u8> {
        let mut out = Vec::new();
        out.extend_from_slice(&(OPEN as u32).to_le_bytes());
        let body = (id as u32) | ((payload.len() as u32) << 8);
        out.extend_from_slice(&body.to_le_bytes());
        out.extend_from_slice(payload);
        out.extend_from_slice(&(CLOSE as u32).to_le_bytes());
        out
    }

    #[test]
    fn parses_nested_sections() {
        let child = make_section(0x0E, &[1, 2, 3, 4]);
        let root = make_section(0xF1, &child);
        let tree = parse(&root).unwrap();
        assert_eq!(tree.len(), 1);
        assert_eq!(tree[0].section_id, 0xF1);
        assert_eq!(tree[0].children.len(), 1);
        assert_eq!(tree[0].children[0].section_id, 0x0E);
    }
}
