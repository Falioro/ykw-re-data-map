//! Live Azahar memory session via ExHeader segment checks, `arm-none-eabi-gdb`,
//! or native TCP GDB Remote Serial Protocol (`--rsp`).
//!
//! Mirrors `tools/live_session.py`.

use std::fs::File;
use std::io::{Read, Seek, SeekFrom, Write};
use std::net::TcpStream;
use std::path::Path;
use std::process::Command;
use std::time::Duration;

use crate::yw_save::parse_u32_auto;

pub const DEFAULT_PORT: u16 = 24689;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Segment {
    pub name: &'static str,
    pub start: u32,
    pub end: u32,
}

/// Reads `(name, start, end)` segments declared by the NCCH ExHeader.
pub fn read_segments(rom_path: &Path) -> Result<Vec<Segment>, String> {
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

    let exheader = partition + 0x200;
    let mut segments = Vec::new();
    for (name, base) in [("text", 0x10u64), ("read-only", 0x20), ("data", 0x30)] {
        let mut buf = [0u8; 8];
        file.seek(SeekFrom::Start(exheader + base))
            .and_then(|_| file.read_exact(&mut buf))
            .map_err(|e| format!("lecture segment {name}: {e}"))?;
        let addr = u32::from_le_bytes(buf[0..4].try_into().unwrap());
        let pages = u32::from_le_bytes(buf[4..8].try_into().unwrap());
        if pages == 0 {
            continue;
        }
        segments.push(Segment {
            name,
            start: addr,
            end: addr.saturating_add(pages.saturating_mul(0x1000)),
        });
    }
    Ok(segments)
}

pub fn build_gdb_args(gdb: &str, port: u16, reads: &[(u32, usize)]) -> Vec<String> {
    let mut args = vec![
        gdb.to_string(),
        "-q".to_string(),
        "-batch".to_string(),
        "-ex".to_string(),
        "set confirm off".to_string(),
        "-ex".to_string(),
        "set pagination off".to_string(),
        "-ex".to_string(),
        format!("target remote 127.0.0.1:{port}"),
        "-ex".to_string(),
        "info registers pc".to_string(),
    ];
    for &(addr, words) in reads {
        args.push("-ex".to_string());
        args.push(format!("x/{words}xw {addr:#010x}"));
    }
    args.push("-ex".to_string());
    args.push("continue&".to_string());
    args.push("-ex".to_string());
    args.push("quit".to_string());
    args
}

pub fn filter_addresses(
    segments: &[Segment],
    addresses: &[u32],
) -> (Vec<(u32, &'static str)>, Vec<u32>) {
    let mut kept = Vec::new();
    let mut refused = Vec::new();
    for &address in addresses {
        if let Some(seg) = segments
            .iter()
            .find(|s| s.start <= address && address < s.end)
        {
            kept.push((address, seg.name));
        } else {
            refused.push(address);
        }
    }
    (kept, refused)
}

/// Computes the 8-bit GDB RSP packet checksum.
pub fn rsp_checksum(payload: &str) -> u8 {
    payload.bytes().fold(0u8, |acc, b| acc.wrapping_add(b))
}

/// Formats a GDB RSP packet (`$<payload>#<cc>`).
pub fn rsp_packet(payload: &str) -> String {
    format!("${payload}#{:02x}", rsp_checksum(payload))
}

/// Sends a single GDB RSP command over TCP and returns the reply payload.
pub fn rsp_exchange(stream: &mut TcpStream, payload: &str) -> Result<String, String> {
    let pkt = rsp_packet(payload);
    stream
        .write_all(pkt.as_bytes())
        .and_then(|_| stream.flush())
        .map_err(|e| format!("envoi RSP: {e}"))?;

    let mut byte = [0u8; 1];
    // Wait for start of packet '$', ignoring leading '+' ACKs.
    loop {
        stream
            .read_exact(&mut byte)
            .map_err(|e| format!("lecture RSP: {e}"))?;
        if byte[0] == b'$' {
            break;
        }
        if byte[0] == b'-' {
            return Err("NAK reçu du stub GDB".to_string());
        }
    }

    let mut reply = Vec::new();
    loop {
        stream
            .read_exact(&mut byte)
            .map_err(|e| format!("lecture payload RSP: {e}"))?;
        if byte[0] == b'#' {
            break;
        }
        reply.push(byte[0]);
    }
    let mut csum = [0u8; 2];
    stream
        .read_exact(&mut csum)
        .map_err(|e| format!("lecture checksum RSP: {e}"))?;
    let _ = stream.write_all(b"+");

    let text = String::from_utf8(reply).map_err(|e| format!("payload RSP non UTF-8: {e}"))?;
    Ok(text)
}

/// Reads `words` 32-bit little-endian words starting at `addr` via GDB RSP.
pub fn rsp_read_words(stream: &mut TcpStream, addr: u32, words: usize) -> Result<Vec<u32>, String> {
    let byte_len = words * 4;
    let reply = rsp_exchange(stream, &format!("m{addr:x},{byte_len:x}"))?;
    if let Some(err_code) = reply.strip_prefix('E') {
        return Err(format!("erreur mémoire GDB E{err_code} à 0x{addr:08x}"));
    }
    if reply.len() != byte_len * 2 {
        return Err(format!(
            "réponse RSP tronquée : {} hex chars, {} attendus",
            reply.len(),
            byte_len * 2
        ));
    }
    let mut bytes = Vec::with_capacity(byte_len);
    for chunk in reply.as_bytes().as_chunks::<2>().0 {
        let hex = std::str::from_utf8(chunk).map_err(|e| format!("hex invalide: {e}"))?;
        let val = u8::from_str_radix(hex, 16).map_err(|e| format!("hex invalide: {e}"))?;
        bytes.push(val);
    }
    Ok(bytes
        .as_chunks::<4>()
        .0
        .iter()
        .copied()
        .map(u32::from_le_bytes)
        .collect())
}

fn find_in_path(name: &str) -> Option<String> {
    let p = Path::new(name);
    if p.is_file() {
        return Some(name.to_string());
    }
    let path_var = std::env::var_os("PATH")?;
    for dir in std::env::split_paths(&path_var) {
        let candidate = dir.join(name);
        if candidate.is_file() {
            return Some(candidate.to_string_lossy().into_owned());
        }
        #[cfg(windows)]
        {
            let exe = dir.join(format!("{name}.exe"));
            if exe.is_file() {
                return Some(exe.to_string_lossy().into_owned());
            }
        }
    }
    None
}

/// CLI handler for `ykw1 live-session`.
#[allow(clippy::too_many_arguments)]
pub fn run_cli(
    rom: &Path,
    read_addrs: &[String],
    words: usize,
    port: u16,
    gdb: &str,
    print_only: bool,
    rsp: bool,
) -> i32 {
    let segments = match read_segments(rom) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    println!("segments déclarés par l'exheader :");
    for seg in &segments {
        println!(
            "  {:<10} {:#010x} .. {:#010x}",
            seg.name, seg.start, seg.end
        );
    }

    let mut parsed_addrs = Vec::with_capacity(read_addrs.len());
    for raw in read_addrs {
        match parse_u32_auto(raw) {
            Ok(a) => parsed_addrs.push(a),
            Err(e) => {
                eprintln!("erreur : {e}");
                return 2;
            }
        }
    }

    let (kept, refused_addrs) = filter_addresses(&segments, &parsed_addrs);
    for address in &refused_addrs {
        println!("  refusé : {address:#010x} hors des segments mappés au chargement");
    }
    for &(address, name) in &kept {
        println!("  lecture {address:#010x} ({words} mots, segment {name})");
    }
    let reads: Vec<(u32, usize)> = kept.iter().map(|&(a, _)| (a, words)).collect();
    let refused = refused_addrs.len();

    if reads.is_empty() && !read_addrs.is_empty() {
        eprintln!("aucune adresse valide : rien à lire");
        return 2;
    }

    if rsp {
        if print_only || reads.is_empty() {
            println!("\nmode RSP natif : 127.0.0.1:{port}");
            for &(addr, w) in &reads {
                println!("  {}", rsp_packet(&format!("m{addr:x},{:x}", w * 4)));
            }
            return 0;
        }
        let mut stream = match TcpStream::connect(("127.0.0.1", port)) {
            Ok(s) => s,
            Err(e) => {
                eprintln!("erreur connexion RSP 127.0.0.1:{port} : {e}");
                return 1;
            }
        };
        let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));
        let _ = stream.set_write_timeout(Some(Duration::from_secs(5)));
        println!();
        for &(addr, w) in &reads {
            match rsp_read_words(&mut stream, addr, w) {
                Ok(values) => {
                    for (i, val) in values.iter().enumerate() {
                        println!("{:#010x}: 0x{val:08x}", addr.wrapping_add((i * 4) as u32));
                    }
                }
                Err(e) => {
                    eprintln!("erreur : {e}");
                    let _ = rsp_exchange(&mut stream, "c");
                    return 1;
                }
            }
        }
        let _ = stream.write_all(rsp_packet("c").as_bytes());
        if refused > 0 {
            eprintln!("\n{refused} adresse(s) écartée(s) avant connexion.");
        }
        return 0;
    }

    let gdb_bin = find_in_path(gdb).unwrap_or_else(|| gdb.to_string());
    let command = build_gdb_args(&gdb_bin, port, &reads);

    if print_only || reads.is_empty() {
        let formatted: Vec<String> = command
            .iter()
            .map(|a| {
                if a.contains(' ') {
                    format!("\"{a}\"")
                } else {
                    a.clone()
                }
            })
            .collect();
        println!("\ncommande :");
        println!("  {}", formatted.join(" "));
        return 0;
    }

    println!();
    let output = match Command::new(&command[0]).args(&command[1..]).output() {
        Ok(o) => o,
        Err(e) => {
            eprintln!("erreur lancement gdb : {e}");
            return 1;
        }
    };
    print!("{}", String::from_utf8_lossy(&output.stdout));
    eprint!("{}", String::from_utf8_lossy(&output.stderr));
    if refused > 0 {
        eprintln!("\n{refused} adresse(s) écartée(s) avant connexion.");
    }
    output.status.code().unwrap_or(1)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::net::TcpListener;
    use std::thread;

    #[test]
    fn rsp_packet_checksum() {
        let pkt = rsp_packet("m100050,8");
        assert!(pkt.starts_with("$m100050,8#"));
        assert_eq!(pkt.len(), "$m100050,8#00".len());
    }

    #[test]
    fn rsp_read_words_loopback() {
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let addr = listener.local_addr().unwrap();

        let server = thread::spawn(move || {
            let (mut sock, _) = listener.accept().unwrap();
            let mut req = [0u8; 64];
            let n = sock.read(&mut req).unwrap();
            let req_str = std::str::from_utf8(&req[..n]).unwrap();
            assert!(req_str.starts_with("$m100000,8#"));
            // Two LE words: 0x11223344, 0xAABBCCDD
            let resp = rsp_packet("44332211ddccbbaa");
            sock.write_all(b"+").unwrap();
            sock.write_all(resp.as_bytes()).unwrap();
            sock.flush().unwrap();
        });

        let mut client = TcpStream::connect(addr).unwrap();
        let words = rsp_read_words(&mut client, 0x0010_0000, 2).unwrap();
        assert_eq!(words, vec![0x1122_3344, 0xAABB_CCDD]);
        server.join().unwrap();
    }
}
