# 19 — Catalogue complet des Yo-kai et Boss (`chara_param_0.02`)

**Statut : ✅** — extrait directement de `chara_param_0.02.cfg.bin` (`0x202F2390` dans `yw1_a.fa`, `398 × 224` o `@0x001C`), croisé avec `chara_base_0.04j.cfg.bin` (`CHARA_BASE_YOKAI_INFO` / `CHARA_BASE_INFO`), `legend_config.cfg.bin` et `chara_text_fr.cfg.bin` (`0x2152E304`).

## Répartition des `398` entrées (`397` Yo-kai/Boss + `1` entrée spéciale `#260 Nathan`)

| Catégorie | Nombre | Critère dans les tables |
|---|---:|---|
| **Légendaires** | **5** | `Tribe > 0` et `IsLegend == 1` (`legend_config.cfg.bin`) |
| **Yo-kai Rares** | **59** | `Tribe > 0` et `IsRare == 1` (`CHARA_BASE_YOKAI_INFO.col[12]`) |
| **Yo-kai Normaux** | **213** | `Tribe > 0`, `IsRare == 0`, `IsLegend == 0` |
| **Boss & parties/variantes** | **121** | `Tribe == 0` (inclut `#260 Nathan`, non-Yo-kai) |
| **Total** | **398** | `0x001C .. 0x15C5C` dans `chara_param_0.02.cfg.bin` |

## Légendaires (5)

| # | Nom (FR) | Méd. | Tribu | Rang | Offset `chara_param` | Offset `yw1_a.fa` | `ParamHash` | `BaseHash` | Stats base (PV/FOR/ESP/DÉF/VIT) |
|---:|---|---:|---|---|---|---|---|---|---|
| 218 | Shogunyan | 214 | Vaillant | S | `0x0BEDC` | `0x202FE26C` | `0xBA205F4E` | `0x9393B2EB` | `31/39/27/23/50` |
| 219 | Komashura | 215 | Mystérieux | S | `0x0BFBC` | `0x202FE34C` | `0x2444CAED` | `0x0DF72748` | `37/25/50/27/39` |
| 220 | Cabotin | 216 | Sinistre | S | `0x0C09C` | `0x202FE42C` | `0xA33B6E0F` | `0x8A8883AA` | `43/20/40/26/47` |
| 221 | Camaïeul | 217 | Bienveillant | S | `0x0C17C` | `0x202FE50C` | `0x3D5FFBAC` | `0x14EC1609` | `32/29/41/31/45` |
| 222 | Gorgouille | 218 | Costaud | S | `0x0C25C` | `0x202FE5EC` | `0x88163DCC` | `0xA1A5D069` | `45/50/18/35/40` |

## Yo-kai Rares (59)

| # | Nom (FR) | Méd. | Tribu | Rang | Offset `chara_param` | Offset `yw1_a.fa` | `ParamHash` | `BaseHash` | Stats base (PV/FOR/ESP/DÉF/VIT) |
|---:|---|---:|---|---|---|---|---|---|---|
| 2 | Alfoncéo | 3 | Vaillant | B | `0x001DC` | `0x202F256C` | `0xDD42CB38` | `0xF4F1269D` | `43/36/24/18/30` |
| 5 | Bastata | 34 | Mystérieux | C | `0x0047C` | `0x202F280C` | `0xA3F3B785` | `0x8A405A20` | `34/23/36/22/29` |
| 10 | Samoumouraï | 6 | Vaillant | B | `0x008DC` | `0x202F2C6C` | `0xEF74A9BA` | `0xC6C7441F` | `38/31/24/29/30` |
| 14 | Orox | 18 | Vaillant | S | `0x00C5C` | `0x202F2FEC` | `0xA0353F7D` | `0x8986D2D8` | `33/44/25/27/42` |
| 17 | Âmiral | 11 | Vaillant | S | `0x00EFC` | `0x202F328C` | `0x274A9B9F` | `0x0EF9763A` | `36/38/27/32/38` |
| 20 | Siro | 14 | Vaillant | A | `0x0119C` | `0x202F352C` | `0x0C67C85C` | `0x25D425F9` | `31/35/31/29/38` |
| 23 | Scarnage | 25 | Vaillant | S | `0x0143C` | `0x202F37CC` | `0x157CF91D` | `0x3CCF14B8` | `43/40/25/31/35` |
| 27 | Fouétar | 27 | Vaillant | S | `0x017BC` | `0x202F3B4C` | `0xFCF8E405` | `0xD54B09A0` | `37/41/24/33/39` |
| 37 | Kapunki | 22 | Vaillant | A | `0x0207C` | `0x202F440C` | `0x6EA4A376` | `0x47174ED3` | `34/33/23/25/37` |
| 43 | Mémétal | 39 | Mystérieux | C | `0x025BC` | `0x202F494C` | `0x3F93C0E9` | `0x16202D4C` | `30/22/32/25/33` |
| 48 | Dynamo | 45 | Mystérieux | S | `0x02A1C` | `0x202F4DAC` | `0x93C137C8` | `0xBA72DA6D` | `33/34/41/32/34` |
| 56 | Damona | 110 | Mignon | S | `0x0311C` | `0x202F54AC` | `0x8A3DBEA4` | `0xA38E5301` | `39/33/41/31/30` |
| 58 | Barakabo | 56 | Mystérieux | S | `0x032DC` | `0x202F566C` | `0x2EBE8B22` | `0x070D6687` | `34/26/47/30/37` |
| 66 | Squelèbelle | 86 | Mignon | B | `0x039DC` | `0x202F5D6C` | `0xECF07DD4` | `0xC5439071` | `35/29/26/32/32` |
| 69 | Granpart | 62 | Costaud | A | `0x03C7C` | `0x202F600C` | `0xA3B1EB13` | `0x8A0206B6` | `40/32/17/45/30` |
| 77 | Corniaque | 75 | Costaud | S | `0x0437C` | `0x202F670C` | `0x916031BC` | `0xB8D3DC19` | `43/40/17/40/34` |
| 81 | Castelius Max | 79 | Costaud | S | `0x046FC` | `0x202F6A8C` | `0xF811F472` | `0xD1A219D7` | `45/34/23/37/33` |
| 83 | Ressak | 83 | Costaud | S | `0x048BC` | `0x202F6C4C` | `0x2F7CE115` | `0x06CF0CB0` | `45/18/34/47/30` |
| 86 | Cigazouille | 89 | Mignon | B | `0x04B5C` | `0x202F6EEC` | `0xDF047561` | `0xF6B798C4` | `35/34/29/20/36` |
| 89 | Volatriste | 168 | Sinistre | A | `0x04DFC` | `0x202F718C` | `0x6A4DB301` | `0x43FE5EA4` | `38/32/32/28/34` |
| 93 | Robonyan | 80 | Costaud | A | `0x0517C` | `0x202F750C` | `0xED3217E3` | `0xC481FA46` | `39/32/24/35/34` |
| 94 | Oronyan | 81 | Costaud | S | `0x0525C` | `0x202F75EC` | `0x9A352775` | `0xB386CAD0` | `44/33/21/37/39` |
| 95 | Diamanyan | 223 | Mignon | A | `0x0533C` | `0x202F76CC` | `0x033C76CF` | `0x2A8F9B6A` | `35/33/30/31/34` |
| 96 | Saphinyan | 219 | Mignon | A | `0x0541C` | `0x202F77AC` | `0x743B4659` | `0x5D88ABFC` | `33/28/38/28/36` |
| 97 | Émeranyan | 220 | Mignon | A | `0x054FC` | `0x202F788C` | `0xE4845BC8` | `0xCD37B66D` | `31/30/34/30/38` |
| 98 | Rubinyan | 221 | Mignon | A | `0x055DC` | `0x202F796C` | `0x93836B5E` | `0xBA3086FB` | `38/39/27/27/32` |
| 99 | Topanyan | 222 | Mignon | A | `0x056BC` | `0x202F7A4C` | `0xA51E453D` | `0x8CADA898` | `41/31/28/35/28` |
| 102 | Kappaloha | 98 | Mignon | A | `0x0595C` | `0x202F7CEC` | `0x3C171487` | `0x15A4F922` | `39/34/34/25/32` |
| 111 | Cho-cho | 92 | Mignon | S | `0x0613C` | `0x202F84CC` | `0x173A4744` | `0x3E89AAE1` | `36/35/38/30/35` |
| 117 | Tengurou | 54 | Mystérieux | S | `0x0667C` | `0x202F8A0C` | `0x2A33F790` | `0x03801A35` | `34/30/33/26/19` |
| 120 | Grainpère | 118 | Bienveillant | B | `0x0691C` | `0x202F8CAC` | `0x442FF647` | `0x6D9C1BE2` | `34/28/37/26/29` |
| 123 | Cerbébert | 171 | Sinistre | A | `0x06BBC` | `0x202F8F4C` | `0xF1663027` | `0xD8D5DD82` | `35/38/28/30/33` |
| 130 | Vitapillon | 124 | Bienveillant | S | `0x071DC` | `0x202F956C` | `0xA73C97A1` | `0x8E8F7A04` | `39/27/42/27/39` |
| 136 | Satandre | 107 | Mignon | A | `0x0771C` | `0x202F9AAC` | `0x0B6E6080` | `0x22DD8D25` | `35/28/34/29/38` |
| 139 | Potaumorose | 127 | Bienveillant | A | `0x079BC` | `0x202F9D4C` | `0x127551C1` | `0x3BC6BC64` | `35/32/37/26/34` |
| 143 | Tata Câlin | 135 | Bienveillant | S | `0x07D3C` | `0x202FA0CC` | `0xFBF14CD9` | `0xD242A17C` | `39/31/38/27/39` |
| 145 | Omnitonton | 133 | Bienveillant | S | `0x07EFC` | `0x202FA28C` | `0x2BF19DA7` | `0x02427002` | `39/37/31/31/36` |
| 148 | Contracto | 140 | Sombre | B | `0x0819C` | `0x202FA52C` | `0xDB8909D3` | `0xF23AE476` | `35/36/23/27/33` |
| 151 | Grattoptère | 143 | Sombre | A | `0x0843C` | `0x202FA7CC` | `0xF0A45A10` | `0xD917B7B5` | `37/34/27/29/37` |
| 158 | Frérosse | 72 | Costaud | A | `0x08A5C` | `0x202FADEC` | `0x93A55B0D` | `0xBA16B6A8` | `38/40/20/30/33` |
| 162 | Hennimi | 156 | Sombre | A | `0x08DDC` | `0x202FB16C` | `0x64B00B60` | `0x4D03E6C5` | `36/31/28/33/36` |
| 165 | Éterna | 186 | Sinistre | S | `0x0907C` | `0x202FB40C` | `0x942F2739` | `0xBD9CCA9C` | `43/26/40/27/38` |
| 171 | Morféa | 188 | Sinistre | S | `0x095BC` | `0x202FB94C` | `0x30AC12BF` | `0x191FFF1A` | `39/28/38/29/40` |
| 179 | Hémorhino | 176 | Sinistre | D | `0x09CBC` | `0x202FC04C` | `0x9CFEE59E` | `0xB54D083B` | `27/24/29/23/31` |
| 185 | Vampiloc | 149 | Sombre | A | `0x0A1FC` | `0x202FC58C` | `0x08EAB4EE` | `0x2159594B` | `30/31/32/40/31` |
| 195 | Dente | 159 | Sombre | S | `0x0AABC` | `0x202FCE4C` | `0x5F72795F` | `0x76C194FA` | `44/35/33/23/39` |
| 197 | Maltesse | 161 | Sombre | S | `0x0AC7C` | `0x202FD00C` | `0x316E7888` | `0x18DD952D` | `40/29/39/34/32` |
| 200 | Pandanoko | 191 | Insaisissable | A | `0x0AF1C` | `0x202FD2AC` | `0x6D441BDD` | `0x44F7F678` | `35/28/31/31/41` |
| 203 | Dragô | 200 | Insaisissable | S | `0x0B1BC` | `0x202FD54C` | `0x745F2A9C` | `0x5DECC739` | `40/38/32/31/33` |
| 206 | Vexturgeon | 197 | Insaisissable | A | `0x0B45C` | `0x202FD7EC` | `0xA57A29F8` | `0x8CC9C45D` | `37/36/31/35/25` |
| 209 | Cocpille | 206 | Insaisissable | B | `0x0B6FC` | `0x202FDA8C` | `0x90218F63` | `0xB99262C6` | `33/24/28/43/26` |
| 212 | Bananar | 208 | Insaisissable | A | `0x0B99C` | `0x202FDD2C` | `0x6734DF0E` | `0x4E8732AB` | `39/41/21/32/31` |
| 217 | Octorgombre | 213 | Insaisissable | S | `0x0BDFC` | `0x202FE18C` | `0xF9B7F280` | `0xD0041F25` | `38/39/33/29/35` |
| 236 | Cocpille | 206 | Insaisissable | B | `0x0CE9C` | `0x202FF22C` | `0xA595FE94` | `0xB99262C6` | `33/24/28/43/26` |
| 238 | Fouétar | 27 | Vaillant | S | `0x0D05C` | `0x202FF3EC` | `0x99860887` | `0xD54B09A0` | `50/50/50/50/50` |
| 239 | Fouétar | 27 | Vaillant | S | `0x0D13C` | `0x202FF4CC` | `0x008F593D` | `0xD54B09A0` | `50/50/50/50/50` |
| 240 | Fouétar | 27 | Vaillant | S | `0x0D21C` | `0x202FF5AC` | `0x778869AB` | `0xD54B09A0` | `50/50/50/50/50` |
| 241 | Fouétar | 27 | Vaillant | S | `0x0D2FC` | `0x202FF68C` | `0xE9ECFC08` | `0xD54B09A0` | `50/50/50/50/50` |
| 242 | Grainpère | 118 | Bienveillant | B | `0x0D3DC` | `0x202FF76C` | `0x9942143C` | `0x6D9C1BE2` | `34/28/37/26/29` |

## Yo-kai Normaux (213)

| # | Nom (FR) | Méd. | Tribu | Rang | Offset `chara_param` | Offset `yw1_a.fa` | `ParamHash` | `BaseHash` | Stats base (PV/FOR/ESP/DÉF/VIT) |
|---:|---|---:|---|---|---|---|---|---|---|
| 0 | Woko | 1 | Vaillant | E | `0x0001C` | `0x202F23AC` | `0xAD283FB7` | `0x849BD212` | `29/27/19/17/26` |
| 1 | Pagno | 2 | Vaillant | C | `0x000FC` | `0x202F248C` | `0x34216E0D` | `0x1D9283A8` | `36/33/21/18/30` |
| 3 | Papa Ress | 32 | Mystérieux | E | `0x002BC` | `0x202F264C` | `0x334CAA14` | `0x1AFF47B1` | `26/18/27/20/25` |
| 4 | Ralbouc | 33 | Mystérieux | C | `0x0039C` | `0x202F272C` | `0x444B9A82` | `0x6DF87727` | `32/22/34/20/29` |
| 6 | Sumochi | 7 | Vaillant | D | `0x0055C` | `0x202F28EC` | `0x86056C74` | `0xAFB681D1` | `34/30/17/25/21` |
| 7 | Mochimacho | 8 | Vaillant | D | `0x0063C` | `0x202F29CC` | `0x1F0C3DCE` | `0x36BFD06B` | `37/32/13/28/17` |
| 8 | Toumou | 4 | Vaillant | E | `0x0071C` | `0x202F2AAC` | `0x9F1E5D35` | `0xB6ADB090` | `27/26/20/23/21` |
| 9 | Lamlam'mou | 5 | Vaillant | C | `0x007FC` | `0x202F2B8C` | `0x06170C8F` | `0x2FA4E12A` | `34/28/22/28/26` |
| 11 | Bonneto | 15 | Vaillant | C | `0x009BC` | `0x202F2D4C` | `0xD05FCBF2` | `0xF9EC2657` | `31/29/24/21/27` |
| 12 | Sabri | 16 | Vaillant | A | `0x00A9C` | `0x202F2E2C` | `0x49569A48` | `0x60E577ED` | `37/38/23/22/37` |
| 13 | Padelou | 17 | Vaillant | A | `0x00B7C` | `0x202F2F0C` | `0x3E51AADE` | `0x17E2477B` | `33/36/29/23/36` |
| 15 | Heaumer | 9 | Vaillant | D | `0x00D3C` | `0x202F30CC` | `0xC944FAB3` | `0xE0F71716` | `33/29/17/30/19` |
| 16 | Bushidos | 10 | Vaillant | A | `0x00E1C` | `0x202F31AC` | `0x504DAB09` | `0x79FE46AC` | `36/35/23/30/33` |
| 18 | Feulion | 12 | Vaillant | C | `0x00FDC` | `0x202F336C` | `0xE269A970` | `0xCBDA44D5` | `30/28/27/20/29` |
| 19 | Vibrilion | 13 | Vaillant | B | `0x010BC` | `0x202F344C` | `0x7B60F8CA` | `0x52D3156F` | `30/32/28/23/29` |
| 21 | Scatcheur | 23 | Vaillant | B | `0x0127C` | `0x202F360C` | `0xFB729831` | `0xD2C17594` | `33/30/23/29/32` |
| 22 | Scarmouche | 24 | Vaillant | S | `0x0135C` | `0x202F36EC` | `0x627BC98B` | `0x4BC8242E` | `39/39/24/28/32` |
| 24 | Benkei | 19 | Vaillant | B | `0x0151C` | `0x202F38AC` | `0x7CEA84FE` | `0x5559695B` | `35/39/18/26/30` |
| 25 | B3-NK1 | 20 | Vaillant | B | `0x015FC` | `0x202F398C` | `0xE5E3D544` | `0xCC5038E1` | `33/36/22/23/34` |
| 26 | Zerberker | 26 | Vaillant | S | `0x016DC` | `0x202F3A6C` | `0x65F1B5BF` | `0x4C42581A` | `36/38/21/31/40` |
| 28 | Morvobec | 28 | Mystérieux | E | `0x0189C` | `0x202F3C2C` | `0xB5F164C1` | `0x9C428964` | `24/18/26/24/27` |
| 29 | Matchou | 29 | Mystérieux | D | `0x0197C` | `0x202F3D0C` | `0x2CF8357B` | `0x054BD8DE` | `25/19/27/24/27` |
| 30 | Espi | 51 | Mystérieux | B | `0x01A5C` | `0x202F3DEC` | `0x2B95F162` | `0x02261CC7` | `31/25/32/24/32` |
| 31 | Étassivilia | 52 | Mystérieux | B | `0x01B3C` | `0x202F3ECC` | `0x5C92C1F4` | `0x75212C51` | `30/22/36/21/33` |
| 32 | Chaipô | 30 | Mystérieux | E | `0x01C1C` | `0x202F3FAC` | `0xACEA5580` | `0x8559B825` | `23/15/28/16/37` |
| 33 | Gagalurin | 31 | Mystérieux | E | `0x01CFC` | `0x202F408C` | `0x35E3043A` | `0x1C50E99F` | `22/19/21/20/35` |
| 34 | Marra | 35 | Mystérieux | D | `0x01DDC` | `0x202F416C` | `0x87C70643` | `0xAE74EBE6` | `26/20/29/24/28` |
| 35 | Violette | 36 | Mystérieux | C | `0x01EBC` | `0x202F424C` | `0x1ECE57F9` | `0x377DBA5C` | `31/22/31/25/30` |
| 36 | Sushiyama | 21 | Vaillant | B | `0x01F9C` | `0x202F432C` | `0x19A393E0` | `0x30107E45` | `34/33/22/25/30` |
| 38 | Cupistol | 40 | Mystérieux | D | `0x0215C` | `0x202F44EC` | `0x9EDC3702` | `0xB76FDAA7` | `26/20/30/22/31` |
| 39 | Donjouant | 41 | Mystérieux | A | `0x0223C` | `0x202F45CC` | `0x07D566B8` | `0x2E668B1D` | `33/25/39/26/35` |
| 40 | Nonjuan | 42 | Mystérieux | A | `0x0231C` | `0x202F46AC` | `0xEEB6C38D` | `0xC7052E28` | `31/23/43/24/37` |
| 41 | Toutouïe | 37 | Mystérieux | D | `0x023FC` | `0x202F478C` | `0xD19DA1C5` | `0xF82E4C60` | `27/21/31/22/28` |
| 42 | Babalance | 38 | Mystérieux | B | `0x024DC` | `0x202F486C` | `0x4894F07F` | `0x61271DDA` | `30/22/39/24/34` |
| 44 | Baku | 103 | Mignon | D | `0x0269C` | `0x202F4A2C` | `0xC8869084` | `0xE1357D21` | `24/22/28/23/27` |
| 45 | Tapur | 104 | Mignon | C | `0x0277C` | `0x202F4B0C` | `0x518FC13E` | `0x783C2C9B` | `26/25/31/26/29` |
| 46 | Padrézo | 43 | Mystérieux | D | `0x0285C` | `0x202F4BEC` | `0xE3ABC347` | `0xCA182EE2` | `24/24/28/22/26` |
| 47 | Émettor | 44 | Mystérieux | A | `0x0293C` | `0x202F4CCC` | `0x7AA292FD` | `0x53117F58` | `30/29/36/29/28` |
| 49 | Télémir | 46 | Mystérieux | C | `0x02AFC` | `0x202F4E8C` | `0xFAB0F206` | `0xD3031FA3` | `30/20/34/30/25` |
| 50 | Nuiroir | 47 | Mystérieux | A | `0x02BDC` | `0x202F4F6C` | `0x63B9A3BC` | `0x4A0A4E19` | `31/23/38/38/24` |
| 51 | Hiblusion | 48 | Mystérieux | C | `0x02CBC` | `0x202F504C` | `0x7D28EEC9` | `0x549B036C` | `27/19/36/23/29` |
| 52 | Hibrouille | 49 | Mystérieux | C | `0x02D9C` | `0x202F512C` | `0xE421BF73` | `0xCD9252D6` | `24/17/41/20/32` |
| 53 | Hibourling | 50 | Mystérieux | B | `0x02E7C` | `0x202F520C` | `0x93268FE5` | `0xBA956240` | `29/21/38/26/34` |
| 54 | Angélik | 108 | Mignon | B | `0x02F5C` | `0x202F52EC` | `0x6433DF88` | `0x4D80322D` | `32/22/37/25/33` |
| 55 | Blizzaria | 109 | Mignon | S | `0x0303C` | `0x202F53CC` | `0xFD3A8E32` | `0xD4896397` | `36/27/43/29/34` |
| 57 | Kyubi | 55 | Mystérieux | S | `0x031FC` | `0x202F558C` | `0xB7B7DA98` | `0x9E04373D` | `32/24/44/31/38` |
| 59 | Darabajoie | 57 | Costaud | E | `0x033BC` | `0x202F574C` | `0xAEACEBD9` | `0x871F067C` | `30/26/18/26/17` |
| 60 | Darumastar | 58 | Costaud | B | `0x0349C` | `0x202F582C` | `0x37A5BA63` | `0x1E1657C6` | `41/30/20/35/23` |
| 61 | Goruma | 59 | Costaud | B | `0x0357C` | `0x202F590C` | `0xDEC61F56` | `0xF775F2F3` | `41/37/19/33/19` |
| 62 | Malmidal | 162 | Sinistre | E | `0x0365C` | `0x202F59EC` | `0x8581B81A` | `0xAC3255BF` | `28/23/17/25/26` |
| 63 | Écchinose | 163 | Sinistre | D | `0x0373C` | `0x202F5ACC` | `0x1C88E9A0` | `0x353B0405` | `30/25/16/26/25` |
| 64 | Squarlett | 84 | Mignon | E | `0x0381C` | `0x202F5BAC` | `0x9C9A895B` | `0xB52964FE` | `26/24/16/25/26` |
| 65 | Margoth | 85 | Mignon | C | `0x038FC` | `0x202F5C8C` | `0x0593D8E1` | `0x2C203544` | `32/27/23/29/28` |
| 67 | Nanpart | 60 | Costaud | E | `0x03ABC` | `0x202F5E4C` | `0xD3DB1F9C` | `0xFA68F239` | `27/24/18/28/20` |
| 68 | Passpa | 61 | Costaud | A | `0x03B9C` | `0x202F5F2C` | `0x4AD24E26` | `0x6361A383` | `38/29/21/44/27` |
| 70 | Boulapic | 66 | Costaud | D | `0x03D5C` | `0x202F60EC` | `0xCAC02EDD` | `0xE373C378` | `34/25/18/30/20` |
| 71 | Bouldacier | 67 | Costaud | D | `0x03E3C` | `0x202F61CC` | `0x53C97F67` | `0x7A7A92C2` | `31/28/15/28/20` |
| 72 | Hauber | 63 | Costaud | D | `0x03F1C` | `0x202F62AC` | `0xE1ED7D1E` | `0xC85E90BB` | `35/26/20/27/21` |
| 73 | Lama Laya | 68 | Costaud | C | `0x03FFC` | `0x202F638C` | `0xF8F64C5F` | `0xD145A1FA` | `36/28/21/29/25` |
| 74 | Etna Magma | 69 | Costaud | B | `0x040DC` | `0x202F646C` | `0x61FF1DE5` | `0x484CF040` | `39/32/20/30/28` |
| 75 | Coléroptère | 73 | Costaud | B | `0x041BC` | `0x202F654C` | `0x7F6E5090` | `0x56DDBD35` | `38/32/18/33/21` |
| 76 | Rhinolimit | 74 | Costaud | S | `0x0429C` | `0x202F662C` | `0xE667012A` | `0xCFD4EC8F` | `38/37/21/36/30` |
| 78 | Castelius III | 76 | Costaud | C | `0x0445C` | `0x202F67EC` | `0x887B00FD` | `0xA1C8ED58` | `33/26/21/30/24` |
| 79 | Castelius II | 77 | Costaud | B | `0x0453C` | `0x202F68CC` | `0x161F955E` | `0x3FAC78FB` | `35/27/19/32/27` |
| 80 | Castelius I | 78 | Costaud | A | `0x0461C` | `0x202F69AC` | `0x6118A5C8` | `0x48AB486D` | `39/27/20/36/30` |
| 82 | Misterre | 82 | Costaud | S | `0x047DC` | `0x202F6B6C` | `0xB675B0AF` | `0x9FC65D0A` | `44/31/22/48/27` |
| 84 | Cigalopin | 87 | Mignon | E | `0x0499C` | `0x202F6D2C` | `0xAF6E81EE` | `0x86DD6C4B` | `24/25/21/19/26` |
| 85 | Cigaillard | 88 | Mignon | C | `0x04A7C` | `0x202F6E0C` | `0x3667D054` | `0x1FD43DF1` | `32/33/27/21/31` |
| 87 | Flamente | 166 | Sinistre | E | `0x04C3C` | `0x202F6FCC` | `0x8443D22D` | `0xADF03F88` | `26/19/27/22/25` |
| 88 | Volibrius | 167 | Sinistre | C | `0x04D1C` | `0x202F70AC` | `0x1D4A8397` | `0x34F96E32` | `30/22/32/24/31` |
| 90 | Jibanyan | 93 | Mignon | D | `0x04EDC` | `0x202F726C` | `0x9D58E36C` | `0xB4EB0EC9` | `30/20/19/24/35` |
| 91 | Épinyan | 94 | Mignon | B | `0x04FBC` | `0x202F734C` | `0x0451B2D6` | `0x2DE25F73` | `33/24/20/27/38` |
| 92 | Bandinyan | 95 | Mignon | B | `0x0509C` | `0x202F742C` | `0x73568240` | `0x5AE56FE5` | `35/33/15/30/36` |
| 100 | Kappacap | 96 | Mignon | D | `0x0579C` | `0x202F7B2C` | `0xD21975AB` | `0xFBAA980E` | `28/22/29/22/28` |
| 101 | Appak | 97 | Mignon | A | `0x0587C` | `0x202F7C0C` | `0x4B102411` | `0x62A3C9B4` | `38/37/29/24/31` |
| 103 | Komasan | 99 | Mignon | D | `0x05A3C` | `0x202F7DCC` | `0xCB0244EA` | `0xE2B1A94F` | `25/22/30/23/27` |
| 104 | Komaous | 100 | Mignon | A | `0x05B1C` | `0x202F7EAC` | `0x520B1550` | `0x7BB8F8F5` | `35/26/39/23/36` |
| 105 | Komajiro | 101 | Mignon | D | `0x05BFC` | `0x202F7F8C` | `0x250C25C6` | `0x0CBFC863` | `25/26/27/24/25` |
| 106 | Komistigri | 102 | Mignon | A | `0x05CDC` | `0x202F806C` | `0xBB68B065` | `0x92DB5DC0` | `31/30/34/24/33` |
| 107 | Bababou | 201 | Insaisissable | C | `0x05DBC` | `0x202F814C` | `0xE02F1729` | `0xC99CFA8C` | `32/15/33/27/36` |
| 108 | Tourneboul | 202 | Insaisissable | B | `0x05E9C` | `0x202F822C` | `0x79264693` | `0x5095AB36` | `29/26/35/30/27` |
| 109 | Chihuaglagla | 90 | Mignon | E | `0x05F7C` | `0x202F830C` | `0xF9342668` | `0xD087CBCD` | `24/23/25/19/24` |
| 110 | Froahuahua | 91 | Mignon | S | `0x0605C` | `0x202F83EC` | `0x603D77D2` | `0x498E9A77` | `32/37/34/26/33` |
| 112 | Pachycoul | 64 | Costaud | C | `0x0621C` | `0x202F85AC` | `0x7EAC3AA7` | `0x571FD702` | `33/29/22/29/26` |
| 113 | Persévéfant | 65 | Costaud | C | `0x062FC` | `0x202F868C` | `0xE7A56B1D` | `0xCE1686B8` | `30/26/29/31/23` |
| 114 | Dédé | 130 | Bienveillant | A | `0x063DC` | `0x202F876C` | `0x67B70BE6` | `0x4E04E643` | `33/31/31/31/31` |
| 115 | Dédestin | 131 | Bienveillant | A | `0x064BC` | `0x202F884C` | `0xFEBE5A5C` | `0xD70DB7F9` | `36/28/28/32/33` |
| 116 | Tengu | 53 | Mystérieux | S | `0x0659C` | `0x202F892C` | `0xB33AA62A` | `0x9A894B8F` | `29/27/27/26/22` |
| 118 | Granpapéti | 116 | Bienveillant | E | `0x0675C` | `0x202F8AEC` | `0xAA21976B` | `0x83927ACE` | `25/22/26/20/24` |
| 119 | Puissanfon | 117 | Bienveillant | B | `0x0683C` | `0x202F8BCC` | `0x3328C6D1` | `0x1A9B2B74` | `32/35/30/26/26` |
| 121 | Corniot | 169 | Sinistre | E | `0x069FC` | `0x202F8D8C` | `0x810CC4A8` | `0xA8BF290D` | `24/25/23/20/25` |
| 122 | Bicorniot | 170 | Sinistre | B | `0x06ADC` | `0x202F8E6C` | `0x18059512` | `0x31B678B7` | `32/34/26/25/30` |
| 124 | Anghihihille | 192 | Insaisissable | D | `0x06C9C` | `0x202F902C` | `0x9817F5E9` | `0xB1A4184C` | `27/30/21/25/24` |
| 125 | Méroubadour | 193 | Insaisissable | C | `0x06D7C` | `0x202F910C` | `0x011EA453` | `0x28AD49F6` | `29/31/24/26/27` |
| 126 | Urnaconda | 194 | Insaisissable | C | `0x06E5C` | `0x202F91EC` | `0x761994C5` | `0x5FAA7960` | `30/34/21/28/24` |
| 127 | Papiltation | 121 | Bienveillant | D | `0x06F3C` | `0x202F92CC` | `0xD756632E` | `0xFEE58E8B` | `25/24/28/21/29` |
| 128 | Papiltension | 122 | Bienveillant | D | `0x0701C` | `0x202F93AC` | `0x4E5F3294` | `0x67ECDF31` | `26/20/30/22/26` |
| 129 | Hyprapillon | 123 | Bienveillant | A | `0x070FC` | `0x202F948C` | `0x39580202` | `0x10EBEFA7` | `35/25/39/25/35` |
| 131 | Noripop | 111 | Bienveillant | E | `0x072BC` | `0x202F964C` | `0xCE4D526F` | `0xE7FEBFCA` | `24/22/26/20/27` |
| 132 | Wakapoeira | 112 | Bienveillant | E | `0x0739C` | `0x202F972C` | `0x574403D5` | `0x7EF7EE70` | `26/20/24/24/25` |
| 133 | Salsalga | 113 | Bienveillant | D | `0x0747C` | `0x202F980C` | `0x20433343` | `0x09F0DEE6` | `28/19/28/23/31` |
| 134 | Pitou | 105 | Mignon | C | `0x0755C` | `0x202F98EC` | `0xE56001AC` | `0xCCD3EC09` | `26/22/31/24/29` |
| 135 | Choubidou | 106 | Mignon | B | `0x0763C` | `0x202F99CC` | `0x7C695016` | `0x55DABDB3` | `31/22/39/26/36` |
| 137 | Jojojoyeux | 125 | Bienveillant | C | `0x077FC` | `0x202F9B8C` | `0xFC7B30ED` | `0xD5C8DD48` | `27/23/29/25/28` |
| 138 | Paradoxa | 126 | Bienveillant | A | `0x078DC` | `0x202F9C6C` | `0x65726157` | `0x4CC18CF2` | `31/29/36/29/32` |
| 140 | Ratatam | 128 | Bienveillant | B | `0x07A9C` | `0x202F9E2C` | `0x7BE32C22` | `0x5250C187` | `28/27/30/26/31` |
| 141 | Supernoël | 129 | Bienveillant | B | `0x07B7C` | `0x202F9F0C` | `0xE2EA7D98` | `0xCB59903D` | `31/26/30/28/27` |
| 142 | Tata Aura | 134 | Bienveillant | S | `0x07C5C` | `0x202F9FEC` | `0x62F81D63` | `0x4B4BF0C6` | `36/29/36/28/38` |
| 144 | Tontonerre | 132 | Bienveillant | A | `0x07E1C` | `0x202FA1AC` | `0xB2F8CC1D` | `0x9B4B21B8` | `33/32/29/30/35` |
| 146 | Tortico | 138 | Sombre | E | `0x07FDC` | `0x202FA36C` | `0xABE3FD5C` | `0x825010F9` | `24/25/22/20/26` |
| 147 | Tendino | 139 | Sombre | C | `0x080BC` | `0x202FA44C` | `0x32EAACE6` | `0x1B594143` | `32/32/23/25/27` |
| 149 | Nihilistik | 141 | Sombre | E | `0x0827C` | `0x202FA60C` | `0x80CEAE9F` | `0xA97D433A` | `23/26/20/22/25` |
| 150 | Émousstik | 142 | Sombre | C | `0x0835C` | `0x202FA6EC` | `0x19C7FF25` | `0x30741280` | `31/29/22/24/33` |
| 152 | Égaroni | 136 | Sombre | E | `0x0851C` | `0x202FA8AC` | `0x99D59FDE` | `0xB066727B` | `26/26/18/25/24` |
| 153 | Onisoi | 137 | Sombre | D | `0x085FC` | `0x202FA98C` | `0x00DCCE64` | `0x296F23C1` | `28/29/19/27/26` |
| 154 | Chiperpiou | 164 | Sinistre | E | `0x086DC` | `0x202FAA6C` | `0xD6940919` | `0xFF27E4BC` | `25/18/26/28/22` |
| 155 | Pioubidou | 165 | Sinistre | D | `0x087BC` | `0x202FAB4C` | `0x4F9D58A3` | `0x662EB506` | `28/20/27/30/24` |
| 156 | Blablara | 177 | Sinistre | D | `0x0889C` | `0x202FAC2C` | `0xCF8F3858` | `0xE63CD5FD` | `29/23/29/21/27` |
| 157 | Umilie | 178 | Sinistre | C | `0x0897C` | `0x202FAD0C` | `0x568669E2` | `0x7F358447` | `31/34/20/25/29` |
| 159 | Loubarbare | 70 | Costaud | E | `0x08B3C` | `0x202FAECC` | `0xE4A26B9B` | `0xCD11863E` | `25/25/18/21/26` |
| 160 | Racaïd | 71 | Costaud | B | `0x08C1C` | `0x202FAFAC` | `0x7DAB3A21` | `0x5418D784` | `34/37/16/27/30` |
| 161 | Nimpégase | 155 | Sombre | A | `0x08CFC` | `0x202FB08C` | `0xFDB95ADA` | `0xD40AB77F` | `30/23/39/28/39` |
| 163 | Cenridion | 184 | Sinistre | B | `0x08EBC` | `0x202FB24C` | `0x7A214615` | `0x5392ABB0` | `32/25/35/24/33` |
| 164 | Jouvencia | 185 | Sinistre | S | `0x08F9C` | `0x202FB32C` | `0xE32817AF` | `0xCA9BFA0A` | `40/27/40/29/36` |
| 166 | Pégaz | 180 | Sinistre | C | `0x0915C` | `0x202FB4EC` | `0x633A7754` | `0x4A899AF1` | `26/27/26/23/30` |
| 167 | Méphito | 181 | Sinistre | A | `0x0923C` | `0x202FB5CC` | `0xFA3326EE` | `0xD380CB4B` | `32/33/30/28/36` |
| 168 | Misterbide | 182 | Sinistre | A | `0x0931C` | `0x202FB6AC` | `0xB0BE7244` | `0x990D9FE1` | `32/27/32/29/37` |
| 169 | Flopito | 183 | Sinistre | A | `0x093FC` | `0x202FB78C` | `0x29B723FE` | `0x0004CE5B` | `37/26/28/26/35` |
| 170 | Insomnelle | 187 | Sinistre | S | `0x094DC` | `0x202FB86C` | `0xA9A54305` | `0x8016AEA0` | `35/26/36/27/38` |
| 172 | Marcognito | 144 | Sombre | E | `0x0969C` | `0x202FBA2C` | `0x828810C6` | `0xAB3BFD63` | `24/24/23/18/28` |
| 173 | Ninjamévu | 145 | Sombre | B | `0x0977C` | `0x202FBB0C` | `0x1B81417C` | `0x3232ACD9` | `31/32/31/20/35` |
| 174 | Nihilo | 146 | Sombre | A | `0x0985C` | `0x202FBBEC` | `0x6C8671EA` | `0x45359C4F` | `33/35/34/20/37` |
| 175 | Humidon | 172 | Sinistre | E | `0x0993C` | `0x202FBCCC` | `0x9B932187` | `0xB220CC22` | `22/23/26/24/22` |
| 176 | Délujien | 173 | Sinistre | B | `0x09A1C` | `0x202FBDAC` | `0x029A703D` | `0x2B299D98` | `28/25/30/28/31` |
| 177 | Fryzeur | 174 | Sinistre | E | `0x09AFC` | `0x202FBE8C` | `0x759D40AB` | `0x5C2EAD0E` | `24/22/24/26/21` |
| 178 | Kongel | 175 | Sinistre | B | `0x09BDC` | `0x202FBF6C` | `0xEBF9D508` | `0xC24A38AD` | `30/20/31/34/27` |
| 180 | Lulugubre | 179 | Sinistre | D | `0x09D9C` | `0x202FC12C` | `0xD4D2B740` | `0xFD615AE5` | `30/22/26/28/23` |
| 181 | Amoiz | 114 | Bienveillant | E | `0x09E7C` | `0x202FC20C` | `0xCDC98601` | `0xE47A6BA4` | `26/25/23/20/26` |
| 182 | Pikor | 115 | Bienveillant | D | `0x09F5C` | `0x202FC2EC` | `0x54C0D7BB` | `0x7D733A1E` | `29/28/23/21/28` |
| 183 | Chauvekipeut | 147 | Sombre | D | `0x0A03C` | `0x202FC3CC` | `0xE6E4D5C2` | `0xCF573867` | `27/22/26/29/25` |
| 184 | Chauv'coucou | 148 | Sombre | A | `0x0A11C` | `0x202FC4AC` | `0x7FED8478` | `0x565E69DD` | `29/30/31/37/30` |
| 186 | Noproblemo | 120 | Bienveillant | C | `0x0A2DC` | `0x202FC66C` | `0x88F8D415` | `0xA14B39B0` | `29/25/27/27/29` |
| 187 | Nomoné | 119 | Bienveillant | D | `0x0A3BC` | `0x202FC74C` | `0xFFFFE483` | `0xD64C0926` | `27/22/29/24/27` |
| 188 | Bibliotengu | 154 | Sombre | B | `0x0A49C` | `0x202FC82C` | `0x0F60C8DA` | `0x26D3257F` | `30/23/34/25/32` |
| 189 | Tengubre | 153 | Sombre | C | `0x0A57C` | `0x202FC90C` | `0x7867F84C` | `0x51D415E9` | `28/21/32/23/30` |
| 190 | Suspicioni | 150 | Sombre | D | `0x0A65C` | `0x202FC9EC` | `0x617CC90D` | `0x48CF24A8` | `20/25/26/26/27` |
| 191 | Ragioni | 151 | Sombre | D | `0x0A73C` | `0x202FCACC` | `0xF87598B7` | `0xD1C67512` | `22/29/19/29/25` |
| 192 | Contrarioni | 152 | Sombre | B | `0x0A81C` | `0x202FCBAC` | `0x8F72A821` | `0xA6C14584` | `25/28/33/31/29` |
| 193 | Timidémon | 157 | Sombre | A | `0x0A8FC` | `0x202FCC8C` | `0xB17C1873` | `0x98CFF5D6` | `26/37/29/33/32` |
| 194 | Belzel | 158 | Sombre | S | `0x0A9DC` | `0x202FCD6C` | `0x287549C9` | `0x01C6A46C` | `28/33/31/35/35` |
| 196 | Vénaldo | 160 | Sombre | S | `0x0AB9C` | `0x202FCF2C` | `0xA8672932` | `0x81D4C497` | `37/27/41/32/35` |
| 198 | Noko | 189 | Insaisissable | E | `0x0AD5C` | `0x202FD0EC` | `0x834A7AF1` | `0xAAF99754` | `29/15/25/16/39` |
| 199 | Nénunoko | 190 | Insaisissable | A | `0x0AE3C` | `0x202FD1CC` | `0x1A432B4B` | `0x33F0C6EE` | `33/26/31/29/46` |
| 201 | Dracounet | 198 | Insaisissable | D | `0x0AFFC` | `0x202FD38C` | `0x9A514BB0` | `0xB3E2A615` | `30/22/28/23/26` |
| 202 | Sire Dragon | 199 | Insaisissable | S | `0x0B0DC` | `0x202FD46C` | `0x03581A0A` | `0x2AEBF7AF` | `35/30/32/29/36` |
| 204 | Murhaine | 195 | Insaisissable | D | `0x0B29C` | `0x202FD62C` | `0xD510DD77` | `0xFCA330D2` | `27/23/26/25/21` |
| 205 | Saumhonni | 196 | Insaisissable | B | `0x0B37C` | `0x202FD70C` | `0x4C198CCD` | `0x65AA6168` | `33/29/36/31/20` |
| 207 | Croquin | 203 | Insaisissable | C | `0x0B53C` | `0x202FD8CC` | `0xCC0BEC36` | `0xE5B80193` | `33/32/20/26/28` |
| 208 | Inisquale | 204 | Insaisissable | B | `0x0B61C` | `0x202FD9AC` | `0x5502BD8C` | `0x7CB15029` | `37/35/18/31/25` |
| 210 | Claquille | 205 | Insaisissable | C | `0x0B7DC` | `0x202FDB6C` | `0xE726BFF5` | `0xCE955250` | `30/22/25/34/23` |
| 211 | Jacquasseur | 207 | Insaisissable | C | `0x0B8BC` | `0x202FDC4C` | `0xFE3D8EB4` | `0xD78E6311` | `32/31/19/27/30` |
| 213 | Vipètesec | 209 | Insaisissable | B | `0x0BA7C` | `0x202FDE0C` | `0x79A5927B` | `0x50167FDE` | `35/28/24/27/35` |
| 214 | Vipairflay | 211 | Insaisissable | A | `0x0BB5C` | `0x202FDEEC` | `0xE0ACC3C1` | `0xC91F2E64` | `36/32/22/33/29` |
| 215 | Vipérâle | 210 | Insaisissable | B | `0x0BC3C` | `0x202FDFCC` | `0x97ABF357` | `0xBE181EF2` | `33/20/33/30/28` |
| 216 | Octorgone | 212 | Insaisissable | S | `0x0BD1C` | `0x202FE0AC` | `0x60BEA33A` | `0x490D4E9F` | `35/32/38/25/42` |
| 223 | Bushidos | 10 | Vaillant | A | `0x0C33C` | `0x202FE6CC` | `0x910D0C8D` | `0xB8BEE128` | `42/34/28/32/21` |
| 224 | Kapunki | 22 | Vaillant | A | `0x0C41C` | `0x202FE7AC` | `0x08045D37` | `0x21B7B092` | `37/35/27/27/26` |
| 225 | Passpa | 61 | Costaud | A | `0x0C4FC` | `0x202FE88C` | `0x7F036DA1` | `0x56B08004` | `41/32/24/37/25` |
| 226 | Frérosse | 72 | Costaud | A | `0x0C5DC` | `0x202FE96C` | `0xE167F802` | `0xC8D415A7` | `38/41/22/32/28` |
| 227 | Komaous | 100 | Mignon | A | `0x0C6BC` | `0x202FEA4C` | `0x9660C894` | `0xBFD32531` | `34/24/39/23/39` |
| 228 | Choubidou | 106 | Mignon | B | `0x0C79C` | `0x202FEB2C` | `0x0F69992E` | `0x26DA748B` | `31/22/39/26/36` |
| 229 | Flopito | 183 | Sinistre | A | `0x0C87C` | `0x202FEC0C` | `0x786EA9B8` | `0x51DD441D` | `37/26/28/26/35` |
| 230 | Cerbébert | 171 | Sinistre | A | `0x0C95C` | `0x202FECEC` | `0xE8D1B429` | `0xC162598C` | `35/38/28/30/33` |
| 231 | Paradoxa | 126 | Bienveillant | A | `0x0CA3C` | `0x202FEDCC` | `0x9FD684BF` | `0xB665691A` | `31/29/36/29/32` |
| 232 | Dédé | 130 | Bienveillant | A | `0x0CB1C` | `0x202FEEAC` | `0xA94BAADC` | `0x80F84779` | `35/32/24/33/30` |
| 233 | Timidémon | 157 | Sombre | A | `0x0CBFC` | `0x202FEF8C` | `0xDE4C9A4A` | `0xF7FF77EF` | `26/37/29/33/32` |
| 234 | Chauv'coucou | 148 | Sombre | A | `0x0CCDC` | `0x202FF06C` | `0x4745CBF0` | `0x6EF62655` | `33/32/34/23/35` |
| 235 | Vipairflay | 211 | Insaisissable | A | `0x0CDBC` | `0x202FF14C` | `0x3042FB66` | `0x19F116C3` | `36/32/22/33/29` |
| 237 | Castelius I | 78 | Costaud | A | `0x0CF7C` | `0x202FF30C` | `0xE460BDDE` | `0x48AB486D` | `41/29/22/36/24` |
| 243 | Flamente | 166 | Mignon | E | `0x0D4BC` | `0x202FF84C` | `0xE37EB56C` | `0xADF03F88` | `23/3/5/32/19` |
| 244 | Loubarbare | 70 | Costaud | E | `0x0D59C` | `0x202FF92C` | `0xC0A7F0B1` | `0xCD11863E` | `31/37/20/27/24` |
| 245 | Lulugubre | 179 | Sinistre | D | `0x0D67C` | `0x202FFA0C` | `0x3CF3D17F` | `0x64680B5F` | `90/11/22/16/30` |
| 246 | Tengubre | 153 | Sombre | C | `0x0D75C` | `0x202FFAEC` | `0xF9033C7E` | `0x51D415E9` | `60/30/40/25/31` |
| 247 | Nihilistik | 141 | Sombre | E | `0x0D83C` | `0x202FFBCC` | `0x35275671` | `0xA97D433A` | `32/26/21/22/24` |
| 248 | Sumochi | 7 | Vaillant | D | `0x0D91C` | `0x202FFCAC` | `0x65EAC7C2` | `0xAFB681D1` | `60/60/30/26/31` |
| 249 | Suspicioni | 150 | Sombre | D | `0x0D9FC` | `0x202FFD8C` | `0xC46315CE` | `0x48CF24A8` | `27/29/21/22/24` |
| 250 | Chiperpiou | 164 | Sinistre | E | `0x0DADC` | `0x202FFE6C` | `0xBA67A3D1` | `0xFF27E4BC` | `60/25/28/28/23` |
| 251 | Égaroni | 136 | Sombre | E | `0x0DBBC` | `0x202FFF4C` | `0x08477FC1` | `0xB066727B` | `28/30/19/24/24` |
| 252 | Baku | 103 | Mignon | D | `0x0DC9C` | `0x2030002C` | `0x1C96C877` | `0xE1357D21` | `60/30/35/25/30` |
| 253 | Woko | 1 | Vaillant | E | `0x0DD7C` | `0x2030010C` | `0x224ABD12` | `0x849BD212` | `32/28/19/15/26` |
| 254 | Octorgone | 212 | Insaisissable | S | `0x0DE5C` | `0x203001EC` | `0x0F3FC66B` | `0x490D4E9F` | `35/32/38/25/42` |
| 255 | Zerberker | 26 | Vaillant | S | `0x0DF3C` | `0x203002CC` | `0x2A05B051` | `0x4C42581A` | `36/38/21/31/40` |
| 256 | Insomnelle | 187 | Sinistre | S | `0x0E01C` | `0x203003AC` | `0x017DBE35` | `0x8016AEA0` | `35/26/36/27/38` |
| 261 | Bonneto | — | Vaillant | C | `0x0E47C` | `0x2030080C` | `0x19AE1A45` | `0xF9EC2657` | `102/1/1/24/29` |
| 262 | Squarlett | — | Costaud | E | `0x0E55C` | `0x203008EC` | `0x556B58EC` | `0xB52964FE` | `72/1/1/25/24` |
| 263 | Tontonerre | — | Bienveillant | A | `0x0E63C` | `0x203009CC` | `0x7B091DAA` | `0x9B4B21B8` | `120/1/1/32/34` |
| 264 | Feulion | — | Vaillant | C | `0x0E71C` | `0x20300AAC` | `0x2B9878C7` | `0xCBDA44D5` | `90/1/1/26/29` |
| 265 | Croquin | — | Insaisissable | C | `0x0E7FC` | `0x20300B8C` | `0x05FA3D81` | `0xE5B80193` | `102/1/1/28/25` |
| 266 | Loubarbare | — | Costaud | E | `0x0E8DC` | `0x20300C6C` | `0x2D53BA2C` | `0xCD11863E` | `72/1/1/25/21` |
| 267 | Kappacap | — | Mignon | D | `0x0E9BC` | `0x20300D4C` | `0xF6AE3A82` | `0xFBAA980E` | `27/22/28/23/25` |
| 268 | Jibanyan | — | Mignon | D | `0x0EA9C` | `0x20300E2C` | `0xB9EFAC45` | `0xB4EB0EC9` | `28/14/20/22/28` |
| 269 | Toutouïe | — | Mystérieux | D | `0x0EB7C` | `0x20300F0C` | `0xF52AEEEC` | `0xF82E4C60` | `27/20/31/20/25` |
| 270 | Noko | — | Insaisissable | E | `0x0EC5C` | `0x20300FEC` | `0xA7FD35D8` | `0xAAF99754` | `29/24/22/25/24` |
| 271 | Komasan | — | Mignon | D | `0x0ED3C` | `0x203010CC` | `0xEFB50BC3` | `0xE2B1A94F` | `26/23/11/21/26` |
| 272 | Sumochi | — | Vaillant | D | `0x0EE1C` | `0x203011AC` | `0xA2B2235D` | `0xAFB681D1` | `34/29/16/30/21` |
| 273 | Darabajoie | — | Costaud | E | `0x0EEFC` | `0x2030128C` | `0x8A1BA4F0` | `0x871F067C` | `31/24/18/25/25` |
| 274 | Lama Laya | — | Costaud | C | `0x0EFDC` | `0x2030136C` | `0xDC410376` | `0xD145A1FA` | `27/30/22/29/20` |
| 275 | Nihilistik | — | Sombre | E | `0x0F0BC` | `0x2030144C` | `0xA479E1B6` | `0xA97D433A` | `30/34/22/26/29` |
| 276 | Humidon | — | Sinistre | E | `0x0F19C` | `0x2030152C` | `0xBF246EAE` | `0xB220CC22` | `28/23/33/30/27` |
| 277 | Granpapéti | — | Bienveillant | E | `0x0F27C` | `0x2030160C` | `0x8E96D842` | `0x83927ACE` | `28/25/30/27/28` |
| 278 | Flamente | — | Sinistre | E | `0x0F35C` | `0x203016EC` | `0xA0F49D04` | `0xADF03F88` | `31/28/28/25/33` |
| 279 | Lulugubre | — | Sinistre | D | `0x0F43C` | `0x203017CC` | `0xF065F869` | `0xFD615AE5` | `63/39/29/36/25` |
| 280 | Chauvekipeut | — | Sombre | D | `0x0F51C` | `0x203018AC` | `0xC2539AEB` | `0xCF573867` | `43/26/34/26/32` |

## Boss et variantes de combat (121)

| # | Nom (FR) | Méd. | Tribu | Rang | Offset `chara_param` | Offset `yw1_a.fa` | `ParamHash` | `BaseHash` | Stats base (PV/FOR/ESP/DÉF/VIT) |
|---:|---|---:|---|---|---|---|---|---|---|
| 257 | Gargaros | 243 | Boss | E | `0x0E0FC` | `0x2030048C` | `0x6A208E30` | `0x43936395` | `6000/270/270/150/270` |
| 258 | Ogralos | 244 | Boss | E | `0x0E1DC` | `0x2030056C` | `0xF329DF8A` | `0xDA9A322F` | `8000/300/360/170/320` |
| 259 | Orqanos | 245 | Boss | E | `0x0E2BC` | `0x2030064C` | `0x842EEF1C` | `0xAD9D02B9` | `9900/450/430/190/340` |
| 260 | Nathan | — | Boss | — | `0x0E39C` | `0x2030072C` | `0x8B97B90D` | `0xA22454A8` | `999/999/999/999/999` |
| 281 | Triptyk | 224 | Boss | E | `0x0F5FC` | `0x2030198C` | `0xC757AB0B` | `0xEEE446AE` | `400/12/10/0/10` |
| 282 | Triptyk | — | Boss | E | `0x0F6DC` | `0x20301A6C` | `0x5E5EFAB1` | `0x77ED1714` | `43/12/10/14/10` |
| 283 | Triptyk | — | Boss | E | `0x0F7BC` | `0x20301B4C` | `0x2959CA27` | `0x00EA2782` | `43/12/10/14/10` |
| 284 | Triptyk | — | Boss | E | `0x0F89C` | `0x20301C2C` | `0xB73D5F84` | `0x9E8EB221` | `43/12/10/14/10` |
| 285 | Triptyk | — | Boss | E | `0x0F97C` | `0x20301D0C` | `0x59333EA8` | `0xEEE446AE` | `4300/149/10/10/65` |
| 286 | Triptyk | — | Boss | E | `0x0FA5C` | `0x20301DEC` | `0x2E340E3E` | `0x77ED1714` | `400/98/103/87/65` |
| 287 | Triptyk | — | Boss | E | `0x0FB3C` | `0x20301ECC` | `0xBE8B13AF` | `0x00EA2782` | `400/98/103/87/90` |
| 288 | Triptyk | — | Boss | E | `0x0FC1C` | `0x20301FAC` | `0xC98C2339` | `0x9E8EB221` | `400/98/103/87/115` |
| 289 | Hydreux | 235 | Boss | E | `0x0FCFC` | `0x2030208C` | `0xEC7AF8C8` | `0xC5C9156D` | `4400/15/10/10/120` |
| 290 | Hydreux | — | Boss | E | `0x0FDDC` | `0x2030216C` | `0x7573A972` | `0x5CC044D7` | `1200/145/160/103/80` |
| 291 | Hydreux | — | Boss | E | `0x0FEBC` | `0x2030224C` | `0x027499E4` | `0x2BC77441` | `1200/145/160/103/110` |
| 292 | Hydreux | — | Boss | E | `0x0FF9C` | `0x2030232C` | `0x9C100C47` | `0xB5A3E1E2` | `1200/145/160/103/140` |
| 293 | Crocho | 225 | Boss | E | `0x1007C` | `0x2030240C` | `0xF561C989` | `0xDCD2242C` | `900/37/32/20/33` |
| 294 | Crocho | — | Boss | E | `0x1015C` | `0x203024EC` | `0x25DDFF29` | `0xDCD2242C` | `900/43/32/5/33` |
| 295 | Porcinator | 236 | Boss | E | `0x1023C` | `0x203025CC` | `0x6B055C2A` | `0x42B6B18F` | `4700/226/300/197/128` |
| 296 | Porcinator | — | Boss | E | `0x1031C` | `0x203026AC` | `0x2092E9AC` | `0x42B6B18F` | `4700/256/300/53/128` |
| 297 | Carpitaine | 226 | Boss | E | `0x103FC` | `0x2030278C` | `0x72F9D546` | `0x5B4A38E3` | `1100/43/37/23/38` |
| 298 | Rascasstou | — | Boss | E | `0x104DC` | `0x2030286C` | `0xEBF084FC` | `0xC2436959` | `90/40/10/15/30` |
| 299 | Grondingue | — | Boss | E | `0x105BC` | `0x2030294C` | `0x9CF7B46A` | `0xB54459CF` | `90/40/30/15/30` |
| 300 | Meditathon | — | Boss | E | `0x1069C` | `0x20302A2C` | `0x029321C9` | `0x2B20CC6C` | `90/40/10/15/30` |
| 301 | Sniperche | — | Boss | E | `0x1077C` | `0x20302B0C` | `0x7594115F` | `0x5C27FCFA` | `90/40/30/15/30` |
| 302 | Styx VI | 237 | Boss | E | `0x1085C` | `0x20302BEC` | `0xEC9D40E5` | `0xC52EAD40` | `4500/215/230/121/150` |
| 303 | Chatouage | — | Boss | E | `0x1093C` | `0x20302CCC` | `0x9B9A7073` | `0xB2299DD6` | `400/200/200/112/135` |
| 304 | Ensandre | — | Boss | E | `0x10A1C` | `0x20302DAC` | `0x0B256DE2` | `0x22968047` | `400/200/200/112/135` |
| 305 | Pierranha | — | Boss | E | `0x10AFC` | `0x20302E8C` | `0x7C225D74` | `0x5591B0D1` | `400/200/200/112/135` |
| 306 | Soursilure | — | Boss | E | `0x10BDC` | `0x20302F6C` | `0x1CE5D491` | `0x35563934` | `400/200/200/112/135` |
| 307 | Ombraptor | 227 | Boss | E | `0x10CBC` | `0x2030304C` | `0x6BE2E407` | `0x425109A2` | `1800/75/45/25/40` |
| 308 | Ombraptor | — | Boss | E | `0x10D9C` | `0x2030312C` | `0xC502881A` | `0x425109A2` | `180/10/10/20/5` |
| 309 | Ombraptor | — | Boss | E | `0x10E7C` | `0x2030320C` | `0x5C0BD9A0` | `0x425109A2` | `180/10/10/20/5` |
| 310 | Nébulor | 238 | Boss | E | `0x10F5C` | `0x203032EC` | `0xF58671A4` | `0xDC359C01` | `4900/256/230/136/168` |
| 311 | Nébulor | — | Boss | E | `0x1103C` | `0x203033CC` | `0xC04D9E9F` | `0xDC359C01` | `1000/10/10/120/168` |
| 312 | Nébulor | — | Boss | E | `0x1111C` | `0x203034AC` | `0x5944CF25` | `0xDC359C01` | `1000/10/10/120/168` |
| 313 | Sabroclair | 228 | Boss | E | `0x111FC` | `0x2030358C` | `0xBBE23579` | `0x9251D8DC` | `1200/64/52/5/59` |
| 314 | Sabroclair | — | Boss | E | `0x112DC` | `0x2030366C` | `0x856AEE20` | `0x9251D8DC` | `650/5/5/40/5` |
| 315 | Sabroclair | — | Boss | E | `0x113BC` | `0x2030374C` | `0x1C63BF9A` | `0x9251D8DC` | `1100/5/5/30/5` |
| 316 | Sabroclair | — | Boss | E | `0x1149C` | `0x2030382C` | `0x6B648F0C` | `0x9251D8DC` | `750/5/5/30/5` |
| 317 | Sabroclair | — | Boss | E | `0x1157C` | `0x2030390C` | `0xF5001AAF` | `0x9251D8DC` | `10/54/42/5/59` |
| 318 | Sabroclair | — | Boss | E | `0x1165C` | `0x203039EC` | `0x82072A39` | `0x9251D8DC` | `10/74/62/5/59` |
| 319 | Sabroclair | — | Boss | E | `0x1173C` | `0x20303ACC` | `0x1B0E7B83` | `0x9251D8DC` | `10/69/57/5/59` |
| 320 | Sabroclair | — | Boss | E | `0x1181C` | `0x20303BAC` | `0x6C094B15` | `0x9251D8DC` | `10/59/47/5/59` |
| 321 | Hagacurée | 240 | Boss | E | `0x118FC` | `0x20303C8C` | `0x2586A0DA` | `0x0C354D7F` | `4000/265/200/5/185` |
| 322 | Hagacurée | — | Boss | E | `0x119DC` | `0x20303D6C` | `0x8025F8A5` | `0x0C354D7F` | `1400/5/5/140/185` |
| 323 | Hagacurée | — | Boss | E | `0x11ABC` | `0x20303E4C` | `0x192CA91F` | `0x0C354D7F` | `2400/5/5/123/185` |
| 324 | Hagacurée | — | Boss | E | `0x11B9C` | `0x20303F2C` | `0x6E2B9989` | `0x0C354D7F` | `1900/5/5/123/185` |
| 325 | Hagacurée | — | Boss | E | `0x11C7C` | `0x2030400C` | `0xF04F0C2A` | `0x0C354D7F` | `10/245/200/5/185` |
| 326 | Hagacurée | — | Boss | E | `0x11D5C` | `0x203040EC` | `0x87483CBC` | `0x0C354D7F` | `10/315/200/5/185` |
| 327 | Hagacurée | — | Boss | E | `0x11E3C` | `0x203041CC` | `0x1E416D06` | `0x0C354D7F` | `10/295/200/5/185` |
| 328 | Hagacurée | — | Boss | E | `0x11F1C` | `0x203042AC` | `0x69465D90` | `0x0C354D7F` | `10/275/200/5/185` |
| 329 | Inamygal | 229 | Boss | E | `0x11FFC` | `0x2030438C` | `0x3C9D919B` | `0x152E7C3E` | `2400/94/82/5/71` |
| 330 | Inamygal | — | Boss | E | `0x120DC` | `0x2030446C` | `0x38999FC0` | `0x152E7C3E` | `400/15/15/35/15` |
| 331 | Inamygal | — | Boss | E | `0x121BC` | `0x2030454C` | `0xA190CE7A` | `0x152E7C3E` | `400/15/15/35/15` |
| 332 | Inamygal | — | Boss | E | `0x1229C` | `0x2030462C` | `0xD697FEEC` | `0x152E7C3E` | `400/15/15/35/15` |
| 333 | Inamygal | — | Boss | E | `0x1237C` | `0x2030470C` | `0x48F36B4F` | `0x152E7C3E` | `400/15/15/35/15` |
| 334 | Dr Jobard | 230 | Boss | E | `0x1245C` | `0x203047EC` | `0x89D457FB` | `0xA067BA5E` | `3000/98/101/51/95` |
| 335 | Pr Létripe | 239 | Boss | E | `0x1253C` | `0x203048CC` | `0x17B0C258` | `0x3E032FFD` | `4500/206/210/134/224` |
| 336 | McKraken | 231 | Boss | E | `0x1261C` | `0x203049AC` | `0xDF8EF07D` | `0xF63D1DD8` | `3800/121/113/68/102` |
| 337 | McKraken | — | Boss | E | `0x126FC` | `0x20304A8C` | `0x0A087977` | `0xF63D1DD8` | `700/121/113/68/102` |
| 338 | McKraken | — | Boss | E | `0x127DC` | `0x20304B6C` | `0x930128CD` | `0xF63D1DD8` | `500/121/113/68/102` |
| 339 | ラスボス（変身前）イカ足1 | — | Boss | E | `0x128BC` | `0x20304C4C` | `0x4687A1C7` | `0x6F344C62` | `190/15/15/10/15` |
| 340 | ラスボス（変身前）イカ足2 | — | Boss | E | `0x1299C` | `0x20304D2C` | `0x31809151` | `0x18337CF4` | `190/15/15/10/15` |
| 341 | ラスボス（変身前）イカ足3 | — | Boss | E | `0x12A7C` | `0x20304E0C` | `0xAFE404F2` | `0x8657E957` | `190/15/15/10/15` |
| 342 | ラスボス（変身前）イカ足4 | — | Boss | E | `0x12B5C` | `0x20304EEC` | `0xD8E33464` | `0xF150D9C1` | `190/15/15/10/15` |
| 343 | ラスボス（変身前）イカ足5 | — | Boss | E | `0x12C3C` | `0x20304FCC` | `0x41EA65DE` | `0x6859887B` | `190/15/15/10/15` |
| 344 | McKraken | 232 | Boss | E | `0x12D1C` | `0x203050AC` | `0xC695C13C` | `0xEF262C99` | `3800/115/112/45/106` |
| 345 | McKraken | — | Boss | E | `0x12DFC` | `0x2030518C` | `0xB2B41E12` | `0xEF262C99` | `200/15/15/25/15` |
| 346 | McKraken | — | Boss | E | `0x12EDC` | `0x2030526C` | `0x2BBD4FA8` | `0xEF262C99` | `200/15/15/25/15` |
| 347 | McKraken | — | Boss | E | `0x12FBC` | `0x2030534C` | `0x5CBA7F3E` | `0xEF262C99` | `300/15/15/158/15` |
| 348 | McKraken | — | Boss | E | `0x1309C` | `0x2030542C` | `0xC2DEEA9D` | `0xEF262C99` | `3800/115/125/45/106` |
| 349 | McKraken | — | Boss | E | `0x1317C` | `0x2030550C` | `0xB5D9DA0B` | `0xEF262C99` | `300/15/15/10/15` |
| 350 | McKraken | — | Boss | E | `0x1325C` | `0x203055EC` | `0x2CD08BB1` | `0xEF262C99` | `3800/115/112/45/106` |
| 351 | McKraken | — | Boss | E | `0x1333C` | `0x203056CC` | `0x5BD7BB27` | `0xEF262C99` | `3800/115/125/45/106` |
| 352 | Rancornet | 241 | Boss | E | `0x1341C` | `0x203057AC` | `0x58F1549F` | `0x7142B93A` | `4600/210/190/75/186` |
| 353 | Rancornet | — | Boss | E | `0x134FC` | `0x2030588C` | `0xB7FB0897` | `0x7142B93A` | `250/15/15/35/15` |
| 354 | Rancornet | — | Boss | E | `0x135DC` | `0x2030596C` | `0x2EF2592D` | `0x7142B93A` | `250/15/15/35/15` |
| 355 | Rancornet | — | Boss | E | `0x136BC` | `0x20305A4C` | `0x59F569BB` | `0x7142B93A` | `350/15/15/198/15` |
| 356 | Rancornet | — | Boss | E | `0x1379C` | `0x20305B2C` | `0xC791FC18` | `0x7142B93A` | `4600/225/200/75/186` |
| 357 | Rancornet | — | Boss | E | `0x1387C` | `0x20305C0C` | `0xB096CC8E` | `0x7142B93A` | `350/15/15/10/15` |
| 358 | Rancornet | — | Boss | E | `0x1395C` | `0x20305CEC` | `0x299F9D34` | `0x7142B93A` | `4600/210/190/75/186` |
| 359 | Rancornet | — | Boss | E | `0x13A3C` | `0x20305DCC` | `0x5E98ADA2` | `0x7142B93A` | `4600/225/200/75/186` |
| 360 | Potofeu | 242 | Boss | E | `0x13B1C` | `0x20305EAC` | `0xEDB892FF` | `0xC40B7F5A` | `5000/195/195/141/145` |
| 361 | Potofeu | — | Boss | E | `0x13BFC` | `0x20305F8C` | `0xA001B1FC` | `0xC40B7F5A` | `350/1/1/40/1` |
| 362 | Potofeu | — | Boss | E | `0x13CDC` | `0x2030606C` | `0x3908E046` | `0xC40B7F5A` | `350/1/1/40/1` |
| 363 | Potofeu | — | Boss | E | `0x13DBC` | `0x2030614C` | `0x4E0FD0D0` | `0xC40B7F5A` | `350/1/1/40/1` |
| 364 | Potofeu | — | Boss | E | `0x13E9C` | `0x2030622C` | `0xD06B4573` | `0xC40B7F5A` | `5000/234/218/141/189` |
| 365 | Potofeu | — | Boss | E | `0x13F7C` | `0x2030630C` | `0xA76C75E5` | `0xC40B7F5A` | `5000/208/235/141/189` |
| 366 | Volteface | 233 | Boss | E | `0x1405C` | `0x203063EC` | `0xF4A3A3BE` | `0xDD104E1B` | `4500/105/112/112/121` |
| 367 | Volteface | — | Boss | E | `0x1413C` | `0x203064CC` | `0x18BDD699` | `0xDD104E1B` | `4500/1/80/30/5` |
| 368 | Volteface | — | Boss | E | `0x1421C` | `0x203065AC` | `0x81B48723` | `0xDD104E1B` | `4500/1/80/30/5` |
| 369 | Volteface | — | Boss | E | `0x142FC` | `0x2030668C` | `0xF6B3B7B5` | `0xDD104E1B` | `4500/1/80/30/5` |
| 370 | Volteface | — | Boss | E | `0x143DC` | `0x2030676C` | `0x68D72216` | `0xDD104E1B` | `4500/1/80/30/5` |
| 371 | Volteface | — | Boss | E | `0x144BC` | `0x2030684C` | `0x1FD01280` | `0xDD104E1B` | `4500/1/80/30/5` |
| 372 | Volteface | — | Boss | E | `0x1459C` | `0x2030692C` | `0x86D9433A` | `0xDD104E1B` | `4500/126/123/132/136` |
| 373 | Didgeai | 234 | Boss | E | `0x1467C` | `0x20306A0C` | `0x6AC7361D` | `0x4374DBB8` | `3500/124/147/121/128` |
| 374 | Grande boîte | — | Boss | E | `0x1475C` | `0x20306AEC` | `0x1DC0068B` | `0x3473EB2E` | `1500/106/108/98/103` |
| 375 | Tit'boîte | — | Boss | E | `0x1483C` | `0x20306BCC` | `0x8D7F1B1A` | `0xA4CCF6BF` | `1500/98/117/103/96` |
| 376 | Triptyk | — | Boss | E | `0x1491C` | `0x20306CAC` | `0x6147B122` | `0x77ED1714` | `300/22/44/99/88` |
| 377 | Triptyk | — | Boss | E | `0x149FC` | `0x20306D8C` | `0x164081B4` | `0x00EA2782` | `100/999/999/1/1` |
| 378 | Triptyk | — | Boss | E | `0x14ADC` | `0x20306E6C` | `0x8F49D00E` | `0x9E8EB221` | `200/1/1/999/33` |
| 379 | Triptyk | — | Boss | E | `0x14BBC` | `0x20306F4C` | `0xF84EE098` | `0xEEE446AE` | `400/20/20/0/10` |
| 380 | Triptyk | — | Boss | E | `0x14C9C` | `0x2030702C` | `0x662A753B` | `0x77ED1714` | `40/20/20/20/10` |
| 381 | Triptyk | — | Boss | E | `0x14D7C` | `0x2030710C` | `0x112D45AD` | `0x00EA2782` | `40/20/20/20/10` |
| 382 | Triptyk | — | Boss | E | `0x14E5C` | `0x203071EC` | `0x88241417` | `0x9E8EB221` | `40/20/20/20/10` |
| 383 | Triptyk | — | Boss | E | `0x14F3C` | `0x203072CC` | `0x785C8063` | `0x77ED1714` | `300/22/44/99/88` |
| 384 | Triptyk | — | Boss | E | `0x1501C` | `0x203073AC` | `0x0F5BB0F5` | `0x00EA2782` | `300/999/999/1/1` |
| 385 | Triptyk | — | Boss | E | `0x150FC` | `0x2030748C` | `0x9652E14F` | `0x9E8EB221` | `300/1/1/999/33` |
| 386 | Crocho | — | Boss | E | `0x151DC` | `0x2030756C` | `0xE155D1D9` | `0xDCD2242C` | `800/10/10/20/1` |
| 387 | Crocho | — | Boss | E | `0x152BC` | `0x2030764C` | `0x7F31447A` | `0xDCD2242C` | `800/10/10/20/1` |
| 388 | Carpitaine | — | Boss | E | `0x1539C` | `0x2030772C` | `0x5371D3A0` | `0x5B4A38E3` | `9999/15/15/15/15` |
| 389 | Sabroclair | — | Boss | E | `0x1547C` | `0x2030780C` | `0x052B7426` | `0x9251D8DC` | `400/1/15/15/15` |
| 390 | Sabroclair | — | Boss | E | `0x1555C` | `0x203078EC` | `0xB9926074` | `0x9251D8DC` | `200/1/15/15/15` |
| 391 | Sabroclair | — | Boss | E | `0x1563C` | `0x203079CC` | `0x209B31CE` | `0x9251D8DC` | `150/1/15/15/15` |
| 392 | Sabroclair | — | Boss | E | `0x1571C` | `0x20307AAC` | `0x579C0158` | `0x9251D8DC` | `100/1/15/15/15` |
| 393 | Sabroclair | — | Boss | E | `0x157FC` | `0x20307B8C` | `0xB2CC66DC` | `0x9251D8DC` | `50/1/15/15/15` |
| 394 | Sabroclair | — | Boss | E | `0x158DC` | `0x20307C6C` | `0x722C44B0` | `0x9251D8DC` | `400/1/15/15/15` |
| 395 | Sabroclair | — | Boss | E | `0x159BC` | `0x20307D4C` | `0xEB25150A` | `0x9251D8DC` | `400/50/15/15/15` |
| 396 | Sabroclair | — | Boss | E | `0x15A9C` | `0x20307E2C` | `0x9C22259C` | `0x9251D8DC` | `400/30/15/15/15` |
| 397 | Sabroclair | — | Boss | E | `0x15B7C` | `0x20307F0C` | `0x0246B03F` | `0x9251D8DC` | `400/10/15/15/15` |
