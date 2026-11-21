import sys, collections
sys.path.insert(0, r"C:\Users\Mateo\Documents\Ai\ykw-re-data-map\tools")
import xq
ARC = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\yw1_a.fa"
IDX = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\arc0_index.txt"
DATA = 0x7CB78
entrees = []
for line in open(IDX, encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3 and p[2].endswith(".xq"):
        entrees.append((int(p[0]), int(p[1]), p[2]))
ok = 0; echecs = []
types = collections.Counter(); cmds = collections.Counter()
nf = ni = 0
with open(ARC, "rb") as f:
    for taille, off, nom in entrees:
        f.seek(DATA + off); blob = f.read(taille)
        try:
            s = xq.parse(blob)
        except Exception as e:
            echecs.append((nom, type(e).__name__, str(e)[:70])); continue
        ok += 1
        nf += len(s.functions); ni += len(s.instructions)
        for ins in s.instructions: cmds[ins.cmd] += 1
        for a in s.args: types[a.type] += 1
print("analyses : %d / %d" % (ok, len(entrees)))
print("fonctions : %d | instructions : %d | args : %d" % (nf, ni, sum(types.values())))
print("types d'arguments :", dict(sorted(types.items())))
print("opcodes distincts : %d" % len(cmds))
print("plus frequents :", cmds.most_common(8))
if echecs:
    print("\n%d echecs :" % len(echecs))
    for e in echecs[:6]: print("   ", e)
