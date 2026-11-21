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
        taille, off = int(p[0]), int(p[1])
        with open(ARC, "rb") as f:
            f.seek(DATA + off); blob = f.read(taille)
print("taille :", len(blob))
print("magic :", blob[:4])
ch = struct.unpack_from("<12H", blob, 0)
print("en-tete :", ["0x%04X" % v for v in ch])
noms = ["magic_lo","nfunc","func_off","sym_off","nsym","inst_off","ninst","arg_off","narg","nvar","str_off","x"]
for n, v in zip(noms, ch): print("   %-9s %5d  (x4 = 0x%X)" % (n, v, v*4))
# decompression de la section fonctions
func_off = ch[2]*4
hdr = struct.unpack_from("<I", blob, func_off)[0]
meth = hdr & 7; dec = hdr >> 3
print("\nsection fonctions @0x%X : hdr=0x%08X methode=%d taille=%d" % (func_off, hdr, meth, dec))
sec = xq.decompress_l5(blob[func_off:])
print("decompresse : %d octets" % len(sec))
print("  /nfunc (%d) = %.1f" % (ch[1], len(sec)/ch[1]))
print("  20 premiers u32 :", ["0x%08X" % struct.unpack_from("<I", sec, 4*i)[0] for i in range(10)])
