use std::path::PathBuf;
use std::process::ExitCode;

use clap::{Parser, Subcommand, ValueEnum};

#[derive(Parser)]
#[command(
    name = "ykw1",
    version,
    about = "Pure-Rust CLI mirror of ykw1-re-data-map tools (Yo-kai Watch 1, Nintendo 3DS)"
)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(ValueEnum, Clone, Copy)]
enum SaveAction {
    Decrypt,
    Encrypt,
}

#[derive(Subcommand)]
enum Commands {
    /// Decompress the ExeFS `.code` section from an unencrypted `.3ds` ROM
    Lzss {
        /// Unencrypted `.3ds` dump
        rom: PathBuf,
        /// Optional output file path
        #[arg(short, long)]
        output: Option<PathBuf>,
    },
    /// Inspect a `.cfg.bin` (Level-5 T2b) file
    Cfgbin {
        /// Path to a `.cfg.bin` file
        file: PathBuf,
    },
    /// Decrypt or re-encrypt a Yo-kai Watch 1 save file (`game1.yw`, `head.yw`)
    Save {
        #[arg(value_enum)]
        action: SaveAction,
        source: PathBuf,
        destination: PathBuf,
        /// Seed for encryption (decimal or 0x hex; defaults to trailing u32 in source)
        #[arg(long)]
        seed: Option<String>,
    },
    /// Walk the TLV section tree of a decrypted save file
    Sections {
        /// Path to decrypted save file
        save: PathBuf,
    },
    /// Decompress and disassemble an `.xq` (`XQ32`/`XSEQ`) script
    Xq {
        /// Extracted `.xq` file
        script: PathBuf,
        /// Optional common script for resolving function hashes
        #[arg(long)]
        common: Option<PathBuf>,
    },
    /// List or extract files from an ARC0 archive (`yw1_a.fa`)
    Arc0 {
        #[arg(long)]
        archive: PathBuf,
        #[arg(long)]
        index: Option<PathBuf>,
        #[arg(long)]
        name: Option<String>,
        #[arg(long, default_value = "extrait")]
        out: PathBuf,
        #[arg(long)]
        list: bool,
        #[arg(long)]
        grep: Option<String>,
    },
    /// Inspect Bingo-kai prize lists in `capsule_config.cfg.bin`
    Capsule { file: PathBuf },
    /// List inventory items in an encrypted `game1.yw` save
    Items { save: PathBuf },
    /// Activate Medallium entries in-place in an encrypted `game1.yw` save
    Medallium {
        save: PathBuf,
        #[arg(required = true)]
        medals: Vec<String>,
    },
    /// Display the 9 `CHARA_FRIEND_RATE_INFO` classes from `chara_param_0.01.cfg.bin`
    FriendRate { file: PathBuf },
    /// Predict upcoming Bingo-kai (Crank-a-kai) draws from save or manual RNG state
    CrankPredict {
        #[arg(long)]
        capsule: PathBuf,
        #[arg(long, group = "source")]
        save: Option<PathBuf>,
        #[arg(long, group = "source")]
        state: Option<String>,
        #[arg(long)]
        coin: Option<usize>,
        #[arg(long)]
        all: bool,
        #[arg(long, default_value_t = 10)]
        count: usize,
        #[arg(long)]
        find: Option<String>,
        #[arg(long = "max-search", default_value_t = 200)]
        max_search: usize,
        #[arg(long = "names-dir")]
        names_dir: Vec<PathBuf>,
    },
    /// Validate extracted `.cfg.bin` files against `data/tables.json`
    Validate {
        #[arg(long, default_value = ".")]
        dir: PathBuf,
        #[arg(long)]
        spec: Option<PathBuf>,
        #[arg(long)]
        quiet: bool,
    },
    /// Read Azahar FCRAM via GDB stub (with optional native `--rsp` TCP client)
    LiveSession {
        #[arg(long)]
        rom: PathBuf,
        #[arg(long = "read")]
        reads: Vec<String>,
        #[arg(long, default_value_t = 8)]
        words: usize,
        #[arg(long, default_value_t = ykw1::live_session::DEFAULT_PORT)]
        port: u16,
        #[arg(long, default_value = "arm-none-eabi-gdb")]
        gdb: String,
        #[arg(long = "print-only")]
        print_only: bool,
        /// Use native Rust TCP GDB Remote Serial Protocol instead of spawning gdb
        #[arg(long)]
        rsp: bool,
    },
}

fn main() -> ExitCode {
    let cli = Cli::parse();
    let code = match cli.command {
        Commands::Lzss { rom, output } => ykw1::lzss::run_cli(&rom, output.as_deref()),
        Commands::Cfgbin { file } => ykw1::cfgbin::run_cli(&file),
        Commands::Save {
            action,
            source,
            destination,
            seed,
        } => {
            let parsed_seed = match seed {
                Some(s) => match ykw1::yw_save::parse_u32_auto(&s) {
                    Ok(v) => Some(v),
                    Err(e) => {
                        eprintln!("erreur : {e}");
                        return ExitCode::from(2);
                    }
                },
                None => None,
            };
            let act = match action {
                SaveAction::Decrypt => "decrypt",
                SaveAction::Encrypt => "encrypt",
            };
            ykw1::yw_save::run_cli(act, &source, &destination, parsed_seed)
        }
        Commands::Sections { save } => ykw1::yw_sections::run_cli(&save),
        Commands::Xq { script, common } => ykw1::xq::run_cli(&script, common.as_deref()),
        Commands::Arc0 {
            archive,
            index,
            name,
            out,
            list,
            grep,
        } => ykw1::arc0::run_cli(
            &archive,
            index.as_deref(),
            name.as_deref(),
            &out,
            list,
            grep.as_deref(),
        ),
        Commands::Capsule { file } => ykw1::capsule::run_cli(&file),
        Commands::Items { save } => ykw1::items::run_cli(&save),
        Commands::Medallium { save, medals } => {
            let mut parsed = Vec::with_capacity(medals.len());
            for m in &medals {
                match ykw1::yw_save::parse_u32_auto(m) {
                    Ok(v) => parsed.push(v as usize),
                    Err(e) => {
                        eprintln!("erreur : {e}");
                        return ExitCode::from(2);
                    }
                }
            }
            ykw1::medallium::run_cli(&save, &parsed)
        }
        Commands::FriendRate { file } => ykw1::friend_rate::run_cli(&file),
        Commands::CrankPredict {
            capsule,
            save,
            state,
            coin,
            all,
            count,
            find,
            max_search,
            names_dir,
        } => ykw1::crank_predict::run_cli(
            &capsule,
            save.as_deref(),
            state.as_deref(),
            coin,
            all,
            count,
            find.as_deref(),
            max_search,
            &names_dir,
        ),
        Commands::Validate { dir, spec, quiet } => {
            ykw1::validate::run_cli(&dir, spec.as_deref(), quiet)
        }
        Commands::LiveSession {
            rom,
            reads,
            words,
            port,
            gdb,
            print_only,
            rsp,
        } => ykw1::live_session::run_cli(&rom, &reads, words, port, &gdb, print_only, rsp),
    };
    ExitCode::from(code as u8)
}
