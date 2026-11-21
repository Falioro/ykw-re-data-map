ARC = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\yw1_a.fa"
IDX = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\arc0_index.txt"
DATA = 0x7CB78
voulu = {"seq/prog_common_001e.xq": r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\prog_common_001e.xq"}
for line in open(IDX, encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3 and p[2] in voulu:
        taille, off = int(p[0]), int(p[1])
        with open(ARC, "rb") as f:
            f.seek(DATA + off); b = f.read(taille)
        open(voulu[p[2]], "wb").write(b)
        print("extrait", p[2], len(b), "o | magic", b[:4])
