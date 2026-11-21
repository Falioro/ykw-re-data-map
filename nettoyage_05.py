from pathlib import Path
p = Path(r"C:\Users\Mateo\Documents\Ai\ykw-re-data-map\docs\05-save.md")
t = p.read_text(encoding="utf-8")
# 1) titre head.yw orphelin, juste avant "## Preuve par consommation"
orphelin = "## `head.yw` : le résumé du menu de chargement\n\n## Preuve par consommation"
if orphelin in t:
    t = t.replace(orphelin, "## Preuve par consommation")
    print("titre orphelin retire")
# 2) sous-section dupliquee, deja fondue dans le tableau
deb = t.find("### Ce qui tient à la sauvegarde (quantités vs composition)")
if deb >= 0:
    fin = t.find("## `head.yw` : le résumé du menu de chargement", deb)
    if fin < 0:
        fin = len(t)
    t = t[:deb] + t[fin:]
    print("sous-section dupliquee retiree (%d o)" % (fin - deb))
p.write_text(t, encoding="utf-8")
print("taille finale :", len(t.encode("utf-8")))
