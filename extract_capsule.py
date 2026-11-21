ARC = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\yw1_a.fa"
IDX = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\arc0_index.txt"
DATA = 0x7CB78
out = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\capsule.xq"
for line in open(IDX, encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3 and p[2] == "seq/capsule/capsule.xq":
        taille, off = int(p[0]), int(p[1])
        with open(ARC, "rb") as f:
            f.seek(DATA + off); b = f.read(taille)
        open(out, "wb").write(b)
        print("extrait :", out, len(b), "o | magic", b[:4])
        break
