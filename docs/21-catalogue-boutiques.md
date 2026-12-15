# 21 — Catalogue complet des 30 boutiques (`shop_shp*.cfg.bin`)

**Statut : ✅** — extrait directement des `30` fichiers `data/res/shop/shop_shp*.cfg.bin` déclarés dans `def_shoplist.cfg.bin` (`0x214720A4` dans `yw1_a.fa`), croisés avec `item_config_0.05d.cfg.bin` et `item_text_fr.cfg.bin`.

Total : **`30` boutiques** (`3` `shpM*` spéciales, `25` `shpN*` standards, `2` `shpT*` échange/bazar) et **`241` lignes d'articles** `SHOP_CONFIG_INFO` (`52` o chacune). Les prix standards sont en centimes d'euro (`100` = `1,00 €`) ; pour `shpT001` (Jungle Hunter), la colonne prix représente les **points Jungle**.

## Sommaire des 30 boutiques

| Fichier | Offset `yw1_a.fa` | Taille | Articles | Aperçu |
|---|---|---:|---:|---|
| `shop_shpM001.cfg.bin` | `0x214722A8` | `272` o | **2** | Y-Cola, Thé de l'âme |
| `shop_shpM002.cfg.bin` | `0x214723BC` | `272` o | **2** | Y-Cola, Spiritizer Y |
| `shop_shpM003.cfg.bin` | `0x214724D0` | `272` o | **2** | Thé de l'âme, Spiritizer Y |
| `shop_shpN001.cfg.bin` | `0x214725E4` | `640` o | **7** | Riz à la prune, Riz dans feuille, Riz œufs saumon… |
| `shop_shpN002.cfg.bin` | `0x21472868` | `640` o | **7** | Riz à la prune, Riz dans feuille, Riz œufs saumon… |
| `shop_shpN003.cfg.bin` | `0x21472AEC` | `640` o | **7** | Riz à la prune, Riz dans feuille, Riz œufs saumon… |
| `shop_shpN004.cfg.bin` | `0x21472D70` | `640` o | **7** | Riz à la prune, Riz dans feuille, Riz œufs saumon… |
| `shop_shpN005.cfg.bin` | `0x21472FF4` | `720` o | **8** | Riz à la prune, Riz dans feuille, Riz œufs saumon… |
| `shop_shpN006.cfg.bin` | `0x214732C8` | `384` o | **4** | Patte d'ours, Baguette, Pain au curry… |
| `shop_shpN007.cfg.bin` | `0x2147344C` | `704` o | **9** | Maquereau séch., Sériole, Oursin cru… |
| `shop_shpN008.cfg.bin` | `0x21473710` | `512` o | **6** | Chewing-gum, Bonb. poisseux, Chips géante… |
| `shop_shpN009.cfg.bin` | `0x21473914` | `384` o | **4** | Lait, Café au lait, Lait aux fruits… |
| `shop_shpN010.cfg.bin` | `0x21473A98` | `416` o | **4** | Hamburger, Cheeseburger, Double burger… |
| `shop_shpN011.cfg.bin` | `0x21473C3C` | `464` o | **5** | Staminum, Staminum Alpha, Remède infect… |
| `shop_shpN012.cfg.bin` | `0x21473E10` | `336` o | **3** | Ramen au poulet, Ramen deluxe, Ramen complets |
| `shop_shpN013.cfg.bin` | `0x21473F64` | `384` o | **4** | Raviolis chinois, Foie à l'oignon, Omelette crabe… |
| `shop_shpN014.cfg.bin` | `0x214740E8` | `384` o | **4** | Carotte, Concombre, Pousse bambou… |
| `shop_shpN015.cfg.bin` | `0x2147426C` | `384` o | **4** | Cuisse de poulet, Morceau de lard, Langue de bœuf… |
| `shop_shpN016.cfg.bin` | `0x214743F0` | `1280` o | **20** | Petit EXPorbe, EXPorbe moyen, Grand EXPorbe… |
| `shop_shpN017.cfg.bin` | `0x214748F4` | `1040` o | **16** | Coups secrets, Tech. tip-top, Secrets de l'âme… |
| `shop_shpN018.cfg.bin` | `0x21474D08` | `384` o | **4** | Talisman force, Talisman d'esprit, Talisman de déf.… |
| `shop_shpN019.cfg.bin` | `0x21474E8C` | `224` o | **1** | Mélasse |
| `shop_shpN020.cfg.bin` | `0x21474F70` | `432` o | **5** | Chewing-gum, Bonb. poisseux, Chips géante… |
| `shop_shpN021.cfg.bin` | `0x21475124` | `384` o | **4** | Patte d'ours, Baguette, Pain au curry… |
| `shop_shpN022.cfg.bin` | `0x214752A8` | `224` o | **1** | Granité |
| `shop_shpN023.cfg.bin` | `0x2147538C` | `384` o | **4** | Cuisse de poulet, Morceau de lard, Langue de bœuf… |
| `shop_shpN024.cfg.bin` | `0x21475510` | `384` o | **4** | Carotte, Concombre, Pousse bambou… |
| `shop_shpN025.cfg.bin` | `0x21475694` | `544` o | **7** | Y-Cola, Thé de l'âme, Spiritizer Y… |
| `shop_shpT001.cfg.bin` | `0x214758B8` | `4496` o | **78** | Pensez Karaté, Pensez Karaté, Dico-tech… |
| `shop_shpT002.cfg.bin` | `0x21476A4C` | `592` o | **8** | Pièce rouge, Pièce jaune, Pièce orange… |

## `shop_shpM001.cfg.bin` (`0x214722A8`, 2 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x214722C8` |
| 1 | Thé de l'âme | `0xF585391C` | `120` | `0` | `0x214722FC` |

## `shop_shpM002.cfg.bin` (`0x214723BC`, 2 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x214723DC` |
| 1 | Spiritizer Y | `0x8282098A` | `120` | `0` | `0x21472410` |

## `shop_shpM003.cfg.bin` (`0x214724D0`, 2 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Thé de l'âme | `0xF585391C` | `120` | `0` | `0x214724F0` |
| 1 | Spiritizer Y | `0x8282098A` | `120` | `0` | `0x21472524` |

## `shop_shpN001.cfg.bin` (`0x214725E4`, 7 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Riz à la prune | `0x6B85C07A` | `100` | `0` | `0x21472604` |
| 1 | Riz dans feuille | `0xF28C91C0` | `140` | `0` | `0x21472638` |
| 2 | Riz œufs saumon | `0x858BA156` | `300` | `29` | `0x2147266C` |
| 3 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x214726A0` |
| 4 | Sandwich | `0x6A47AA4D` | `220` | `0` | `0x214726D4` |
| 5 | Ramen minute | `0x6ECAD6FF` | `180` | `58` | `0x21472708` |
| 6 | Poupée de fuite | `0x166FFC45` | `500` | `0` | `0x2147273C` |

## `shop_shpN002.cfg.bin` (`0x21472868`, 7 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Riz à la prune | `0x6B85C07A` | `100` | `0` | `0x21472888` |
| 1 | Riz dans feuille | `0xF28C91C0` | `140` | `0` | `0x214728BC` |
| 2 | Riz œufs saumon | `0x858BA156` | `300` | `29` | `0x214728F0` |
| 3 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x21472924` |
| 4 | Sandwich | `0x6A47AA4D` | `220` | `0` | `0x21472958` |
| 5 | Ramen minute | `0x6ECAD6FF` | `180` | `58` | `0x2147298C` |
| 6 | Poupée de fuite | `0x166FFC45` | `500` | `0` | `0x214729C0` |

## `shop_shpN003.cfg.bin` (`0x21472AEC`, 7 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Riz à la prune | `0x6B85C07A` | `100` | `0` | `0x21472B0C` |
| 1 | Riz dans feuille | `0xF28C91C0` | `140` | `0` | `0x21472B40` |
| 2 | Riz œufs saumon | `0x858BA156` | `300` | `29` | `0x21472B74` |
| 3 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x21472BA8` |
| 4 | Sandwich | `0x6A47AA4D` | `220` | `0` | `0x21472BDC` |
| 5 | Ramen minute | `0x6ECAD6FF` | `180` | `58` | `0x21472C10` |
| 6 | Poupée de fuite | `0x166FFC45` | `500` | `0` | `0x21472C44` |

## `shop_shpN004.cfg.bin` (`0x21472D70`, 7 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Riz à la prune | `0x6B85C07A` | `100` | `0` | `0x21472D90` |
| 1 | Riz dans feuille | `0xF28C91C0` | `140` | `0` | `0x21472DC4` |
| 2 | Riz œufs saumon | `0x858BA156` | `300` | `29` | `0x21472DF8` |
| 3 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x21472E2C` |
| 4 | Sandwich | `0x6A47AA4D` | `220` | `0` | `0x21472E60` |
| 5 | Ramen minute | `0x6ECAD6FF` | `180` | `58` | `0x21472E94` |
| 6 | Poupée de fuite | `0x166FFC45` | `500` | `0` | `0x21472EC8` |

## `shop_shpN005.cfg.bin` (`0x21472FF4`, 8 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Riz à la prune | `0x6B85C07A` | `100` | `0` | `0x21473014` |
| 1 | Riz dans feuille | `0xF28C91C0` | `140` | `0` | `0x21473048` |
| 2 | Riz œufs saumon | `0x858BA156` | `300` | `29` | `0x2147307C` |
| 3 | Riz à la crevette | `0x1BEF34F5` | `600` | `58` | `0x214730B0` |
| 4 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x214730E4` |
| 5 | Sandwich | `0x6A47AA4D` | `220` | `0` | `0x21473118` |
| 6 | Ramen minute | `0x6ECAD6FF` | `180` | `87` | `0x2147314C` |
| 7 | Poupée de fuite | `0x166FFC45` | `500` | `0` | `0x21473180` |

## `shop_shpN006.cfg.bin` (`0x214732C8`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Patte d'ours | `0xF34EFBF7` | `100` | `0` | `0x214732E8` |
| 1 | Baguette | `0x8449CB61` | `380` | `0` | `0x2147331C` |
| 2 | Pain au curry | `0x6D2A6E54` | `180` | `0` | `0x21473350` |
| 3 | Blablagel | `0x1A2D5EC2` | `600` | `0` | `0x21473384` |

## `shop_shpN007.cfg.bin` (`0x2147344C`, 9 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Maquereau séch. | `0xD17F1946` | `140` | `0` | `0x2147346C` |
| 1 | Sériole | `0x487648FC` | `260` | `0` | `0x214734A0` |
| 2 | Oursin cru | `0x3F71786A` | `1300` | `0` | `0x214734D4` |
| 3 | Thon 1er choix | `0xA115EDC9` | `15000` | `29` | `0x21473508` |
| 4 | Maquereau | `0x389FE8FC` | `250` | `0` | `0x2147353C` |
| 5 | Rascasse | `0xCF8AB891` | `600` | `0` | `0x21473570` |
| 6 | Ayu | `0xD69189D0` | `1300` | `0` | `0x214735A4` |
| 7 | Vivaneau rouge | `0xA820F56D` | `2800` | `0` | `0x214735D8` |
| 8 | Appât poissons | `0xAD574F4E` | `100` | `0` | `0x2147360C` |

## `shop_shpN008.cfg.bin` (`0x21473710`, 6 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Chewing-gum | `0x68011414` | `10` | `0` | `0x21473730` |
| 1 | Bonb. poisseux | `0xF10845AE` | `20` | `0` | `0x21473764` |
| 2 | Chips géante | `0x860F7538` | `30` | `0` | `0x21473798` |
| 3 | Bonbons fruits | `0x186BE09B` | `120` | `0` | `0x214737CC` |
| 4 | Granité | `0x6F6CD00D` | `300` | `0` | `0x21473800` |
| 5 | Pomme d'amour | `0xF66581B7` | `350` | `0` | `0x21473834` |

## `shop_shpN009.cfg.bin` (`0x21473914`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Lait | `0x69C37E23` | `120` | `0` | `0x21473934` |
| 1 | Café au lait | `0xF0CA2F99` | `200` | `0` | `0x21473968` |
| 2 | Lait aux fruits | `0x87CD1F0F` | `280` | `0` | `0x2147399C` |
| 3 | Lait merveilleux | `0x19A98AAC` | `1500` | `0` | `0x214739D0` |

## `shop_shpN010.cfg.bin` (`0x21473A98`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Hamburger | `0x6D4E0291` | `260` | `0` | `0x21473AB8` |
| 1 | Cheeseburger | `0xF447532B` | `340` | `0` | `0x21473AEC` |
| 2 | Double burger | `0x834063BD` | `500` | `0` | `0x21473B20` |
| 3 | Burger Miam | `0x1D24F61E` | `880` | `0` | `0x21473B54` |

## `shop_shpN011.cfg.bin` (`0x21473C3C`, 5 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Staminum | `0x17AD9672` | `1200` | `0` | `0x21473C5C` |
| 1 | Staminum Alpha | `0x8EA4C7C8` | `3000` | `0` | `0x21473C90` |
| 2 | Remède infect | `0x1429421C` | `3000` | `0` | `0x21473CC4` |
| 3 | Remède amer | `0x8D2013A6` | `6000` | `0` | `0x21473CF8` |
| 4 | Remède puiss. | `0xFA272330` | `12000` | `0` | `0x21473D2C` |

## `shop_shpN012.cfg.bin` (`0x21473E10`, 3 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Ramen au poulet | `0xF7C38745` | `420` | `0` | `0x21473E30` |
| 1 | Ramen deluxe | `0x80C4B7D3` | `650` | `0` | `0x21473E64` |
| 2 | Ramen complets | `0x1EA02270` | `1200` | `0` | `0x21473E98` |

## `shop_shpN013.cfg.bin` (`0x21473F64`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Raviolis chinois | `0x6454FBF5` | `180` | `0` | `0x21473F84` |
| 1 | Foie à l'oignon | `0xFD5DAA4F` | `260` | `0` | `0x21473FB8` |
| 2 | Omelette crabe | `0x8A5A9AD9` | `380` | `0` | `0x21473FEC` |
| 3 | Crevette piment | `0x143E0F7A` | `550` | `0` | `0x21474020` |

## `shop_shpN014.cfg.bin` (`0x214740E8`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Carotte | `0xD2FBCD28` | `100` | `0` | `0x21474108` |
| 1 | Concombre | `0x4BF29C92` | `100` | `0` | `0x2147413C` |
| 2 | Pousse bambou | `0x3CF5AC04` | `500` | `0` | `0x21474170` |
| 3 | Matsutake | `0xA29139A7` | `8000` | `0` | `0x214741A4` |

## `shop_shpN015.cfg.bin` (`0x2147426C`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Cuisse de poulet | `0xD0BD7371` | `180` | `0` | `0x2147428C` |
| 1 | Morceau de lard | `0x49B422CB` | `340` | `0` | `0x214742C0` |
| 2 | Langue de bœuf | `0x3EB3125D` | `550` | `0` | `0x214742F4` |
| 3 | Bœuf persillé | `0xA0D787FE` | `18000` | `0` | `0x21474328` |

## `shop_shpN016.cfg.bin` (`0x214743F0`, 20 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Petit EXPorbe | `0x1320EAC0` | `3000` | `0` | `0x21474410` |
| 1 | EXPorbe moyen | `0x8A29BB7A` | `15000` | `0` | `0x21474444` |
| 2 | Grand EXPorbe | `0xFD2E8BEC` | `54000` | `29` | `0x21474478` |
| 3 | Bague normale | `0x2F61B53F` | `10000` | `0` | `0x214744AC` |
| 4 | Amulette vide | `0xB668E485` | `10000` | `0` | `0x214744E0` |
| 5 | Bracelet usé | `0x4511AA26` | `5000` | `0` | `0x21474514` |
| 6 | Bracelet rocker | `0xDC18FB9C` | `16000` | `0` | `0x21474548` |
| 7 | Bracelet brute | `0xAB1FCB0A` | `38000` | `0` | `0x2147457C` |
| 8 | Anneau rouillé | `0x44D3C011` | `5000` | `0` | `0x214745B0` |
| 9 | Bague mimi | `0xDDDA91AB` | `16000` | `0` | `0x214745E4` |
| 10 | Anneau illusion | `0xAADDA13D` | `38000` | `0` | `0x21474618` |
| 11 | Amul. vieillotte | `0x46957E48` | `5000` | `0` | `0x2147464C` |
| 12 | Amulette runique | `0xDF9C2FF2` | `16000` | `0` | `0x21474680` |
| 13 | Amulette armure | `0xA89B1F64` | `38000` | `0` | `0x214746B4` |
| 14 | Badge simple | `0x4757147F` | `5000` | `0` | `0x214746E8` |
| 15 | Badge brillant | `0xDE5E45C5` | `16000` | `0` | `0x2147471C` |
| 16 | Badge d'Hermès | `0xA9597553` | `38000` | `0` | `0x21474750` |
| 17 | Reporeiller | `0xB4CF38A0` | `70000` | `29` | `0x21474784` |
| 18 | Noctude | `0xDAD33977` | `90000` | `29` | `0x214747B8` |
| 19 | Insigne de haine | `0x2DC6691A` | `55000` | `29` | `0x214747EC` |

## `shop_shpN017.cfg.bin` (`0x214748F4`, 16 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Coups secrets | `0x10A43EAE` | `20000` | `0` | `0x21474914` |
| 1 | Tech. tip-top | `0x89AD6F14` | `20000` | `0` | `0x21474948` |
| 2 | Secrets de l'âme | `0xFEAA5F82` | `20000` | `0` | `0x2147497C` |
| 3 | La vie en tête | `0x1BF87993` | `25000` | `0` | `0x214749B0` |
| 4 | Pensez Karaté | `0x82F12829` | `980` | `0` | `0x214749E4` |
| 5 | Vivez Karaté | `0xF5F618BF` | `5000` | `0` | `0x21474A18` |
| 6 | Dico-tech | `0x6B928D1C` | `980` | `0` | `0x21474A4C` |
| 7 | Techni-clopédie | `0x1C95BD8A` | `5000` | `0` | `0x21474A80` |
| 8 | La déf. de A à Z | `0x859CEC30` | `980` | `0` | `0x21474AB4` |
| 9 | Tout sur la déf. | `0xF29BDCA6` | `5000` | `0` | `0x21474AE8` |
| 10 | Docteur Tit'ange | `0x6224C137` | `980` | `0` | `0x21474B1C` |
| 11 | Au rev., Tit'ange | `0x1523F1A1` | `5000` | `0` | `0x21474B50` |
| 12 | Petite teigne | `0x75E47844` | `980` | `0` | `0x21474B84` |
| 13 | Teigne parfaite | `0x02E348D2` | `5000` | `0` | `0x21474BB8` |
| 14 | Secours mag #7 | `0x9BEA1968` | `980` | `0` | `0x21474BEC` |
| 15 | Sec. hors-série | `0xECED29FE` | `5000` | `0` | `0x21474C20` |

## `shop_shpN018.cfg.bin` (`0x21474D08`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Talisman force | `0x15EB282B` | `1000` | `0` | `0x21474D28` |
| 1 | Talisman d'esprit | `0x8CE27991` | `1000` | `0` | `0x21474D5C` |
| 2 | Talisman de déf. | `0xFBE54907` | `1000` | `0` | `0x21474D90` |
| 3 | Talisman vitesse | `0x6581DCA4` | `1000` | `0` | `0x21474DC4` |

## `shop_shpN019.cfg.bin` (`0x21474E8C`, 1 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Mélasse | `0x345E1EF4` | `100` | `0` | `0x21474EAC` |

## `shop_shpN020.cfg.bin` (`0x21474F70`, 5 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Chewing-gum | `0x68011414` | `10` | `0` | `0x21474F90` |
| 1 | Bonb. poisseux | `0xF10845AE` | `20` | `0` | `0x21474FC4` |
| 2 | Chips géante | `0x860F7538` | `30` | `0` | `0x21474FF8` |
| 3 | Bonbons fruits | `0x186BE09B` | `120` | `0` | `0x2147502C` |
| 4 | Pomme d'amour | `0xF66581B7` | `350` | `0` | `0x21475060` |

## `shop_shpN021.cfg.bin` (`0x21475124`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Patte d'ours | `0xF34EFBF7` | `100` | `0` | `0x21475144` |
| 1 | Baguette | `0x8449CB61` | `380` | `0` | `0x21475178` |
| 2 | Pain au curry | `0x6D2A6E54` | `180` | `0` | `0x214751AC` |
| 3 | Blablagel | `0x1A2D5EC2` | `600` | `0` | `0x214751E0` |

## `shop_shpN022.cfg.bin` (`0x214752A8`, 1 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Granité | `0x6F6CD00D` | `300` | `0` | `0x214752C8` |

## `shop_shpN023.cfg.bin` (`0x2147538C`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Cuisse de poulet | `0xD0BD7371` | `180` | `0` | `0x214753AC` |
| 1 | Morceau de lard | `0x49B422CB` | `340` | `0` | `0x214753E0` |
| 2 | Langue de bœuf | `0x3EB3125D` | `550` | `0` | `0x21475414` |
| 3 | Bœuf persillé | `0xA0D787FE` | `18000` | `0` | `0x21475448` |

## `shop_shpN024.cfg.bin` (`0x21475510`, 4 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Carotte | `0xD2FBCD28` | `100` | `0` | `0x21475530` |
| 1 | Concombre | `0x4BF29C92` | `100` | `0` | `0x21475564` |
| 2 | Pousse bambou | `0x3CF5AC04` | `500` | `0` | `0x21475598` |
| 3 | Matsutake | `0xA29139A7` | `8000` | `0` | `0x214755CC` |

## `shop_shpN025.cfg.bin` (`0x21475694`, 7 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Y-Cola | `0x6C8C68A6` | `120` | `0` | `0x214756B4` |
| 1 | Thé de l'âme | `0xF585391C` | `120` | `0` | `0x214756E8` |
| 2 | Spiritizer Y | `0x8282098A` | `120` | `0` | `0x2147571C` |
| 3 | Lait | `0x69C37E23` | `120` | `0` | `0x21475750` |
| 4 | Café au lait | `0xF0CA2F99` | `200` | `0` | `0x21475784` |
| 5 | Lait aux fruits | `0x87CD1F0F` | `280` | `0` | `0x214757B8` |
| 6 | Lait merveilleux | `0x19A98AAC` | `1500` | `0` | `0x214757EC` |

## `shop_shpT001.cfg.bin` (`0x214758B8`, 78 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Pensez Karaté | `0x82F12829` | `0` | `0` | `0x214758D8` |
| 1 | Pensez Karaté | `0x82F12829` | `0` | `0` | `0x2147590C` |
| 2 | Dico-tech | `0x6B928D1C` | `0` | `0` | `0x21475940` |
| 3 | Dico-tech | `0x6B928D1C` | `0` | `0` | `0x21475974` |
| 4 | La déf. de A à Z | `0x859CEC30` | `0` | `0` | `0x214759A8` |
| 5 | La déf. de A à Z | `0x859CEC30` | `0` | `0` | `0x214759DC` |
| 6 | Docteur Tit'ange | `0x6224C137` | `0` | `0` | `0x21475A10` |
| 7 | Docteur Tit'ange | `0x6224C137` | `0` | `0` | `0x21475A44` |
| 8 | Petite teigne | `0x75E47844` | `0` | `0` | `0x21475A78` |
| 9 | Petite teigne | `0x75E47844` | `0` | `0` | `0x21475AAC` |
| 10 | Secours mag #7 | `0x9BEA1968` | `0` | `0` | `0x21475AE0` |
| 11 | Secours mag #7 | `0x9BEA1968` | `0` | `0` | `0x21475B14` |
| 12 | Vivez Karaté | `0xF5F618BF` | `0` | `0` | `0x21475B48` |
| 13 | Techni-clopédie | `0x1C95BD8A` | `0` | `0` | `0x21475B7C` |
| 14 | Tout sur la déf. | `0xF29BDCA6` | `0` | `0` | `0x21475BB0` |
| 15 | Au rev., Tit'ange | `0x1523F1A1` | `0` | `0` | `0x21475BE4` |
| 16 | Teigne parfaite | `0x02E348D2` | `0` | `0` | `0x21475C18` |
| 17 | Sec. hors-série | `0xECED29FE` | `0` | `0` | `0x21475C4C` |
| 18 | Bracelet usé | `0x4511AA26` | `0` | `0` | `0x21475C80` |
| 19 | Bracelet rocker | `0xDC18FB9C` | `0` | `0` | `0x21475CB4` |
| 20 | Bracelet brute | `0xAB1FCB0A` | `0` | `0` | `0x21475CE8` |
| 21 | Anneau rouillé | `0x44D3C011` | `0` | `0` | `0x21475D1C` |
| 22 | Bague mimi | `0xDDDA91AB` | `0` | `0` | `0x21475D50` |
| 23 | Anneau illusion | `0xAADDA13D` | `0` | `0` | `0x21475D84` |
| 24 | Amul. vieillotte | `0x46957E48` | `0` | `0` | `0x21475DB8` |
| 25 | Amulette runique | `0xDF9C2FF2` | `0` | `0` | `0x21475DEC` |
| 26 | Amulette armure | `0xA89B1F64` | `0` | `0` | `0x21475E20` |
| 27 | Badge simple | `0x4757147F` | `0` | `0` | `0x21475E54` |
| 28 | Badge brillant | `0xDE5E45C5` | `0` | `0` | `0x21475E88` |
| 29 | Badge d'Hermès | `0xA9597553` | `0` | `0` | `0x21475EBC` |
| 30 | Matsutake | `0xA29139A7` | `0` | `0` | `0x21475EF0` |
| 31 | Bœuf persillé | `0xA0D787FE` | `0` | `0` | `0x21475F24` |
| 32 | Oursin cru | `0x3F71786A` | `0` | `0` | `0x21475F58` |
| 33 | Thon 1er choix | `0xA115EDC9` | `0` | `0` | `0x21475F8C` |
| 34 | Remède infect | `0x1429421C` | `0` | `0` | `0x21475FC0` |
| 35 | Remède infect | `0x1429421C` | `0` | `0` | `0x21475FF4` |
| 36 | Remède amer | `0x8D2013A6` | `0` | `0` | `0x21476028` |
| 37 | Remède amer | `0x8D2013A6` | `0` | `0` | `0x2147605C` |
| 38 | Remède puiss. | `0xFA272330` | `0` | `0` | `0x21476090` |
| 39 | Remède puiss. | `0xFA272330` | `0` | `0` | `0x214760C4` |
| 40 | Petit EXPorbe | `0x1320EAC0` | `0` | `0` | `0x214760F8` |
| 41 | Petit EXPorbe | `0x1320EAC0` | `0` | `0` | `0x2147612C` |
| 42 | EXPorbe moyen | `0x8A29BB7A` | `0` | `0` | `0x21476160` |
| 43 | EXPorbe moyen | `0x8A29BB7A` | `0` | `0` | `0x21476194` |
| 44 | Grand EXPorbe | `0xFD2E8BEC` | `0` | `0` | `0x214761C8` |
| 45 | Grand EXPorbe | `0xFD2E8BEC` | `0` | `0` | `0x214761FC` |
| 46 | Bague normale | `0x2F61B53F` | `0` | `0` | `0x21476230` |
| 47 | Bague normale | `0x2F61B53F` | `0` | `0` | `0x21476264` |
| 48 | Amulette vide | `0xB668E485` | `0` | `0` | `0x21476298` |
| 49 | Amulette vide | `0xB668E485` | `0` | `0` | `0x214762CC` |
| 50 | Rubis | `0xC16FD413` | `0` | `0` | `0x21476300` |
| 51 | Rubis | `0xC16FD413` | `0` | `0` | `0x21476334` |
| 52 | Aigue-marine | `0x51D0C982` | `0` | `0` | `0x21476368` |
| 53 | Aigue-marine | `0x51D0C982` | `0` | `0` | `0x2147639C` |
| 54 | Topaze | `0x26D7F914` | `0` | `0` | `0x214763D0` |
| 55 | Topaze | `0x26D7F914` | `0` | `0` | `0x21476404` |
| 56 | Tourmaline | `0x461070F1` | `0` | `0` | `0x21476438` |
| 57 | Tourmaline | `0x461070F1` | `0` | `0` | `0x2147646C` |
| 58 | Opale | `0x31174067` | `0` | `0` | `0x214764A0` |
| 59 | Opale | `0x31174067` | `0` | `0` | `0x214764D4` |
| 60 | Émeraude | `0xA81E11DD` | `0` | `0` | `0x21476508` |
| 61 | Émeraude | `0xA81E11DD` | `0` | `0` | `0x2147653C` |
| 62 | Étoile dansante | `0xAC952579` | `0` | `0` | `0x21476570` |
| 63 | Étoile dansante | `0xAC952579` | `0` | `0` | `0x214765A4` |
| 64 | Manteau d'allégr. | `0x3BC4BA5E` | `0` | `0` | `0x214765D8` |
| 65 | Ceinture retenue | `0x419CD694` | `0` | `0` | `0x2147660C` |
| 66 | Coiffe de singe | `0xAF92B7B8` | `0` | `0` | `0x21476640` |
| 67 | Laméliore | `0x2C04032D` | `0` | `0` | `0x21476674` |
| 68 | Grigrififi | `0x5B0333BB` | `0` | `0` | `0x214766A8` |
| 69 | Réflector | `0xC20A6201` | `0` | `0` | `0x214766DC` |
| 70 | Clochette force | `0xDB115340` | `0` | `29` | `0x21476710` |
| 71 | Cloch. charme | `0xAC1663D6` | `0` | `70` | `0x21476744` |
| 72 | Cloch. vigueur | `0x3272F675` | `0` | `111` | `0x21476778` |
| 73 | Cloch. vitesse | `0x4575C6E3` | `0` | `152` | `0x214767AC` |
| 74 | Épée légendaire | `0x1A3A13A4` | `0` | `193` | `0x214767E0` |
| 75 | Épée maudite | `0x8333421E` | `0` | `193` | `0x21476814` |
| 76 | Âme imbattable | `0x63E6AB00` | `0` | `234` | `0x21476848` |
| 77 | Âme du général | `0xF4347288` | `0` | `234` | `0x2147687C` |

## `shop_shpT002.cfg.bin` (`0x21476A4C`, 8 articles)

| # | Objet (FR) | `ItemHash` | Prix / Pts | Condition (`col[10]`) | Offset `yw1_a.fa` |
|---:|---|---|---:|---:|---|
| 0 | Pièce rouge | `0x9A89BF7C` | `0` | `0` | `0x21476A6C` |
| 1 | Pièce jaune | `0x0380EEC6` | `0` | `0` | `0x21476AA0` |
| 2 | Pièce orange | `0x7487DE50` | `0` | `0` | `0x21476AD4` |
| 3 | Pièce rose | `0xEAE34BF3` | `0` | `0` | `0x21476B08` |
| 4 | Pièce verte | `0x9DE47B65` | `0` | `0` | `0x21476B3C` |
| 5 | Pièce bleue | `0x04ED2ADF` | `0` | `0` | `0x21476B70` |
| 6 | Pièce mauve | `0x73EA1A49` | `0` | `0` | `0x21476BA4` |
| 7 | Pièce bleu ciel | `0xE35507D8` | `0` | `0` | `0x21476BD8` |
