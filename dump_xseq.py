import struct
ARC = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\yw1_a.fa"
IDX = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\arc0_index.txt"
DATA = 0x7CB78
blob = None
for line in open(IDX, encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3 and p[2] == "seq/view/view_sound.xq":
        with open(ARC, "rb") as f:
            f.seek(DATA + int(p[1])); blob = f.read(int(p[0]))
print("taille", len(blob), "| magic", blob[:4])
for i in range(0, 0x60, 16):
    c = blob[i:i+16]
    print("  +0x%03X  %s  |%s|" % (i, c.hex(" "), "".join(chr(x) if 32 <= x < 127 else "." for x in c)))
print("\nu32 a partir de +0x04 :")
for i in range(4, 0x30, 4):
    print("   +0x%02X : 0x%08X (%d)" % (i, struct.unpack_from("<I", blob, i)[0], struct.unpack_from("<I", blob, i)[0]))
