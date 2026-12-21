//! `CHARA_FRIEND_RATE_INFO` parser for `chara_param_0.01.cfg.bin`.
//!
//! Mirrors `tools/friend_rate.py`.

use std::path::Path;

use crate::cfgbin::u32_le;

pub const TAG_BEGIN: u32 = 0x73B6_998C;
pub const TAG_ROW: u32 = 0x9DC1_AD51;
pub const TAG_END: u32 = 0x257E_C7C3;
pub const BEGIN_SIZE: usize = 12;
pub const ROW_SIZE: usize = 44;
pub const END_SIZE: usize = 8;
pub const ROW_DESCRIPTOR: u32 = 0x0155_5509;
pub const END_DESCRIPTOR: u32 = 0xFFFF_FF00;
pub const CLASS_COUNT: usize = 9;
pub const DENOMINATORS: [i32; CLASS_COUNT] = [0, 8, 16, 32, 64, 128, 256, 512, 1024];

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct FriendRate {
    pub tier: usize,
    pub denominator: i32,
    pub food: [i32; 4],
    pub popularity: i32,
    pub unpopularity: i32,
    pub blue_wisp: i32,
    pub golden_wisp: i32,
    pub offset: usize,
}

impl FriendRate {
    pub fn recruitable(&self) -> bool {
        self.denominator != 0
    }

    pub fn base_rate(&self) -> String {
        if self.recruitable() {
            format!("1/{}", self.denominator)
        } else {
            "non recrutable".to_string()
        }
    }
}

pub fn find_u32(buf: &[u8], value: u32, start: usize) -> Option<usize> {
    let needle = value.to_le_bytes();
    if start >= buf.len() {
        return None;
    }
    buf[start..]
        .windows(4)
        .position(|w| w == needle)
        .map(|rel| start + rel)
}

pub fn parse(buf: &[u8]) -> Result<Vec<FriendRate>, String> {
    let begin = find_u32(buf, TAG_BEGIN, 0).ok_or_else(|| {
        format!(
            "marqueur d'ouverture (0x{TAG_BEGIN:08X}) absent : ce n'est pas chara_param, ou l'arbre a été extrait à un autre offset"
        )
    })?;
    let declared = u32_le(buf, begin + 8)? as usize;
    if declared != CLASS_COUNT {
        return Err(format!(
            "l'arbre annonce {declared} classes, {CLASS_COUNT} attendues"
        ));
    }

    let mut rows = Vec::with_capacity(CLASS_COUNT);
    let mut offset = begin + BEGIN_SIZE;
    while offset + ROW_SIZE <= buf.len() && u32_le(buf, offset)? == TAG_ROW {
        let desc = u32_le(buf, offset + 4)?;
        if desc != ROW_DESCRIPTOR {
            return Err(format!(
                "descripteur 0x{desc:08X} à 0x{offset:X}, 0x{ROW_DESCRIPTOR:08X} attendu — décalage probable"
            ));
        }
        let mut vals = [0i32; 9];
        for (idx, slot) in vals.iter_mut().enumerate() {
            let p = offset + 8 + idx * 4;
            *slot = i32::from_le_bytes(buf[p..p + 4].try_into().unwrap());
        }
        rows.push(FriendRate {
            tier: rows.len(),
            denominator: vals[0],
            food: [vals[1], vals[2], vals[3], vals[4]],
            popularity: vals[5],
            unpopularity: vals[6],
            blue_wisp: vals[7],
            golden_wisp: vals[8],
            offset,
        });
        offset += ROW_SIZE;
    }

    if rows.len() != CLASS_COUNT {
        return Err(format!(
            "{} lignes lues, {CLASS_COUNT} attendues",
            rows.len()
        ));
    }

    let end = offset;
    if end + END_SIZE > buf.len() || u32_le(buf, end)? != TAG_END {
        let got = u32_le(buf, end).unwrap_or(0);
        return Err(format!(
            "marqueur de fermeture attendu à 0x{end:X}, lu 0x{got:08X}"
        ));
    }
    let end_desc = u32_le(buf, end + 4)?;
    if end_desc != END_DESCRIPTOR {
        return Err(format!(
            "fin d'arbre 0x{end_desc:08X} à 0x{:X}, 0x{END_DESCRIPTOR:08X} attendu",
            end + 4
        ));
    }

    let observed: Vec<i32> = rows.iter().map(|r| r.denominator).collect();
    if observed.as_slice() != DENOMINATORS {
        return Err(format!(
            "dénominateurs {observed:?}, {DENOMINATORS:?} attendus — les lignes ne sont pas celles de la version européenne"
        ));
    }

    Ok(rows)
}

/// CLI handler for `ykw1 friend-rate <chara_param_0.01.cfg.bin>`.
pub fn run_cli(path: &Path) -> i32 {
    let buf = match std::fs::read(path) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    let rows = match parse(&buf) {
        Ok(r) => r,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 1;
        }
    };
    println!("classe  dénom.  taux            nourriture 1..4          symp.  antip.  off");
    for row in rows {
        let food = row
            .food
            .iter()
            .map(|v| format!("{v:>4}"))
            .collect::<Vec<_>>()
            .join("/");
        println!(
            "{:>6}  {:>6}  {:<14} {:<22} {:>5}  {:>6}  0x{:X}",
            row.tier,
            row.denominator,
            row.base_rate(),
            food,
            row.popularity,
            row.unpopularity,
            row.offset
        );
    }
    0
}
