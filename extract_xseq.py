ARC = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\yw1_a.fa"
IDX = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\arc0_index.txt"
DATA = 0x7CB78
for line in open(IDX, encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3 and p[2] == "seq/view/view_sound.xq":
        with open(ARC, "rb") as f:
            f.seek(DATA + int(p[1])); b = f.read(int(p[0]))
        open(r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\view_sound.xq","wb").write(b)
        print("extrait", len(b), "o")
