import sys, struct
sys.path.insert(0, r"C:\Users\Mateo\Documents\Ai\ykw-re-data-map\tools")
import xq
ARC = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\yw1_a.fa"
IDX = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\arc0_index.txt"
DATA = 0x7CB78
blob = None
for line in open(IDX, encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3 and p[2] == "seq/view/view_sound.xq":
        with open(ARC, "rb") as f:
            f.seek(DATA + int(p[1])); blob = f.read(int(p[0]))
sec = xq.decompress_l5(blob[0x20:])
print("100 octets decompresses :")
for i in range(0, 100, 20):
    c = sec[i:i+20]
    print("  rec %d : %s" % (i//20, c.hex(" ")))
    print("          u32 = %s" % ["0x%08X" % struct.unpack_from("<I", c, 4*j)[0] for j in range(5)])
    print("          u16 = %s" % ["%d" % struct.unpack_from("<H", c, 4*j)[0] for j in range(5)])
# la table des chaines
strs = xq.decompress_l5(blob[0x45C:])
print("\nchaines (%d o) :" % len(strs), strs[:120])
