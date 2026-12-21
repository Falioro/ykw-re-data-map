//! Deterministic Bingo-kai (Crank-a-kai) draw predictor for Yo-kai Watch 1 (EU).
//!
//! Mirrors `tools/crank_predict.py`.

use std::collections::HashMap;
use std::path::{Path, PathBuf};

use unicode_normalization::char::canonical_combining_class;
use unicode_normalization::UnicodeNormalization;

use crate::capsule::{prize_lists, PrizeList};
use crate::cfgbin::{u32_le, walk_nodes};
use crate::items::read_items;
use crate::yw_save::{decrypt, parse_u32_auto};

pub const TAG_CAPSULE_CONFIG_INFO: u32 = 0x8E7C_5F77;
pub const SEC0E_BASE: usize = 0x8470;
pub const SEC0E_SLOTS: usize = 32;
pub const DAILY_COUNTER_OFFSET: usize = 0x020C;

pub type State = (u32, u32, u32, u32);

pub fn coin_name(hash: u32) -> Option<&'static str> {
    match hash {
        0x9A89_BF7C => Some("Pièce rouge"),
        0x0380_EEC6 => Some("Pièce jaune"),
        0x7487_DE50 => Some("Pièce orange"),
        0xEAE3_4BF3 => Some("Pièce rose"),
        0x9DE4_7B65 => Some("Pièce verte"),
        0x04ED_2ADF => Some("Pièce bleue"),
        0x73EA_1A49 => Some("Pièce mauve"),
        0xE355_07D8 => Some("Pièce bleu ciel"),
        0xBC51_4DBA => Some("Pièce d'euphorie"),
        0xCB56_7D2C => Some("Pièce 5 étoiles"),
        0x5BE9_60BD => Some("Pièce spéciale"),
        0xBB3C_89A3 => Some("Pièce saphir"),
        0xCC3B_B935 => Some("Pièce émeraude"),
        0x525F_2C96 => Some("Pièce rubis"),
        0x2558_1C00 => Some("Pièce topaze"),
        0x2235_D819 => Some("Pièce diamant"),
        0x0000_0000 => Some("Pièces de jeu 3DS"),
        _ => None,
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CapsuleReward {
    pub reward_id: u32,
    pub is_item: bool,
    pub target_hash: u32,
    pub quantity: u32,
    pub color_weights: [u32; 5],
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PredictedDraw {
    pub step: usize,
    pub roll: u32,
    pub total_weight: u32,
    pub reward_id: u32,
    pub weight: u32,
    pub reward: Option<CapsuleReward>,
    pub state_before: State,
    pub state_after: State,
}

/// Advances a Xorshift128 state by one step (`0x0029FC20`).
pub fn xorshift128_step(state: State) -> State {
    let (x, y, z, w) = state;
    let mut t = x ^ (x << 11);
    t ^= t >> 8;
    let nw = w ^ (w >> 19) ^ t;
    (y, z, w, nw)
}

pub fn parse_capsule_rewards(buf: &[u8]) -> Result<HashMap<u32, CapsuleReward>, String> {
    let mut rewards = HashMap::new();
    for (off, tag, pc) in walk_nodes(buf, 0x10)? {
        if tag == TAG_CAPSULE_CONFIG_INFO {
            if pc < 11 {
                return Err(format!(
                    "CAPSULE_CONFIG_INFO à 0x{off:X} : {pc} champs (< 11)"
                ));
            }
            let hdr = (4 + 1 + pc.div_ceil(4) + 3) & !3;
            let mut vals = Vec::with_capacity(pc);
            for i in 0..pc {
                vals.push(u32_le(buf, off + hdr + i * 4)?);
            }
            rewards.insert(
                vals[0],
                CapsuleReward {
                    reward_id: vals[0],
                    is_item: vals[1] != 0,
                    target_hash: vals[2],
                    quantity: vals[4],
                    color_weights: [vals[6], vals[7], vals[8], vals[9], vals[10]],
                },
            );
        }
    }
    Ok(rewards)
}

pub fn read_crank_states(plain_save: &[u8]) -> Result<Vec<State>, String> {
    let needed = SEC0E_BASE + SEC0E_SLOTS * 16;
    if plain_save.len() < needed {
        return Err(format!(
            "sauvegarde trop courte pour la section 0x0E : {} < {needed}",
            plain_save.len()
        ));
    }
    let mut states = Vec::with_capacity(SEC0E_SLOTS);
    for slot in 0..SEC0E_SLOTS {
        let base = SEC0E_BASE + slot * 16;
        states.push((
            u32_le(plain_save, base)?,
            u32_le(plain_save, base + 4)?,
            u32_le(plain_save, base + 8)?,
            u32_le(plain_save, base + 12)?,
        ));
    }
    Ok(states)
}

pub fn load_plain_save(raw: &[u8]) -> Result<Vec<u8>, String> {
    if raw.len() >= 2 && u16::from_le_bytes([raw[0], raw[1]]) == 0xFFFE {
        return Ok(raw.to_vec());
    }
    let (plain, ok) = decrypt(raw)?;
    if !ok {
        return Err("CRC invalide (fichier corrompu ou format inattendu)".to_string());
    }
    Ok(plain)
}

pub fn predict_draws(
    prize_list: &PrizeList,
    rewards: &HashMap<u32, CapsuleReward>,
    state: State,
    count: usize,
) -> Result<Vec<PredictedDraw>, String> {
    let total = prize_list.total();
    if total == 0 || prize_list.lots.is_empty() {
        return Err("liste de lots vide ou de poids nul".to_string());
    }

    let mut draws = Vec::with_capacity(count);
    let mut cur = state;
    for step in 1..=count {
        let roll = (cur.3 % total) + 1;
        let mut acc = 0u32;
        let (mut picked_id, mut picked_wt) = *prize_list.lots.last().unwrap();
        for &(rid, wt) in &prize_list.lots {
            acc = acc.saturating_add(wt);
            if acc >= roll {
                picked_id = rid;
                picked_wt = wt;
                break;
            }
        }
        let nxt = xorshift128_step(cur);
        draws.push(PredictedDraw {
            step,
            roll,
            total_weight: total,
            reward_id: picked_id,
            weight: picked_wt,
            reward: rewards.get(&picked_id).cloned(),
            state_before: cur,
            state_after: nxt,
        });
        cur = nxt;
    }
    Ok(draws)
}

fn load_noun_table(path: &Path) -> Result<HashMap<u32, String>, String> {
    let buf = std::fs::read(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let str_off = u32_le(&buf, 4)? as usize;
    let tag_noun = crc32fast::hash(b"NOUN_INFO");
    let mut out = HashMap::new();
    for (off, tag, pc) in walk_nodes(&buf, 0x10)? {
        if tag == tag_noun && pc >= 6 {
            let hdr = (4 + 1 + pc.div_ceil(4) + 3) & !3;
            let key = u32_le(&buf, off + hdr)?;
            let so = u32_le(&buf, off + hdr + 20)?;
            if so != 0xFFFF_FFFF {
                let start = str_off + so as usize;
                if start < buf.len() {
                    if let Some(rel) = buf[start..].iter().position(|&b| b == 0) {
                        let s = String::from_utf8_lossy(&buf[start..start + rel]).into_owned();
                        out.insert(key, s);
                    }
                }
            }
        }
    }
    Ok(out)
}

fn find_file(dirs: &[PathBuf], filename: &str) -> Option<PathBuf> {
    for d in dirs {
        let direct = d.join(filename);
        if direct.is_file() {
            return Some(direct);
        }
        let nested = d.join(filename).join(filename);
        if nested.is_file() {
            return Some(nested);
        }
    }
    None
}

pub fn load_names(dirs: &[PathBuf]) -> (HashMap<u32, String>, HashMap<u32, String>) {
    let mut item_names = HashMap::new();
    let mut yokai_names = HashMap::new();

    if let (Some(icfg_p), Some(itxt_p)) = (
        find_file(dirs, "item_config_0.05d.cfg.bin"),
        find_file(dirs, "item_text_fr.cfg.bin"),
    ) {
        if let (Ok(nouns), Ok(icfg)) = (load_noun_table(&itxt_p), std::fs::read(&icfg_p)) {
            if let Ok(nodes) = walk_nodes(&icfg, 0x10) {
                let tags: [u32; 4] = [
                    crc32fast::hash(b"ITEM_EQUIPMENT"),
                    crc32fast::hash(b"ITEM_CONSUME"),
                    crc32fast::hash(b"ITEM_IMPORTANT"),
                    crc32fast::hash(b"ITEM_CREATURE"),
                ];
                for (off, tag, pc) in nodes {
                    if tags.contains(&tag) && pc >= 2 {
                        let hdr = (4 + 1 + pc.div_ceil(4) + 3) & !3;
                        if let (Ok(ih), Ok(nh)) =
                            (u32_le(&icfg, off + hdr), u32_le(&icfg, off + hdr + 4))
                        {
                            if let Some(name) = nouns.get(&nh) {
                                item_names.insert(ih, name.clone());
                            }
                        }
                    }
                }
            }
        }
    }

    if let (Some(cp_p), Some(cb_p), Some(ct_p)) = (
        find_file(dirs, "chara_param_0.02.cfg.bin"),
        find_file(dirs, "chara_base_0.04j.cfg.bin"),
        find_file(dirs, "chara_text_fr.cfg.bin"),
    ) {
        if let (Ok(nouns), Ok(cb), Ok(cp)) = (
            load_noun_table(&ct_p),
            std::fs::read(&cb_p),
            std::fs::read(&cp_p),
        ) {
            let tag_yk = crc32fast::hash(b"CHARA_BASE_YOKAI_INFO");
            let tag_bs = crc32fast::hash(b"CHARA_BASE_INFO");
            let mut base_to_name = HashMap::new();
            if let Ok(nodes) = walk_nodes(&cb, 0x10) {
                for (off, tag, pc) in nodes {
                    if (tag == tag_yk || tag == tag_bs) && pc >= 5 {
                        let hdr = (4 + 1 + pc.div_ceil(4) + 3) & !3;
                        if let (Ok(bh), Ok(nh)) =
                            (u32_le(&cb, off + hdr), u32_le(&cb, off + hdr + 16))
                        {
                            if let Some(name) = nouns.get(&nh) {
                                base_to_name.insert(bh, name.clone());
                            }
                        }
                    }
                }
            }
            if let Ok(nodes) = walk_nodes(&cp, 0x10) {
                for (off, tag, pc) in nodes {
                    if tag == 0x4BC0_A14A && pc >= 2 {
                        let hdr = (4 + 1 + pc.div_ceil(4) + 3) & !3;
                        if let (Ok(ph), Ok(bh)) =
                            (u32_le(&cp, off + hdr), u32_le(&cp, off + hdr + 4))
                        {
                            if let Some(name) = base_to_name.get(&bh) {
                                yokai_names.insert(ph, name.clone());
                            }
                        }
                    }
                }
            }
        }
    }

    (item_names, yokai_names)
}

pub fn parse_state_arg(text: &str) -> Result<State, String> {
    let parts: Vec<&str> = text.split(',').map(str::trim).collect();
    if parts.len() != 4 {
        return Err("--state attend 4 entiers séparés par des virgules (x,y,z,w)".to_string());
    }
    Ok((
        parse_u32_auto(parts[0])?,
        parse_u32_auto(parts[1])?,
        parse_u32_auto(parts[2])?,
        parse_u32_auto(parts[3])?,
    ))
}

/// NFKD accent- and case-insensitive normalization matching Python's `unicodedata`.
pub fn normalize(text: &str) -> String {
    text.nfkd()
        .filter(|&c| canonical_combining_class(c) == 0)
        .flat_map(char::to_lowercase)
        .collect()
}

#[allow(clippy::too_many_arguments)]
pub fn find_draws(
    prize_list: &PrizeList,
    rewards: &HashMap<u32, CapsuleReward>,
    state: State,
    query: &str,
    item_names: &HashMap<u32, String>,
    yokai_names: &HashMap<u32, String>,
    max_search: usize,
    max_hits: usize,
) -> Result<Vec<PredictedDraw>, String> {
    let q_norm = normalize(query.trim());
    if q_norm.is_empty() || max_hits == 0 {
        return Ok(Vec::new());
    }
    let q_hash = q_norm
        .strip_prefix("0x")
        .and_then(|h| u32::from_str_radix(h, 16).ok());

    let mut hits = Vec::new();
    for draw in predict_draws(prize_list, rewards, state, max_search)? {
        let matched = if let Some(qh) = q_hash {
            draw.reward_id == qh || draw.reward.as_ref().is_some_and(|r| r.target_hash == qh)
        } else if let Some(rew) = &draw.reward {
            let lookup = if rew.is_item { item_names } else { yokai_names };
            lookup
                .get(&rew.target_hash)
                .is_some_and(|lbl| normalize(lbl).contains(&q_norm))
        } else {
            false
        };
        if matched {
            hits.push(draw);
            if hits.len() >= max_hits {
                break;
            }
        }
    }
    Ok(hits)
}

fn format_reward(
    draw: &PredictedDraw,
    item_names: &HashMap<u32, String>,
    yokai_names: &HashMap<u32, String>,
) -> String {
    let Some(rew) = &draw.reward else {
        return format!("Reward 0x{:08X}", draw.reward_id);
    };
    let (kind, lookup) = if rew.is_item {
        ("Objet", item_names)
    } else {
        ("Yo-kai", yokai_names)
    };
    let label = lookup
        .get(&rew.target_hash)
        .cloned()
        .unwrap_or_else(|| format!("0x{:08X}", rew.target_hash));
    let qty = if rew.is_item && rew.quantity > 1 {
        format!(" x{}", rew.quantity)
    } else {
        String::new()
    };
    format!("[{kind:<6}] {label}{qty} (0x{:08X})", rew.target_hash)
}

#[allow(clippy::too_many_arguments)]
pub fn run_cli(
    capsule_path: &Path,
    save_path: Option<&Path>,
    state_arg: Option<&str>,
    coin: Option<usize>,
    all: bool,
    count: usize,
    find: Option<&str>,
    max_search: usize,
    names_dirs: &[PathBuf],
) -> i32 {
    let cap_buf = match std::fs::read(capsule_path) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("erreur capsule : {e}");
            return 1;
        }
    };
    let lists = match prize_lists(&cap_buf) {
        Ok(l) => l,
        Err(e) => {
            eprintln!("erreur capsule : {e}");
            return 1;
        }
    };
    let rewards = match parse_capsule_rewards(&cap_buf) {
        Ok(r) => r,
        Err(e) => {
            eprintln!("erreur capsule : {e}");
            return 1;
        }
    };

    let mut owned_coins = HashMap::new();
    let mut daily_used: Option<u8> = None;
    let mut states: Option<Vec<State>> = None;
    let mut manual_state: Option<State> = None;

    if let Some(sp) = save_path {
        let raw = match std::fs::read(sp) {
            Ok(b) => b,
            Err(e) => {
                eprintln!("erreur état/sauvegarde : {e}");
                return 1;
            }
        };
        let plain = match load_plain_save(&raw) {
            Ok(p) => p,
            Err(e) => {
                eprintln!("erreur état/sauvegarde : {e}");
                return 1;
            }
        };
        match read_crank_states(&plain) {
            Ok(s) => states = Some(s),
            Err(e) => {
                eprintln!("erreur état/sauvegarde : {e}");
                return 1;
            }
        }
        if plain.len() > DAILY_COUNTER_OFFSET {
            daily_used = Some(plain[DAILY_COUNTER_OFFSET]);
        }
        for (_, ident, qty) in read_items(&plain) {
            owned_coins.insert(ident, qty);
        }
    } else if let Some(st_str) = state_arg {
        match parse_state_arg(st_str) {
            Ok(s) => manual_state = Some(s),
            Err(e) => {
                eprintln!("erreur état/sauvegarde : {e}");
                return 1;
            }
        }
    } else {
        eprintln!("erreur : --save ou --state requis");
        return 2;
    }

    let indices: Vec<usize> = if all || (find.is_some() && coin.is_none()) {
        (0..lists.len()).collect()
    } else {
        let idx = coin.unwrap_or(0);
        if idx >= lists.len() {
            eprintln!(
                "erreur : --coin doit être entre 0 et {}",
                lists.len().saturating_sub(1)
            );
            return 2;
        }
        vec![idx]
    };

    let mut search_dirs = names_dirs.to_vec();
    if let Some(parent) = capsule_path.parent() {
        let parent_buf = parent.to_path_buf();
        if !search_dirs.contains(&parent_buf) {
            search_dirs.push(parent_buf);
        }
    }
    let (item_names, yokai_names) = load_names(&search_dirs);

    if let Some(used) = daily_used {
        println!("Bingo-kai · tirages du jour (0x020C) : {used}/3");
    }

    if let Some(query) = find {
        let mut found_any = false;
        for idx in indices {
            let plist = &lists[idx];
            let st = states.as_ref().map(|s| s[idx]).or(manual_state).unwrap();
            let hits = match find_draws(
                plist,
                &rewards,
                st,
                query,
                &item_names,
                &yokai_names,
                max_search,
                count.min(5),
            ) {
                Ok(h) => h,
                Err(e) => {
                    eprintln!("erreur : {e}");
                    return 1;
                }
            };
            if hits.is_empty() {
                continue;
            }
            found_any = true;
            let clabel = item_names
                .get(&plist.coin)
                .map(String::as_str)
                .or_else(|| coin_name(plist.coin))
                .map(str::to_string)
                .unwrap_or_else(|| format!("0x{:08X}", plist.coin));
            let owned_str = if states.is_some() && plist.coin != 0 {
                format!(
                    " · en sac : x{}",
                    owned_coins.get(&plist.coin).copied().unwrap_or(0)
                )
            } else {
                String::new()
            };
            println!("\n[{idx:2}] {clabel} (0x{:08X}){owned_str}", plist.coin);
            for d in hits {
                let desc = format_reward(&d, &item_names, &yokai_names);
                println!(
                    "  -> tirage #{:3}  roll={:3}/{:<3} ({:3}%)  {desc}",
                    d.step, d.roll, d.total_weight, d.weight
                );
            }
        }
        if !found_any {
            println!("Aucun résultat pour '{query}' dans les {max_search} prochains tirages.");
        }
        return 0;
    }

    for idx in indices {
        let plist = &lists[idx];
        let st = states.as_ref().map(|s| s[idx]).or(manual_state).unwrap();
        let clabel = item_names
            .get(&plist.coin)
            .map(String::as_str)
            .or_else(|| coin_name(plist.coin))
            .map(str::to_string)
            .unwrap_or_else(|| format!("0x{:08X}", plist.coin));
        let owned_str = if states.is_some() && plist.coin != 0 {
            format!(
                " · en sac : x{}",
                owned_coins.get(&plist.coin).copied().unwrap_or(0)
            )
        } else {
            String::new()
        };
        let forced_str = if !plist.drawable() {
            " [lot forcé]"
        } else {
            ""
        };
        println!(
            "\n[{idx:2}] {clabel} (0x{:08X}){owned_str}{forced_str}",
            plist.coin
        );
        println!(
            "     état 0x{:04X} = ({:08x}, {:08x}, {:08x}, {:08x})",
            SEC0E_BASE + idx * 16,
            st.0,
            st.1,
            st.2,
            st.3
        );
        let draws = match predict_draws(plist, &rewards, st, count) {
            Ok(d) => d,
            Err(e) => {
                eprintln!("erreur : {e}");
                return 1;
            }
        };
        for d in draws {
            let desc = format_reward(&d, &item_names, &yokai_names);
            println!(
                "  #{:2}  roll={:3}/{:<3} ({:3}%)  {desc}",
                d.step, d.roll, d.total_weight, d.weight
            );
        }
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn xorshift_step_deterministic() {
        let s = (0x90D7_9B96, 0xC35B_4A19, 0x784B_EEE9, 0x5A22_73BC);
        let next = xorshift128_step(s);
        assert_eq!(next.0, s.1);
        assert_eq!(next.1, s.2);
        assert_eq!(next.2, s.3);
        // Verify manual computation
        let mut t = s.0 ^ (s.0 << 11);
        t ^= t >> 8;
        assert_eq!(next.3, s.3 ^ (s.3 >> 19) ^ t);
    }

    #[test]
    fn normalize_strips_accents_and_case() {
        assert_eq!(normalize("Émeraude"), "emeraude");
        assert_eq!(normalize("Pièce d'Euphorie"), "piece d'euphorie");
    }
}
