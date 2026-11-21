import sys, collections, traceback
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
print("fichiers a tester :", len(entrees))
ok = 0; echecs = []; magies = collections.Counter()
types = collections.Counter(); cmds = collections.Counter()
total_f = total_i = 0
with open(ARC, "rb") as f:
    for taille, off, nom in entrees:
        f.seek(DATA + off); blob = f.read(taille)
        magies[blob[:4]] += 1
        try:
            s = xq.parse(blob)
            ok += 1
            total_f += len(s.functions); total_i += len(s.insts)
            for ins in s.insts: cmds[ins.cmd] += 1
            for a in s.args: types[a.type] += 1
        except Exception as e:
            echecs.append((nom, type(e).__name__, str(e)[:60]))
print("analyses : %d / %d" % (ok, len(entrees)))
print("magies :", {m.decode("latin-1"): c for m, c in magies.items()})
print("fonctions : %d | instructions : %d" % (total_f, total_i))
print("types d'arguments :", dict(sorted(types.items())))
print("opcodes distincts :", len(cmds), "| plus frequents :", cmds.most_common(6))
if echecs:
    print("\n%d echecs :" % len(echecs))
    for e in echecs[:10]: print("   ", e)
