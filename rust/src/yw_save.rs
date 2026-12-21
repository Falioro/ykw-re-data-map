//! Save-file cipher (`game1.yw`, `head.yw`) using Xorshift + indirect S-box.
//!
//! Mirrors `tools/yw_save.py`.

use std::path::Path;

pub const FOOTER: usize = 8;
pub const TABLE_ROUNDS: usize = 0x1000;

/// The first 256 odd prime numbers.
pub const ODD_PRIMES: [u32; 256] = [
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
    101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193,
    197, 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307,
    311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419, 421,
    431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503, 509, 521, 523, 541, 547,
    557, 563, 569, 571, 577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659,
    661, 673, 677, 683, 691, 701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797,
    809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887, 907, 911, 919, 929,
    937, 941, 947, 953, 967, 971, 977, 983, 991, 997, 1009, 1013, 1019, 1021, 1031, 1033, 1039,
    1049, 1051, 1061, 1063, 1069, 1087, 1091, 1093, 1097, 1103, 1109, 1117, 1123, 1129, 1151, 1153,
    1163, 1171, 1181, 1187, 1193, 1201, 1213, 1217, 1223, 1229, 1231, 1237, 1249, 1259, 1277, 1279,
    1283, 1289, 1291, 1297, 1301, 1303, 1307, 1319, 1321, 1327, 1361, 1367, 1373, 1381, 1399, 1409,
    1423, 1427, 1429, 1433, 1439, 1447, 1451, 1453, 1459, 1471, 1481, 1483, 1487, 1489, 1493, 1499,
    1511, 1523, 1531, 1543, 1549, 1553, 1559, 1567, 1571, 1579, 1583, 1597, 1601, 1607, 1609, 1613,
    1619, 1621,
];

/// Four-state Xorshift PRNG seeded from the save footer.
#[derive(Debug, Clone)]
pub struct Xorshift {
    state: [u32; 4],
}

impl Xorshift {
    pub fn new(mut seed: u32) -> Self {
        let mut state = [0x6C07_8966, 0xDD52_54A5, 0xB952_3B81, 0x03DF_95B3];
        if seed != 0 {
            for (i, slot) in state.iter_mut().enumerate().take(3) {
                seed ^= seed >> 30;
                seed = seed.wrapping_mul(0x6C07_8965);
                seed = seed.wrapping_add(1 + i as u32);
                *slot = seed;
            }
        }
        Self { state }
    }

    pub fn next(&mut self, modulus: u32) -> u32 {
        let mut x = self.state[0];
        let mut y = self.state[3];
        self.state[0] = self.state[1];
        self.state[1] = self.state[2];
        self.state[2] = self.state[3];
        x ^= x << 11;
        x ^= x >> 8;
        y ^= y >> 19;
        let nw = x ^ y;
        self.state[3] = nw;
        if modulus == 0 {
            nw
        } else {
            nw % modulus
        }
    }
}

/// Level-5 save stream cipher.
#[derive(Debug, Clone)]
pub struct YWCipher {
    table: [u8; 256],
}

impl YWCipher {
    pub fn new(seed: u32) -> Self {
        Self::with_rounds(seed, TABLE_ROUNDS)
    }

    pub fn with_rounds(seed: u32, rounds: usize) -> Self {
        let mut table = [0u8; 256];
        for (i, slot) in table.iter_mut().enumerate() {
            *slot = i as u8;
        }
        let mut rng = Xorshift::new(seed);
        for _ in 0..rounds {
            let r = rng.next(0x10000);
            let i = (r & 0xFF) as usize;
            let j = ((r >> 8) & 0xFF) as usize;
            if i != j {
                // Indirect swap on table[table[i]] and table[table[j]].
                let a = table[i] as usize;
                let b = table[j] as usize;
                table.swap(a, b);
            }
        }
        Self { table }
    }

    pub fn apply(&self, data: &[u8]) -> Vec<u8> {
        let mut out = Vec::with_capacity(data.len());
        let mut step: usize = 0;
        for (i, &byte) in data.iter().enumerate() {
            if (i & 0xFF) == 0 {
                step = ODD_PRIMES[self.table[i >> 8] as usize] as usize;
            }
            let key = self.table[(step.wrapping_mul(i + 1)) & 0xFF];
            out.push(byte ^ key);
        }
        out
    }
}

/// Decrypts a `.yw` buffer and returns `(plaintext_with_original_footer, crc_ok)`.
pub fn decrypt(data: &[u8]) -> Result<(Vec<u8>, bool), String> {
    if data.len() < FOOTER {
        return Err(format!("fichier trop court : {} octets", data.len()));
    }
    let body_len = data.len() - FOOTER;
    let crc = u32::from_le_bytes(data[body_len..body_len + 4].try_into().unwrap());
    let seed = u32::from_le_bytes(data[body_len + 4..data.len()].try_into().unwrap());
    let mut out = YWCipher::new(seed).apply(&data[..body_len]);
    out.extend_from_slice(&data[body_len..]);
    let actual_crc = crc32fast::hash(&data[..body_len]);
    Ok((out, actual_crc == crc))
}

/// Encrypts a plaintext body and appends the 8-byte `<crc32, seed>` footer.
pub fn encrypt(plain: &[u8], seed: u32) -> Vec<u8> {
    let mut out = YWCipher::new(seed).apply(plain);
    let crc = crc32fast::hash(&out);
    out.extend_from_slice(&crc.to_le_bytes());
    out.extend_from_slice(&seed.to_le_bytes());
    out
}

/// Parses a decimal or `0x`/`0o`/`0b`-prefixed `u32` (matching Python's `int(s, 0)`).
pub fn parse_u32_auto(s: &str) -> Result<u32, String> {
    let trimmed = s.trim();
    if let Some(hex) = trimmed
        .strip_prefix("0x")
        .or_else(|| trimmed.strip_prefix("0X"))
    {
        u32::from_str_radix(hex, 16)
    } else if let Some(oct) = trimmed
        .strip_prefix("0o")
        .or_else(|| trimmed.strip_prefix("0O"))
    {
        u32::from_str_radix(oct, 8)
    } else if let Some(bin) = trimmed
        .strip_prefix("0b")
        .or_else(|| trimmed.strip_prefix("0B"))
    {
        u32::from_str_radix(bin, 2)
    } else {
        trimmed.parse::<u32>()
    }
    .map_err(|e| format!("entier invalide '{s}': {e}"))
}

/// CLI handler for `ykw1 save {decrypt|encrypt}`.
pub fn run_cli(action: &str, source: &Path, destination: &Path, seed: Option<u32>) -> i32 {
    let data = match std::fs::read(source) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };

    if action == "decrypt" {
        let (plain, ok) = match decrypt(&data) {
            Ok(v) => v,
            Err(e) => {
                eprintln!("erreur : {e}");
                return 1;
            }
        };
        println!(
            "{} : {} octets, CRC32 {}",
            source.display(),
            data.len(),
            if ok { "valide" } else { "INVALIDE" }
        );
        if !ok {
            eprintln!("le fichier ne suit pas le format attendu");
            return 1;
        }
        if let Err(e) = std::fs::write(destination, &plain) {
            eprintln!("erreur : {e}");
            return 1;
        }
        return 0;
    }

    let seed = match seed {
        Some(s) => s,
        None => {
            if data.len() < 4 {
                eprintln!("erreur : fichier trop court pour lire la graine");
                return 1;
            }
            u32::from_le_bytes(data[data.len() - 4..].try_into().unwrap())
        }
    };
    let enc = encrypt(&data, seed);
    if let Err(e) = std::fs::write(destination, &enc) {
        eprintln!("erreur : {e}");
        return 1;
    }
    println!(
        "{} : {} octets chiffrés (graine {seed:#010x})",
        destination.display(),
        data.len()
    );
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn encrypt_decrypt_roundtrip() {
        let payload: Vec<u8> = (0..600).map(|i| (i * 37) as u8).collect();
        let enc = encrypt(&payload, 0x1234_5678);
        assert_eq!(enc.len(), payload.len() + FOOTER);
        let (dec, ok) = decrypt(&enc).unwrap();
        assert!(ok);
        assert_eq!(&dec[..payload.len()], payload.as_slice());
    }

    #[test]
    fn detects_corrupt_crc() {
        let mut enc = encrypt(b"hello ykw1 save!", 42);
        enc[0] ^= 0x01;
        let (_, ok) = decrypt(&enc).unwrap();
        assert!(!ok);
    }

    #[test]
    fn zero_seed_supported() {
        let enc = encrypt(b"zero seed test", 0);
        let (dec, ok) = decrypt(&enc).unwrap();
        assert!(ok);
        assert_eq!(&dec[..14], b"zero seed test");
    }
}
