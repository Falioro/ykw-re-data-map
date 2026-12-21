//! Save inventory reader (`game1.yw`).
//!
//! Mirrors `tools/items.py`.

use std::path::Path;

use crate::yw_save::decrypt;

pub const BASE: usize = 0x5F0;
pub const STRIDE: usize = 12;
pub const MAX_SLOTS: usize = 0x400;

/// Returns `(slot, hash, quantity)` for every occupied inventory slot.
pub fn read_items(save: &[u8]) -> Vec<(usize, u32, u32)> {
    let mut items = Vec::new();
    for slot in 0..MAX_SLOTS {
        let offset = BASE + slot * STRIDE;
        if offset + STRIDE > save.len() {
            break;
        }
        let ident = u32::from_le_bytes(save[offset + 4..offset + 8].try_into().unwrap());
        let quantity = u32::from_le_bytes(save[offset + 8..offset + 12].try_into().unwrap());
        if ident == 0 {
            break;
        }
        items.push((slot, ident, quantity));
    }
    items
}

/// CLI handler for `ykw1 items <save.yw>`.
pub fn run_cli(path: &Path) -> i32 {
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
    let items = read_items(&plain);
    println!("{} objets", items.len());
    for (slot, ident, quantity) in items {
        println!("  [{slot:2}]  0x{ident:08X}  x{quantity}");
    }
    0
}
