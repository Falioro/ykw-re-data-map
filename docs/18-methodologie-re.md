# 18 — Méthodologie de rétro-ingénierie (comment reproduire)

Cette page documente la **procédure complète** et les **outils** utilisés pour
construire et vérifier `ykw1-re-data-map` sur Yo-kai Watch 1 (3DS, EU). Elle
permet à n'importe qui de reproduire chaque mesure ou d'appliquer la même
démarche à un autre titre Level-5 3DS.

## Vue d'ensemble du pipeline

```mermaid
flowchart LR
    A["ROM .3ds déchiffrée"] --> B["tools/lzss.py -> code.bin"]
    A --> C["tools/arc0_extract.py -> yw1_a.fa"]
    B --> D["Statique : Ghidra / Rizin / REA"]
    C --> E["Tables .cfg.bin (tools/cfgbin.py)"]
    C --> F["Scripts .xq (tools/xq.py)"]
    A --> G["Dynamique : Azahar + GDB stub"]
    G --> H["FCRAM + watchpoints + saves .yw"]
    D & E & F & H --> I["data/tables.json + tools/validate.py + unittest"]
```

## 1. Préparation des artefacts locaux (hors dépôt)

Ne jamais placer de ROM ou de fichiers extraits dans le dépôt Git. Tout se fait
dans un dossier de travail externe (ex. `work/`) :

1. **Décompresser `.code` (ExeFS) :**
   ```powershell
   python tools/lzss.py "jeu.3ds" work/code.bin
   ```
   Produit le binaire ARM32 plat de `0x500000` octets (mappé à **`0x00100000`**
   en mémoire 3DS). Vérifiable à 0 octet près contre un dump FCRAM et via
   `YKW_ROM=jeu.3ds python -m unittest tests.test_lzss.TestRealRom.test_code`.
2. **Lister et extraire depuis `yw1_a.fa` (ARC0) :**
   ```powershell
   python tools/arc0_extract.py --archive work/yw1_a.fa --list
   python tools/arc0_extract.py --archive work/yw1_a.fa \
       --name data/res/character/chara_param_0.02.cfg.bin --out work/extracted
   ```

## 2. Analyse statique des données (`.cfg.bin` et `.xq`)

- **Tables `.cfg.bin` (format Level-5 T2b) :** `tools/cfgbin.py` décode l'en-tête
  (`parse_header`), parcourt les nœuds (`walk_nodes`) et vérifie le pied T2b.
  Règle d'or : **toujours valider `nombre × pas == taille de section`** avant
  d'interpréter une colonne. Les hashes de nœuds sont des **CRC32 IEEE** des
  noms présents dans la table de chaînes en fin de fichier (`data[h.data_end:]`).
- **Scripts `.xq` (`XQ32` / `XSEQ`) :** `tools/xq.py` décompresse les sections
  L5CC (LZ10/Huffman/RLE) et désassemble le bytecode :
  ```powershell
  python tools/xq.py work/ev50_0080.xq
  ```
  C'est la voie la plus rapide pour relier un événement en jeu (`ev*.xq`,
  `CombineMenu`, `qr_001e.xq`) aux commandes C++ (`cmd_NNNN`) dans `.code`.

## 3. Analyse statique du binaire ARM32 (`.code`)

Trois outils complémentaires couvrent 100 % des besoins, du survol rapide à la
décompilation complète :

### A. Rizin (désassemblage chirurgical et instantané)
Idéal pour lire 30 à 150 instructions autour d'une adresse connue ou inspecter
une table de saut sans lancer de JVM :
```powershell
rizin -q -a arm -b 32 -m 0x00100000 -c "pd 60 @ 0x0041CFC0" work/code.bin
```
Couplé à un script Python scannant les instructions ARM32 (`BL`, `LDR`, `STRB`
avec offset fixe, ou pools littéraux CRC32), Rizin permet de retrouver tous les
appelants d'une fonction ou tous les accès à un offset de structure (ex.
`[Rn, #0x132]` pour l'attitude en combat).

### B. Ghidra headless (décompilation C)
Pour les fonctions complexes à virgule flottante VFP ou à multiples branches
(formules de dégâts `FUN_00413248`, interpolation cubique `FUN_002a46d0`,
horloge/météo `FUN_003776b0`, `FUN_0034faf8`) :
- Importer `work/code.bin` en **ARMv6K / ARM:LE:32:v6** avec adresse de base
  **`0x00100000`**.
- Lancer des décompilations ciblées en ligne de commande via `analyzeHeadless`
  et un script `DecompileAt.java <addr1> <addr2> ...` (`-noanalysis` une fois
  le projet analysé une première fois).

### C. REA (Reverse Engineer Anything — MCP)
En workflow assisté par agent, le serveur MCP **REA** (`reverse-engineer-anything`)
unifie l'analyse statique et la corrélation binaire :
- `open_binary` / `binary_overview` pour charger l'image ;
- `search_strings` / `xrefs` / `find_xrefs_to_name` pour partir d'un nom de
  fichier `.cfg.bin` ou d'une constante ;
- `procedure_pseudo_code` / `procedure_assembly` / `get_call_graph` pour
  remonter la chaîne d'appels et vérifier les invariants.

## 4. Analyse dynamique sur émulateur (Azahar + GDB + saves)

Quand le code statique ne suffit pas à nommer un champ ou confirmer une formule :

1. **Lancer Azahar avec le stub GDB actif :**
   ```powershell
   azahar.exe -g 24689 "jeu.3ds"
   ```
   *(Penser à activer `Debugging → Enable GDB stub` ou `use_gdbstub=true` dans
   `qt-config.ini` ; une seule connexion GDB à la fois.)*
2. **Lire la FCRAM en sécurité** (filtrée sur les segments mappés de l'exheader) :
   ```powershell
   python tools/live_session.py --rom "jeu.3ds" --read 0x005C7A40 --words 16
   ```
3. **Remonter d'une donnée en RAM à la fonction `.code`** via `arm-none-eabi-gdb` :
   poser un `watch *0x08XXXXXX` (écriture) ou `rwatch` (lecture) sur une adresse
   localisée en FCRAM, déclencher l'action en jeu, et lire le `PC` / `LR` atteint.
4. **Diff de sauvegardes `.yw`** avant/après une action en jeu :
   ```powershell
   python tools/yw_save.py decrypt avant.yw avant.clear.yw
   python tools/yw_save.py decrypt apres.yw apres.clear.yw
   python tools/yw_sections.py avant.clear.yw
   ```
   C'est ainsi qu'ont été mesurés les bits du Médallium (`0x004DC`), les slots
   d'inventaire (`0x05F0`), l'horodatage quotidien (`0x0098`) et les sections
   `0x01..0x0F`.

## 5. Discipline de preuve et validation automatisée

Pour éviter que la documentation ne dérive ou ne propage des hypothèses non
vérifiées :
1. **Traçabilité :** chaque affirmation cite son offset fichier ou son adresse
   `.code`/RAM. Tout ce qui n'est pas prouvé porte **`[à confirmer]`** ; toute
   hypothèse réfutée est consignée dans [99-impasses.md](99-impasses.md) avec
   le test qui l'a réfutée.
2. **Invariants exécutables :** toute nouvelle table majeure est déclarée dans
   `data/tables.json` et vérifiée en lecture seule par :
   ```powershell
   python tools/validate.py --dir work/validate_dir
   ```
3. **Tests unitaires autonomes :** chaque outil de `tools/` est couvert dans
   `tests/` sur des images synthétiques en mémoire (et optionnellement sur vrais
   artefacts via `YKW_DATA`, `YKW_CODE`, `YKW_SAVE`, `YKW_ROM`) :
   ```powershell
   python -m unittest discover -s tests
   ```
