//! Level-5 `ARC0` archive reader and extractor (`yw1_a.fa`).
//!
//! Mirrors `tools/arc0_extract.py`.

use std::collections::BTreeMap;
use std::fs::File;
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};

use crate::cfgbin::has_footer;
use crate::xq::{decode_cp932, decompress_l5};

pub const DATA_BASE: u64 = 0x7CB78;
pub const ARC0_MAGIC: &[u8; 4] = b"ARC0";
pub const ARC0_HEADER_SIZE: usize = 0x48;
pub const ARC0_DIR_SIZE: usize = 20;
pub const ARC0_ENTRY_SIZE: usize = 16;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Entry {
    pub name: String,
    pub size: u64,
    pub offset: u64,
    pub data_base: u64,
}

impl Entry {
    pub fn absolute(&self) -> u64 {
        self.offset + self.data_base
    }
}

fn read_cstr(names: &[u8], off: usize) -> Result<&[u8], String> {
    if off >= names.len() {
        return Err(format!(
            "offset de nom hors table : 0x{off:X} >= 0x{:X}",
            names.len()
        ));
    }
    let end = names[off..]
        .iter()
        .position(|&b| b == 0)
        .map(|rel| off + rel)
        .ok_or_else(|| format!("chaîne non terminée à 0x{off:X}"))?;
    Ok(&names[off..end])
}

fn read_l5_table(file: &mut File, start: u64, end: u64, label: &str) -> Result<Vec<u8>, String> {
    if end <= start {
        return Err(format!("table ARC0 {label} vide : 0x{start:X}..0x{end:X}"));
    }
    let len = (end - start) as usize;
    let mut blob = vec![0u8; len];
    file.seek(SeekFrom::Start(start))
        .and_then(|_| file.read_exact(&mut blob))
        .map_err(|e| format!("table ARC0 {label} tronquée : {e}"))?;
    decompress_l5(&blob).map_err(|e| format!("décompression L5CC de la table {label} : {e}"))
}

/// Decodes ARC0 directory, entry, and name tables directly from `archive`.
pub fn read_arc0_index(
    archive: &Path,
    verify_crc: bool,
) -> Result<BTreeMap<String, Entry>, String> {
    let mut file = File::open(archive).map_err(|e| format!("{}: {e}", archive.display()))?;
    let total = file
        .seek(SeekFrom::End(0))
        .map_err(|e| format!("seek fin: {e}"))?;
    if total < ARC0_HEADER_SIZE as u64 {
        return Err(format!("en-tête ARC0 tronqué : {total} octets"));
    }
    file.seek(SeekFrom::Start(0))
        .map_err(|e| format!("seek début: {e}"))?;
    let mut hdr = [0u8; ARC0_HEADER_SIZE];
    file.read_exact(&mut hdr)
        .map_err(|e| format!("lecture en-tête: {e}"))?;
    if &hdr[0..4] != ARC0_MAGIC {
        return Err(format!(
            "magie ARC0 absente : {:?}",
            String::from_utf8_lossy(&hdr[0..4])
        ));
    }

    let u32_at = |o: usize| u32::from_le_bytes(hdr[o..o + 4].try_into().unwrap()) as u64;
    let dirs_off = u32_at(4);
    let dir_hashes_off = u32_at(8);
    let entries_off = u32_at(12);
    let names_off = u32_at(16);
    let data_off = u32_at(20);
    let file_count = u32_at(28) as usize;

    if !(ARC0_HEADER_SIZE as u64 <= dirs_off
        && dirs_off < dir_hashes_off
        && dir_hashes_off <= entries_off
        && entries_off < names_off
        && names_off < data_off
        && data_off <= total)
    {
        return Err("offsets d'en-tête ARC0 incohérents".to_string());
    }

    let dirs = read_l5_table(&mut file, dirs_off, dir_hashes_off, "dirs")?;
    let entries_buf = read_l5_table(&mut file, entries_off, names_off, "entries")?;
    let names = read_l5_table(&mut file, names_off, data_off, "names")?;

    if dirs.len() % ARC0_DIR_SIZE != 0 {
        return Err(format!(
            "table dirs de taille {} non multiple de {ARC0_DIR_SIZE}",
            dirs.len()
        ));
    }
    if entries_buf.len() < file_count * ARC0_ENTRY_SIZE {
        return Err(format!(
            "table entries trop courte : {} < {}",
            entries_buf.len(),
            file_count * ARC0_ENTRY_SIZE
        ));
    }

    let mut out = BTreeMap::new();
    let ndirs = dirs.len() / ARC0_DIR_SIZE;
    for d in 0..ndirs {
        let base = d * ARC0_DIR_SIZE;
        let dir_crc = u32::from_le_bytes(dirs[base..base + 4].try_into().unwrap());
        let first_file = u16::from_le_bytes(dirs[base + 8..base + 10].try_into().unwrap()) as usize;
        let fcnt = u16::from_le_bytes(dirs[base + 10..base + 12].try_into().unwrap()) as usize;
        let fnames_off =
            u32::from_le_bytes(dirs[base + 12..base + 16].try_into().unwrap()) as usize;
        let dname_off = u32::from_le_bytes(dirs[base + 16..base + 20].try_into().unwrap()) as usize;

        let dname_raw = read_cstr(&names, dname_off)?;
        if dir_crc == 0xFFFF_FFFF {
            if !dname_raw.is_empty() {
                continue;
            }
        } else if verify_crc {
            let calc = crc32fast::hash(dname_raw);
            if calc != dir_crc {
                return Err(format!(
                    "CRC32 dossier invalide pour {:?} : 0x{calc:08X} != 0x{dir_crc:08X}",
                    String::from_utf8_lossy(dname_raw)
                ));
            }
        }

        let dname = decode_cp932(dname_raw);
        if first_file + fcnt > file_count {
            return Err(format!(
                "dossier {dname} : plage fichiers {first_file}+{fcnt} > {file_count}"
            ));
        }

        for idx in first_file..first_file + fcnt {
            let eb = idx * ARC0_ENTRY_SIZE;
            let fcrc = u32::from_le_bytes(entries_buf[eb..eb + 4].try_into().unwrap());
            let name_off =
                u32::from_le_bytes(entries_buf[eb + 4..eb + 8].try_into().unwrap()) as usize;
            let rel_off =
                u32::from_le_bytes(entries_buf[eb + 8..eb + 12].try_into().unwrap()) as u64;
            let size = u32::from_le_bytes(entries_buf[eb + 12..eb + 16].try_into().unwrap()) as u64;

            let fname_raw = read_cstr(&names, fnames_off + name_off)?;
            if verify_crc {
                let calc = crc32fast::hash(fname_raw);
                if calc != fcrc {
                    return Err(format!(
                        "CRC32 fichier invalide dans {dname} pour {:?} : 0x{calc:08X} != 0x{fcrc:08X}",
                        String::from_utf8_lossy(fname_raw)
                    ));
                }
            }
            let full_name = format!("{dname}{}", decode_cp932(fname_raw));
            out.insert(
                full_name.clone(),
                Entry {
                    name: full_name,
                    size,
                    offset: rel_off,
                    data_base: data_off,
                },
            );
        }
    }

    if out.len() != file_count {
        return Err(format!(
            "{} entrées reconstruites, {file_count} attendues",
            out.len()
        ));
    }
    Ok(out)
}

/// Reads an optional tab-separated index file (`size\toffset\tname`).
pub fn read_index(path: &Path) -> Result<BTreeMap<String, Entry>, String> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let mut entries = BTreeMap::new();
    for (idx, line) in text.lines().enumerate() {
        let number = idx + 1;
        if line.trim().is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split('\t').collect();
        if parts.len() != 3 {
            return Err(format!(
                "ligne {number} : 3 champs attendus, {} lus",
                parts.len()
            ));
        }
        let size: u64 = parts[0]
            .parse()
            .map_err(|e| format!("ligne {number} : {e}"))?;
        let offset: u64 = parts[1]
            .parse()
            .map_err(|e| format!("ligne {number} : {e}"))?;
        if size == 0 {
            return Err(format!("ligne {number} : taille {size}"));
        }
        let name = parts[2].trim().to_string();
        entries.insert(
            name.clone(),
            Entry {
                name,
                size,
                offset,
                data_base: DATA_BASE,
            },
        );
    }
    if entries.is_empty() {
        return Err(format!("index vide : {}", path.display()));
    }
    Ok(entries)
}

pub fn read_entry(archive: &Path, entry: &Entry) -> Result<Vec<u8>, String> {
    let mut file = File::open(archive).map_err(|e| format!("{}: {e}", archive.display()))?;
    let total = file
        .seek(SeekFrom::End(0))
        .map_err(|e| format!("seek fin: {e}"))?;
    if entry.absolute() + entry.size > total {
        return Err(format!(
            "{} : 0x{:X} + {} dépasse l'archive (0x{total:X})",
            entry.name,
            entry.absolute(),
            entry.size
        ));
    }
    let mut buf = vec![0u8; entry.size as usize];
    file.seek(SeekFrom::Start(entry.absolute()))
        .and_then(|_| file.read_exact(&mut buf))
        .map_err(|e| format!("lecture entrée: {e}"))?;
    Ok(buf)
}

pub fn extract(
    archive: &Path,
    index: Option<&Path>,
    name: &str,
    out_dir: &Path,
) -> Result<(PathBuf, Vec<u8>), String> {
    let entries = match index {
        Some(idx) => read_index(idx)?,
        None => read_arc0_index(archive, true)?,
    };
    let entry = entries
        .get(name)
        .ok_or_else(|| format!("{name} absent de l'index"))?;
    let blob = read_entry(archive, entry)?;
    let filename = Path::new(name)
        .file_name()
        .ok_or_else(|| format!("nom de fichier invalide : {name}"))?;
    let out_path = out_dir.join(filename);
    std::fs::create_dir_all(out_dir).map_err(|e| format!("mkdir {}: {e}", out_dir.display()))?;
    std::fs::write(&out_path, &blob).map_err(|e| format!("write {}: {e}", out_path.display()))?;
    Ok((out_path, blob))
}

/// CLI handler for `ykw1 arc0`.
pub fn run_cli(
    archive: &Path,
    index: Option<&Path>,
    name: Option<&str>,
    out_dir: &Path,
    list: bool,
    grep: Option<&str>,
) -> i32 {
    let entries = match index {
        Some(idx) => read_index(idx),
        None => read_arc0_index(archive, true),
    };
    let entries = match entries {
        Ok(e) => e,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };

    if list {
        for entry in entries.values() {
            if let Some(pat) = grep {
                if !entry.name.contains(pat) {
                    continue;
                }
            }
            println!(
                "{:>9}  0x{:08X}  {}",
                entry.size,
                entry.absolute(),
                entry.name
            );
        }
        return 0;
    }

    let Some(name) = name else {
        eprintln!("erreur : --name est requis sans --list");
        return 2;
    };

    let (out_path, blob) = match extract(archive, index, name, out_dir) {
        Ok(v) => v,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let footer = has_footer(&blob);
    println!("{} : {} octets", out_path.display(), blob.len());
    println!("pied T2b : {}", if footer { "oui" } else { "non" });
    if footer {
        0
    } else {
        3
    }
}
