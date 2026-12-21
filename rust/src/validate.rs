//! Read-only invariant validator against `data/tables.json`.
//!
//! Mirrors `tools/validate.py`.

use std::path::{Path, PathBuf};

use serde_json::Value;

use crate::cfgbin::u32_le;
use crate::yw_save::parse_u32_auto;

fn f32_le(buf: &[u8], off: usize) -> f32 {
    f32::from_le_bytes(buf[off..off + 4].try_into().unwrap())
}

fn num_val(v: &Value) -> Result<usize, String> {
    if let Some(n) = v.as_u64() {
        Ok(n as usize)
    } else if let Some(n) = v.as_i64() {
        Ok(n as usize)
    } else if let Some(s) = v.as_str() {
        parse_u32_auto(s).map(|x| x as usize)
    } else {
        Err(format!("valeur numérique invalide : {v}"))
    }
}

fn num_u32(v: &Value) -> Result<u32, String> {
    num_val(v).map(|x| x as u32)
}

#[derive(Default)]
struct Report {
    ok: usize,
    ko: usize,
    skip: usize,
    quiet: bool,
}

impl Report {
    fn say(&self, line: &str) {
        if !self.quiet {
            println!("{line}");
        }
    }

    fn good(&mut self, msg: &str) {
        self.ok += 1;
        self.say(&format!("  [ok]   {msg}"));
    }

    fn bad(&mut self, msg: &str) {
        self.ko += 1;
        self.say(&format!("  [ko]   {msg}"));
    }

    fn skipped(&mut self, msg: &str) {
        self.skip += 1;
        self.say(&format!("  [skip] {msg}"));
    }

    fn expect(&mut self, got: usize, want: usize, label: &str) {
        if got == want {
            self.good(&format!("{label} = {want}"));
        } else {
            self.bad(&format!("{label} : lu {got}, attendu {want}"));
        }
    }
}

fn find_file(dir: &Path, spec: &Value) -> Option<PathBuf> {
    let mut names = Vec::new();
    if let Some(p) = spec.get("path").and_then(Value::as_str) {
        names.push(p);
    }
    if let Some(aliases) = spec.get("aliases").and_then(Value::as_array) {
        for a in aliases.iter().filter_map(Value::as_str) {
            names.push(a);
        }
    }
    let candidates: Vec<PathBuf> = names
        .into_iter()
        .map(|n| dir.join(n))
        .filter(|p| p.is_file())
        .collect();
    if candidates.is_empty() {
        return None;
    }
    if let Some(want_size) = spec.get("size").and_then(|v| num_val(v).ok()) {
        for c in &candidates {
            if c.metadata().is_ok_and(|m| m.len() as usize == want_size) {
                return Some(c.clone());
            }
        }
    }
    Some(candidates[0].clone())
}

fn check_tree(buf: &[u8], tree: &Value, rep: &mut Report) {
    let base_str = tree["entry_base"].as_str().unwrap_or("0");
    let base = match num_val(&tree["entry_base"]) {
        Ok(v) => v,
        Err(e) => {
            rep.bad(&e);
            return;
        }
    };
    let stride = num_val(&tree["stride"]).unwrap_or(0);
    let count = num_val(&tree["count"]).unwrap_or(0);
    let hoff = tree
        .get("hash_offset")
        .and_then(|v| num_val(v).ok())
        .unwrap_or(0);
    let hash_str = tree["hash"].as_str().unwrap_or("0");
    let want_hash = num_u32(&tree["hash"]).unwrap_or(0);
    let name = tree.get("name").and_then(Value::as_str).unwrap_or("arbre");

    let needed = base + count * stride + 8;
    if needed > buf.len() {
        rep.bad(&format!(
            "{name} : entrées jusqu'à 0x{needed:X}, au-delà du fichier (0x{:X})",
            buf.len()
        ));
        return;
    }

    let count_at_val = tree.get("count_at");
    let count_at_opt: Option<(usize, String)> = match count_at_val {
        None => Some((0x18, "0x18".to_string())),
        Some(Value::Null) => None,
        Some(Value::String(s)) if s.is_empty() => None,
        Some(v) => num_val(v).ok().map(|off| {
            let lbl = v
                .as_str()
                .map(str::to_string)
                .unwrap_or_else(|| off.to_string());
            (off, lbl)
        }),
    };
    if let Some((off, lbl)) = count_at_opt {
        if let Ok(got) = u32_le(buf, off) {
            rep.expect(got as usize, count, &format!("{name} : compte à {lbl}"));
        }
    }
    rep.good(&format!(
        "{name} : {count} entrées x {stride} o depuis {base_str}"
    ));

    let mut bad_count = 0usize;
    let mut first_bad = 0usize;
    for k in 0..count {
        let got = u32_le(buf, base + k * stride + hoff).unwrap_or(0);
        if got != want_hash {
            if bad_count == 0 {
                first_bad = base + k * stride;
            }
            bad_count += 1;
        }
    }
    if bad_count > 0 {
        rep.bad(&format!(
            "{name} : hash {hash_str} absent sur {bad_count}/{count} entrées (première à 0x{first_bad:x})"
        ));
    } else {
        rep.good(&format!(
            "{name} : hash d'arbre {hash_str} sur {count}/{count}"
        ));
    }

    let Some(checks) = tree.get("checks").and_then(Value::as_array) else {
        return;
    };
    for check in checks {
        let kind = check.get("kind").and_then(Value::as_str).unwrap_or("");
        match kind {
            "sum" => {
                let off = num_val(&check["offset"]).unwrap_or(0);
                let n = num_val(&check["count"]).unwrap_or(0);
                let want = num_u32(&check["expect"]).unwrap_or(0);
                let mut bad = 0usize;
                for k in 0..count {
                    let mut sum = 0u32;
                    for j in 0..n {
                        sum = sum.wrapping_add(
                            u32_le(buf, base + k * stride + off + 4 * j).unwrap_or(0),
                        );
                    }
                    if sum != want {
                        bad += 1;
                    }
                }
                let default_label = format!("somme de {n} champs == {want}");
                let label = check
                    .get("label")
                    .and_then(Value::as_str)
                    .unwrap_or(&default_label);
                if bad > 0 {
                    rep.bad(&format!(
                        "{name} : {label} — {bad}/{count} entrées hors norme"
                    ));
                } else {
                    rep.good(&format!("{name} : {label} sur {count}/{count}"));
                }
            }
            "linear" => {
                let ao = num_val(&check["a"]).unwrap_or(0);
                let bo = num_val(&check["b"]).unwrap_or(0);
                let factor = check["factor"].as_f64().unwrap_or(0.0);
                let offset = check.get("offset").and_then(Value::as_f64).unwrap_or(0.0);
                let tol = check
                    .get("tolerance")
                    .and_then(Value::as_f64)
                    .unwrap_or(1e-4);
                let mini = check
                    .get("min_matches")
                    .and_then(|v| num_val(v).ok())
                    .unwrap_or(count);
                let mut hits = 0usize;
                for k in 0..count {
                    let a = f32_le(buf, base + k * stride + ao) as f64;
                    let b = f32_le(buf, base + k * stride + bo) as f64;
                    if (b - (factor * a + offset)).abs() <= tol {
                        hits += 1;
                    }
                }
                let label = check
                    .get("label")
                    .and_then(Value::as_str)
                    .unwrap_or("relation linéaire");
                if hits >= mini {
                    rep.good(&format!("{name} : {label} — {hits}/{count} (min {mini})"));
                } else {
                    rep.bad(&format!(
                        "{name} : {label} — seulement {hits}/{count} (min {mini})"
                    ));
                }
            }
            "separator" => {
                let want = num_u32(&check["expect"]).unwrap_or(0);
                let pos = base + count * stride + 4;
                if pos + 4 > buf.len() {
                    rep.bad(&format!("{name} : séparateur hors fichier (0x{pos:X})"));
                } else {
                    let got = u32_le(buf, pos).unwrap_or(0);
                    if got == want {
                        rep.good(&format!("{name} : séparateur 0x{want:08X} @0x{pos:X}"));
                    } else {
                        rep.bad(&format!(
                            "{name} : séparateur @0x{pos:X} = 0x{got:08X}, attendu 0x{want:08X}"
                        ));
                    }
                }
            }
            other => rep.bad(&format!("{name} : contrôle inconnu « {other} »")),
        }
    }
}

fn check_file(path: &Path, spec: &Value, rep: &mut Report) {
    let fname = path.file_name().and_then(|s| s.to_str()).unwrap_or("");
    println!("\n{fname}");
    let buf = match std::fs::read(path) {
        Ok(b) => b,
        Err(e) => {
            rep.bad(&format!("lecture impossible : {e}"));
            return;
        }
    };
    let want_size = num_val(&spec["size"]).unwrap_or(0);
    rep.expect(buf.len(), want_size, "taille");
    if buf.len() < 0x20 {
        rep.bad(&format!(
            "fichier tronqué ({} o) — extraction incomplète ?",
            buf.len()
        ));
        return;
    }
    let want_data = num_val(&spec["data_size"]).unwrap_or(0);
    let want_nodes = num_val(&spec["nodes"]).unwrap_or(0);
    rep.expect(
        u32_le(&buf, 0x04).unwrap_or(0) as usize,
        want_data,
        "data_size @0x04",
    );
    rep.expect(
        u32_le(&buf, 0x00).unwrap_or(0) as usize,
        want_nodes,
        "nœuds @0x00",
    );

    let data_end = want_data + 0x30;
    if data_end > buf.len() {
        rep.bad(&format!(
            "data_size dépasse le fichier (0x{data_end:X} > 0x{:X})",
            buf.len()
        ));
    } else {
        rep.good(&format!(
            "fin des données 0x{data_end:X}, table des noms sur {} o",
            buf.len() - data_end
        ));
    }

    if let Some(trees) = spec.get("trees").and_then(Value::as_array) {
        for tree in trees {
            check_tree(&buf, tree, rep);
        }
    }
}

/// Default `data/tables.json` path relative to the current directory or crate root.
pub fn default_spec_path() -> PathBuf {
    let cwd = PathBuf::from("data/tables.json");
    if cwd.is_file() {
        return cwd;
    }
    let manifest = Path::new(env!("CARGO_MANIFEST_DIR"));
    if let Some(parent) = manifest.parent() {
        let candidate = parent.join("data").join("tables.json");
        if candidate.is_file() {
            return candidate;
        }
    }
    cwd
}

/// CLI handler for `ykw1 validate`.
pub fn run_cli(dir: &Path, spec_path: Option<&Path>, quiet: bool) -> i32 {
    let spec_file = spec_path
        .map(PathBuf::from)
        .unwrap_or_else(default_spec_path);
    if !spec_file.is_file() {
        eprintln!("spécification introuvable : {}", spec_file.display());
        return 2;
    }
    let text = match std::fs::read_to_string(&spec_file) {
        Ok(t) => t,
        Err(e) => {
            eprintln!("erreur : {e}");
            return 2;
        }
    };
    let spec: Value = match serde_json::from_str(&text) {
        Ok(v) => v,
        Err(e) => {
            eprintln!("erreur JSON : {e}");
            return 2;
        }
    };

    let mut rep = Report {
        quiet,
        ..Default::default()
    };

    let target = &spec["target"];
    println!(
        "Cible : {} ({}) — {} / {}",
        target["game"].as_str().unwrap_or(""),
        target["region"].as_str().unwrap_or(""),
        target["product_code"].as_str().unwrap_or(""),
        target["title_id"].as_str().unwrap_or("")
    );

    if let Some(files) = spec.get("files").and_then(Value::as_array) {
        for file_spec in files {
            match find_file(dir, file_spec) {
                None => {
                    let p = file_spec["path"].as_str().unwrap_or("");
                    println!("\n{p}");
                    let mut tried = vec![p.to_string()];
                    if let Some(aliases) = file_spec.get("aliases").and_then(Value::as_array) {
                        for a in aliases.iter().filter_map(Value::as_str) {
                            if !tried.iter().any(|x| x == a) {
                                tried.push(a.to_string());
                            }
                        }
                    }
                    rep.skipped(&format!(
                        "absent de {} — essayé : {}",
                        dir.display(),
                        tried.join(", ")
                    ));
                }
                Some(path) => check_file(&path, file_spec, &mut rep),
            }
        }
    }

    println!("\n{}", "-".repeat(60));
    println!("{} ok · {} ko · {} skip", rep.ok, rep.ko, rep.skip);
    if rep.ko > 0 {
        println!("ÉCHEC : un invariant ne tient pas. Voir docs/02-cfgbin.md.");
        return 1;
    }
    if rep.skip > 0 && rep.ok == 0 {
        println!("Rien à vérifier : indiquer le dossier des fichiers extraits avec --dir.");
        return 0;
    }
    println!("Tous les invariants tiennent.");
    0
}
