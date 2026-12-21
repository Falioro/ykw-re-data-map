//! Reverse-LZSS decompressor for Nintendo 3DS NCCH ExeFS `.code` sections.
//!
//! Mirrors `tools/lzss.py`.

use std::fs::File;
use std::io::{Read, Seek, SeekFrom};
use std::path::Path;

pub const FOOTER_SIZE: usize = 8;

/// Returns the decompressed size declared by the 8-byte reverse-LZSS footer.
pub fn decompressed_size(data: &[u8]) -> Result<usize, String> {
    if data.len() < FOOTER_SIZE {
        return Err(format!(
            "flux trop court : {} octets, il en faut {}",
            data.len(),
            FOOTER_SIZE
        ));
    }
    let len = data.len();
    let delta = u32::from_le_bytes(data[len - 4..len].try_into().unwrap()) as usize;
    Ok(delta + len)
}

/// Decompresses a reverse-LZSS stream (`data`) into a newly allocated buffer.
pub fn decompress(data: &[u8]) -> Result<Vec<u8>, String> {
    if data.len() < FOOTER_SIZE {
        return Err(format!("flux trop court : {} octets", data.len()));
    }
    let len = data.len();
    let dec_size = decompressed_size(data)?;
    let top_bottom = u32::from_le_bytes(data[len - 8..len - 4].try_into().unwrap());
    let top = ((top_bottom >> 24) & 0xFF) as usize;
    let bottom = (top_bottom & 0x00FF_FFFF) as usize;
    if top > len || bottom > len {
        return Err(format!(
            "pied incohérent : top={top}, bottom={bottom}, taille={len}"
        ));
    }

    let mut out = vec![0u8; dec_size];
    out[..len].copy_from_slice(data);

    let mut o = dec_size;
    let mut index = len - top;
    let stop = len - bottom;

    while index > stop {
        index -= 1;
        let mut control = data[index];
        for _ in 0..8 {
            if index <= stop || index == 0 || o == 0 {
                break;
            }
            if (control & 0x80) != 0 {
                if index < 2 {
                    return Err(format!("recopie incomplète à l'index {index}"));
                }
                index -= 2;
                let segment = (data[index] as usize) | ((data[index + 1] as usize) << 8);
                let length = ((segment >> 12) & 0xF) + 3;
                let offset = (segment & 0x0FFF) + 2;
                if o < length {
                    return Err(format!("recopie de {length} octets pour {o} restants"));
                }
                for _ in 0..length {
                    if o + offset >= dec_size {
                        return Err(format!(
                            "recopie hors tampon : {} >= {dec_size}",
                            o + offset
                        ));
                    }
                    let byte = out[o + offset];
                    o -= 1;
                    out[o] = byte;
                }
            } else {
                if o < 1 {
                    return Err("littéral hors tampon".to_string());
                }
                index -= 1;
                o -= 1;
                out[o] = data[index];
            }
            control <<= 1;
        }
    }

    Ok(out)
}

/// Reads the raw (compressed) `.code` section from an unencrypted `.3ds` ROM.
pub fn read_code(rom_path: &Path) -> Result<Vec<u8>, String> {
    let mut file = File::open(rom_path).map_err(|e| format!("{}: {e}", rom_path.display()))?;

    let mut magic = [0u8; 4];
    file.seek(SeekFrom::Start(0x100))
        .and_then(|_| file.read_exact(&mut magic))
        .map_err(|e| format!("lecture NCSD: {e}"))?;
    if &magic != b"NCSD" {
        return Err("ce fichier n'est pas un NCSD (.3ds)".to_string());
    }

    let mut part_buf = [0u8; 8];
    file.seek(SeekFrom::Start(0x120))
        .and_then(|_| file.read_exact(&mut part_buf))
        .map_err(|e| format!("lecture partition 0: {e}"))?;
    let partition = u32::from_le_bytes(part_buf[0..4].try_into().unwrap()) as u64 * 0x200;

    file.seek(SeekFrom::Start(partition + 0x100))
        .and_then(|_| file.read_exact(&mut magic))
        .map_err(|e| format!("lecture NCCH: {e}"))?;
    if &magic != b"NCCH" {
        return Err("pas de NCCH dans la partition 0".to_string());
    }

    let mut u32_buf = [0u8; 4];
    file.seek(SeekFrom::Start(partition + 0x1A0))
        .and_then(|_| file.read_exact(&mut u32_buf))
        .map_err(|e| format!("lecture offset ExeFS: {e}"))?;
    let exefs = partition + u32::from_le_bytes(u32_buf) as u64 * 0x200;

    let mut name_buf = [0u8; 8];
    let mut entry_buf = [0u8; 8];
    file.seek(SeekFrom::Start(exefs))
        .and_then(|_| file.read_exact(&mut name_buf))
        .and_then(|_| file.read_exact(&mut entry_buf))
        .map_err(|e| format!("lecture entrée ExeFS: {e}"))?;
    let name_end = name_buf
        .iter()
        .rposition(|&b| b != 0)
        .map_or(0, |idx| idx + 1);
    let name = &name_buf[..name_end];
    if name != b".code" {
        return Err(format!(
            "première section ExeFS inattendue : {:?}",
            String::from_utf8_lossy(name)
        ));
    }

    let offset = u32::from_le_bytes(entry_buf[0..4].try_into().unwrap()) as u64;
    let size = u32::from_le_bytes(entry_buf[4..8].try_into().unwrap()) as usize;
    let mut data = vec![0u8; size];
    file.seek(SeekFrom::Start(exefs + 0x200 + offset))
        .and_then(|_| file.read_exact(&mut data))
        .map_err(|e| format!("lecture .code: {e}"))?;
    Ok(data)
}

/// CLI handler for `ykw1 lzss`.
pub fn run_cli(rom: &Path, output: Option<&Path>) -> i32 {
    let compressed = match read_code(rom) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let raw = match decompress(&compressed) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    println!(".code compressé : {} octets", compressed.len());
    println!("décompressé     : {} octets ({:#x})", raw.len(), raw.len());
    if let Some(out_path) = output {
        if let Err(e) = std::fs::write(out_path, &raw) {
            eprintln!("erreur : {e}");
            return 1;
        }
        println!("écrit dans {}", out_path.display());
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_short_stream() {
        assert!(decompress(&[0u8; 7]).is_err());
        assert!(decompressed_size(&[0u8; 4]).is_err());
    }

    #[test]
    fn rejects_bad_footer() {
        let mut data = vec![0u8; 16];
        // top = 20 > len(16)
        data[8..12].copy_from_slice(&(20u32 << 24).to_le_bytes());
        assert!(decompress(&data).is_err());
    }

    #[test]
    fn decompresses_literals_and_backref() {
        // Construct a minimal reverse-LZSS stream encoding b"ABCDEFABCDEF" (12 bytes)
        // Wait: reverse writer writes from end to start.
        // We emit 6 literals from the end: F,E,D,C,B,A (flag=0), then 1 backref copying
        // 6 bytes from offset +6 (Wait: offset = (seg & 0xFFF) + 2, length = (seg >> 12) + 3).
        // For length=6 -> hi = 3. When writing byte at index o-1, it reads out[o + offset].
        // After writing 6 literals at indices 11..6 (so o = 6), out[6..12] = "ABCDEF".
        // At o = 6, we want out[5] = out[11] = 'F'. Wait: o + offset = 6 + offset.
        // To hit index 11, offset = 5 => lo = 5 - 2 = 3.
        // Backref bytes (low byte, high byte): seg = (3 << 12) | 3 = 0x3003.
        // Control byte (MSB first): 0,0,0,0,0,0,1,0 = 0x02.
        // Stream read backwards from len - top:
        //   control = 0x02
        //   6 literals: b'F', b'E', b'D', b'C', b'B', b'A'
        //   2-byte backref: 0x03, 0x30
        // So forward order (indices 0..9): [0x03, 0x30, b'A', b'B', b'C', b'D', b'E', b'F', 0x02]
        // plus 8-byte footer: top = 8, bottom = 8 + 9 = 17, delta = 12 - 17? Wait: dec_size >= len.
        // Let's make dec_size = 20 by setting delta = 3, with 8 bytes padding after.
        let mut payload = vec![0x03, 0x30, b'A', b'B', b'C', b'D', b'E', b'F', 0x02];
        let total_len = payload.len() + 8;
        let top: u32 = 8;
        let bottom: u32 = total_len as u32;
        let delta: u32 = 3; // dec_size = 20
        payload.extend_from_slice(&((top << 24) | bottom).to_le_bytes());
        payload.extend_from_slice(&delta.to_le_bytes());
        let out = decompress(&payload).unwrap();
        assert_eq!(out.len(), 20);
        assert_eq!(&out[8..20], b"ABCDEFABCDEF");
    }
}
