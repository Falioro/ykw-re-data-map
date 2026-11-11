# 05 — Sauvegarde (`game1.yw`)

**Statut : ❌ inconnu** — cette page est un plan de travail, pas un résultat.

## Ce qu'on sait

- Le fichier de sauvegarde s'appelle **`game1.yw`**.
- Ce n'est **pas** un fichier de sauvegarde 3DS standard : c'est un conteneur
  propre à Level-5, donc **le chiffrement, s'il y en a, est celui du jeu**, pas
  celui de la console.
- Sous émulateur, les sauvegardes sont des fichiers en clair dans le dossier de
  données du titre :
  `<user>/sdmc/Nintendo 3DS/<id>/<id>/title/00040000/00167800/data/00000001/`
- Sur console réelle, une couche supplémentaire s'ajoute (conteneur DISA/DIFF +
  CMAC de la console). Ce n'est **pas** le sujet de cette page.

## Ce qu'on ne sait pas

- [ ] Y a-t-il un chiffrement, un simple obfuscation, ou seulement un CRC ?
- [ ] Où sont les offsets des sections (argent, inventaire, Yo-kai recrutés,
      drapeaux d'histoire) ?
- [ ] Le fichier est-il réécrit en entier à chaque sauvegarde ?

## Plan

1. **Sauvegarder le dossier complet avant toute manipulation** (copie du
   répertoire `00000001/`).
2. **Mesurer l'entropie.** Un fichier en clair a des zones très structurées
   (séries de `00`, compteurs qui se suivent). Si l'entropie est uniformément
   ~8 bits/octet, c'est chiffré ou compressé.
3. **Chercher des invariants lisibles** : une chaîne connue (le nom du joueur,
   en UTF-8 **et** en UTF-16), la valeur d'argent connue (ex. 9999 = `0x270F`),
   une séquence de quantités d'inventaire.
4. **Comparer deux sauvegardes** faites à peu de choses près (même partie, un
   achat entre les deux) : si des octets changent aux mêmes offsets, c'est en
   clair.
5. Si c'est chiffré : poser un **watchpoint sur le tampon en clair** au moment
   de la sauvegarde. Le jeu déchiffre en chargeant et chiffre en écrivant ; le
   plaintext existe juste avant le chiffrement. Dumper à ce moment-là.
6. Localiser la routine de chiffrement dans `ykw_code_mem.bin` (voir
   [04 — mémoire](04-ram.md)), puis la reproduire en Python pour relire les
   sauvegardes hors émulateur.

## Critère de réussite

Pouvoir modifier l'argent dans une sauvegarde **avec un script**, recharger dans
le jeu et voir la valeur — sans passer par l'émulateur.

## Pourquoi c'est prioritaire

C'est la fonctionnalité que la communauté attend d'un dépôt de ce type : un
éditeur de sauvegarde se vérifie, se partage et se documente, alors qu'une
adresse RAM ne survit pas à un redémarrage.
