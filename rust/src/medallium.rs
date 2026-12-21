//! Medallium bitset helper for `game1.yw`.
//!
//! Mirrors `tools/medallium.py`.

use std::path::Path;

use crate::yw_save::{decrypt, encrypt, FOOTER};

pub const MEDAL_BASE: usize = 0x4DC;
pub const STRIDE: usize = 220;
pub const START: usize = 0x1C;
pub const MEDALLIUM_FIELD: usize = 0xD8;

pub fn has(save: &[u8], medal: usize) -> bool {
    let index = MEDAL_BASE + medal / 8;
    ((save[index] >> (medal % 8)) & 1) != 0
}

pub fn activate(save: &mut [u8], medal: usize) -> bool {
    let index = MEDAL_BASE + medal / 8;
    let before = save[index];
    save[index] = before | (1u8 << (medal % 8));
    save[index] != before
}

pub fn medals_from_params(params: &[u8]) -> Vec<u32> {
    if params.len() < START {
        return Vec::new();
    }
    let count = (params.len() - START) / STRIDE;
    (0..count)
        .map(|i| {
            let off = START + i * STRIDE + MEDALLIUM_FIELD;
            u32::from_le_bytes(params[off..off + 4].try_into().unwrap())
        })
        .collect()
}

/// CLI handler for `ykw1 medallium <save.yw> <medal>...`.
pub fn run_cli(path: &Path, medals: &[usize]) -> i32 {
    let raw = match std::fs::read(path) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let (plain, ok) = match decrypt(&raw) {
        Ok(v) => v,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    if !ok {
        eprintln!("CRC invalide");
        return 1;
    }

    let body_len = plain.len() - FOOTER;
    let seed = u32::from_le_bytes(plain[plain.len() - 4..].try_into().unwrap());
    let mut body = plain[..body_len].to_vec();
    for &medal in medals {
        let index = MEDAL_BASE + medal / 8;
        if index >= body.len() {
            eprintln!("erreur : médaille {medal} hors sauvegarde");
            return 1;
        }
        let changed = activate(&mut body, medal);
        println!(
            "  medaille {medal:3} : {}",
            if changed { "activee" } else { "deja active" }
        );
    }
    let enc = encrypt(&body, seed);
    if let Err(e) = std::fs::write(path, enc) {
        eprintln!("erreur : {e}");
        return 1;
    }
    0
}
