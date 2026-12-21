//! Bingo-kai (`capsule_config.cfg.bin`) prize-list parser.
//!
//! Mirrors `tools/capsule.py`.

use std::path::Path;

use crate::cfgbin::{u32_le, walk_nodes};

pub const TAG_BEGIN: u32 = 0x9B0B_F14A;
pub const TAG_ROW: u32 = 0x6DE7_D080;
pub const TAG_END: u32 = 0x99DC_9304;
pub const LIST_COUNT: usize = 17;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PrizeList {
    pub coin: u32,
    pub offset: usize,
    pub lots: Vec<(u32, u32)>,
}

impl PrizeList {
    pub fn total(&self) -> u32 {
        self.lots.iter().map(|&(_, w)| w).sum()
    }

    pub fn drawable(&self) -> bool {
        self.total() == 100
    }
}

pub fn prize_lists(buf: &[u8]) -> Result<Vec<PrizeList>, String> {
    let mut lists = Vec::new();
    let mut coin: Option<u32> = None;
    let mut offset = 0usize;
    let mut lots: Vec<(u32, u32)> = Vec::new();

    for (node_offset, tag, fields) in walk_nodes(buf, 0x10)? {
        if tag == TAG_BEGIN {
            if coin.is_some() {
                return Err(format!("liste ouverte à 0x{offset:X} jamais fermée"));
            }
            coin = Some(u32_le(buf, node_offset + 8)?);
            offset = node_offset;
            lots.clear();
        } else if tag == TAG_ROW {
            if coin.is_none() {
                return Err(format!("lot à 0x{node_offset:X} hors de toute liste"));
            }
            if fields != 2 {
                return Err(format!(
                    "lot à 0x{node_offset:X} : {fields} champs, 2 attendus"
                ));
            }
            let reward = u32_le(buf, node_offset + 8)?;
            let weight = u32_le(buf, node_offset + 12)?;
            lots.push((reward, weight));
        } else if tag == TAG_END {
            let Some(c) = coin.take() else {
                return Err(format!("fin de liste à 0x{node_offset:X} sans ouverture"));
            };
            lists.push(PrizeList {
                coin: c,
                offset,
                lots: std::mem::take(&mut lots),
            });
        }
    }
    if coin.is_some() {
        return Err("dernière liste non fermée".to_string());
    }
    Ok(lists)
}

/// CLI handler for `ykw1 capsule <capsule_config.cfg.bin>`.
pub fn run_cli(path: &Path) -> i32 {
    let buf = match std::fs::read(path) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let lists = match prize_lists(&buf) {
        Ok(l) => l,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    println!("  #   offset   pièce        lots  somme");
    for (index, prize) in lists.iter().enumerate() {
        println!(
            "{index:>3}  0x{:05X}  {:08x}  {:>4}  {:>5}",
            prize.offset,
            prize.coin,
            prize.lots.len(),
            prize.total()
        );
    }
    let total_lots: usize = lists.iter().map(|p| p.lots.len()).sum();
    let forced = lists.iter().filter(|p| !p.drawable()).count();
    println!(
        "{} listes, {total_lots} lots, {forced} forcée(s)",
        lists.len()
    );
    0
}
